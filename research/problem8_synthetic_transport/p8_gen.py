"""Problem 8 -- the generator (arm S) and the matched direct forecaster (arm D).

design §3.3.  One dilated causal TCN backbone, kernel 3, sequence 300
(240 context bars + 60 horizon steps), channel width C and depth L from the
frozen capacity ladder (`small` 32/8, `mid` 64/12 default, `large` 128/16).
Both arms use the *same* backbone class, the same F_t (via p8_windows), the same
seed and the same optimiser schedule; they differ only in the head:

  S : conditional flow-matching head -- velocity v_θ(z_τ, τ, F_t) on the 60-step
      path, deterministic Euler ODE with 8 steps at sampling time (§3.3).
  D : quantile/CRPS head on the final position -- Q pinball quantiles of the
      60-minute return and of the log realised volatility.  No sampling, no
      transport.

CAUSAL MASKING (design §3.3, after Acciaio-Eckstein-Hou).  Every convolution is
left-padded, so the velocity at horizon coordinate s is a function of
(F_t, z_{≤s}) only.  The induced noise→path map is therefore triangular in time,
i.e. the coupling it defines with the reference Gaussian is causal.  This is the
TC-VAE-style constraint the design calls load-bearing for *generator
correctness*.  `test_causality()` verifies it numerically by perturbation.

CONTEXT CACHING.  At sampling time the 240 context positions do not depend on z,
so their per-layer activations are computed once per event and reused for all
N × ODE-steps evaluations; only the 60 horizon positions are recomputed.  This
is a 5x reduction in sampling flops against the design's §6.1 arithmetic (which
costs every sample at the full 300-length sequence) and is the reason the gate
stage fits locally.  `test_cache()` asserts the cached path reproduces the full
forward pass to float32 tolerance.

REFERENCE MEASURE (design amendment A2, 2026-08-09 -- see gate_stage_results.md
§F.2).  The flow's reference measure is a **driftless Gaussian random walk at the
trailing per-minute scale**, not white noise.  It is implemented as a white
N(0, I_60) base in the *per-minute increment* coordinate `u = diff(path)`; since
`cumsum` is linear, causal and invertible, that is exactly equivalent to a
Brownian base in path coordinates, and flow matching commutes with the transform
(the interpolant, the velocity and the conditional expectation all map through
`cumsum`).  Causality is preserved because a prefix of `u` determines and is
determined by the same prefix of `path`, so the triangular/prefix-closure
argument that makes the induced coupling causal is untouched.

WHY IT IS NOT A COSMETIC CHOICE.  The target path's covariance (measured on the
BTCUSDT dev region, in sigma-hat units) has eigen-sds spanning 0.57 to 44.9,
against a white base's 1.0.  Even with the EXACT marginal velocity field, an
8-step forward-Euler integration of a flow with that much anisotropic gain
delivers only **0.276** of the target terminal dispersion -- which is the
measured ~3.9x under-dispersion of the first dev-scale run, essentially exactly
(measured deficit 0.259).  In the increment coordinate the eigen-sds span
1.01 to 1.72 and the same 8 steps deliver 0.848; with Heun (2nd order, 2 NFE per
step) they deliver 0.997.  `p8_dispersion_diag.py` reproduces all of these.
"""
from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import p8_data as D

L_CTX, HZN, SEQ = D.L_CTX, D.H, D.L_CTX + D.H
DILS = [1, 2, 4, 8, 16, 32]
RUNGS = {"small": (32, 8), "mid": (64, 12), "large": (128, 16), "survey": (128, 24)}
N_Q = 19
QLEV = torch.tensor([(i + 1) / (N_Q + 1) for i in range(N_Q)], dtype=torch.float32)

# --- frozen sampler specification (design §3.3 as amended, A2/A3) -------------
REF_MEASURE = "brownian"    # {"brownian", "white"}; "white" is the pre-amendment
                            # behaviour and is retained ONLY so the defect can be
                            # reproduced by p8_dispersion_diag.py
ODE_METHOD = "heun"         # {"heun", "euler"}; 2nd order, 2 NFE per step
ODE_STEPS = 8               # NFE = 16.  Selected by the §7.4(d3) discretisation
                            # criterion, not by cost: see the docstring table.


def tau_embed(tau: torch.Tensor, dim: int = 8) -> torch.Tensor:
    """Sinusoidal embedding of the flow time τ ∈ [0,1]."""
    f = torch.exp(torch.arange(dim // 2, device=tau.device) * math.log(50.0) / (dim // 2 - 1))
    a = tau[:, None] * f[None, :] * 2 * math.pi
    return torch.cat([torch.sin(a), torch.cos(a)], dim=1)


class Backbone(nn.Module):
    """Shared dilated causal TCN.  in_ch = 6 fine + 1 z + 1 horizon-flag."""

    def __init__(self, C: int, layers: int, cond_dim: int = 44):
        super().__init__()
        self.C, self.L = C, layers
        self.dils = [DILS[i % len(DILS)] for i in range(layers)]
        self.inp = nn.Conv1d(8, C, 1)
        self.convs = nn.ModuleList([nn.Conv1d(C, C, 3, dilation=d) for d in self.dils])
        # coarse-branch encoder (design §3.1's K=128 x m=3 branch)
        self.cin = nn.Conv1d(3, 32, 1)
        self.cdils = [1, 2, 4, 8]
        self.cconv = nn.ModuleList([nn.Conv1d(32, 32, 3, dilation=d) for d in self.cdils])
        self.cond = nn.Linear(cond_dim, C)

    def encode_cond(self, coarse: torch.Tensor, tfeat: torch.Tensor,
                    tau: torch.Tensor | None) -> torch.Tensor:
        h = self.cin(coarse.transpose(1, 2))
        for cv, d in zip(self.cconv, self.cdils):
            h = h + F.gelu(cv(F.pad(h, (2 * d, 0))))
        v = [h[:, :, -1], tfeat]
        v.append(tau_embed(tau) if tau is not None
                 else torch.zeros(coarse.shape[0], 8, device=coarse.device))
        return self.cond(torch.cat(v, dim=1))

    # --------------------------------------------------------------- full pass
    def trunk(self, fine: torch.Tensor, z: torch.Tensor, cond: torch.Tensor):
        """fine (E,240,6), z (E,60) -> hidden (E,C,300)."""
        E = fine.shape[0]
        x = torch.zeros(E, 8, SEQ, device=fine.device, dtype=fine.dtype)
        x[:, :6, :L_CTX] = fine.transpose(1, 2)
        x[:, 6, L_CTX:] = z
        x[:, 7, L_CTX:] = 1.0
        h = self.inp(x) + cond[:, :, None]
        for cv, d in zip(self.convs, self.dils):
            h = h + F.gelu(cv(F.pad(h, (2 * d, 0))))
        return h

    # --------------------------------------------------------- cached sampling
    def context_cache(self, fine: torch.Tensor, cond: torch.Tensor):
        """Per-layer left-context activations (E, C, 2*dil) with z = 0."""
        E = fine.shape[0]
        x = torch.zeros(E, 8, L_CTX, device=fine.device, dtype=fine.dtype)
        x[:, :6, :] = fine.transpose(1, 2)
        h = self.inp(x) + cond[:, :, None]
        cache = []
        for cv, d in zip(self.convs, self.dils):
            cache.append(h[:, :, L_CTX - 2 * d:].contiguous())
            h = h + F.gelu(cv(F.pad(h, (2 * d, 0))))
        return cache

    def trunk_cached(self, cache, z: torch.Tensor, cond: torch.Tensor, rep: int):
        """Horizon-only trunk.  cache entries are (E,C,2d); z is (E*rep, 60)."""
        R = z.shape[0]
        x = torch.zeros(R, 8, HZN, device=z.device, dtype=z.dtype)
        x[:, 6, :] = z
        x[:, 7, :] = 1.0
        h = self.inp(x) + cond.repeat_interleave(rep, 0)[:, :, None]
        for cv, d, cc in zip(self.convs, self.dils, cache):
            pre = cc.repeat_interleave(rep, 0)
            h = h + F.gelu(cv(torch.cat([pre, h], dim=2)))
        return h


class GenS(nn.Module):
    """Arm S: conditional flow matching with causal masking.

    `ref` selects the reference measure (see the module docstring):
      "brownian"  the flow runs in the per-minute increment coordinate, i.e. the
                  reference is a driftless random walk at the trailing scale.
                  FROZEN CHOICE.
      "white"     the flow runs directly on the cumulative path against a white
                  N(0, I_60) base.  Retained only to reproduce the defect.
    """

    def __init__(self, rung="mid", ref: str = REF_MEASURE,
                 ode_method: str = ODE_METHOD, ode_steps: int = ODE_STEPS):
        super().__init__()
        if ref not in ("brownian", "white"):
            raise ValueError(f"unknown reference measure {ref!r}")
        if ode_method not in ("heun", "euler"):
            raise ValueError(f"unknown ODE method {ode_method!r}")
        C, L = RUNGS[rung]
        self.bb = Backbone(C, L)
        self.head = nn.Sequential(nn.Conv1d(C, C, 1), nn.GELU(), nn.Conv1d(C, 1, 1))
        self.rung, self.ref = rung, ref
        self.ode_method, self.ode_steps = ode_method, ode_steps

    # ------------------------------------------------- reference-measure change
    @staticmethod
    def to_ref(path: torch.Tensor, ref: str) -> torch.Tensor:
        """Cumulative path -> the coordinate the flow is defined in."""
        if ref == "brownian":
            return torch.diff(path, dim=-1, prepend=torch.zeros_like(path[..., :1]))
        return path

    @staticmethod
    def from_ref(z: torch.Tensor, ref: str) -> torch.Tensor:
        """Inverse of `to_ref`: back to the cumulative path every downstream
        functional (π, s_mag, the fidelity checks) is defined on."""
        return torch.cumsum(z, dim=-1) if ref == "brownian" else z

    def config(self) -> dict:
        return {"rung": self.rung, "ref_measure": self.ref,
                "ode_method": self.ode_method, "ode_steps": self.ode_steps,
                "nfe": self.ode_steps * (2 if self.ode_method == "heun" else 1)}

    def velocity(self, batch, z, tau):
        cond = self.bb.encode_cond(batch["coarse"], batch["tfeat"], tau)
        h = self.bb.trunk(batch["fine"], z, cond)[:, :, L_CTX:]
        return self.head(h)[:, 0, :]

    def loss(self, batch, gen: torch.Generator | None = None):
        z1 = self.to_ref(batch["path"], self.ref)
        E = z1.shape[0]
        z0 = torch.randn(z1.shape, device=z1.device, generator=gen)
        tau = torch.rand(E, device=z1.device, generator=gen)
        zt = (1 - tau)[:, None] * z0 + tau[:, None] * z1
        return F.mse_loss(self.velocity(batch, zt, tau), z1 - z0)

    @torch.no_grad()
    def sample(self, batch, n: int, steps: int | None = None,
               gen: torch.Generator | None = None, chunk: int = 16,
               method: str | None = None, base: torch.Tensor | None = None):
        """(E, n, 60) simulated CUMULATIVE paths in σ̂_t units.

        `cond` and the context cache depend on (F_t, τ) but not on z, so they are
        computed once per τ-grid point and reused across the n paths and, for
        Heun, across the predictor and corrector evaluations at the same τ.

        `base` (E, n, 60) supplies the reference-measure draw explicitly instead
        of sampling it from `gen`.  It exists for COMMON RANDOM NUMBERS: the ODE
        stability criterion §7.4(d3) compares the dispersion at `steps` and at
        `4 * steps`, and drawing the two legs from independent noise adds a
        variance term that has nothing to do with the discretisation being
        measured (gate_stage_results.md §G.7 item 5, §J.2.2).  With the same
        `base` the sampler is a deterministic map and the comparison isolates the
        step count exactly."""
        steps = self.ode_steps if steps is None else steps
        method = self.ode_method if method is None else method
        dev = batch["fine"].device
        E = batch["fine"].shape[0]
        if base is not None:
            if tuple(base.shape) != (E, n, HZN):
                raise ValueError(f"base must be {(E, n, HZN)}, got {tuple(base.shape)}")
            base = base.to(device=dev, dtype=torch.float32)
        out = torch.empty(E, n, HZN, device=dev)
        ntau = steps + 1 if method == "heun" else steps
        for i in range(0, E, chunk):
            j = min(i + chunk, E)
            sub = {k: v[i:j] for k, v in batch.items() if torch.is_tensor(v)}
            pre = []
            for s in range(ntau):
                tau = torch.full((j - i,), s / steps, device=dev)
                cond = self.bb.encode_cond(sub["coarse"], sub["tfeat"], tau)
                pre.append((cond, self.bb.context_cache(sub["fine"], cond)))
            z = (torch.randn((j - i) * n, HZN, device=dev, generator=gen)
                 if base is None else base[i:j].reshape((j - i) * n, HZN).clone())
            for s in range(steps):
                cond, cache = pre[s]
                v0 = self.head(self.bb.trunk_cached(cache, z, cond, n))[:, 0, :]
                if method == "euler":
                    z = z + v0 / steps
                else:
                    cond1, cache1 = pre[s + 1]
                    zp = z + v0 / steps
                    v1 = self.head(self.bb.trunk_cached(cache1, zp, cond1, n))[:, 0, :]
                    z = z + 0.5 * (v0 + v1) / steps
            out[i:j] = self.from_ref(z, self.ref).view(j - i, n, HZN)
            del pre
        return out


class GenD(nn.Module):
    """Arm D: matched direct forecaster -- same backbone, quantile/CRPS head."""

    def __init__(self, rung="mid"):
        super().__init__()
        C, L = RUNGS[rung]
        self.bb = Backbone(C, L)
        self.head = nn.Linear(C, 2 * N_Q)
        self.rung = rung

    def forward(self, batch):
        cond = self.bb.encode_cond(batch["coarse"], batch["tfeat"], None)
        z = torch.zeros(batch["fine"].shape[0], HZN, device=batch["fine"].device)
        h = self.bb.trunk(batch["fine"], z, cond)[:, :, -1]
        q = self.head(h)
        return q[:, :N_Q], q[:, N_Q:]

    def loss(self, batch, gen=None):
        p = batch["path"]
        y_ret = p[:, -1]
        step = torch.diff(p, dim=1, prepend=torch.zeros_like(p[:, :1]))
        y_rv = torch.log(torch.sqrt((step ** 2).sum(1)).clamp_min(1e-8))
        qr, qv = self(batch)
        lev = QLEV.to(p.device)
        lo = 0.0
        for q, y in ((qr, y_ret), (qv, y_rv)):
            e = y[:, None] - q
            lo = lo + torch.maximum(lev * e, (lev - 1) * e).mean()
        return lo

    @torch.no_grad()
    def predict(self, batch):
        qr, qv = self(batch)
        qr, _ = torch.sort(qr, dim=1)
        qv, _ = torch.sort(qv, dim=1)
        return qr.mean(1), qv.mean(1), qr, qv


# ------------------------------------------------------------------- training
def n_params(m):
    return sum(p.numel() for p in m.parameters())


def train(model, series, t_idx, *, epochs, batch=128, lr=3e-4, seed=0,
          device="cuda", val_t=None, log=None, wd=1e-4):
    torch.manual_seed(seed)
    np.random.seed(seed)
    model.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    nstep = max(1, (t_idx.size // batch)) * epochs
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=nstep,
                                              pct_start=0.15)
    gen = torch.Generator(device=device).manual_seed(seed + 991)
    rng = np.random.default_rng(seed + 17)
    hist = []
    k = 0
    for ep in range(epochs):
        perm = rng.permutation(t_idx.size)
        tot, nb = 0.0, 0
        for i in range(0, t_idx.size - batch + 1, batch):
            b = series.batch(t_idx[perm[i:i + batch]], device=device)
            lo = model.loss(b, gen)
            opt.zero_grad(set_to_none=True)
            lo.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            if k < nstep - 1:
                sch.step()
            k += 1
            tot += float(lo.detach()); nb += 1
        rec = {"epoch": ep, "train": tot / max(nb, 1)}
        if val_t is not None:
            rec["val"] = evaluate(model, series, val_t, device=device, seed=seed)
        hist.append(rec)
        if log:
            log(rec)
    return hist


@torch.no_grad()
def evaluate(model, series, t_idx, batch=256, device="cuda", seed=0):
    gen = torch.Generator(device=device).manual_seed(seed + 4242)
    tot, nb = 0.0, 0
    for i in range(0, t_idx.size, batch):
        b = series.batch(t_idx[i:i + batch], device=device)
        tot += float(model.loss(b, gen)); nb += 1
    return tot / max(nb, 1)


# ------------------------------------------------------------------- self-tests
def test_cache(rung="mid", device="cuda", tol=2e-3):
    torch.manual_seed(0)
    m = GenS(rung).to(device).eval()
    E, n = 3, 5
    b = {"fine": torch.randn(E, L_CTX, 6, device=device),
         "coarse": torch.randn(E, D.K_TRAIL, 3, device=device),
         "tfeat": torch.randn(E, 4, device=device)}
    z = torch.randn(E * n, HZN, device=device)
    tau = torch.rand(E, device=device)
    with torch.no_grad():
        cond = m.bb.encode_cond(b["coarse"], b["tfeat"], tau)
        hc = m.bb.trunk_cached(m.bb.context_cache(b["fine"], cond), z, cond, n)
        vc = m.head(hc)[:, 0, :]
        bf = {k: v.repeat_interleave(n, 0) for k, v in b.items()}
        hf = m.bb.trunk(bf["fine"], z, cond.repeat_interleave(n, 0))[:, :, L_CTX:]
        vf = m.head(hf)[:, 0, :]
    err = (vc - vf).abs().max().item() / vf.abs().max().item()
    assert err < tol, f"context cache mismatch: rel {err:.2e}"
    return err


def test_causality(rung="mid", device="cuda"):
    """Perturb z at coordinate s: no output coordinate < s may move."""
    torch.manual_seed(1)
    m = GenS(rung).to(device).eval()
    b = {"fine": torch.randn(2, L_CTX, 6, device=device),
         "coarse": torch.randn(2, D.K_TRAIL, 3, device=device),
         "tfeat": torch.randn(2, 4, device=device)}
    z = torch.randn(2, HZN, device=device)
    tau = torch.rand(2, device=device)
    with torch.no_grad():
        v0 = m.velocity(b, z, tau)
        worst = 0.0
        for s in (1, 17, 40, 59):
            z2 = z.clone(); z2[:, s] += 3.0
            d = (m.velocity(b, z2, tau) - v0).abs()
            worst = max(worst, d[:, :s].max().item())
    assert worst < 1e-5, f"causal mask leak {worst:.2e}"
    return worst


def test_crn(rung="small", device="cpu"):
    """Common random numbers.  With `base` supplied the sampler is a
    deterministic function of (F_t, base, steps), so the two legs of §7.4(d3)
    differ ONLY by the step count.

    Two stages, because an *untrained* velocity field makes the 8-step Heun
    integration chaotic -- the residual trunk carries O(20) activations, so a
    float32 reduction difference of 1e-7 grows to O(1e-2) by the last step, and
    a plumbing test must not be measuring that:
      (1) a zero velocity field, where the sampler must return `from_ref(base)`
          exactly, at any step count and any chunking -- this is the base
          plumbing, and it also reproduces §G.3's observation that a
          zero-velocity generator has no step dependence at all;
      (2) a scaled-down velocity field, a mild perturbation of the identity,
          where repeat calls must agree far more closely than the two step
          counts differ from each other.
    Thread count is pinned for the duration: CPU BLAS reduction order depends on
    it, and that is not what is under test."""
    nthreads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        torch.manual_seed(3)
        E, n = 4, 6
        b = {"fine": torch.randn(E, L_CTX, 6, device=device),
             "coarse": torch.randn(E, D.K_TRAIL, 3, device=device),
             "tfeat": torch.randn(E, 4, device=device)}
        base = torch.randn(E, n, HZN, device=device)

        m0 = GenS(rung).to(device).eval()
        with torch.no_grad():
            for prm in m0.head[-1].parameters():
                prm.zero_()
        want = GenS.from_ref(base, m0.ref)
        zero_err = 0.0
        for st in (None, m0.ode_steps * 4):
            got = m0.sample(b, n, st, None, chunk=2, base=base)
            zero_err = max(zero_err, float((got - want).abs().max()))
        got3 = m0.sample(b, n, None, None, chunk=3, base=base)
        zero_err = max(zero_err, float((got3 - want).abs().max()))
        assert zero_err < 1e-5, f"base plumbing / step independence: {zero_err:.2e}"

        m = GenS(rung).to(device).eval()
        with torch.no_grad():
            for prm in m.head.parameters():
                prm.mul_(0.005)
        a1 = m.sample(b, n, None, None, chunk=2, base=base)
        a1b = m.sample(b, n, None, None, chunk=2, base=base)
        a4 = m.sample(b, n, m.ode_steps * 4, None, chunk=2, base=base)
        rep = float((a1 - a1b).abs().max())
        d14 = float((a1 - a4).abs().max())
        assert rep == 0.0, f"same base did not reproduce: {rep:.3e}"
        assert d14 > 0.0, "4x steps must move the solution"
        g1 = torch.Generator(device=device).manual_seed(1)
        g2 = torch.Generator(device=device).manual_seed(2)
        ind = float((m.sample(b, n, None, g1, chunk=2)
                     - m.sample(b, n, None, g2, chunk=2)).abs().max())
        assert ind > 10.0 * d14, ("independent draws must differ by far more than "
                                  "the discretisation effect -- which is the whole "
                                  f"point of CRN: {ind:.3e} vs {d14:.3e}")
        return {"zero_velocity_plumbing": zero_err, "crn_repeat": rep,
                "crn_1x_vs_4x": d14, "independent_draws": ind}
    finally:
        torch.set_num_threads(nthreads)



def test_ref_roundtrip():
    """`from_ref(to_ref(x)) == x`, and the increment coordinate is causal:
    coordinate s of `to_ref` depends only on path coordinates <= s."""
    x = torch.randn(4, 7, HZN)
    for ref in ("brownian", "white"):
        y = GenS.from_ref(GenS.to_ref(x, ref), ref)
        assert (y - x).abs().max() < 1e-4, f"{ref} round trip {(y-x).abs().max():.2e}"
    u = GenS.to_ref(x, "brownian")
    x2 = x.clone(); x2[..., 40] += 5.0
    u2 = GenS.to_ref(x2, "brownian")
    assert (u2 - u)[..., :40].abs().max() == 0.0, "increment coordinate is not causal"
    return True


if __name__ == "__main__":
    for r in ("small", "mid", "large"):
        s, d = GenS(r), GenD(r)
        print(f"{r:6s} S={n_params(s):,}  D={n_params(d):,}")
    print("ref round trip", test_ref_roundtrip())
    print("common random numbers", test_crn())
    print("cache rel-err", test_cache())
    print("causality leak", test_causality())

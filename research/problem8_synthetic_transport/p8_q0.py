"""Arm Q0 -- the local, hardware-free test of the quantum-RBM premise.

design.md §3.6.  Every quantum-assisted-RBM proposal rests on one premise: the
negative phase <v_i h_j>_{p_theta} is intractable, contrastive divergence
approximates it badly, and a quantum sampler would do better.  Q0 tests that
premise directly, on the primary instrument's own data, with no quantum
hardware, by computing the negative phase EXACTLY.

Protocol, verbatim from §3.6: Kondratyev-Schwarz-style Bernoulli RBM,
n_v = 64 (4 series x 16-bit encoding of the block readouts),
n_h in {16, 20, 25} plus one confirmatory n_h = 30 run, 3 seeds, trained three
ways -- exact gradient, CD-1, CD-25 -- scored by held-out negative
log-likelihood (exactly computable at these n_h) and by KL on the discretised
marginals (Perot's metric).

Pre-registered read-out (§3.6), which is the falsifiable form of the user's
architecture opinion:
  * exact ~= CD-k  (held-out NLL gap below the seed-to-seed spread)
        -> the negative phase is not the bottleneck on this data at this scale;
           a better sampler, quantum or otherwise, has nothing to fix, and the
           quantum-RBM route is closed empirically rather than by citation.
  * exact >> CD-k AND the best n_h on validation is at the top of the ladder
        -> sampling quality genuinely binds and the quantum question is live
           again; the thing to provision is gate-model hardware for
           Layden-style quantum-enhanced MCMC, not a D-Wave annealer.

Experimental hygiene, deliberately stricter than the literature Q0 is arguing
with (Bowles-Ahmed-Schuld's benchmarking-asymmetry critique, applied to
ourselves): the positive phase is FULL-BATCH, so it is byte-identical across
arms; initialisation, optimiser, weight decay, step count and seed are shared;
and the learning rate is tuned SYMMETRICALLY -- the same grid, the same
selection rule, the same budget for every arm at every n_h.  The only thing
that differs between arms is the negative phase.

Data: the development region only (design §4.4 -- dev is used for everything
iterative and no OOS statistic is ever computed on it), split 80/20 in time
into a Q0 training set and a Q0 held-out set.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time

import numpy as np
import torch

import p8_data as D
from p8_rbm import RBM, ExactEnumerator, train

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)

N_BITS = 16
N_SERIES = 4
N_V = N_BITS * N_SERIES          # 64, as in Kondratyev-Schwarz / Perot
STEPS = 5000
LR_GRID = (0.01, 0.03, 0.1, 0.3, 1.0)
TUNE_STEPS = 1500
SEEDS = (0, 1, 2)
ARMS = ("exact", "cd1", "cd25")


# ------------------------------------------------------------------ encoding
def encode(X_tr: np.ndarray, X_ev: np.ndarray):
    """Kondratyev-Schwarz 16-bit encoding, per series, MSB first.

    Each series is mapped affinely onto [0,1] using the *training* min and max,
    scaled to a 16-bit integer and written in binary; held-out values are
    clipped into the training range.  Affine and not a rank transform: the
    rank transform would make every bit exactly Bernoulli(1/2) and mutually
    independent within a series, deleting all marginal structure and leaving the
    RBM nothing but cross-series dependence to learn -- which would make Q0
    uninformative about the negative phase.  Under the affine map the four
    series carry 57.14 bits of independent-bit entropy against a 64-bit ceiling,
    so marginal shape and dependence are both on the table, and this is what the
    cited protocol (Kondratyev-Schwarz, replicated by Perot §3.2.1 and Coyle et
    al. §2) actually does.
    """
    n_s = X_tr.shape[1]
    rng = [(float(X_tr[:, j].min()), float(X_tr[:, j].max())) for j in range(n_s)]
    outs = [np.empty((x.shape[0], n_s * N_BITS), dtype=np.float32)
            for x in (X_tr, X_ev)]
    for j, (lo, hi) in enumerate(rng):
        for a, x in enumerate((X_tr, X_ev)):
            u = np.clip((x[:, j] - lo) / max(hi - lo, 1e-12), 0.0, 1.0)
            q = np.round(u * (2 ** N_BITS - 1)).astype(np.int64)
            for k in range(N_BITS):
                outs[a][:, j * N_BITS + k] = (q >> (N_BITS - 1 - k)) & 1
    return outs[0], outs[1], rng


def decode(Vb: np.ndarray, rng) -> np.ndarray:
    out = np.empty((Vb.shape[0], len(rng)), dtype=np.float64)
    for j, (lo, hi) in enumerate(rng):
        q = np.zeros(Vb.shape[0], dtype=np.int64)
        for k in range(N_BITS):
            q = (q << 1) | Vb[:, j * N_BITS + k].astype(np.int64)
        out[:, j] = lo + (hi - lo) * q / (2 ** N_BITS - 1)
    return out


# ------------------------------------------------------------------ scoring
def marginal_kl(Vd: np.ndarray, Vm: np.ndarray, n_s=N_SERIES, nbin=16) -> float:
    """Mean KL(data || model) over per-series discretised marginals (Perot §4)."""
    tot = 0.0
    for j in range(n_s):
        qd = np.zeros(nbin); qm = np.zeros(nbin)
        for arr, q in ((Vd, qd), (Vm, qm)):
            b = np.zeros(arr.shape[0], dtype=np.int64)
            for k in range(4):                       # top 4 bits -> 16 bins
                b = (b << 1) | arr[:, j * N_BITS + k].astype(np.int64)
            np.add.at(q, b, 1.0)
        pd = (qd + 0.5) / (qd.sum() + 0.5 * nbin)
        pm = (qm + 0.5) / (qm.sum() + 0.5 * nbin)
        tot += float((pd * np.log(pd / pm)).sum())
    return tot / n_s


# ------------------------------------------------------------------ dataset
def q0_dataset():
    bars = D.load_bars()
    R = D.block_readouts(bars)                       # (n_blocks, 4)
    lo, hi = D.K_TRAIL, D.DEV_BLOCKS                 # development region only
    R = R[lo:hi]
    cut = int(0.8 * R.shape[0])
    Xtr, Xev = R[:cut], R[cut:]
    Vtr, Vev, grids = encode(Xtr, Xev)
    return Vtr, Vev, Xtr, Xev, grids


# ------------------------------------------------------------------ driver
def run(n_h_list, steps, seeds, tune_steps, tag, device="cuda"):
    Vtr_np, Vev_np, Xtr, Xev, grids = q0_dataset()
    Vtr = torch.from_numpy(Vtr_np).to(device)
    Vev = torch.from_numpy(Vev_np).to(device)
    print(f"Q0 data: train {Vtr.shape}, held-out {Vev.shape}", flush=True)

    res = {"config": {"n_v": N_V, "n_bits": N_BITS, "n_series": N_SERIES,
                      "steps": steps, "tune_steps": tune_steps,
                      "lr_grid": list(LR_GRID), "seeds": list(seeds),
                      "arms": list(ARMS), "n_train": int(Vtr.shape[0]),
                      "n_heldout": int(Vev.shape[0]),
                      "dev_region_blocks": [D.K_TRAIL, D.DEV_BLOCKS]},
           "tuning": [], "runs": []}

    for n_h in n_h_list:
        enum = ExactEnumerator(N_V, n_h, device)
        lr_sel = {}
        for arm in ARMS:
            best = None
            for lr in LR_GRID:
                t0 = time.perf_counter()
                m, _ = train(Vtr, n_h, arm, seed=seeds[0], steps=tune_steps, lr=lr,
                             device=device, enum=enum)
                nll = m.nll(Vev, enum)
                dt = time.perf_counter() - t0
                res["tuning"].append({"n_h": n_h, "arm": arm, "lr": lr,
                                      "nll_heldout": nll, "sec": dt})
                print(f"  tune n_h={n_h} {arm:5s} lr={lr:<6} "
                      f"heldout NLL={nll:9.4f}  ({dt:.1f}s)", flush=True)
                if not np.isfinite(nll):
                    continue
                if best is None or nll < best[1]:
                    best = (lr, nll)
            lr_sel[arm] = best[0]
        print(f"  selected lr: {lr_sel}", flush=True)

        for arm in ARMS:
            for sd in seeds:
                t0 = time.perf_counter()
                m, hist = train(Vtr, n_h, arm, seed=sd, steps=steps,
                                lr=lr_sel[arm], device=device, enum=enum,
                                eval_every=max(1, steps // 20), V_val=Vev)
                nll_tr = m.nll(Vtr, enum)
                nll_ev = m.nll(Vev, enum)
                Vm = m.gibbs_samples(chains=2048, draws=8, burn=3000, thin=100,
                                     seed=1234 + sd).cpu().numpy()
                kl = marginal_kl(Vev_np, Vm)
                dt = time.perf_counter() - t0
                rec = {"n_h": n_h, "arm": arm, "seed": sd, "lr": lr_sel[arm],
                       "nll_train": nll_tr, "nll_heldout": nll_ev,
                       "marginal_kl": kl, "sec": dt, "curve": hist}
                res["runs"].append(rec)
                print(f"  n_h={n_h} {arm:5s} seed={sd} lr={lr_sel[arm]:<6} "
                      f"NLL train={nll_tr:9.4f} heldout={nll_ev:9.4f} "
                      f"KL={kl:.5f}  ({dt/60:.1f} min)", flush=True)
                (OUT / f"q0_{tag}.json").write_text(json.dumps(res, indent=2))
        del enum
        torch.cuda.empty_cache()
    (OUT / f"q0_{tag}.json").write_text(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n_h", type=int, nargs="+", default=[16, 20, 25])
    ap.add_argument("--steps", type=int, default=STEPS)
    ap.add_argument("--tune_steps", type=int, default=TUNE_STEPS)
    ap.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    ap.add_argument("--tag", type=str, default="ladder")
    a = ap.parse_args()
    run(a.n_h, a.steps, a.seeds, a.tune_steps, a.tag)

"""Bernoulli RBM with three interchangeable negative phases -- Arm Q0's engine.

design.md §3.6.  Energy  E(v,h) = -a.v - b.h - v^T W h,  v in {0,1}^{n_v},
h in {0,1}^{n_h}, W of shape (n_v, n_h).

Negative phases:
  * ``exact``  -- the native CUDA enumerator (native/rbm_exact.cu), giving the
    model expectations to float32 round-off with no sampling error at all;
  * ``cd1`` / ``cd25`` -- contrastive divergence with k Gibbs sweeps started at
    the data, i.e. the approximation the whole quantum-assisted-RBM programme
    exists to improve on.

Everything else -- initialisation, the positive phase, the optimiser, the data
order, the seed -- is byte-identical across the three arms *by construction*
(full-batch positive phase, no minibatch noise), so the only difference between
runs is the negative phase.  That is the point of Q0: it isolates exactly the
quantity a better sampler would fix.
"""
from __future__ import annotations

import ctypes
import math
import os
import pathlib

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
_DLL = HERE / "native" / "rbm_exact.dll"

_lib = None


def _load():
    global _lib
    if _lib is None:
        for p in (r"D:\CUDA\v12.4\bin",):
            if os.path.isdir(p):
                os.add_dll_directory(p)
        if not _DLL.exists():
            raise RuntimeError(f"{_DLL} missing -- run native/build.py")
        _lib = ctypes.CDLL(str(_DLL))
        _lib.p8_rbm_sweep.restype = ctypes.c_int
        _lib.p8_rbm_sweep.argtypes = ([ctypes.c_void_p] * 4 + [ctypes.c_int] * 3
                                      + [ctypes.c_void_p] * 3 + [ctypes.c_int])
        _lib.p8_sync.restype = ctypes.c_int
        _lib.p8_sync.argtypes = []
    return _lib


def _p(t: torch.Tensor) -> ctypes.c_void_p:
    return ctypes.c_void_p(t.data_ptr())


def _bits(n: int, device) -> torch.Tensor:
    """(2^n, n) float32 matrix of all binary configurations, bit 0 = LSB."""
    idx = torch.arange(1 << n, device=device, dtype=torch.int64)
    return ((idx[:, None] >> torch.arange(n, device=device)) & 1).float()


class ExactEnumerator:
    """Exact log Z and model expectations by full enumeration over h.

    Splits h into a high half (n_A bits) and a low half (n_B bits) so the inner
    loop costs one add per (configuration, visible unit) instead of an
    n_h-length dot product -- see native/rbm_exact.cu for the full argument.
    """

    def __init__(self, n_v: int, n_h: int, device="cuda", ty: int = 8):
        _load()
        self.n_v, self.n_h, self.device, self.ty = n_v, n_h, device, ty
        self.nA = (n_h + 1) // 2
        self.nB = n_h - self.nA
        self.nAc, self.nBc = 1 << self.nA, 1 << self.nB
        self.HA = _bits(self.nA, device)          # (2^nA, nA)
        self.HB = _bits(self.nB, device)          # (2^nB, nB)
        self.Mk = torch.empty(self.nAc, device=device)
        self.Sk = torch.empty(self.nAc, device=device)
        self.Ml = torch.empty(self.nBc, device=device)
        self.Sl = torch.empty(self.nBc, device=device)
        self.Macc = torch.empty(self.nAc, n_v, device=device)
        self.Nacc = torch.empty(self.nBc, n_v, device=device)
        self.PA = torch.empty(self.nAc, device=device)
        self.PB = torch.empty(self.nBc, device=device)

    # -- tables -----------------------------------------------------------
    def _tables(self, a, b, W):
        WA, WB = W[:, :self.nA], W[:, self.nA:]
        TA = (a[None, :] + self.HA @ WA.t()).contiguous()      # (2^nA, n_v)
        TB = (self.HB @ WB.t()).contiguous()                   # (2^nB, n_v)
        bA = (self.HA @ b[:self.nA]).contiguous()
        bB = (self.HB @ b[self.nA:]).contiguous()
        return TA, TB, bA, bB

    def _sweep(self, TA, TB, bA, bB, nAc, nBc, Mk, Sk, U):
        rc = _lib.p8_rbm_sweep(_p(TA), _p(TB), _p(bA), _p(bB),
                               self.n_v, nAc, nBc, _p(Mk), _p(Sk), _p(U), self.ty)
        if rc:
            raise RuntimeError(f"p8_rbm_sweep cuda error {rc}")

    def log_z(self, a, b, W) -> float:
        TA, TB, bA, bB = self._tables(a, b, W)
        self._sweep(TA, TB, bA, bB, self.nAc, self.nBc, self.Mk, self.Sk, self.Macc)
        return float(torch.logsumexp(self.Mk + torch.log(self.Sk), 0))

    def expectations(self, a, b, W):
        """Return (logZ, <v>, <h>, <v h^T>) under the model, all exact."""
        TA, TB, bA, bB = self._tables(a, b, W)
        self._sweep(TA, TB, bA, bB, self.nAc, self.nBc, self.Mk, self.Sk, self.Macc)
        logZ = float(torch.logsumexp(self.Mk + torch.log(self.Sk), 0))
        self._sweep(TB, TA, bB, bA, self.nBc, self.nAc, self.Ml, self.Sl, self.Nacc)
        wA = torch.exp(self.Mk - logZ)
        wB = torch.exp(self.Ml - logZ)
        PA = self.Sk * wA
        PB = self.Sl * wB
        M = self.Macc * wA[:, None]
        N = self.Nacc * wB[:, None]
        v_mean = M.sum(0)                                      # (n_v,)
        h_mean = torch.cat([self.HA.t() @ PA, self.HB.t() @ PB])
        vh = torch.cat([M.t() @ self.HA, N.t() @ self.HB], dim=1)
        return logZ, v_mean, h_mean, vh


def exact_reference(a, b, W):
    """Dense torch reference for the enumerator -- only used in tests (n_h<=16)."""
    n_h = b.numel()
    H = _bits(n_h, a.device)                     # (2^n_h, n_h)
    A = a[None, :] + H @ W.t()                   # (2^n_h, n_v)
    lp = H @ b + torch.nn.functional.softplus(A).sum(1)
    logZ = torch.logsumexp(lp, 0)
    p = torch.exp(lp - logZ)
    sig = torch.sigmoid(A)
    return (float(logZ), (p[:, None] * sig).sum(0), p @ H,
            (p[:, None] * sig).t() @ H)


class RBM:
    def __init__(self, n_v, n_h, seed, device="cuda", init_scale=0.01):
        g = torch.Generator(device="cpu").manual_seed(seed)
        self.n_v, self.n_h, self.device = n_v, n_h, device
        self.W = (init_scale * torch.randn(n_v, n_h, generator=g)).to(device)
        self.a = torch.zeros(n_v, device=device)
        self.b = torch.zeros(n_h, device=device)
        self.gen = torch.Generator(device=device).manual_seed(seed + 10_000)

    # -- free energy / likelihood ----------------------------------------
    def free_energy(self, V):
        """-log p~(v), summed form: F(v) = -a.v - sum_j softplus(b_j+(W^T v)_j)."""
        return -(V @ self.a) - torch.nn.functional.softplus(V @ self.W + self.b).sum(1)

    def nll(self, V, enum: ExactEnumerator) -> float:
        logZ = enum.log_z(self.a, self.b, self.W)
        return float(self.free_energy(V).mean()) + logZ

    # -- Gibbs ------------------------------------------------------------
    def _sample_h(self, V):
        ph = torch.sigmoid(V @ self.W + self.b)
        return (torch.rand(ph.shape, device=self.device, generator=self.gen) < ph).float(), ph

    def _sample_v(self, H):
        pv = torch.sigmoid(H @ self.W.t() + self.a)
        return (torch.rand(pv.shape, device=self.device, generator=self.gen) < pv).float(), pv

    def cd_stats(self, V, k: int):
        Hs, _ = self._sample_h(V)
        for _ in range(k):
            Vs, pv = self._sample_v(Hs)
            Hs, ph = self._sample_h(Vs)
        n = V.shape[0]
        return pv.mean(0), ph.mean(0), (pv.t() @ ph) / n

    def data_stats(self, V):
        ph = torch.sigmoid(V @ self.W + self.b)
        n = V.shape[0]
        return V.mean(0), ph.mean(0), (V.t() @ ph) / n

    def gibbs_samples(self, chains=2048, draws=8, burn=2000, thin=50, seed=0):
        """`chains` parallel Gibbs chains, random start, burn-in then thinning."""
        g = torch.Generator(device=self.device).manual_seed(seed)
        V = (torch.rand(chains, self.n_v, device=self.device, generator=g) < 0.5).float()
        out, keep = [], self.gen
        self.gen = g
        try:
            for t in range(burn + draws * thin):
                Hs, _ = self._sample_h(V)
                V, _ = self._sample_v(Hs)
                if t >= burn and (t - burn) % thin == thin - 1:
                    out.append(V.clone())
        finally:
            self.gen = keep
        return torch.cat(out, 0)


def train(V, n_h, mode, seed, steps=5000, lr=0.01, momentum=0.9, wd=1e-4,
          device="cuda", enum: ExactEnumerator | None = None,
          eval_every=0, V_val=None, log=None):
    """One Q0 training run.  ``mode`` in {'exact','cd1','cd25'}."""
    n_v = V.shape[1]
    m = RBM(n_v, n_h, seed, device)
    own_enum = enum is None
    if own_enum and (mode == "exact" or eval_every):
        enum = ExactEnumerator(n_v, n_h, device)
    dW = torch.zeros_like(m.W); da = torch.zeros_like(m.a); db = torch.zeros_like(m.b)
    hist = []
    for t in range(steps):
        vd, hd, vhd = m.data_stats(V)
        if mode == "exact":
            _, vm, hm, vhm = enum.expectations(m.a, m.b, m.W)
        else:
            k = 1 if mode == "cd1" else 25
            vm, hm, vhm = m.cd_stats(V, k)
        gW = vhd - vhm - wd * m.W
        ga = vd - vm
        gb = hd - hm
        dW.mul_(momentum).add_(gW); da.mul_(momentum).add_(ga); db.mul_(momentum).add_(gb)
        m.W += lr * dW; m.a += lr * da; m.b += lr * db
        if eval_every and ((t + 1) % eval_every == 0 or t == 0):
            rec = {"step": t + 1, "nll_train": m.nll(V, enum)}
            if V_val is not None:
                rec["nll_val"] = m.nll(V_val, enum)
            hist.append(rec)
            if log:
                log(rec)
    return m, hist

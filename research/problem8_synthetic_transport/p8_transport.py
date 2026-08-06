"""Problem 8 -- the transport signals.

design.md §4.  Two pre-registered functionals of (mu_hat_t, nu_t):

  s_dir  (PRIMARY, §4.1)
      s_dir_t = <e_1, T_eps^{nu->mu_hat}(x_t) - x_t> / sigma_hat_t
      where T_eps is the *entropic barycentric projection* (Pooladian &
      Niles-Weed) from the trailing realised law to the simulated conditional
      law, both pushed through the frozen m = 3 readout pi, and x_t is the
      readout of the most recently completed block.  §1.3: on an m-dimensional
      readout the trivial filtration makes AW_p = W_p, so static entropic OT is
      the right tool and no adapted machinery is needed *here*.
      §4.1's non-triviality point is load-bearing and is respected by the code:
      the map is evaluated AT THE CURRENT STATE, not averaged -- the average
      displacement would collapse identically to mean(mu_hat) - mean(nu).

  s_mag  (SECONDARY + positive control, §4.2)
      s_mag_t = AW_2^{(sigma)}(mu_hat_t, nu_t), the smoothed adapted Wasserstein
      distance between the full 60-step path laws, via the native nested solver.

Scale normalisation: the m = 3 readout coordinates differ by two orders of
magnitude (block log return ~1e-2, normalised signed path area ~1), so the OT
cost would otherwise be dominated by one coordinate.  Both measures are
standardised by the trailing (K-block) mean and sd of nu_t before transport.
Coordinate 1's trailing sd IS design §4.1's sigma_hat_t, so the standardised
displacement in coordinate 1 is exactly s_dir with the division already done.
"""
from __future__ import annotations

import ctypes
import os
import pathlib

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
_DLL = HERE / "native" / "nested_ot.dll"
_lib = None

# frozen transport hyper-parameters (see gate V2 for how they were selected)
EPS_DIR = 0.05          # entropic regularisation, standardised readout units^2
SINK_ITERS = 200
N_BINS = 8              # conditioning bins per time step (design §3.4 / arithmetic §4)
EPS_NESTED = 0.05       # entropic regularisation inside the nested recursion
SIGMA_SMOOTH = 0.25     # Gaussian smoothing width, in trailing per-minute-sd units


def _load():
    global _lib
    if _lib is None:
        for p in (r"D:\CUDA\v12.4\bin",):
            if os.path.isdir(p):
                os.add_dll_directory(p)
        if not _DLL.exists():
            raise RuntimeError(f"{_DLL} missing -- run native/build.py")
        _lib = ctypes.CDLL(str(_DLL))
        _lib.p8_nested_step.restype = ctypes.c_int
        _lib.p8_nested_step.argtypes = ([ctypes.c_void_p] * 10 + [ctypes.c_int] * 6
                                        + [ctypes.c_float] + [ctypes.c_int] * 4)
        _lib.p8_nested_sync.restype = ctypes.c_int
    return _lib


def _p(t):
    return ctypes.c_void_p(t.data_ptr())


# --------------------------------------------------------------------- s_dir
def sinkhorn_log(Cst: torch.Tensor, eps: float, iters: int = SINK_ITERS):
    """Batched log-domain Sinkhorn with uniform marginals.  Cst: (E, K, N)."""
    E, K, N = Cst.shape
    f = torch.zeros(E, K, device=Cst.device, dtype=Cst.dtype)
    g = torch.zeros(E, N, device=Cst.device, dtype=Cst.dtype)
    la, lb = -np.log(K), -np.log(N)
    for _ in range(iters):
        f = -eps * (torch.logsumexp((g[:, None, :] - Cst) / eps, dim=2) + lb)
        g = -eps * (torch.logsumexp((f[:, :, None] - Cst) / eps, dim=1) + la)
    logpi = (f[:, :, None] + g[:, None, :] - Cst) / eps + la + lb
    return torch.exp(logpi)


def s_dir(sim_read: torch.Tensor, real_read: torch.Tensor,
          eps: float = EPS_DIR, iters: int = SINK_ITERS, coord: int = 0):
    """s_dir for a batch of events.

    sim_read  : (E, N, m) readouts of the simulated conditional law mu_hat_t
    real_read : (E, K, m) readouts of the K trailing realised blocks; the LAST
                row of each event is x_t, the most recently completed block.
    Returns (s_dir (E,), displacement (E, m), plan-row entropy (E,)).
    """
    mu = real_read.mean(1, keepdim=True)
    sd = real_read.std(1, keepdim=True).clamp_min(1e-8)
    A = (real_read - mu) / sd                      # nu, standardised
    Bm = (sim_read - mu) / sd                      # mu_hat, same standardisation
    Cst = ((A[:, :, None, :] - Bm[:, None, :, :]) ** 2).sum(-1)     # (E,K,N)
    pi = sinkhorn_log(Cst, eps, iters)
    row = pi[:, -1, :]                             # the x_t row
    w = row / row.sum(1, keepdim=True).clamp_min(1e-30)
    Tx = (w[:, :, None] * Bm).sum(1)               # barycentric projection of x_t
    disp = Tx - A[:, -1, :]
    ent = -(w * torch.log(w.clamp_min(1e-30))).sum(1)
    return disp[:, coord], disp, ent


def s_static(sim_read: torch.Tensor, real_read: torch.Tensor, coord: int = 0):
    """Ablation S_static (design §3.2): the same displacement under PLAIN
    (unsmoothed, unregularised-limit) OT -- here the exact 1-D monotone
    rearrangement on the readout coordinate, which is what plain OT reduces to
    when the cost is evaluated on that coordinate alone."""
    mu = real_read.mean(1, keepdim=True)
    sd = real_read.std(1, keepdim=True).clamp_min(1e-8)
    a = ((real_read - mu) / sd)[:, :, coord]
    b = ((sim_read - mu) / sd)[:, :, coord]
    K, N = a.shape[1], b.shape[1]
    r = (a < a[:, -1:]).sum(1).float() + 0.5 * (a == a[:, -1:]).sum(1).float()
    u = (r / K).clamp(0.0, 1.0)
    bs, _ = torch.sort(b, dim=1)
    idx = (u * (N - 1)).round().long().clamp(0, N - 1)
    return bs.gather(1, idx[:, None])[:, 0] - a[:, -1]


# --------------------------------------------------------------------- s_mag
def _pooled_bins(X: torch.Tensor, Y: torch.Tensor, B: int):
    """Common value-grid quantisation: B equal-count bins of the POOLED sample
    at every time step.  Returns per-process bin index, bin-sorted permutation
    and bin offsets, plus the largest bin occupancy of each process.

    Binning both processes on ONE set of thresholds is what makes the bin index
    a comparable state across them; per-process rank bins would normalise away
    the scale difference the distance is measuring (see native/nested_ot.cu).
    """
    E, N, T = X.shape
    K = Y.shape[1]
    Xt = X.permute(0, 2, 1).contiguous().view(E * T, N)
    Yt = Y.permute(0, 2, 1).contiguous().view(E * T, K)
    M = (N + K) // B
    ps, _ = torch.sort(torch.cat([Xt, Yt], 1), dim=1)
    thr = ps[:, M: M * B: M].contiguous()                       # (E*T, B-1)
    out = []
    for Z, n in ((Xt, N), (Yt, K)):
        b = torch.searchsorted(thr, Z.contiguous(), right=True).to(torch.int32)
        perm = torch.argsort(b.long(), dim=1, stable=True).to(torch.int32)
        cnt = torch.zeros(E * T, B, device=X.device, dtype=torch.int32)
        cnt.scatter_add_(1, b.long(), torch.ones_like(b, dtype=torch.int32))
        off = torch.cat([torch.zeros(E * T, 1, device=X.device, dtype=torch.int32),
                         torch.cumsum(cnt, 1, dtype=torch.int32)], 1)
        out.append((b.view(E, T, n).contiguous(), perm.view(E, T, n).contiguous(),
                    off.view(E, T, B + 1).contiguous(), int(cnt.max())))
    return out


def aw2_smoothed(sim_paths: torch.Tensor, real_paths: torch.Tensor,
                 sigma: float, eps: float = EPS_NESTED, bins: int = N_BINS,
                 iters: int = SINK_ITERS, threads: int = 128, seed: int = 0):
    """Smoothed adapted (bicausal) Wasserstein-2, squared, per event.

    sim_paths  : (E, N, T) cumulative within-block log-return paths, simulated
    real_paths : (E, K, T) the K trailing realised block paths
    sigma      : Gaussian smoothing width, same units as the paths
    """
    _load()
    dev = sim_paths.device
    E, N, T = sim_paths.shape
    K = real_paths.shape[1]
    g = torch.Generator(device=dev).manual_seed(seed)
    X = (sim_paths + sigma * torch.randn(sim_paths.shape, device=dev, generator=g)).contiguous()
    Y = (real_paths + sigma * torch.randn(real_paths.shape, device=dev, generator=g)).contiguous()
    (BX, PX, OX, maxn), (BY, PY, OY, maxk) = _pooled_bins(X, Y, bins)
    Vnext = torch.zeros(E, bins, bins, device=dev)
    Vcur = torch.zeros_like(Vnext)
    for t in range(T - 2, -1, -1):
        rc = _lib.p8_nested_step(_p(X), _p(Y), _p(PX), _p(OX), _p(BX),
                                 _p(PY), _p(OY), _p(BY),
                                 _p(Vnext), _p(Vcur), E, N, K, T, bins, t,
                                 ctypes.c_float(eps), iters, threads, maxn, maxk)
        if rc:
            raise RuntimeError(f"p8_nested_step cuda error {rc}")
        Vnext, Vcur = Vcur, Vnext
    # top level: full K x N coupling with cost (x_0-y_0)^2 + V_0(bin, bin)
    bx = BX[:, 0, :].long()
    by = BY[:, 0, :].long()
    cont = Vnext.gather(1, by[:, :, None].expand(E, K, bins)).gather(
        2, bx[:, None, :].expand(E, K, N))
    d = (Y[:, :, 0][:, :, None] - X[:, :, 0][:, None, :])
    Cst = d * d + cont
    pi = sinkhorn_log(Cst, eps, iters)
    return (pi * Cst).sum(dim=(1, 2))

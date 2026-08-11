"""Problem 8 -- window assembly.  THE single place F_t is constructed.

design §2.2 anti-fooling clause 1 ("equalise F_t across every arm ... byte for
byte") is enforced structurally: every arm calls `Series.batch()` and receives
the *same* tensors.  Gate G1 (design §7.1) audits this module by (a) poisoning
every bar strictly after t and asserting the assembled tensors are bit-identical,
and (b) asserting byte-identity of the S and D inputs.

EVENT GRID (design §3.1/§4.4).  One event per completed 60-minute block.  The
event at block b is formed at bar `t = 60(b+1) - 1` (the last bar of block b) and
targets block b+1.  ν_t is the empirical law of blocks b-127..b and x_t is block
b's readout, so ν_t is a deterministic function of the coarse branch that arm D
also receives -- design §3.1's honesty condition.

TRAINING GRID.  Stride 15 minutes over the training window (design §6.1's
`WINDOWS_PER_EPOCH = TRAIN_BLOCKS * 60 / 15`), so t is generally *not* aligned to
a block boundary; the coarse branch then holds the last 128 blocks that have
completed at or before t.  Everything stays causal.

DECLARED PREPROCESSING (not in design.md; stated here rather than hidden).
Every quantity with the units of a return is divided by the causal trailing
scale σ̂_t := rv60 at bar t (fine channel 3), floored at SIG_FLOOR.  Without this
the network sees a series whose scale moves by ~5x across the sample and the
parent project's own OOD lesson applies.  σ̂_t is a function of bars ≤ t, so L1
is preserved, and it is exactly the "trailing per-minute return sd" that design
§4.2 already freezes the smoothing width σ against.
"""
from __future__ import annotations

import numpy as np
import torch

import p8_data as D

SIG_FLOOR = 1e-6
CLIP = 10.0
BLK = D.H


class Series:
    """Precomputed causal channels for one bar series (real or synthetic)."""

    def __init__(self, bars: dict, name: str = "?"):
        self.name = name
        self.fine = D.fine_channels(bars)                     # (n, 6) float32
        self.read = D.block_readouts(bars)                    # (nb, 4) float32
        self.paths = D.block_paths(bars)                      # (nb, 60) float32
        # logc stays float64: log-prices are ~10.3 and the differences of interest
        # are ~1e-3, so float32 would carry ~0.1 % error on every return.
        self.logc = np.log(bars["close"].astype(np.float64))
        self.ms = np.ascontiguousarray(bars["open_ms"])
        self.n = self.logc.size
        self.nb = self.read.shape[0]
        self.sig = np.maximum(self.fine[:, 3].astype(np.float64), SIG_FLOOR)
        self.close = np.ascontiguousarray(bars["close"])

    # ------------------------------------------------------------------ grids
    def event_blocks(self, lo_blk: int, hi_blk: int) -> np.ndarray:
        """Block indices b usable as events (need 128 trailing blocks, 240 bars
        of context, and block b+1 present as the target)."""
        b0 = max(lo_blk, D.K_TRAIL - 1, (D.L_CTX + BLK - 1) // BLK)
        b1 = min(hi_blk, self.nb - 2)
        return np.arange(b0, b1 + 1, dtype=np.int64)

    def train_t(self, lo_blk: int, hi_blk: int, stride: int = 15) -> np.ndarray:
        """Bar indices t usable as training anchors inside [lo_blk, hi_blk)."""
        b = self.event_blocks(lo_blk, hi_blk)
        if b.size == 0:
            return b
        t0, t1 = (b[0] + 1) * BLK - 1, (b[-1] + 1) * BLK - 1
        return np.arange(t0, t1 + 1, stride, dtype=np.int64)

    @staticmethod
    def t_of_block(b):
        return (np.asarray(b) + 1) * BLK - 1

    # ------------------------------------------------------------------ tensors
    def time_feats(self, t: np.ndarray) -> np.ndarray:
        end = self.ms[t].astype(np.float64) / 1000.0
        tod = (end % 86400.0) / 86400.0
        dow = ((end // 86400.0 + 4.0) % 7.0) / 7.0
        return np.stack([np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod),
                         np.sin(2 * np.pi * dow), np.cos(2 * np.pi * dow)],
                        axis=1).astype(np.float32)

    def batch(self, t: np.ndarray, device="cpu", want_target=True) -> dict:
        """F_t (and, optionally, the target path) for a batch of anchors."""
        t = np.asarray(t, dtype=np.int64)
        sig = self.sig[t]                                              # (E,)
        idx = t[:, None] - np.arange(D.L_CTX - 1, -1, -1)[None, :]     # (E, 240)
        fine = self.fine[idx].astype(np.float32).copy()                # (E,240,6)
        fine[:, :, :4] /= sig[:, None, None].astype(np.float32)
        np.clip(fine, -CLIP, CLIP, out=fine)

        bl = (t + 1) // BLK - 1                                        # last completed block
        cidx = bl[:, None] - np.arange(D.K_TRAIL - 1, -1, -1)[None, :]  # (E,128)
        coarse = self.read[cidx][:, :, :D.M_READ].astype(np.float32).copy()
        bs = (sig * np.sqrt(BLK)).astype(np.float32)                   # block-scale
        coarse[:, :, 0] /= bs[:, None]
        coarse[:, :, 1] /= bs[:, None]
        np.clip(coarse, -CLIP, CLIP, out=coarse)

        tf = self.time_feats(t)
        out = {"fine": fine, "coarse": coarse, "tfeat": tf,
               "sig": sig.astype(np.float32), "t": t, "blk": bl}
        if want_target:
            j = t[:, None] + np.arange(1, BLK + 1)[None, :]
            out["path"] = ((self.logc[j] - self.logc[t][:, None])
                           / sig[:, None]).astype(np.float32)
        return {k: (torch.from_numpy(v).to(device) if isinstance(v, np.ndarray)
                    and v.dtype in (np.float32,) else v) for k, v in out.items()}

    # ------------------------------------------------- event-level side quantities
    def nu(self, b: np.ndarray) -> np.ndarray:
        """(E, K, 3) realised trailing readouts; row -1 is x_t (block b)."""
        b = np.asarray(b, dtype=np.int64)
        cidx = b[:, None] - np.arange(D.K_TRAIL - 1, -1, -1)[None, :]
        return self.read[cidx][:, :, :D.M_READ].astype(np.float32)

    def nu_paths(self, b: np.ndarray) -> np.ndarray:
        """(E, K, 60) realised trailing block paths."""
        b = np.asarray(b, dtype=np.int64)
        cidx = b[:, None] - np.arange(D.K_TRAIL - 1, -1, -1)[None, :]
        return self.paths[cidx].astype(np.float32)

    def targets(self, b: np.ndarray) -> dict:
        """Y_{t+h} for both families, on the *raw* scale (design §2.2 clause 2:
        the series that generates the decision, no re-basing)."""
        b = np.asarray(b, dtype=np.int64)
        nxt = self.read[b + 1]
        return {"ret": nxt[:, 0].astype(np.float64),
                "rv": nxt[:, 1].astype(np.float64),
                "logrv": np.log(np.maximum(nxt[:, 1], 1e-12)).astype(np.float64)}


# ------------------------------------------------------------------ readout π
def readout(paths: torch.Tensor) -> torch.Tensor:
    """π: R^60 -> R^3, the frozen readout of design §4 (block log return, block
    realised vol, normalised signed path area).  Identical arithmetic to
    p8_data.block_readouts, applied to a batch of simulated paths."""
    ret = paths[..., -1]
    step = torch.diff(paths, dim=-1, prepend=torch.zeros_like(paths[..., :1]))
    rvol = torch.sqrt((step ** 2).sum(-1))
    area = paths.mean(-1) / rvol.clamp_min(1e-12)
    return torch.stack([ret, rvol, area], dim=-1)

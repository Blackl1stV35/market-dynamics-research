"""Problem 8 -- primary-instrument data layer, feature construction, fold geometry.

Everything downstream (Arm Q0, the gates, the generator, the transport signal)
reads its data through this module, so that the "identical F_t for every arm"
requirement of design §2.2 clause 1 is enforced in one place and auditable in
one place (gate G1).

Frozen definitions, from design §3.1 / §4.4:

  fine branch   L = 240 one-minute bars x d = 6 channels
  coarse branch K = 128 completed non-overlapping 60-minute block readouts
                x m = 3 channels
  deterministic sin/cos of time-of-day and day-of-week
  event grid    one event per completed 60-minute block; the signal formed at
                the end of block b predicts block b+1's log return
  folds         dev = earliest 24 months (17,520 blocks); then 6 OOS folds of
                9 months (6,570 blocks) each, each preceded by a fixed-width
                24-month rolling training window

DECLARED RESOLUTION OF A DESIGN-DOC INCONSISTENCY (not a silent change):
design §3.1 states `d = 6` for the fine branch but then lists seven quantities
(log return; log range proxy; realised vol over 5/15/60 min -- three channels;
taker-buy share; log volume z-score).  The channel count `d = 6` is the figure
the frozen arithmetic uses, so it is taken as binding and the 5-minute realised
vol is the channel dropped, because at 1-minute resolution it is the one most
nearly collinear with the log range proxy that §3.1 lists first.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "problem8"

H = 60                      # horizon / block length, minutes
L_CTX = 240                 # fine-branch context, minutes
K_TRAIL = 128               # coarse-branch trailing blocks
M_READ = 3                  # coarse readout channels
D_FINE = 6                  # fine-branch channels

BLOCKS_PER_MONTH = 730      # = 365*24/12, the figure the frozen power table uses
DEV_MONTHS = 24
OOS_MONTHS = 9
N_FOLDS = 6
DEV_BLOCKS = DEV_MONTHS * BLOCKS_PER_MONTH          # 17,520
OOS_BLOCKS = OOS_MONTHS * BLOCKS_PER_MONTH          # 6,570


# --------------------------------------------------------------------------- raw
def load_bars(symbol="BTCUSDT", tag="perp_1m", lo=0, hi=None):
    """Load bars, optionally only the bar range [lo, hi).

    The range argument is a RAM measure, not a convenience: the machine this runs
    on has 7.9 GB total with ~0.5 GB typically free, and holding all 3.46 M bars
    plus their derived channels alongside a CUDA context is what killed the first
    attempt at the gate stage (silent OS kill, no traceback)."""
    z = np.load(DATA / f"{symbol}_{tag}.npz")
    if lo == 0 and hi is None:
        return {k: z[k] for k in z.files}
    return {k: np.ascontiguousarray(z[k][lo:hi]) for k in z.files}


# --------------------------------------------------------------------------- QC
def qc(bars: dict) -> dict:
    """Gate G2 -- data QC census.  Declares, never repairs."""
    ms = bars["open_ms"]
    c = bars["close"]; v = bars["volume"]; hi = bars["high"]; lo = bars["low"]
    d = np.diff(ms)
    lr = np.diff(np.log(c))
    sd = float(lr.std())
    runs = (np.diff(c) == 0)
    # longest run of identical closes
    best = cur = 0
    for x in runs:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    return {
        "n_bars": int(ms.size),
        "first_ms": int(ms[0]), "last_ms": int(ms[-1]),
        "n_duplicate_ts": int(ms.size - np.unique(ms).size),
        "n_gaps": int((d != 60_000).sum()),
        "max_gap_minutes": float(d.max() / 60_000.0),
        "n_zero_volume_bars": int((v == 0).sum()),
        "frac_zero_volume": float((v == 0).mean()),
        "n_nonpositive_price": int((c <= 0).sum()),
        "n_high_lt_low": int((hi < lo).sum()),
        "n_close_outside_hl": int(((c > hi) | (c < lo)).sum()),
        "logret_sd": sd,
        "n_logret_gt_10sd": int((np.abs(lr) > 10 * sd).sum()),
        "n_logret_gt_20sd": int((np.abs(lr) > 20 * sd).sum()),
        "max_abs_logret": float(np.abs(lr).max()),
        "longest_constant_close_run": int(best),
        "months_available": float(ms.size / 60.0 / BLOCKS_PER_MONTH),
    }


# ------------------------------------------------------------------ fine channels
def fine_channels(bars: dict) -> np.ndarray:
    """(n_bars, 6) float32 -- causal by construction: channel at bar i uses bars <= i."""
    c = bars["close"].astype(np.float64)
    hi = bars["high"].astype(np.float64)
    lo = bars["low"].astype(np.float64)
    vol = bars["volume"].astype(np.float64)
    tb = bars["taker_buy"].astype(np.float64)
    n = c.size

    lr = np.zeros(n); lr[1:] = np.diff(np.log(c))
    rng = np.log(np.maximum(hi, 1e-12) / np.maximum(lo, 1e-12))

    def trail_rms(x, w):
        s = np.concatenate([[0.0], np.cumsum(x * x)])
        out = np.sqrt(np.maximum(s[w:] - s[:-w], 0.0) / w)
        return np.concatenate([np.full(w - 1, out[0]), out])

    rv15 = trail_rms(lr, 15)
    rv60 = trail_rms(lr, 60)
    share = np.where(vol > 0, 2.0 * tb / np.maximum(vol, 1e-12) - 1.0, 0.0)
    lv = np.log1p(vol)
    w = 1440
    cs = np.concatenate([[0.0], np.cumsum(lv)])
    cs2 = np.concatenate([[0.0], np.cumsum(lv * lv)])
    mu = (cs[w:] - cs[:-w]) / w
    va = np.maximum((cs2[w:] - cs2[:-w]) / w - mu * mu, 1e-12)
    mu = np.concatenate([np.full(w - 1, mu[0]), mu])
    sg = np.sqrt(np.concatenate([np.full(w - 1, va[0]), va]))
    lvz = (lv - mu) / sg

    X = np.stack([lr, rng, rv15, rv60, share, lvz], axis=1)
    return np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)


# --------------------------------------------------------------- block readouts
def block_paths(bars: dict) -> np.ndarray:
    """(n_blocks, 60) float32 -- within-block cumulative log return from block open.

    Block b covers bars [60b, 60b+60).  Element s is
    log C_{60b+s} - log C_{60b-1}, i.e. the path measured from the last close
    *before* the block, so element 59 is exactly the block log return and the
    object is the h-step path the generator has to produce.
    """
    c = np.log(bars["close"].astype(np.float64))
    nb = c.size // H
    anchor = np.empty(nb)
    anchor[0] = c[0]
    anchor[1:] = c[H - 1: (nb - 1) * H: H]
    P = c[: nb * H].reshape(nb, H) - anchor[:, None]
    return P.astype(np.float32)


def block_readouts(bars: dict) -> np.ndarray:
    """(n_blocks, 4) float32.

    Columns 0..2 are design §3.1's frozen m = 3 coarse readout
    (block log return, block realised vol, normalised signed path area).
    Column 3 is the block taker-buy imbalance; it is NOT part of the m = 3
    readout and never enters the transport signal -- it exists only because Arm
    Q0 (design §3.6) calls for "4 series x 16-bit encoding of the block
    readouts", and the coarse branch supplies only three.
    """
    P = block_paths(bars).astype(np.float64)
    nb = P.shape[0]
    ret = P[:, -1]
    step = np.diff(np.concatenate([np.zeros((nb, 1)), P], axis=1), axis=1)
    rvol = np.sqrt((step ** 2).sum(1))
    area = P.mean(1) / np.maximum(rvol, 1e-12)
    vol = bars["volume"][: nb * H].reshape(nb, H).sum(1)
    tb = bars["taker_buy"][: nb * H].reshape(nb, H).sum(1)
    imb = np.where(vol > 0, 2.0 * tb / np.maximum(vol, 1e-12) - 1.0, 0.0)
    return np.stack([ret, rvol, area, imb], axis=1).astype(np.float32)


def time_features(bars: dict) -> np.ndarray:
    """(n_blocks, 4) sin/cos of time-of-day and day-of-week at each block end."""
    ms = bars["open_ms"]
    nb = ms.size // H
    end = ms[H - 1:: H][:nb].astype(np.float64) / 1000.0
    tod = (end % 86400.0) / 86400.0
    dow = ((end // 86400.0 + 4.0) % 7.0) / 7.0
    return np.stack([np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod),
                     np.sin(2 * np.pi * dow), np.cos(2 * np.pi * dow)],
                    axis=1).astype(np.float32)


# ------------------------------------------------------------------ fold geometry
def folds(n_blocks: int) -> dict:
    need = DEV_BLOCKS + N_FOLDS * OOS_BLOCKS
    fs = []
    for k in range(N_FOLDS):
        o0 = DEV_BLOCKS + k * OOS_BLOCKS
        fs.append({"fold": k, "train": (o0 - DEV_BLOCKS, o0), "oos": (o0, o0 + OOS_BLOCKS)})
    return {
        "n_blocks": n_blocks,
        "blocks_required": need,
        "fits": n_blocks >= need,
        "slack_blocks": n_blocks - need,
        "slack_months": (n_blocks - need) / BLOCKS_PER_MONTH,
        "dev": (K_TRAIL, DEV_BLOCKS),
        "folds": fs,
    }


if __name__ == "__main__":
    b = load_bars()
    r = qc(b)
    r["folds"] = folds(b["open_ms"].size // H)
    print(json.dumps(r, indent=2))

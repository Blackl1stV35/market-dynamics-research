"""Problem 8 -- synthetic ground-truth DGPs (design §7.2) and the N1/N2 surrogates
(design §5.2).

All builders emit the *same* dict shape p8_data.load_bars returns, so the whole
pipeline runs on them without knowing they are synthetic -- which is the point:
the gates test the pipeline, not a special-cased copy of it.

  martingale  V4/V3 reference: i.i.d. Gaussian minute returns, constant vol.
  garch       V1 sharp control: GARCH(1,1), i.i.d. symmetric innovations, so the
              conditional mean given F_t is EXACTLY zero while volatility
              clustering is strong (design §2.2 clause 3).
  planted     V0 recovery: two-regime process whose conditional law shifts one
              block BEFORE its mean does.  Block b's within-block skew carries
              the regime R_b; block b+1's mean is mu*R_b.  So a simulator that
              gets the conditional *law* right sees the mean shift coming, and
              the planted correlation is analytically controllable.

Bar dressing (open/high/low/volume/taker_buy) is generated from the return path
with no forward-looking content; the fine branch's range and volume channels
therefore exist and are non-degenerate, but carry no signal beyond |r|.
"""
from __future__ import annotations

import numpy as np

H = 60


def _dress(lr: np.ndarray, seed: int, p0: float = 30000.0,
           t0_ms: int = 1577836800000) -> dict:
    """Bars from a minute log-return series."""
    rng = np.random.default_rng(seed + 555)
    n = lr.size
    logc = np.log(p0) + np.cumsum(lr)
    c = np.exp(logc)
    o = np.empty(n); o[0] = p0; o[1:] = c[:-1]
    a = np.abs(lr)
    hi = np.maximum(o, c) * (1.0 + a * rng.uniform(0.1, 0.9, n))
    lo = np.minimum(o, c) * (1.0 - a * rng.uniform(0.1, 0.9, n))
    lv = 6.0 + 1.2 * (a / max(a.std(), 1e-12)) + 0.6 * rng.standard_normal(n)
    vol = np.exp(lv)
    share = np.clip(0.5 + 0.15 * rng.standard_normal(n), 0.02, 0.98)
    return {"open_ms": t0_ms + 60_000 * np.arange(n, dtype=np.int64),
            "open": o, "high": hi, "low": lo, "close": c, "volume": vol,
            "taker_buy": vol * share, "quote_volume": vol * c,
            "count": np.maximum(1.0, np.round(vol / 50.0))}


def martingale(n_blocks: int, seed: int = 0, sigma: float = 9.0e-4) -> dict:
    rng = np.random.default_rng(seed)
    return _dress(sigma * rng.standard_normal(n_blocks * H), seed)


def garch(n_blocks: int, seed: int = 0, omega=None, alpha=0.06, beta=0.93,
          sigma: float = 9.0e-4, nu: float = 6.0) -> dict:
    """GARCH(1,1) with symmetric Student-t innovations; E[r_t | F_{t-1}] = 0."""
    rng = np.random.default_rng(seed)
    n = n_blocks * H
    if omega is None:
        omega = sigma ** 2 * (1.0 - alpha - beta)
    z = rng.standard_t(nu, n) * np.sqrt((nu - 2.0) / nu)
    r = np.empty(n)
    s2 = sigma ** 2
    for i in range(n):
        r[i] = np.sqrt(s2) * z[i]
        s2 = omega + alpha * r[i] ** 2 + beta * s2
    return _dress(r, seed)


def planted(n_blocks: int, seed: int = 0, rho: float = 0.08, sigma: float = 9.0e-4,
            tent: float = 0.30, p_switch: float = 0.04) -> dict:
    """V0 recovery DGP: the conditional LAW shifts one block before the MEAN does.

    Latent regime R_b in {-1,+1}, persistent.  Block b's within-block path gets a
    symmetric tent-shaped drift, +tent*sigma per minute for the first half and
    -tent*sigma for the second half, with the sign of R_b.  That leaves block b's
    total return exactly unchanged in distribution (the tent sums to zero) and its
    realised volatility unchanged in expectation to first order (the tent enters
    the sum of squares as tent^2, sign-free), so the regime is visible ONLY in the
    SHAPE of the path -- precisely the frozen readout's third coordinate, the
    normalised signed path area.  Block b+1's *mean* is then mu*R_b.

    So a simulator that gets the conditional law right sees the mean shift one
    block before it arrives, and the planted correlation is controllable:
    corr(R_b, Y_{b+1}) = rho/sqrt(rho^2+1) ~ rho by construction.

    The first version of this DGP planted the regime in the innovations' skew;
    it is recorded here as a rejected design because the skew of 60 samples is
    almost invisible to any mean-type readout (measured corr(area_b, R_b) = 0.09),
    so the gate would have been testing the DGP rather than the pipeline."""
    rng = np.random.default_rng(seed)
    R = np.empty(n_blocks, dtype=np.int8)
    R[0] = 1 if rng.random() < 0.5 else -1
    for b in range(1, n_blocks):
        R[b] = -R[b - 1] if rng.random() < p_switch else R[b - 1]
    mu = rho * sigma * np.sqrt(H)                     # per-block drift
    shp = np.ones(H); shp[H // 2:] = -1.0
    e = rng.standard_normal((n_blocks, H))
    drift = np.zeros((n_blocks, H))
    drift[1:] = mu / H * R[:-1, None]                 # block b's mean uses R_{b-1}
    lr = (sigma * e + sigma * tent * R[:, None] * shp[None, :] + drift).reshape(-1)
    d = _dress(lr, seed)
    d["_R"] = R.astype(np.float64)
    d["_mu"] = np.array([mu])
    return d


def planted_oracle(bars: dict) -> dict:
    """Analytic reference for V0: the correlation an ORACLE that knows R_b would
    achieve against the next block's return."""
    R = bars["_R"]
    logc = np.log(bars["close"])
    nb = logc.size // H
    anchor = np.empty(nb); anchor[0] = logc[0]
    anchor[1:] = logc[H - 1: (nb - 1) * H: H]
    ret = logc[H - 1:: H][:nb] - anchor
    y, x = ret[1:], R[:-1]
    return {"oracle_rho": float(np.corrcoef(x, y)[0, 1]),
            "mu": float(bars["_mu"][0]), "n": int(y.size)}


# ------------------------------------------------------------------ surrogates
def n1_block_permute(bars: dict, seed: int) -> dict:
    """Design §5.2 N1.  Permute whole 60-minute blocks of the increment series;
    within-block path shape and the marginal increment law survive, cross-block
    ordering does not.  All bar columns move with their block."""
    rng = np.random.default_rng(seed)
    n = bars["close"].size
    nb = n // H
    logc = np.log(bars["close"][: nb * H])
    d = np.empty(nb * H)
    d[0] = 0.0
    d[1:] = np.diff(logc)
    Dm = d.reshape(nb, H)
    order = rng.permutation(nb)
    lr = Dm[order].reshape(-1)
    out = _dress(lr, seed, p0=float(bars["close"][0]),
                 t0_ms=int(bars["open_ms"][0]))
    # carry the block-permuted volume/flow with their block, preserving shapes
    for k in ("volume", "taker_buy", "quote_volume", "count"):
        out[k] = bars[k][: nb * H].reshape(nb, H)[order].reshape(-1)
    c_old = bars["close"][: nb * H].reshape(nb, H)[order].reshape(-1)
    for k in ("high", "low", "open"):
        out[k] = out["close"] * (bars[k][: nb * H].reshape(nb, H)[order].reshape(-1)
                                 / c_old)
    return out


def n2_phase_randomise(bars: dict, seed: int) -> dict:
    """Design §5.2 N2.  Phase randomisation: the autocovariance function of the
    minute return series (hence its linear/second-order structure) survives, all
    higher-order and nonlinear structure does not.  Log-volume and taker-buy
    share are phase-randomised independently so they cannot reintroduce it."""
    rng = np.random.default_rng(seed)
    n = bars["close"].size
    logc = np.log(bars["close"])
    r = np.empty(n); r[0] = 0.0; r[1:] = np.diff(logc)

    def phaser(x):
        m = x.mean()
        Fx = np.fft.rfft(x - m)
        ph = np.exp(2j * np.pi * rng.random(Fx.size))
        ph[0] = 1.0
        if n % 2 == 0:
            ph[-1] = 1.0
        return np.fft.irfft(Fx * ph, n=n) + m

    lr = phaser(r)
    out = _dress(lr, seed, p0=float(bars["close"][0]), t0_ms=int(bars["open_ms"][0]))
    v = np.exp(phaser(np.log(np.maximum(bars["volume"], 1e-9))))
    sh = np.clip(phaser(np.clip(bars["taker_buy"] / np.maximum(bars["volume"], 1e-9),
                                0.0, 1.0)), 0.02, 0.98)
    out["volume"] = v
    out["taker_buy"] = v * sh
    out["quote_volume"] = v * out["close"]
    return out

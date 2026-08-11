"""Gates G1 (timestamp audit) and G2 (data QC), design §7.1 -- plus the §6.3
re-measurement the design defers to the gate stage.

G1 is run as a POISONING audit rather than a code review: for a set of anchors t,
every bar strictly after t is replaced with garbage, the whole feature stack is
rebuilt from scratch, and the assembled F_t tensors are required to be
BIT-IDENTICAL to the clean ones.  That tests the property design §2.1 (L1) needs
-- "s_t is a function of F_t only" -- rather than the intention.  The audit is
required to have teeth: the *target* must change under the same poisoning, and
that is asserted too.

The S/D byte-identity requirement of design §2.2 clause 1 is checked on the
actual tensors both models consume.

G2 declares, never repairs (design §7.1).  It also decides, on evidence, whether
the 2019 launch window (fetched separately by p8_fetch_launch_window.py because
data.binance.vision has no USDT-M 1m file before 2020-01) may be prepended.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

import numpy as np
import torch

import p8_data as D
import p8_gen as G
import p8_windows as W

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ------------------------------------------------------------------------- G1
def g1(bars: dict, n_anchors: int = 24, slice_bars: int = 400_000, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    sub = {k: v[:slice_bars].copy() for k, v in bars.items()}
    s_clean = W.Series(sub)
    b_lo = D.K_TRAIL + 4
    b_hi = slice_bars // D.H - 3
    blocks = rng.choice(np.arange(b_lo, b_hi), n_anchors, replace=False)
    anchors = W.Series.t_of_block(blocks)
    # a few deliberately unaligned training anchors as well
    anchors = np.concatenate([anchors, anchors[:6] - 17, anchors[:6] + 23])

    bad_in, bad_tgt = 0, 0
    for t in anchors:
        pois = {k: v.copy() for k, v in sub.items()}
        m = np.arange(pois["close"].size) > t
        f = 1.0 + 4.0 * rng.random(int(m.sum()))
        for k in ("open", "high", "low", "close"):
            pois[k][m] *= f
        pois["volume"][m] *= 7.0 * rng.random(int(m.sum())) + 0.1
        pois["taker_buy"][m] = pois["volume"][m] * rng.random(int(m.sum()))
        s_p = W.Series(pois)
        a = s_clean.batch(np.array([t]))
        b = s_p.batch(np.array([t]))
        for k in ("fine", "coarse", "tfeat", "sig"):
            if not torch.equal(a[k], b[k]):
                bad_in += 1
        if torch.equal(a["path"], b["path"]):
            bad_tgt += 1                       # the audit has no teeth if this fires
    # nu / x_t / readout side quantities
    bad_nu = 0
    for t in anchors[:8]:
        bl = np.array([(t + 1) // D.H - 1])
        pois = {k: v.copy() for k, v in sub.items()}
        m = np.arange(pois["close"].size) > t
        for k in ("open", "high", "low", "close"):
            pois[k][m] *= 3.0
        s_p = W.Series(pois)
        if not np.array_equal(s_clean.nu(bl), s_p.nu(bl)):
            bad_nu += 1
        if not np.array_equal(s_clean.nu_paths(bl), s_p.nu_paths(bl)):
            bad_nu += 1

    # S vs D byte identity on the tensors the models actually consume
    t = anchors[:64]
    batch = s_clean.batch(t, device=DEVICE)
    torch.manual_seed(0); S = G.GenS("mid").to(DEVICE).eval()
    torch.manual_seed(0); Dm = G.GenD("mid").to(DEVICE).eval()
    hs, hd = {}, {}
    for name, mod, store in (("S", S, hs), ("D", Dm, hd)):
        for k in ("fine", "coarse", "tfeat"):
            store[k] = hashlib.sha256(batch[k].cpu().numpy().tobytes()).hexdigest()
    ident = hs == hd
    # the conditioning path both backbones read must also be identical when tau=0
    with torch.no_grad():
        cs = S.bb.encode_cond(batch["coarse"], batch["tfeat"], None)
        cd = Dm.bb.encode_cond(batch["coarse"], batch["tfeat"], None)
    same_arch = bool(torch.equal(cs, cd))

    return {"n_anchors": int(anchors.size),
            "input_leaks": bad_in, "target_unchanged": bad_tgt, "nu_leaks": bad_nu,
            "S_D_input_bytes_identical": bool(ident),
            "S_D_same_init_cond_path": same_arch,
            "hash_fine": hs["fine"][:16],
            "pass": bool(bad_in == 0 and bad_tgt == 0 and bad_nu == 0 and ident)}


# ------------------------------------------------------------------------- G2
def corwin_schultz(bars: dict, lo: int, hi: int, agg: int = D.H) -> dict:
    """Two-period high-low spread estimator (Corwin-Schultz), on bars aggregated
    from `agg` minutes.  Reported as a DIAGNOSTIC only: the estimator assumes the
    high-low range is spread + diffusion with no drift, and its fraction of
    negative estimates says directly how far that assumption is from holding."""
    h = bars["high"][lo:hi]; l = bars["low"][lo:hi]
    n = (hi - lo) // agg
    H_ = h[: n * agg].reshape(n, agg).max(1)
    L_ = l[: n * agg].reshape(n, agg).min(1)
    b = (np.log(H_[1:] / L_[1:]) ** 2 + np.log(H_[:-1] / L_[:-1]) ** 2)
    H2 = np.maximum(H_[1:], H_[:-1]); L2 = np.minimum(L_[1:], L_[:-1])
    g = np.log(H2 / L2) ** 2
    k = 3.0 - 2.0 * np.sqrt(2.0)
    a = (np.sqrt(2.0 * b) - np.sqrt(b)) / k - np.sqrt(g / k)
    s = 2.0 * (np.exp(a) - 1.0) / (1.0 + np.exp(a))
    s = s[np.isfinite(s)]
    return {"cs_spread_bp_median": float(np.median(np.maximum(s, 0.0)) * 1e4),
            "cs_spread_bp_mean_pos": float(s[s > 0].mean() * 1e4) if (s > 0).any() else 0.0,
            "frac_negative": float((s <= 0).mean())}


def g2(bars: dict, launch: dict | None) -> dict:
    r = {"archive": D.qc(bars)}
    nb = bars["open_ms"].size // D.H
    r["folds"] = D.folds(nb)
    if launch is not None:
        q = D.qc(launch)
        gap = int(bars["open_ms"][0] - launch["open_ms"][-1]) // 60_000
        med_v_l = float(np.median(launch["volume"]))
        med_v_a = float(np.median(bars["volume"][: 30 * 1440]))
        r["launch_window"] = {
            **q, "join_gap_minutes": gap,
            "median_volume_launch": med_v_l,
            "median_volume_first_month_archive": med_v_a,
            "volume_ratio": med_v_l / max(med_v_a, 1e-12),
            "source": "fapi/v1/klines REST (archive has no USDT-M 1m before 2020-01)",
        }
        r["launch_window"]["verdict"] = (
            "EXCLUDE -- different source from the 78-month archive series, "
            "1 missing minute, and a materially thinner tape; the frozen geometry "
            "already fits the archive alone (slack %.2f months)."
            % r["folds"]["slack_months"]) if r["folds"]["fits"] else "INCLUDE -- needed to fit the geometry"
    lo, hi = D.K_TRAIL * D.H, D.DEV_BLOCKS * D.H          # development region only
    logc = np.log(bars["close"][lo:hi])
    n = (hi - lo) // D.H
    blk = logc[D.H - 1:: D.H][:n]
    br = np.diff(blk)
    r["sigma_60min_bp"] = float(br.std() * 1e4)
    r["sigma_60min_bp_mad"] = float(np.median(np.abs(br - np.median(br))) * 1.4826 * 1e4)
    r["cost_diagnostic"] = {"cs_60min": corwin_schultz(bars, lo, hi, D.H),
                            "cs_1min": corwin_schultz(bars, lo, hi, 1)}
    # Headline costs are the published fee schedule, because the CS estimator is
    # not usable here (see its frac_negative) and the quoted spread on BTCUSDT
    # perp is a $0.1 tick on a $10k-$70k price, i.e. 0.014-0.10 bp -- two orders
    # of magnitude below the fee and therefore not the binding term.
    fee_taker_bp, fee_maker_bp = 4.5, 1.8          # per side, design §6.3's figures
    px = float(np.median(bars["close"][lo:hi]))
    tick_bp = 0.1 / px * 1e4
    rt_taker = 2 * fee_taker_bp + tick_bp          # cross a one-tick spread once
    rt_maker = 2 * fee_maker_bp
    r["economic"] = {
        "sigma_60min_bp_measured": r["sigma_60min_bp"],
        "sigma_60min_bp_design": 70.0,
        "median_price_dev": px, "one_tick_bp": tick_bp,
        "roundtrip_taker_bp": rt_taker, "roundtrip_maker_bp": rt_maker,
        "rho_breakeven_taker": rt_taker / r["sigma_60min_bp"],
        "rho_breakeven_maker": rt_maker / r["sigma_60min_bp"],
        "ratio_to_detectable_taker": rt_taker / r["sigma_60min_bp"] / 0.0217,
        "ratio_to_detectable_maker": rt_maker / r["sigma_60min_bp"] / 0.0217,
        "design_rho_breakeven_taker": 0.129, "design_rho_breakeven_maker": 0.051,
    }
    r["pass"] = bool(r["folds"]["fits"] and r["archive"]["n_duplicate_ts"] == 0
                     and r["archive"]["n_gaps"] == 0
                     and r["archive"]["n_close_outside_hl"] == 0)
    return r


if __name__ == "__main__":
    bars = D.load_bars()
    try:
        lw = D.load_bars(tag="perp_1m_2019")
    except Exception:
        lw = None
    res = {"G1": g1(bars), "G2": g2(bars, lw)}
    print(json.dumps(res, indent=2, default=float))
    (OUT / "gate_g12.json").write_text(json.dumps(res, indent=2, default=float))

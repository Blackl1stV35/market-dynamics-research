"""Pre-flight checks for the perp-basis exploratory run.

The first applied test was downgraded on two defects that a pre-flight pass of this
kind is designed to catch:

  (A) the series that generated PnL was not the series the stationarity gate was
      applied to  -> C6 here decomposes the traded stream against the modelled one
      on the HELD-OUT sample and unit-root-tests both;
  (B) an aggregate statistic silently discarded a third of one instrument's anchors
      -> C5 here asserts that every anchor enters every batch construction, and C2
      asserts the anchor grid is exactly the pre-registered one.

Everything else is engineering assurance: constants are read from the committed
screening JSON and recomputed from the raw CSVs, and the vectorised backtest is
checked against an independent naive Python-loop implementation written from the
pre-registration text.
"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.stats import kendalltau                                  # noqa: F401
from statsmodels.tsa.stattools import adfuller

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402
import pb_engine as PB                                              # noqa: E402


def quad_a_star(c):
    """a*(c) from a plain quadrature of int_0^a e^{u^2/2}du + bisection.
    Uses neither `dawsn` nor `erfi` -- an independent route to the same root."""
    def Dq(a):
        u = np.linspace(0.0, a, 20001)
        return np.trapz(np.exp(u * u / 2.0), u) * np.exp(-a * a / 2.0)
    return brentq(lambda a: 2 * a - 2 * Dq(a) - c, 1e-12, max(4.0, c), xtol=1e-12)


def loop_backtest(x, u, lo, hi, ctilde, lag=1):
    """Naive Python-loop backtest written from pre-registration section 4:
    sig at bar t, executed at the close of bar t+lag, terminal force-liquidation."""
    n = x.size
    sig = np.zeros(n, int)
    st = 0
    state = np.zeros(n, int)
    for t in range(n):
        if x[t] >= hi:
            st = -1
        elif x[t] <= lo:
            st = +1
        sig[t] = st
        state[t] = st
    pnl = 0.0
    units = 0.0
    prev = 0
    rev = 0
    for j in range(n - 1):
        held = state[j - lag] if j - lag >= 0 else 0
        if held != prev:
            units += abs(held - prev)
            if abs(held - prev) == 2:
                rev += 1
            prev = held
        pnl += held * u[j]
    units += abs(prev)
    return pnl - ctilde / 2.0 * units, units, rev


def main():
    out = {}
    fz = L.frozen()
    s15 = fz["screen15"]
    d = L.load()
    sc, ho = L.split(d["x"].size)

    # ---- C1: screening constants recomputed from the raw CSVs
    xs = d["x"][sc]
    c1 = dict(n_total=int(d["x"].size), n_screen=int(xs.size),
              s_bp=float(xs.std(ddof=1) * 1e4), mean_bp=float(xs.mean() * 1e4),
              kurt=float(((xs - xs.mean()) ** 4).mean() / xs.std() ** 4),
              kappa_eff=float(L.kappa_eff(xs, 168 * 4)),
              frac_contig=float(np.mean(np.diff(d["t"][sc]) == 900_000)),
              perp_gap=d["perp_gap"], spot_gap=d["spot_gap"])
    c1["max_rel_dev_vs_committed"] = float(max(
        abs(c1[k] - s15[k]) / max(abs(s15[k]), 1e-12)
        for k in ("n_total", "n_screen", "s_bp", "mean_bp", "kurt", "kappa_eff",
                  "frac_contig")))
    out["C1_screening_constants"] = c1

    # ---- C2: the anchor grid
    smp = L.sample(d, "heldout")
    anc = L.anchors(smp["n"])
    out["C2_anchors"] = dict(
        n_anchors=int(anc.size), first=int(anc[0]), last=int(anc[-1]),
        step=int(L.STEP), tau=int(L.TAU), T_max=int(max(L.T_GRID)),
        preregistered_count=97, matches=bool(anc.size == 97),
        train_start_min=int(anc.min() - max(L.T_GRID)),
        eval_end_max=int(anc.max() + L.TAU), n_heldout=int(smp["n"]),
        every_window_inside_heldout=bool(anc.min() - max(L.T_GRID) >= 0
                                         and anc.max() + L.TAU <= smp["n"]),
        heldout_start_ms=float(smp["t"][0]), heldout_end_ms=float(smp["t"][-1]))

    # ---- C3: independent naive-loop backtest on real cells
    g, _ = L.run_case(smp, L.CTILDE_T2, variants=("full",))
    P = PB.prefix_moments(smp["x"])
    rng = np.random.default_rng(1)
    cells = [(int(e), int(iT)) for e in rng.choice(anc, 8, replace=False)
             for iT in range(len(L.T_GRID))]
    dmax_pnl = dmax_band = 0.0
    for e, iT in cells:
        T = L.T_GRID[iT]
        _, mu, s_, _ = PB.fit_window_moment(P, e - T, e)
        lo, hi, H = PB.band(s_, mu, L.CTILDE_T2)
        i = int(np.where(anc == e)[0][0])
        pnl_ref = (g["full"]["price_pnl"][i, iT] - g["full"]["cost"][i, iT]) * L.TAU
        pnl_loop, units, rev = loop_backtest(
            smp["x"][e:e + L.TAU], smp["u"][e:e + L.TAU - 1], lo, hi, L.CTILDE_T2)
        dmax_pnl = max(dmax_pnl, abs(pnl_loop - pnl_ref))
        dmax_band = max(dmax_band, abs(H - s_ * quad_a_star(L.CTILDE_T2 / s_)))
    out["C3_independent_loop"] = dict(n_cells=len(cells),
                                      max_abs_pnl_diff=float(dmax_pnl),
                                      max_abs_band_diff_quadrature=float(dmax_band))

    # ---- C4: the N2 permutation preserves what it must
    rp = np.random.default_rng(L.SEED)
    pm = L.permute_increments(smp, rp)
    out["C4_permutation"] = dict(
        dx_multiset_preserved=bool(np.allclose(np.sort(pm["dx"]), np.sort(smp["dx"]))),
        u_multiset_preserved=bool(np.allclose(np.sort(pm["u"]), np.sort(smp["u"]))),
        pairing_preserved=bool(np.allclose(np.sort(pm["u"] - pm["dx"]),
                                           np.sort(smp["u"] - smp["dx"]))),
        x0_preserved=bool(pm["x"][0] == smp["x"][0]),
        length_preserved=bool(pm["x"].size == smp["x"].size))

    # ---- C5: every anchor is used by every batching
    b = {nb: L.batches(anc.size, nb) for nb in (2, 3, 4, 5)}
    out["C5_batching"] = {
        f"n_b={nb}": dict(sizes=[int(z.size) for z in v],
                          total=int(sum(z.size for z in v)),
                          uses_every_anchor=bool(
                              np.array_equal(np.sort(np.concatenate(v)),
                                             np.arange(anc.size))))
        for nb, v in b.items()}
    R = L.rho(g, s15["s_bp"] * 1e-4, v="full")
    m2, lo2, hi2 = L.batch_t_interval(R, 2)
    out["C5_batching"]["N1_centre_equals_rho_bar"] = float(
        np.max(np.abs(m2 - R.mean(axis=0))))

    # ---- C6: the traded stream vs the modelled stream, on the HELD-OUT sample
    xt = np.concatenate([[smp["x"][0]], smp["x"][0] + np.cumsum(smp["u"])])
    thin = 16                                   # ADF on 195 k points is slow
    ad_x = adfuller(smp["x"][::thin], regression="c", autolag="AIC")
    ad_t = adfuller(xt[::thin], regression="c", autolag="AIC")
    out["C6_traded_vs_modelled"] = dict(
        corr_u_dx=float(np.corrcoef(smp["u"], smp["dx"])[0, 1]),
        adf_p_modelled_level=float(ad_x[1]), adf_p_traded_level=float(ad_t[1]),
        total_change_modelled_over_s=float((smp["x"][-1] - smp["x"][0])
                                           / (s15["s_bp"] * 1e-4)),
        total_change_traded_over_s=float((xt[-1] - xt[0]) / (s15["s_bp"] * 1e-4)),
        cum_wedge_over_s=float(np.sum(smp["u"] - smp["dx"]) / (s15["s_bp"] * 1e-4)),
        wedge_rms_per_bar_over_s=float(np.std(smp["u"] - smp["dx"])
                                       / (s15["s_bp"] * 1e-4)),
        note="no increment is deleted anywhere in this design: a perpetual has no "
             "roll.  u and dx differ only by the log-vs-simple convexity of the "
             "two legs, which is what these numbers measure.")

    # ---- C7: Theorem 4 self-protection, every cell of the real run
    Hs, mn = [], np.inf
    for e in anc:
        for T in L.T_GRID:
            _, mu, s_, _ = PB.fit_window_moment(P, e - T, e)
            _, _, H = PB.band(s_, mu, L.CTILDE_T2)
            Hs.append(H)
            mn = min(mn, 2 * H / L.CTILDE_T2)
    Hs = np.array(Hs)
    out["C7_self_protection"] = dict(
        n_cells=int(Hs.size), min_2H_over_ctilde=float(mn),
        holds_everywhere=bool(mn > 1.0),
        H_over_ctilde_min=float(Hs.min() / L.CTILDE_T2),
        H_over_ctilde_max=float(Hs.max() / L.CTILDE_T2),
        band_halfwidth_bp_q=[float(np.percentile(Hs, q) * 1e4)
                             for q in (5, 50, 95)])

    # ---- C8: contiguity, funding cadence
    gaps = np.diff(smp["t"])
    fu = np.diff(np.sort(d["f_t"]))
    out["C8_data_qc"] = dict(
        heldout_frac_contig=float(np.mean(gaps == 900_000)),
        heldout_n_gaps=int(np.sum(gaps != 900_000)),
        heldout_max_gap_bars=float(gaps.max() / 900_000),
        n_anchor_windows_containing_a_gap=int(sum(
            1 for e in anc if np.any(np.diff(smp["t"][e - max(L.T_GRID):e + L.TAU])
                                     != 900_000))),
        funding_interval_hours_unique=sorted(set(np.round(fu / 3.6e6, 6).tolist())),
        n_funding_stamps_heldout=int(smp["f_idx"].size))

    # ---- C9: vectorised oracle side vs the scalar/brentq reference
    cs = np.logspace(-3, 1.5, 400)
    av = PB.a_star_vec(cs)
    ab = np.array([PB.a_star(c) for c in cs])
    A = np.full(6, 1.3)
    out["C9_oracle_vec"] = dict(
        max_rel_a_star=float(np.max(np.abs(av - ab) / ab)),
        long_run_rate_vec_matches_scalar=float(np.max(np.abs(
            PB.long_run_rate_vec(A, np.linspace(-1, 1, 6), 1.0, 0.01, 1.0)
            - np.array([PB.long_run_rate(1.3, m, 1.0, 0.01, 1.0)
                        for m in np.linspace(-1, 1, 6)])))),
        a_star_vs_quadrature=float(max(abs(PB.a_star(c) - quad_a_star(c))
                                       for c in (0.3, 1.0, 1.3178, 3.0, 8.0))))

    (L.RES / "pb_selfcheck.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

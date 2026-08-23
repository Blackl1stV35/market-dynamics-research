"""
G6: round 2's walk-forward historical backtest, RE-RUN with a real, itemised
transaction-cost model attached to every date.

This is round 2's `run_shortchain_backtest.py` loop -- the same 275 weekly BTC
dates (138 biweekly ETH dates), the same real DVOL, the same real index and real
ex-ante carry, the same self-similar SVI rescaling, the same LP, the same dual ->
semi-static-hedge extraction -- with one thing added: at every date the hedge the
dual produces is decomposed into the instruments a trader would actually have to
buy on Deribit, and each is charged Deribit's real published fee.  The funding
leg uses the REAL historical `interest_1h` records (48,026 of them) rather than
any assumed rate.

  H0  harness equivalence: the uncosted numbers must reproduce round 2 exactly
  H1  the hedge's traded footprint -- tickets per trial, strip size, and the
      REALISED dynamic position (round 2 only ever reported the grid maximum)
  H2  the itemised cost, per date and on average
  H3  the measure-free check, redone: can the seller charging the model-free
      upper bound still deliver the payoff AND pay the costs?
  H4  the superhedge's realised slack, net of costs -- does the pathwise
      guarantee still make money once it is paid for?
  H5  the cost-widened band, historically
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19b_svi import svi_w
from p19e_backtest import load_dvol, load_index, nw_se
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, hedge_value_at, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19g_costs import (FEE_OPT_DELIVERY, FEE_OPT_TAKER, FEE_PERP_MAKER,
                        FEE_PERP_TAKER, MKT_REL_SPREAD, MKT_SPREAD_FRAC_SPOT,
                        option_delivery_cost, option_leg_cost, perp_leg_cost,
                        perp_tickets, strip_weights)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NGRID = int(sys.argv[2]) if len(sys.argv) > 2 else 96
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 7
SHAPE_EXP = date(2026, 9, 25)
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [SHAPE_EXP], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

log(f"H0  {CCY.upper()} fee-aware walk-forward, n = {NGRID}, step {STEP} d, "
    f"leg [t+{H1D}d, t+{H2D}d]")
log(f"    Deribit STANDARD tier, fetched 2026-08-23: options {1e4*FEE_OPT_TAKER:.1f} bp "
    f"of underlying capped at 12.5% of premium, delivery {1e4*FEE_OPT_DELIVERY:.1f} bp "
    f"same cap,")
log(f"    perpetuals {1e4*FEE_PERP_MAKER:.1f} bp maker / {1e4*FEE_PERP_TAKER:.1f} bp taker; "
    f"funding = the real per-day sum of Deribit's own interest_1h, longs pay when > 0.")

recs = []
todo = dates[::STEP]
for nn, d in enumerate(todo):
    i = pos[d]
    if i == 0 or i + H2D - 1 >= len(ds):
        continue
    S_t = ix[ds[i - 1]][0]
    S_W = ix[ds[i + H1D - 1]][0]
    S_E = ix[ds[i + H2D - 1]][0]
    nh = max(ix[ds[i]][2], 1)
    carry_d = ix[ds[i]][1] / nh * 24.0
    F_W = S_t * np.exp(carry_d * H1D)
    F_E = S_t * np.exp(carry_d * H2D)
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    if c is None:
        continue
    mm = cached_marginals(TH0, c, NGRID)
    if mm is None:
        continue
    g, qW, qE, wATM = mm
    sig_t = float(np.sqrt(wATM))
    k_t = 1.0 + Z * sig_t
    Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
    fm = np.maximum(Rm - k_t, 0.0)
    XW, XE = S_W / F_W, S_E / F_E
    xi = max(S_E / S_W - k_t, 0.0)
    up = leg_hedge(g, qW, g, qE, fm, maximise=True)
    dn = leg_hedge(g, qW, g, qE, fm, maximise=False)
    if up is None or dn is None:
        continue
    hv, clipped = hedge_value_at(g, up["phi"], up["psi"], up["delta"], g, XW, XE)
    lv, _ = hedge_value_at(g, dn["phi"], dn["psi"], dn["delta"], g, XW, XE)

    # ---- the real index / funding paths for the three holding windows
    idx = np.array([ix[ds[j]][0] for j in range(i, i + H2D)], float)
    fnd = np.array([ix[ds[j]][1] for j in range(i, i + H2D)], float)

    r = dict(t=d, dvol=dv[d], k=k_t, S_t=S_t, S_W=S_W, S_E=S_E, F_W=F_W, F_E=F_E,
             XW=XW, XE=XE, carry_d=carry_d, payoff=xi, clipped=clipped,
             sup=up["value"], inf=dn["value"], hedge_up=hv, hedge_dn=lv,
             slack_up=hv - xi, slack_dn=xi - lv)

    for side, h in (("sup", up), ("inf", dn)):
        cphi = option_leg_cost(g, qW, h["phi"], F_W, S_t, fee=FEE_OPT_TAKER,
                               slip_abs=MKT_SPREAD_FRAC_SPOT,
                               slip_rel=MKT_REL_SPREAD)
        cpsi = option_leg_cost(g, qE, h["psi"], F_E, S_t, fee=FEE_OPT_TAKER,
                               slip_abs=MKT_SPREAD_FRAC_SPOT,
                               slip_rel=MKT_REL_SPREAD)
        dvw, nw_itm = option_delivery_cost(g, h["phi"], F_W, S_W, XW)
        dve, ne_itm = option_delivery_cost(g, h["psi"], F_E, S_E, XE)
        # the static legs' own LINEAR parts, and the dynamic leg
        s_phi = cphi["fwd_units"]
        s_psi = cpsi["fwd_units"]
        dlt = float(np.interp(np.clip(XW, g[0], g[-1]), g, h["delta"]))
        legs = [
            perp_leg_cost(s_phi, F_W, S_t, S_W, idx[:H1D], fnd[:H1D],
                          carry_d, H1D),
            perp_leg_cost(s_psi, F_E, S_t, S_E, idx, fnd, carry_d, H2D),
            perp_leg_cost(dlt, F_E, S_W, S_E, idx[H1D:], fnd[H1D:],
                          carry_d, H2D - H1D),
        ]
        # Funding and the carry credit are LINEAR in the position, so netting
        # cannot change them and the per-leg sums above are exact.  Trading fees
        # are not: all three legs live in ONE Deribit perpetual position, so only
        # the net change is ever sent to the exchange.
        q1 = s_phi / F_W + s_psi / F_E
        q2 = s_psi / F_E + dlt / F_E
        tick, dq, sz = perp_tickets([q1, q2], [S_t, S_W, S_E])
        r.update({
            f"{side}_fee_opt": cphi["fee"] + cpsi["fee"],
            f"{side}_fee_opt_unc": cphi["fee_uncapped"] + cpsi["fee_uncapped"],
            f"{side}_fee_deliv": dvw + dve,
            f"{side}_fee_perp": tick,
            f"{side}_fee_perp_unnetted": sum(L["fee"] for L in legs),
            f"{side}_perp_traded": float(sz.sum()),
            f"{side}_q1": q1 * F_E, f"{side}_q2": q2 * F_E,
            f"{side}_fund_gross": sum(L["funding_gross"] for L in legs),
            f"{side}_carry_credit": sum(L["carry_credit"] for L in legs),
            f"{side}_fund_net": sum(L["funding_net"] for L in legs),
            f"{side}_fund_gross_dyn": legs[2]["funding_gross"],
            f"{side}_fund_net_dyn": legs[2]["funding_net"],
            f"{side}_fee_perp_dyn": legs[2]["fee"],
            f"{side}_slip_abs": cphi["slip_abs"] + cpsi["slip_abs"],
            f"{side}_slip_rel": cphi["slip_rel"] + cpsi["slip_rel"],
            f"{side}_contracts": cphi["contracts"] + cpsi["contracts"],
            f"{side}_strikes": cphi["n_strikes"] + cpsi["n_strikes"],
            f"{side}_frac_capped": 0.5 * (cphi["frac_capped"] + cpsi["frac_capped"]),
            f"{side}_delta": dlt,
            f"{side}_delta_max": float(h["delta"].max()),
            f"{side}_dyn_notional": abs(dlt) * S_W / F_E,
            f"{side}_fwd_units": abs(s_phi) * S_t / F_W + abs(s_psi) * S_t / F_E,
            f"{side}_itm": nw_itm + ne_itm,
        })
        r[f"{side}_fees"] = (r[f"{side}_fee_opt"] + r[f"{side}_fee_deliv"]
                             + r[f"{side}_fee_perp"])
        r[f"{side}_tc"] = r[f"{side}_fees"] + r[f"{side}_fund_net"]
        r[f"{side}_tc_cash"] = r[f"{side}_fees"] + r[f"{side}_fund_gross"]
    recs.append(r)
    if nn % 40 == 0:
        log(f"    [{nn}/{len(todo)}] {d} dvol={dv[d]:.1f} k={k_t:.4f} "
            f"delta={r['sup_delta']:+.3f} fees={1e4*r['sup_fees']:.1f}bp "
            f"fund_net={1e4*r['sup_fund_net']:+.1f}bp")

A = lambda key: np.array([r[key] for r in recs], float)
n = len(recs)
log("")
log(f"    {n} usable dates, {recs[0]['t']} .. {recs[-1]['t']}")
log("")
log("    harness equivalence -- the UNCOSTED numbers must reproduce round 2 exactly")
log(f"    {'':28} {'this round':>13} {'round 2 published':>20}")
for lbl, v, ref in (("dates", n, 275 if CCY == "btc" else 138),
                    ("mean sup", A("sup").mean(), 0.128501 if CCY == "btc" else 0.157562),
                    ("mean inf", A("inf").mean(), 0.088731 if CCY == "btc" else 0.108675),
                    ("mean realised payoff", A("payoff").mean(),
                     0.118822 if CCY == "btc" else 0.152684),
                    ("mean superhedge slack", A("slack_up").mean(),
                     0.017535 if CCY == "btc" else float("nan"))):
    log(f"    {lbl:28} {v:13.6f} {ref:20.6f}")

OUT = dict(ccy=CCY, ngrid=NGRID, step=STEP, n=n, records=recs)
with open(os.path.join(RES, f"fee_backtest_{CCY}.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
log("")
log(f"    raw records -> results_crypto/fee_backtest_{CCY}.json  "
    f"(reporting is in run_fee_report.py)")
dump_log(f"fee_backtest_{CCY}_log.txt")

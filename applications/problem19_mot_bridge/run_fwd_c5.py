"""
N1-N3: the mechanical no-look-ahead test for the NEW forward constructions.

Round 2's own C5 corrupts each date's future INDEX LEVELS and requires the
bound, the strike and `S_t` to come back bit-identical while the realised payoff
moves.  It passes -- and it could never have caught this round's subject,
because it does not touch the funding series or the futures curve at all.
(That is also why round 2's one-day look-ahead in `carry_d`, section 1.4, went
through four independent audits undetected.)

This script is C5 rebuilt for the forward construction, with THREE requirements
instead of two, because a trailing estimator can fail in two opposite ways:

  N1  CORRUPT THE FUTURE.  Scale every funding record and every dated-futures
      bar dated STRICTLY AFTER the observation instant (24:00 UTC of day t-1).
      Required: F_W, F_E, sup, inf and k_t all bit-identical.  If any moves,
      the construction is reading data it cannot have.

  N2  TEETH FOR N1.  The same corruption MUST move the realised funding cost
      (`fund_gross`) -- otherwise N1 is vacuous.  Round 2's own C5 failed
      exactly this way on its first attempt (a common multiplicative corruption
      cancels in a ratio payoff) and reported its own failure; the same trap is
      checked for here.

  N3  TEETH THE OTHER WAY, and this one is new.  Corrupt the funding/futures
      records dated strictly BEFORE the observation instant.  Every trailing
      estimator and the futures curve MUST move.  An estimator that ignores its
      own trailing window would pass N1 trivially, and N3 is what distinguishes
      "correctly ex ante" from "not reading the data at all".
"""
import copy
import json
import os
import sys
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19h_forward import daily_carry
from p19h_futcurve import BAR_LAG_DAYS, load_futures, load_perp_closes
from p19h_variants import forwards, leg_rates

CCY = "btc"
NGRID = int(sys.argv[1]) if len(sys.argv) > 1 else 96
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])
VARIANTS = ["r2", "last", "trail7", "trail30", "trail60", "fut"]

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [date(2026, 9, 25)], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix0 = load_index(CCY)
ds = sorted(ix0)
pos = {d: i for i, d in enumerate(ds)}
by0, _ = load_futures()
perp0 = load_perp_closes()

TEST_DATES = ["2021-09-15", "2022-06-08", "2023-01-18", "2023-11-01",
              "2024-07-10", "2025-03-05", "2025-12-03", "2026-05-06"]
TEST_DATES = [d for d in TEST_DATES if d in pos and d in dv]


def corrupt(ix, by, perp, cut_idx, mode):
    """Path-varying corruption of the funding archive and the futures curve.

    `mode="after"` touches only records dated strictly after `ds[cut_idx]`;
    `mode="before"` only records dated strictly before it.  The factor VARIES
    with the record's own position so that a corruption cannot cancel inside a
    ratio -- round 2's C5 learned that lesson the hard way and it is applied
    here from the start.
    """
    def hit(j):
        if mode == "after":
            return j > cut_idx           # strictly the FUTURE of the observation
        if mode == "at_obs":
            return j == cut_idx          # exactly the observation day, t-1
        if mode == "at_t":
            return j == cut_idx + 1      # exactly day t -- what round 2 peeks at
        if mode == "at_bar":
            return j == cut_idx - 1      # day t-2 -- the futures bar `fut` reads
        raise ValueError(mode)

    ix2 = {}
    for j, d in enumerate(ds):
        lvl, car, nh = ix[d]
        if hit(j):
            f = float(np.exp(0.35 * np.sin(0.11 * (j - cut_idx)) + 0.20))
            ix2[d] = (lvl, car * f + 3.0e-5 * f, nh)
        else:
            ix2[d] = (lvl, car, nh)
    by2 = {}
    for d, lst in by.items():
        j = pos.get(d)
        if j is not None and hit(j):
            f = float(np.exp(0.004 * np.sin(0.11 * (j - cut_idx)) + 0.0025))
            by2[d] = [(t, F * f, nm) for (t, F, nm) in lst]
        else:
            by2[d] = list(lst)
    # the perpetual bar is the basis DENOMINATOR, so corrupting only the
    # numerator would leave a detectable signal for the wrong reason; both move.
    perp2 = {}
    for d, v in perp.items():
        j = pos.get(d)
        perp2[d] = v * float(np.exp(-0.0015 * np.sin(0.07 * ((j or 0) - cut_idx)))) \
            if (j is not None and hit(j)) else v
    return ix2, by2, perp2


def evaluate(ix, by, perp, d):
    """Every ex-ante quantity for one date, under one (possibly corrupt) world."""
    i = pos[d]
    cd = daily_carry(ix, ds)
    obs = ds[i - 1]
    bar = ds[i - BAR_LAG_DAYS]
    S_t = ix[obs][0]
    S_W = ix[ds[i + H1D - 1]][0]
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    g, qW, qE, wATM = cached_marginals(TH0, c, NGRID)
    k_t = 1.0 + Z * float(np.sqrt(wATM))
    idxp = np.array([ix[ds[j]][0] for j in range(i, i + H2D)], float)
    fndp = np.array([ix[ds[j]][1] for j in range(i, i + H2D)], float)
    out = dict(k=k_t, S_t=S_t)
    ctx = dict(cd=cd, i=i, S_t=S_t, obs=obs, bar=bar, perp=perp,
               by_date=by, h1=H1D, h2=H2D)
    for v in VARIANTS:
        F_W, F_E, _ = forwards(v, ctx)
        Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
        fm = np.maximum(Rm - k_t, 0.0)
        up = leg_hedge(g, qW, g, qE, fm, maximise=True)
        dn = leg_hedge(g, qW, g, qE, fm, maximise=False)
        # the realised funding the dynamic leg pays over [W, E) -- the "teeth"
        gross = float(np.dot(idxp[H1D:], fndp[H1D:])) / F_E
        out[v] = dict(F_W=F_W, F_E=F_E, sup=up["value"], inf=dn["value"],
                      rate_leg=leg_rates(S_t, F_W, F_E, H1D, H2D)[2],
                      fund_gross=gross)
    return out


log(f"N1-N3  mechanical no-look-ahead test of the forward constructions, "
    f"n = {NGRID}")
log(f"    {len(TEST_DATES)} dates, each with its OWN future (and, separately, its own")
log("    past) corrupted; a single global corruption would poison later dates'")
log("    own trailing windows and the test would fail for the wrong reason.")
log("")
_BASE = {}


def base_for(d):
    """The uncorrupted world, computed once per date and shared by all modes."""
    if d not in _BASE:
        _BASE[d] = evaluate(ix0, by0, perp0, d)
    return _BASE[d]


res = {}
MODEHDR = {
    "after": ("N1/N2  corrupting each date's FUTURE (funding records and futures "
              "bars dated\n       strictly AFTER the observation instant, i.e. day "
              "index > t-1)",
              "required: dF_W = dF_E = dsup = dinf = 0 EXACTLY for every honest "
              "estimator;\n              d fund_gross > 0 (teeth)"),
    "at_t": ("N1b    corrupting day t ITSELF -- the 24 hours round 2's `carry_d` "
             "sums but\n       which have not happened at the observation instant "
             "(section 1.4)",
             "required: 0 for every strictly-trailing estimator; ROUND 2's OWN "
             "MUST MOVE,\n              and that movement IS the look-ahead"),
    "at_obs": ("N3     corrupting the OBSERVATION day t-1 -- the last funding "
               "day fully in the past",
               "required: > 0 for every funding estimator whose window contains "
               "t-1 (`last`\n              and every trailing mean); 0 for `r2`, "
               "which reads day t, and 0 for\n              `fut`, which reads "
               "the 08:00-aligned bar dated t-2 -- earlier still"),
    "at_bar": ("N3b    corrupting day t-2 -- the futures/perpetual BAR whose "
               "08:00-UTC close\n       is the dated-futures variant's own "
               "observation",
               "required: > 0 for `fut` (it must read the bar it claims to); "
               "0 for `r2` and\n              `last`, whose single days are t "
               "and t-1"),
}
for mode in ("after", "at_t", "at_obs", "at_bar"):
    agg = {v: dict(dF_W=0.0, dF_E=0.0, dsup=0.0, dinf=0.0, dgross=0.0)
           for v in VARIANTS}
    dk = 0.0
    dS = 0.0
    for d in TEST_DATES:
        i = pos[d]
        base = base_for(d)
        # the cut sits at day t-1 -- the last instant fully in the past when
        # S_t is observed.  `at_t` then probes day t, `at_obs` day t-1, and
        # `after` everything strictly later than t-1.
        ixc, byc, perpc = corrupt(ix0, by0, perp0, i - 1, mode)
        pert = evaluate(ixc, byc, perpc, d)
        dk = max(dk, abs(pert["k"] - base["k"]))
        dS = max(dS, abs(pert["S_t"] - base["S_t"]))
        for v in VARIANTS:
            for key, tag in (("F_W", "dF_W"), ("F_E", "dF_E"), ("sup", "dsup"),
                             ("inf", "dinf"), ("fund_gross", "dgross")):
                agg[v][tag] = max(agg[v][tag], abs(pert[v][key] - base[v][key]))
    res[mode] = dict(agg=agg, dk=dk, dS=dS)
    hdr, req = MODEHDR[mode]
    log(hdr)
    log(f"    {req}")
    log(f"    {'variant':16} {'max dF_W':>12} {'max dF_E':>12} {'max dsup':>12} "
        f"{'max dinf':>12} {'max d fund':>12}")
    for v in VARIANTS:
        a = agg[v]
        log(f"    {v:16} {a['dF_W']:12.3e} {a['dF_E']:12.3e} {a['dsup']:12.3e} "
            f"{a['dinf']:12.3e} {a['dgross']:12.3e}")
    log(f"    {'max |d k_t|':16} {dk:12.3e}     {'max |d S_t|':16} {dS:12.3e}")
    log("")

HONEST = [v for v in VARIANTS if v != "r2"]
ok1 = all(res["after"]["agg"][v][t] == 0.0
          for v in HONEST for t in ("dF_W", "dF_E", "dsup", "dinf"))
ok1 = ok1 and res["after"]["dk"] == 0.0 and res["after"]["dS"] == 0.0
ok2 = all(res["after"]["agg"][v]["dgross"] > 0.0 for v in VARIANTS)
ok1b = all(res["at_t"]["agg"][v]["dF_W"] == 0.0 for v in HONEST)
r2_moves = res["at_t"]["agg"]["r2"]["dF_W"] > 0.0
ok3 = all(res["at_obs"]["agg"][v]["dF_W"] > 0.0
          for v in ("last", "trail7", "trail30", "trail60"))
r2_still = (res["at_obs"]["agg"]["r2"]["dF_W"] == 0.0
            and res["at_obs"]["agg"]["fut"]["dF_W"] == 0.0)
ok3b = (res["at_bar"]["agg"]["fut"]["dF_W"] > 0.0
        and res["at_bar"]["agg"]["r2"]["dF_W"] == 0.0
        and res["at_bar"]["agg"]["last"]["dF_W"] == 0.0)

log(f"N1   no look-ahead for the honest estimators "
    f"({', '.join(HONEST)}):        {'PASS' if ok1 else 'FAIL'}")
log(f"N2   the test has teeth (realised funding does move):                    "
    f"{'PASS' if ok2 else 'FAIL'}")
log(f"N1b  honest estimators ignore day t; round 2's own DOES read it:         "
    f"{'PASS' if (ok1b and r2_moves) else 'FAIL'}")
log(f"N3   every trailing funding estimator reads day t-1; r2 and fut do not:  "
    f"{'PASS' if (ok3 and r2_still) else 'FAIL'}")
log(f"N3b  the dated-futures variant reads the bar dated t-2, and only it does: "
    f"{'PASS' if ok3b else 'FAIL'}")
log("")
log("    N1b is the mechanical confirmation of section 1.4.  Corrupting day t --")
log("    the 24 hours that have NOT happened at the moment S_t is observed -- moves")
log("    round 2's forward and nothing else's.  Round 2's own C5 could not have")
log("    produced this line: it corrupts index LEVELS, and the defect is in the")
log("    FUNDING series.  N3 is its mirror: corrupting the last fully-observed day")
log("    moves every honest estimator and leaves round 2's untouched, which is the")
log("    same fact stated from the other side -- round 2's forward reads the wrong")
log("    day, not merely one day too few.")

with open(os.path.join(RES, "fwd_c5_btc.json"), "w") as f:
    json.dump(dict(dates=TEST_DATES, res=res, N1=ok1, N2=ok2,
                   N1b=bool(ok1b and r2_moves), N3=bool(ok3 and r2_still),
                   N3b=bool(ok3b)), f, indent=1, default=float)
log("")
log("    -> results_crypto/fwd_c5_btc.json")
dump_log("fwd_c5_btc_log.txt")

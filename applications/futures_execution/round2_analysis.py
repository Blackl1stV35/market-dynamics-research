"""Round-2 pre-registered roll-window test on REAL per-contract curve data.

Implements round2_preregistration.md (which is itself an addendum carrying over
preregistration.md's H1-H4 / T1-T4 / placebo null / null gate / decision rule).

  python round2_analysis.py --validate-null   # synthetic AR(1)+GARCH(1,1)-t5 size gate
  python round2_analysis.py --run             # primary test (refuses without the gate)
  python round2_analysis.py --phases          # calendar-phase null profile (A1)
  python round2_analysis.py --economics       # pre-registered P&L of the implied trade
  python round2_analysis.py --variants        # labeled robustness variants
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data" / "futures" / "eia_nymex"
RES = HERE / "results_round2"
RES.mkdir(exist_ok=True)

INSTRUMENTS = ("CL", "HO", "RB", "NG")
MULTIPLIER = {"CL": 1000.0, "HO": 42000.0, "RB": 42000.0, "NG": 10000.0}
TICK_VALUE = {"CL": 10.0, "NG": 10.0, "HO": 4.20, "RB": 4.20}  # $ per tick per contract

R_PLACEBO = 4000
WINSOR = 6.0
SPACING = 15          # min trading days between placebo anchors
STD_LEN = 60          # changes in the scale window
STD_LAG = 15          # scale window ends this many changes before W starts
STD_MIN = 45          # min finite changes required in the scale window

# anchor specs: offsets are in trading days relative to the anchor position
SPEC = {
    "A1": dict(W=(0, 1, 2, 3, 4), P=(5, 6, 7, 8, 9)),        # bdom 5-9 build, 10-14 post
    "A2": dict(W=(-6, -5, -4), P=(-3, -2, -1)),              # pre-expiry, splice-free
}


# ---------------------------------------------------------------- data


def load(inst):
    df = pd.read_csv(DATA / f"{inst}.csv", parse_dates=["date"]).set_index("date")
    b = df["spread"].to_numpy(dtype=float)
    db = np.empty(len(b))
    db[0] = np.nan
    db[1:] = np.diff(b)
    db[df["is_handover"].to_numpy(dtype=bool)] = np.nan   # splice change -> NaN
    return df, b, db


def anchors_A1(df):
    """positions of trading-day-of-month 5 (index-roll start)."""
    return np.where(df["bdom"].to_numpy() == 5)[0]


def anchors_A2(df):
    return np.where(df["is_ltd"].to_numpy(dtype=bool))[0]


def anchors_phase(df, j):
    return np.where(df["bdom"].to_numpy() == j)[0]


# ---------------------------------------------------------------- event stats


def precompute(db, spec, standardize=True, winsorize=True, p_shift=0):
    """Event statistics for EVERY feasible anchor position (NaN elsewhere).

    Any NaN change inside W, P or an insufficient scale window makes the anchor
    infeasible -- this is how handover splices are excluded, identically for real
    and placebo anchors.
    """
    T = len(db)
    W = np.asarray(spec["W"])
    P = np.asarray(spec["P"]) + p_shift
    s_hi = int(W.min()) - STD_LAG            # last change offset in scale window
    s_lo = s_hi - STD_LEN + 1
    lo = max(0, -s_lo)
    hi = T - 1 - max(0, int(max(W.max(), P.max())))
    if hi < lo:
        return dict(zW=np.full(T, np.nan), zP=np.full(T, np.nan),
                    prod=np.full(T, np.nan), sumP=np.full(T, np.nan),
                    scale=np.full(T, np.nan))
    ii = np.arange(lo, hi + 1)

    def cols(offs):
        return db[ii[:, None] + offs[None, :]]

    Wc, Pc = cols(W), cols(P)
    sW = Wc.sum(1)                     # NaN propagates -> event dropped
    sP = Pc.sum(1)
    kW = float(len(W))
    kP = float(len(P))

    d2 = db ** 2
    csum = np.nancumsum(np.nan_to_num(d2, nan=0.0))
    ccnt = np.cumsum(np.isfinite(d2))
    a = ii + s_lo
    z = ii + s_hi
    tot = csum[z] - np.where(a > 0, csum[a - 1], 0.0)
    cnt = ccnt[z] - np.where(a > 0, ccnt[a - 1], 0)
    s = np.where(cnt >= STD_MIN, np.sqrt(tot / np.maximum(cnt, 1)), np.nan)
    s = np.where(s > 0, s, np.nan)

    if standardize:
        zWv, zPv = sW / (s * np.sqrt(kW)), sP / (s * np.sqrt(kP))
    else:
        zWv, zPv = sW / np.sqrt(kW), sP / np.sqrt(kP)
    if winsorize:
        zWv = np.clip(zWv, -WINSOR, WINSOR)
        zPv = np.clip(zPv, -WINSOR, WINSOR)

    out = {k: np.full(T, np.nan) for k in ("zW", "zP", "prod", "sumP", "scale")}
    out["zW"][ii], out["zP"][ii] = zWv, zPv
    out["prod"][ii] = zWv * zPv
    out["sumP"][ii] = sP
    out["scale"][ii] = s
    return out


# ---------------------------------------------------------------- pooled null


def build_pool(master, per_inst):
    """Master-calendar-aligned arrays of prod / zP for each instrument."""
    n = len(master)
    aligned = {}
    for inst, (df, pre) in per_inst.items():
        pos = master.searchsorted(df.index)
        ok = (pos < n) & (master[np.minimum(pos, n - 1)] == df.index)
        a_prod = np.full(n, np.nan)
        a_zP = np.full(n, np.nan)
        a_zW = np.full(n, np.nan)
        a_prod[pos[ok]] = pre["prod"][np.where(ok)[0]]
        a_zP[pos[ok]] = pre["zP"][np.where(ok)[0]]
        a_zW[pos[ok]] = pre["zW"][np.where(ok)[0]]
        aligned[inst] = dict(prod=a_prod, zP=a_zP, zW=a_zW)
    return aligned


def cycle_pools(elig_by_inst, anchor_pos_by_inst, master):
    """Exact within-roll-cycle randomisation pools, aligned across instruments.

    DEVIATION FROM THE PRE-REGISTRATION, forced and disclosed (see round2_real_data.md
    section "deviations"). The pre-registered sampler ("uniform over eligible days,
    >= 15 trading days apart") is INFEASIBLE here: NaN-ing every handover change removes
    ~10 of every ~21 trading days from the eligible pool (any 10-change window
    straddling a handover is infeasible), so the pool holds ~5100 days while n*15 = 5250
    are needed. It also cannot preserve the cross-instrument date alignment that the four
    correlated energy spreads require, because each instrument blacks out a DIFFERENT
    part of the month.

    Repair used instead: exact conditional randomisation WITHIN each roll cycle. The
    eligible days form one contiguous run per roll cycle (the days between two
    consecutive handover blackouts). Each real anchor sits inside exactly one such run.
    A placebo replication keeps the same set of runs and moves the anchor to a uniformly
    random position inside its own run, using a SHARED uniform fraction per cycle across
    the four instruments -- so placebo events stay contemporaneous, per-instrument event
    counts equal the real ones exactly, and volatility clustering is preserved (real
    series, resampled dates). Under H0 (nothing special about trading-day-of-month 5
    within the roll cycle) the real phase is exchangeable with the others, so this is an
    exact conditional randomisation test rather than an approximate one.
    """
    pools = {}
    keys_all = {}
    for inst, elig in elig_by_inst.items():
        elig = np.asarray(elig)
        bounds = np.flatnonzero(np.diff(elig) != 1) + 1
        starts = np.concatenate([[0], bounds])
        ends = np.concatenate([bounds, [len(elig)]])
        run_of = np.repeat(np.arange(len(starts)), ends - starts)
        loc = {int(v): i for i, v in enumerate(elig)}          # position -> flat index
        st, ln, keys = [], [], []
        for a in anchor_pos_by_inst[inst]:
            r = run_of[loc[int(a)]]
            st.append(starts[r]); ln.append(ends[r] - starts[r])
            keys.append(master[a].year * 100 + master[a].month)
        pools[inst] = dict(flat=elig, start=np.array(st), length=np.array(ln),
                           key=np.array(keys))
        keys_all[inst] = np.array(keys)
    allk = np.unique(np.concatenate(list(keys_all.values())))
    kmap = {int(k): i for i, k in enumerate(allk)}
    for inst in pools:
        pools[inst]["kidx"] = np.array([kmap[int(k)] for k in pools[inst]["key"]])
    return pools, len(allk)


def draw_cycle(rng, pools, n_keys):
    """One placebo replication: shared uniform phase per roll cycle."""
    u = rng.random(n_keys)
    out = {}
    for inst, p in pools.items():
        off = (u[p["kidx"]] * p["length"]).astype(np.int64)
        out[inst] = p["flat"][p["start"] + off]
    return out


def pooled_stats(aligned, anchor_pos_by_inst):
    prods, zps, zws, counts = [], [], [], {}
    for inst, pos in anchor_pos_by_inst.items():
        p = aligned[inst]["prod"][pos]
        q = aligned[inst]["zP"][pos]
        w = aligned[inst]["zW"][pos]
        m = np.isfinite(p) & np.isfinite(q)
        prods.append(p[m]); zps.append(q[m]); zws.append(w[m])
        counts[inst] = int(m.sum())
    prods = np.concatenate(prods); zps = np.concatenate(zps); zws = np.concatenate(zws)
    return dict(S1=float(prods.mean()), S2=float(zps.mean()),
                mean_zW=float(zws.mean()), n=int(len(prods)), counts=counts)


def run_anchor(anchor_kind, spec_key, R=R_PLACEBO, seed=20260804, era_split="median",
               **prevars):
    per_inst, master = {}, None
    for inst in INSTRUMENTS:
        df, b, db = load(inst)
        pre = precompute(db, SPEC[spec_key], **prevars)
        per_inst[inst] = (df, pre)
        master = df.index if master is None else master.union(df.index)
    aligned = build_pool(master, per_inst)

    real_pos, real_dates = {}, {}
    for inst in INSTRUMENTS:
        df, pre = per_inst[inst]
        a = anchor_kind(df)
        a = a[np.isfinite(pre["prod"][a]) & np.isfinite(pre["zP"][a])]
        mp = master.searchsorted(df.index[a])
        real_pos[inst] = mp
        real_dates[inst] = df.index[a]

    real = pooled_stats(aligned, real_pos)

    elig_by_inst = {i: np.where(np.isfinite(aligned[i]["prod"])
                                & np.isfinite(aligned[i]["zP"]))[0] for i in INSTRUMENTS}
    pools, n_keys = cycle_pools(elig_by_inst, real_pos, master)

    # era masks (H3): split each instrument's real events at its own median event date
    era_masks = {}
    for inst in INSTRUMENTS:
        d = real_dates[inst]
        if era_split == "median":
            cut = d[len(d) // 2]
        else:
            cut = pd.Timestamp(era_split)
        era_masks[inst] = cut
    early = {i: real_pos[i][real_dates[i] < era_masks[i]] for i in INSTRUMENTS}
    late = {i: real_pos[i][real_dates[i] >= era_masks[i]] for i in INSTRUMENTS}
    S3 = pooled_stats(aligned, early)["S1"] - pooled_stats(aligned, late)["S1"]

    rng = np.random.default_rng(seed)
    s1s, s2s, s3s, ns = [], [], [], []
    early_mask = {i: (real_dates[i] < era_masks[i]) for i in INSTRUMENTS}
    for _ in range(R):
        ch = draw_cycle(rng, pools, n_keys)
        st = pooled_stats(aligned, ch)
        s1s.append(st["S1"]); s2s.append(st["S2"]); ns.append(st["n"])
        e = {i: ch[i][early_mask[i]] for i in INSTRUMENTS}
        l = {i: ch[i][~early_mask[i]] for i in INSTRUMENTS}
        s3s.append(pooled_stats(aligned, e)["S1"] - pooled_stats(aligned, l)["S1"])
    s1s, s2s, s3s = np.array(s1s), np.array(s2s), np.array(s3s)

    out = dict(
        anchor=spec_key, W=list(SPEC[spec_key]["W"]), P=list(SPEC[spec_key]["P"]),
        n_events_pooled=real["n"], n_by_instrument=real["counts"],
        placebo_n_mean=float(np.mean(ns)),
        S1=real["S1"], p_S1=float(np.mean(s1s <= real["S1"])),
        placebo_S1_mean=float(s1s.mean()), placebo_S1_sd=float(s1s.std()),
        S1_sd_units=float((real["S1"] - s1s.mean()) / s1s.std()),
        S2=real["S2"], p_S2=float(np.mean(s2s <= real["S2"])),
        placebo_S2_mean=float(s2s.mean()), placebo_S2_sd=float(s2s.std()),
        mean_zW=real["mean_zW"],
        S3=float(S3), p_S3=float(np.mean(s3s <= S3)),
        placebo_S3_mean=float(s3s.mean()), placebo_S3_sd=float(s3s.std()),
        era_split={i: str(pd.Timestamp(era_masks[i]).date()) for i in INSTRUMENTS},
    )
    # per-instrument secondary
    out["by_instrument"] = {}
    for inst in INSTRUMENTS:
        st = pooled_stats(aligned, {inst: real_pos[inst]})
        pl1, pl2 = [], []
        rng2 = np.random.default_rng(seed + 17)
        sub = {inst: pools[inst]}
        for _ in range(2000):
            ch = draw_cycle(rng2, sub, n_keys)
            sres = pooled_stats(aligned, ch)
            pl1.append(sres["S1"]); pl2.append(sres["S2"])
        pl1, pl2 = np.array(pl1), np.array(pl2)
        out["by_instrument"][inst] = dict(
            n=st["n"], S1=st["S1"], p_S1=float(np.mean(pl1 <= st["S1"])),
            S2=st["S2"], p_S2=float(np.mean(pl2 <= st["S2"])),
            mean_zW=st["mean_zW"],
            first=str(real_dates[inst][0].date()), last=str(real_dates[inst][-1].date()))
    return out, (per_inst, aligned, master, real_pos, real_dates, pools)


# ---------------------------------------------------------------- phase profile


def phase_profile(spec_key="A1", R=2000, seed=7):
    per_inst, master = {}, None
    for inst in INSTRUMENTS:
        df, b, db = load(inst)
        per_inst[inst] = (df, precompute(db, SPEC[spec_key]))
        master = df.index if master is None else master.union(df.index)
    aligned = build_pool(master, per_inst)
    rows = []
    for j in range(1, 17):
        pos = {}
        for inst in INSTRUMENTS:
            df, pre = per_inst[inst]
            a = anchors_phase(df, j)
            a = a[np.isfinite(pre["prod"][a]) & np.isfinite(pre["zP"][a])]
            pos[inst] = master.searchsorted(df.index[a])
        st = pooled_stats(aligned, pos)
        rows.append(dict(phase=j, n=st["n"], S1=st["S1"], S2=st["S2"],
                         mean_zW=st["mean_zW"]))
    s1 = np.array([r["S1"] for r in rows])
    s2 = np.array([r["S2"] for r in rows])
    j5 = 4
    return dict(rows=rows,
                rank_S1_of_16=int(1 + np.sum(s1 < s1[j5])),
                rank_S2_of_16=int(1 + np.sum(s2 < s2[j5])),
                p_phase_S1=float(np.sum(s1 <= s1[j5]) / 16),
                p_phase_S2=float(np.sum(s2 <= s2[j5]) / 16))


# ---------------------------------------------------------------- null gate


def fit_ar1(x):
    x = x[np.isfinite(x)]
    x0, x1 = x[:-1], x[1:]
    c0 = x0 - x0.mean()
    phi = float(np.dot(c0, x1 - x1.mean()) / np.dot(c0, c0))
    resid = (x1 - x1.mean()) - phi * c0
    return phi, float(np.var(resid)), float(x.mean())


def simulate(T, phi, sig2, mu, rng):
    alpha, beta = 0.08, 0.90
    omega = sig2 * (1 - alpha - beta)
    h = sig2
    e = np.empty(T)
    z = rng.standard_t(5, size=T) * np.sqrt(3.0 / 5.0)
    for t in range(T):
        e[t] = np.sqrt(h) * z[t]
        h = omega + alpha * e[t] ** 2 + beta * h
    b = np.empty(T)
    b[0] = mu
    for t in range(1, T):
        b[t] = mu + phi * (b[t - 1] - mu) + e[t]
    return b


def validate_null(M=300, R=500, alpha=0.05, seed0=4242, spec_key="A1"):
    report = {}
    for inst in INSTRUMENTS:
        df, b, db = load(inst)
        phi, sig2, mu = fit_ar1(b)
        hand = df["is_handover"].to_numpy(dtype=bool)
        a_real = anchors_A1(df) if spec_key == "A1" else anchors_A2(df)
        rej = 0
        for m in range(M):
            rng = np.random.default_rng(seed0 + 1000 * m + INSTRUMENTS.index(inst))
            bs = simulate(len(b), phi, sig2, mu, rng)
            dbs = np.empty(len(bs)); dbs[0] = np.nan; dbs[1:] = np.diff(bs)
            dbs[hand] = np.nan
            pre = precompute(dbs, SPEC[spec_key])
            a = a_real[np.isfinite(pre["prod"][a_real]) & np.isfinite(pre["zP"][a_real])]
            elig = np.where(np.isfinite(pre["prod"]) & np.isfinite(pre["zP"]))[0]
            pools, n_keys = cycle_pools({inst: elig}, {inst: a}, df.index)
            S1 = float(np.mean(pre["prod"][a]))
            pl = np.empty(R)
            for r in range(R):
                ch = draw_cycle(rng, pools, n_keys)[inst]
                pl[r] = np.mean(pre["prod"][ch])
            if np.mean(pl <= S1) <= alpha:
                rej += 1
        rate = rej / M
        report[inst] = dict(M=M, rejections=rej, rate=rate, ar1_phi=phi,
                            resid_var=sig2, passed=bool(0.02 <= rate <= 0.09))
        print(f"[null-gate {spec_key}] {inst}: rate {rate:.3f} ({rej}/{M}) -> "
              f"{'PASS' if report[inst]['passed'] else 'FAIL'}")
    report["all_passed"] = bool(all(report[i]["passed"] for i in INSTRUMENTS))
    with open(RES / "null_validation.json", "w") as f:
        json.dump(report, f, indent=1)
    return report


# ---------------------------------------------------------------- economics


def economics(seed=31337):
    """Pre-registered trades (round2_preregistration.md sec.7):
       Leg R: short 1 spread at bdom9 close, cover at bdom14 close.
       Leg F: long 1 spread at bdom4 close, unwind at bdom9 close.
    """
    costs = {"prof": {"CL": 14.0, "NG": 14.0, "HO": 8.20, "RB": 8.20},
             "retail": {"CL": 50.0, "NG": 50.0, "HO": 26.80, "RB": 26.80}}
    out = {}
    allpnl = {"R": [], "F": []}
    for inst in INSTRUMENTS:
        df, b, db = load(inst)
        bdom = df["bdom"].to_numpy()
        hand = df["is_handover"].to_numpy(dtype=bool)
        mult = MULTIPLIER[inst]
        rec = {"R": [], "F": []}
        dates = {"R": [], "F": []}
        pos5 = np.where(bdom == 5)[0]
        for i in pos5:
            i4, i9, i14 = i - 1, i + 4, i + 9
            if i4 < 0 or i14 >= len(b):
                continue
            if hand[i4 + 1:i14 + 1].any():
                continue      # a handover inside the holding period -> not tradeable
            rec["R"].append(-(b[i14] - b[i9]) * mult)
            rec["F"].append((b[i9] - b[i4]) * mult)
            dates["R"].append(df.index[i]); dates["F"].append(df.index[i])
        for leg in ("R", "F"):
            g = np.array(rec[leg])
            d = dict(n=len(g), gross_mean=float(g.mean()), gross_median=float(np.median(g)),
                     gross_sd=float(g.std()), hit_rate=float(np.mean(g > 0)))
            rng = np.random.default_rng(seed)
            for lvl in ("prof", "retail"):
                net = g - costs[lvl][inst]
                bs = [net[rng.integers(0, len(net), len(net))].mean() for _ in range(4000)]
                lo, hi = np.percentile(bs, [2.5, 97.5])
                d[lvl] = dict(cost=costs[lvl][inst], net_mean=float(net.mean()),
                              net_median=float(np.median(net)),
                              ci95=[float(lo), float(hi)],
                              net_hit_rate=float(np.mean(net > 0)),
                              t_stat=float(net.mean() / (net.std() / np.sqrt(len(net)))))
            out.setdefault(inst, {})[leg] = d
            allpnl[leg].append((inst, np.array(rec[leg]), np.array(dates[leg])))
    # equal-risk portfolio: 1 contract of each instrument each month, net of prof costs
    port = {}
    for leg in ("R", "F"):
        idx = {}
        for inst, g, d in allpnl[leg]:
            for k, v in zip(d, g):
                idx.setdefault(pd.Timestamp(k).to_period("M"), {})[inst] = v - costs["prof"][inst]
        months = sorted(idx)
        tot = np.array([sum(idx[m].values()) for m in months])
        rng = np.random.default_rng(seed + 1)
        bs = [tot[rng.integers(0, len(tot), len(tot))].mean() for _ in range(4000)]
        port[leg] = dict(n_months=len(months), mean_per_month=float(tot.mean()),
                         median=float(np.median(tot)), sd=float(tot.std()),
                         hit_rate=float(np.mean(tot > 0)),
                         ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                         total=float(tot.sum()),
                         ann_sharpe=float(tot.mean() / tot.std() * np.sqrt(12)))
    out["portfolio_prof_costs"] = port

    # --- portfolio at retail costs, and era / per-year breakdown (leg R and leg F) ---
    for lvl in ("prof", "retail"):
        for leg in ("R", "F"):
            idx = {}
            for inst, g, d in allpnl[leg]:
                for k, v in zip(d, g):
                    idx.setdefault(pd.Timestamp(k).to_period("M"), {})[inst] = \
                        v - costs[lvl][inst]
            months = sorted(idx)
            tot = np.array([sum(idx[m].values()) for m in months])
            yr = np.array([m.year for m in months])
            eras = {}
            for name, msk in (("all", np.ones(len(yr), bool)),
                              ("pre2006", yr < 2006),
                              ("2006-2013", (yr >= 2006) & (yr < 2014)),
                              ("2014-2024", yr >= 2014),
                              ("last10y_2014+", yr >= 2014),
                              ("last5y_2019+", yr >= 2019)):
                x = tot[msk]
                if len(x) < 12:
                    continue
                rng = np.random.default_rng(seed + 2)
                bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]
                eras[name] = dict(n_months=int(len(x)), mean=float(x.mean()),
                                  median=float(np.median(x)), sd=float(x.std()),
                                  hit=float(np.mean(x > 0)),
                                  ci95=[float(np.percentile(bs, 2.5)),
                                        float(np.percentile(bs, 97.5))],
                                  ann_sharpe=float(x.mean() / x.std() * np.sqrt(12)),
                                  total=float(x.sum()))
            by_year = {int(y): float(tot[yr == y].sum()) for y in np.unique(yr)}
            out.setdefault("portfolio_detail", {})[f"{lvl}_leg{leg}"] = dict(
                eras=eras, by_year=by_year,
                pos_years=int(sum(v > 0 for v in by_year.values())),
                n_years=len(by_year))

    with open(RES / "economics.json", "w") as f:
        json.dump(out, f, indent=1)
    return out


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate-null", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--phases", action="store_true")
    ap.add_argument("--economics", action="store_true")
    ap.add_argument("--variants", action="store_true")
    args = ap.parse_args()

    if args.validate_null:
        validate_null()
        return

    if args.run:
        gate = RES / "null_validation.json"
        if not gate.exists() or not json.load(open(gate)).get("all_passed"):
            raise SystemExit("Null gate missing/failed -- refusing to run the real test.")
        res = {}
        for key, kind in (("A1", anchors_A1), ("A2", anchors_A2)):
            out, _ = run_anchor(kind, key)
            res[key] = out
            print(f"[{key}] n={out['n_events_pooled']} (placebo n~{out['placebo_n_mean']:.0f})")
            print(f"   T1 S1={out['S1']:+.4f} vs placebo {out['placebo_S1_mean']:+.4f}"
                  f"+-{out['placebo_S1_sd']:.4f}  ({out['S1_sd_units']:+.2f} SD)  p={out['p_S1']:.4f}")
            print(f"   T2 S2={out['S2']:+.4f} vs placebo {out['placebo_S2_mean']:+.4f}"
                  f"+-{out['placebo_S2_sd']:.4f}  p={out['p_S2']:.4f}   mean zW={out['mean_zW']:+.4f}")
            print(f"   T3 S3={out['S3']:+.4f} p={out['p_S3']:.4f}")
            for i in INSTRUMENTS:
                d = out["by_instrument"][i]
                print(f"     {i}: n={d['n']:4d} S1={d['S1']:+.4f} p={d['p_S1']:.3f} | "
                      f"S2={d['S2']:+.4f} p={d['p_S2']:.3f} | zW={d['mean_zW']:+.4f}")
        with open(RES / "results.json", "w") as f:
            json.dump(res, f, indent=1)
        return

    if args.phases:
        pp = phase_profile()
        for r in pp["rows"]:
            mark = "  <== bdom5 (index roll)" if r["phase"] == 5 else ""
            print(f"  phase {r['phase']:2d}: n={r['n']:5d} S1={r['S1']:+.4f} "
                  f"S2={r['S2']:+.4f} zW={r['mean_zW']:+.4f}{mark}")
        print(f"rank of phase 5: S1 {pp['rank_S1_of_16']}/16 (p={pp['p_phase_S1']:.3f}), "
              f"S2 {pp['rank_S2_of_16']}/16 (p={pp['p_phase_S2']:.3f})")
        with open(RES / "phase_profile.json", "w") as f:
            json.dump(pp, f, indent=1)
        return

    if args.economics:
        e = economics()
        for inst in INSTRUMENTS:
            for leg in ("R", "F"):
                d = e[inst][leg]
                print(f"  {inst} leg{leg}: n={d['n']} gross mean ${d['gross_mean']:+.2f} "
                      f"median ${d['gross_median']:+.2f} hit {d['hit_rate']:.3f} | "
                      f"prof net ${d['prof']['net_mean']:+.2f} CI[{d['prof']['ci95'][0]:+.1f},"
                      f"{d['prof']['ci95'][1]:+.1f}] | retail net ${d['retail']['net_mean']:+.2f}")
        for leg in ("R", "F"):
            p = e["portfolio_prof_costs"][leg]
            print(f"  portfolio leg{leg}: {p['n_months']} months mean ${p['mean_per_month']:+.2f}/mo "
                  f"CI[{p['ci95'][0]:+.1f},{p['ci95'][1]:+.1f}] hit {p['hit_rate']:.3f} "
                  f"Sharpe {p['ann_sharpe']:.2f} total ${p['total']:+.0f}")
        for k, d in e["portfolio_detail"].items():
            print(f"  --- {k}: {d['pos_years']}/{d['n_years']} positive years")
            for era, v in d["eras"].items():
                print(f"      {era:14s} n={v['n_months']:3d} mean ${v['mean']:+8.1f}/mo "
                      f"CI[{v['ci95'][0]:+8.1f},{v['ci95'][1]:+8.1f}] hit {v['hit']:.3f} "
                      f"Sharpe {v['ann_sharpe']:+.2f} total ${v['total']:+.0f}")
        return

    if args.variants:
        variants = {
            "unwinsorized": dict(winsorize=False),
            "unstandardized": dict(standardize=False),
            "p_shift_plus1": dict(p_shift=1),
            "p_shift_minus1": dict(p_shift=-1),
        }
        vres = {}
        for name, kw in variants.items():
            out, _ = run_anchor(anchors_A1, "A1", R=1000, **kw)
            vres[name] = {k: out[k] for k in ("S1", "p_S1", "S2", "p_S2",
                                              "n_events_pooled", "mean_zW")}
            print(f"[variant {name}] S1={out['S1']:+.4f} p={out['p_S1']:.4f} "
                  f"S2={out['S2']:+.4f} p={out['p_S2']:.4f}")
        for split in ("2010-01-01", "2016-01-01"):
            out, _ = run_anchor(anchors_A1, "A1", R=1000, era_split=split)
            vres[f"era_split_{split}"] = dict(S3=out["S3"], p_S3=out["p_S3"])
            print(f"[era split {split}] S3={out['S3']:+.4f} p={out['p_S3']:.4f}")
        with open(RES / "variants.json", "w") as f:
            json.dump(vres, f, indent=1)
        return


if __name__ == "__main__":
    main()

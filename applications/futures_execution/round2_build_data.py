"""Round 2 data build: genuine per-contract NYMEX settlement series from EIA.

Source: U.S. Energy Information Administration republishes NYMEX (CME Group) official
DAILY SETTLEMENT prices for the nearest-to-expiry contract ("Contract 1"), the
second-nearest ("Contract 2"), etc., as separate series. At any date t, Contract 1 and
Contract 2 are two DIFFERENT, simultaneously-trading contracts -- so (C2 - C1) is a
genuine calendar spread of two real contracts, not a spliced continuous series.
The identity of C1 changes only on the trading day AFTER the front contract's last
trading day; those handover dates are computed from the exchange rule and excluded.

Downloads (no API key, no registration):
  WTI crude (CL): https://www.eia.gov/dnav/pet/hist_xls/RCLC{1,2,3}d.xls
  NY Harbor ULSD / No.2 heating oil (HO):
      https://www.eia.gov/dnav/pet/hist_xls/EER_EPD2F_PE{1,2}_Y35NY_DPGd.xls
  RBOB gasoline (RB):
      https://www.eia.gov/dnav/pet/hist_xls/EER_EPMRR_PE{1,2}_Y35NY_DPGd.xls
  Henry Hub natural gas (NG): https://www.eia.gov/dnav/ng/hist_xls/RNGC{1,2}d.xls

Usage: python round2_build_data.py --raw <dir with the .xls files>
Writes data/futures/eia_nymex/{CL,HO,RB,NG}.csv and qc_report.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import xlrd

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "data" / "futures" / "eia_nymex"

FILES = {
    "CL": {"c1": "RCLC1d.xls", "c2": "RCLC2d.xls", "c3": "RCLC3d.xls"},
    "HO": {"c1": "HO1d.xls", "c2": "HO2d.xls"},
    "RB": {"c1": "RB1d.xls", "c2": "RB2d.xls"},
    "NG": {"c1": "RNGC1d.xls", "c2": "RNGC2d.xls"},
}

# Exchange last-trading-day (LTD) rules, CME Group rulebook:
#  CL  : 3 business days prior to the 25th calendar day of the month preceding the
#        delivery month; if the 25th is not a business day, 3 business days prior to
#        the last business day before the 25th.
#  NG  : 3 business days prior to the 1st calendar day of the delivery month.
#  HO/RB: last business day of the month preceding the delivery month.
LTD_RULE = {"CL": "cl", "NG": "ng", "HO": "eom", "RB": "eom"}


def load_series(path):
    bk = xlrd.open_workbook(str(path))
    sh = bk.sheet_by_index(1)
    dates, vals = [], []
    for r in range(3, sh.nrows):
        d = sh.cell_value(r, 0)
        v = sh.cell_value(r, 1)
        if d == "" or v == "":
            continue
        dates.append(xlrd.xldate_as_datetime(d, bk.datemode))
        vals.append(float(v))
    s = pd.Series(vals, index=pd.DatetimeIndex(dates)).sort_index()
    return s[~s.index.duplicated(keep="last")]


def ltd_indices(inst, idx):
    """Last-trading-day positions of the front contract, on this instrument's own
    trading calendar `idx` (a DatetimeIndex). Returns sorted list of integer positions."""
    rule = LTD_RULE[inst]
    out = []
    years = range(idx[0].year, idx[-1].year + 1)
    for y in years:
        for m in range(1, 13):
            if rule == "eom":
                # last trading day of month m
                nxt = pd.Timestamp(y + (m == 12), (m % 12) + 1, 1)
                j = idx.searchsorted(nxt, side="left") - 1
                if j < 0 or idx[j].month != m or idx[j].year != y:
                    continue
                out.append(j)
            elif rule == "cl":
                # last trading day <= the 25th of month m, then back 3 trading days
                ref = pd.Timestamp(y, m, 25)
                if ref > idx[-1]:
                    continue  # series truncated before the reference date
                j = idx.searchsorted(ref, side="right") - 1
                if j < 3 or idx[j].month != m or idx[j].year != y:
                    continue
                out.append(j - 3)
            elif rule == "ng":
                # 3 trading days before the 1st calendar day of the delivery month (m+1)
                nxt = pd.Timestamp(y + (m == 12), (m % 12) + 1, 1)
                j = idx.searchsorted(nxt, side="left")  # first trading day >= 1st of m+1
                if j < 3 or j >= len(idx):
                    continue
                e = j - 3
                if idx[e].month != m or idx[e].year != y:
                    continue
                out.append(e)
    return sorted(set(out))


def validate_ltd(c1, c2, idx, ltd):
    """Decisive check that `ltd` really are handover days: on the day AFTER a true LTD
    the C1 series jumps by (approximately) the calendar spread, because it now quotes
    the OLD C2 contract. Regress gap = C1[e+1]-C1[e] on spread = C2[e]-C1[e].
    True handovers  -> slope ~ 1, high R^2.
    Random non-LTD days -> slope ~ 0, no explanatory power."""
    def fit(pos):
        pos = np.array([p for p in pos if 0 <= p < len(idx) - 1])
        s = (c2[pos] - c1[pos])
        g = (c1[pos + 1] - c1[pos])
        ok = np.isfinite(s) & np.isfinite(g)
        s, g = s[ok], g[ok]
        A = np.vstack([np.ones_like(s), s]).T
        coef, *_ = np.linalg.lstsq(A, g, rcond=None)
        pred = A @ coef
        ss_res = float(np.sum((g - pred) ** 2))
        ss_tot = float(np.sum((g - g.mean()) ** 2))
        return dict(n=int(len(s)), intercept=float(coef[0]), slope=float(coef[1]),
                    r2=float(1 - ss_res / ss_tot) if ss_tot > 0 else None,
                    med_abs_gap_minus_spread=float(np.median(np.abs(g - s))),
                    med_abs_spread=float(np.median(np.abs(s))))
    rng = np.random.default_rng(0)
    ltdset = set(ltd)
    pool = [i for i in range(5, len(idx) - 5) if i not in ltdset
            and (i - 1) not in ltdset and (i + 1) not in ltdset]
    ctrl = rng.choice(pool, size=min(len(ltd) * 5, len(pool)), replace=False)
    return dict(at_computed_LTD=fit(ltd), at_control_days=fit(ctrl))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    args = ap.parse_args()
    raw = Path(args.raw)
    OUT.mkdir(parents=True, exist_ok=True)

    qc = {}
    for inst, fs in FILES.items():
        ser = {k: load_series(raw / v) for k, v in fs.items()}
        df = pd.DataFrame(ser).dropna(subset=["c1", "c2"])
        idx = df.index
        c1 = df["c1"].to_numpy()
        c2 = df["c2"].to_numpy()
        ltd = ltd_indices(inst, idx)
        ltd = [e for e in ltd if 0 <= e < len(idx) - 1]
        df["is_ltd"] = False
        df.iloc[[e for e in ltd], df.columns.get_loc("is_ltd")] = True
        # handover day = first trading day on which C1/C2 quote the NEXT pair of
        # contracts; the change b_t - b_{t-1} on that day is a splice, not a price move.
        df["is_handover"] = False
        df.iloc[[e + 1 for e in ltd if e + 1 < len(df)],
                df.columns.get_loc("is_handover")] = True
        df["spread"] = df["c2"] - df["c1"]
        # business-day-of-month index (1-based) on this instrument's trading calendar
        ym = idx.year * 100 + idx.month
        bdom = np.zeros(len(idx), int)
        cur, k = None, 0
        for i, v in enumerate(ym):
            if v != cur:
                cur, k = v, 0
            k += 1
            bdom[i] = k
        df["bdom"] = bdom
        df.index.name = "date"
        df.to_csv(OUT / f"{inst}.csv", float_format="%.6g")

        gaps = np.diff(idx.values).astype("timedelta64[D]").astype(int)
        qc[inst] = dict(
            n_rows=int(len(df)),
            first=str(idx[0].date()), last=str(idx[-1].date()),
            n_ltd_events=len(ltd),
            max_calendar_gap_days=int(gaps.max()),
            frac_gaps_gt_5d=float(np.mean(gaps > 5)),
            spread_mean=float(df["spread"].mean()),
            spread_sd=float(df["spread"].std()),
            dspread_rms=float(np.sqrt(np.nanmean(np.diff(df["spread"].to_numpy()) ** 2))),
            ltd_validation=validate_ltd(c1, c2, idx, np.array(ltd)),
        )
        print(f"{inst}: {len(df)} rows {idx[0].date()}..{idx[-1].date()}  "
              f"LTDs={len(ltd)}  spread mean {df['spread'].mean():+.3f} "
              f"sd {df['spread'].std():.3f}")
        v = qc[inst]["ltd_validation"]
        print(f"    LTD check: slope@LTD={v['at_computed_LTD']['slope']:.3f} "
              f"R2={v['at_computed_LTD']['r2']:.3f} | "
              f"slope@control={v['at_control_days']['slope']:.3f} "
              f"R2={v['at_control_days']['r2']:.3f}")

    # known-value spot checks (public, independently verifiable settlement prices)
    cl = pd.read_csv(OUT / "CL.csv", parse_dates=["date"]).set_index("date")
    checks = {
        "CL_c1_2020-04-20_expect_-37.63": float(cl.loc["2020-04-20", "c1"]),
        "CL_c2_2020-04-20_expect_20.43": float(cl.loc["2020-04-20", "c2"]),
        "CL_c1_2020-04-21_expect_10.01": float(cl.loc["2020-04-21", "c1"]),
        "CL_c1_2008-07-11_expect_145.08": float(cl.loc["2008-07-11", "c1"]),
        "CL_c1_2016-02-11_expect_26.21": float(cl.loc["2016-02-11", "c1"]),
    }
    qc["known_value_spot_checks"] = checks
    for k, v in checks.items():
        print(f"  spot-check {k}: got {v}")

    with open(OUT / "qc_report.json", "w") as f:
        json.dump(qc, f, indent=1)


if __name__ == "__main__":
    main()

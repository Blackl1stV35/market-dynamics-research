"""
Problem 23, Experiment 9 -- READ-ONLY re-check of the note's statement about the real crypto
order-flow data that exists in this environment (second-referee round, 2026-09-25).

Reads (never writes) D:\\market-dynamics-research\\data\\crypto_bookdepth\\*.npz and
D:\\market-dynamics-research\\data\\crypto_lowcap\\*.npz.  Only numeric arrays are loaded
(allow_pickle=False); the object array 'missing_days' is NOT unpickled -- missing calendar days
are recomputed from the timestamps instead.

Applies this project's real-data hygiene checks to what the note describes:
  * calendar/timestamp continuity and duplicates,
  * filler bars (a bar with volume == 0 or trade count <= 1, or an exactly-zero return on a flat
    bar, counts as filler in this project), by year,
  * taker_buy <= volume, negatives, NaNs,
  * bookdepth column ranges (are bid1/ask1/bid2/ask2 prices?), cadence, missing days,
  * bookticker: quote-series length vs ofi-series length, n_events,
  * crypto_lowcap: which symbols, rows, columns.
No analysis of returns or order flow is done; this is a data inventory only.

Run: python p23_exp9_crypto_data_hygiene_check.py    (well under a minute, < 250 MB)
Output: results/p23_exp9_crypto_data_hygiene_check.json
"""
import datetime as dt
import glob
import json
import os

import numpy as np

DATA = r"D:\market-dynamics-research\data"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)


def utc(ms):
    return dt.datetime.fromtimestamp(int(ms) / 1000.0, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def year_of(ms):
    return ms.astype("datetime64[ms]").astype("datetime64[Y]").astype(int) + 1970


def longest_run(mask):
    if not mask.any():
        return 0
    edges = np.diff(np.r_[0, mask.astype(np.int8), 0])
    starts, ends = np.where(edges == 1)[0], np.where(edges == -1)[0]
    return int((ends - starts).max())


def perp_1m(path, full):
    z = np.load(path, allow_pickle=False)
    t = z["open_ms"]
    n = len(t)
    d = np.diff(t)
    sp_vals, sp_cnt = np.unique(d, return_counts=True)
    rec = {"file": os.path.basename(path), "arrays": list(z.files), "rows": int(n),
           "first_utc": utc(t[0]), "last_utc": utc(t[-1]),
           "diff_values_ms_and_counts": {str(int(k)): int(c) for k, c in zip(sp_vals[:5], sp_cnt[:5])},
           "n_distinct_diff_values": int(len(sp_vals)),
           "duplicate_timestamps": int(n - len(np.unique(t))),
           "strictly_increasing": bool(np.all(d > 0))}
    vol = z["volume"]
    tb = z["taker_buy"]
    rec.update({"taker_buy_gt_volume_rows": int((tb > vol).sum()), "negative_volume_rows": int((vol < 0).sum()),
                "negative_taker_buy_rows": int((tb < 0).sum()),
                "nan_rows_volume_takerbuy": int(np.isnan(vol).sum() + np.isnan(tb).sum())})
    yr = year_of(t)
    vol0 = vol == 0
    rec["volume_eq_0_rows"] = int(vol0.sum())
    rec["volume_eq_0_by_year"] = {int(y): int(vol0[yr == y].sum()) for y in np.unique(yr)}
    rec["rows_by_year"] = {int(y): int((yr == y).sum()) for y in np.unique(yr)}
    if full:
        cnt = z["count"]
        o, h, l, c = z["open"], z["high"], z["low"], z["close"]
        cle1 = cnt <= 1
        flat = (o == h) & (h == l) & (l == c)
        ret0 = np.r_[False, c[1:] == c[:-1]]
        rec["count_le_1_rows"] = int(cle1.sum())
        rec["count_le_1_by_year"] = {int(y): int(cle1[yr == y].sum()) for y in np.unique(yr)}
        rec["count_eq_0_rows"] = int((cnt == 0).sum())
        rec["filler_overlap"] = {
            "volume0_and_count_le1": int((vol0 & cle1).sum()),
            "count_le1_but_volume_gt0": int((cle1 & ~vol0).sum()),
            "volume0_and_flat_bar": int((vol0 & flat).sum()),
            "volume0_and_zero_close_to_close_return": int((vol0 & ret0).sum()),
            "flat_bars_with_volume_gt0": int((flat & ~vol0).sum()),
        }
        rec["longest_consecutive_run_of_volume0_minutes"] = longest_run(vol0)
        days = (t // 86_400_000)
        ud, uc = np.unique(days[vol0], return_counts=True)
        top = np.argsort(-uc)[:5]
        rec["volume0_rows_days_affected"] = int(len(ud))
        rec["volume0_top_days_utc(count)"] = {utc(ud[i] * 86_400_000)[:10]: int(uc[i]) for i in top}
        rec["share_of_all_rows_volume0"] = float(vol0.sum() / n)
        rec["share_of_2023_rows_volume0"] = float(vol0[yr == 2023].sum() / max(1, (yr == 2023).sum()))
    return rec


def bookdepth(path):
    z = np.load(path, allow_pickle=False)
    ts = z["ts_ms"]
    n = len(ts)
    d = np.diff(ts)
    days = np.unique(ts // 86_400_000)
    full = np.arange(days.min(), days.max() + 1)
    missing = np.setdiff1d(full, days)
    rec = {"file": os.path.basename(path), "arrays": list(z.files), "rows": int(n),
           "first_utc": utc(ts[0]), "last_utc": utc(ts[-1]),
           "median_cadence_ms": float(np.median(d)), "strictly_increasing": bool(np.all(d > 0)),
           "duplicate_timestamps": int(n - len(np.unique(ts))),
           "distinct_utc_days_present": int(len(days)), "n_days_array": int(z["n_days"]),
           "calendar_days_missing_between_first_and_last(recomputed)": [utc(m * 86_400_000)[:10] for m in missing],
           "column_quantiles(min,1%,50%,99%,max)": {}}
    del ts, d
    for col in ("bid1", "ask1", "bid2", "ask2", "bid1_qty", "ask1_qty"):
        a = z[col]
        rec["column_quantiles(min,1%,50%,99%,max)"][col] = np.quantile(a, [0, .01, .5, .99, 1]).tolist()
        rec.setdefault("nonpositive_rows", {})[col] = int((a <= 0).sum())
        del a
    return rec


def bookticker(path):
    z = np.load(path, allow_pickle=False)
    sec, osec = z["sec"], z["ofi_sec"]
    return {"file": os.path.basename(path), "arrays": list(z.files), "quote_series_len": int(len(sec)),
            "ofi_series_len": int(len(osec)), "n_events": int(z["n_events"]),
            "first_sec_utc": utc(sec[0] * 1000 if sec[0] < 10**11 else sec[0]),
            "last_sec_utc": utc(sec[-1] * 1000 if sec[-1] < 10**11 else sec[-1]),
            "sec_min_max_raw": [int(sec.min()), int(sec.max())],
            "ofi_sec_is_subset_of_sec": bool(np.isin(osec, sec).all()),
            "quote_secs_without_ofi_entry": int(len(sec) - np.isin(sec, osec).sum())}


def main():
    out = {"perp_1m": {}, "bookdepth": {}, "bookticker": {}, "lowcap": {}}
    for sym in ("BTCUSDT", "ETHUSDT"):
        out["perp_1m"][sym] = perp_1m(os.path.join(DATA, "crypto_bookdepth", f"{sym}_perp_1m.npz"), True)
        print(sym, "perp done", flush=True)
        out["bookdepth"][sym] = bookdepth(os.path.join(DATA, "crypto_bookdepth", f"{sym}_bookdepth.npz"))
        print(sym, "bookdepth done", flush=True)
        for f in sorted(glob.glob(os.path.join(DATA, "crypto_bookdepth", f"{sym}_bookticker_*.npz"))):
            out["bookticker"][os.path.basename(f)] = bookticker(f)
    for f in sorted(glob.glob(os.path.join(DATA, "crypto_lowcap", "*_1m.npz"))):
        out["lowcap"][os.path.basename(f)] = perp_1m(f, False)
    out["lowcap_symbols"] = sorted(os.path.basename(f).replace("_1m.npz", "") for f in
                                   glob.glob(os.path.join(DATA, "crypto_lowcap", "*_1m.npz")))
    with open(os.path.join(OUT_DIR, "p23_exp9_crypto_data_hygiene_check.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=1)[:12000])


if __name__ == "__main__":
    main()

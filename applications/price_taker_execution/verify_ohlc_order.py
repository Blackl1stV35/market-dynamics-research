r"""
Verify the field order of Dukascopy `*_candles_*.bi5` records, and check the
xauusd_system bar files against it.

`d:\xauusd_system\download_dukascopy.py:39` declares

    RECORD_FMT = ">IIIIIf"    # big-endian: ms, open, high, low, close, vol_float

and writes CSV columns `open,high,low,close` in that order. This script tests that
claim two ways:

  (A) INTERNAL CONSISTENCY of the committed bar files. For any genuine OHLC bar,
      low <= close <= high must hold. Count violations under the declared mapping
      and under the alternative mapping (open, close, low, high).

  (B) DIRECT DECODE of a freshly fetched .bi5 for the same minutes, comparing raw
      field-by-field against the CSV columns.

Run:  python verify_ohlc_order.py
"""
import csv
import json
import lzma
import struct
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np

SRC = Path("d:/xauusd_system")
FILES = {"XAUUSD": "bars_2020_2026.csv",
         "USDJPY": "bars_USDJPY_full.csv",
         "GBPJPY": "bars_GBPJPY_full.csv"}
OUT = Path(__file__).with_name("ohlc_order_verification.json")


def part_a():
    res = {}
    for sym, fn in FILES.items():
        import pandas as pd
        df = pd.read_csv(SRC / fn, usecols=["open", "high", "low", "close"], dtype=np.float32)
        o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
        declared = {  # columns mean what the header says: o,h,l,c
            "close_gt_high": float((c > h).mean()),
            "close_lt_low": float((c < l).mean()),
            "open_gt_high": float((o > h).mean()),
            "open_lt_low": float((o < l).mean()),
            "high_lt_low": float((h < l).mean()),
        }
        # alternative: the CSV's 4 columns are really (open, close, low, high)
        O, C, L, H = o, h, l, c
        alt = {
            "close_gt_high": float((C > H).mean()),
            "close_lt_low": float((C < L).mean()),
            "open_gt_high": float((O > H).mean()),
            "open_lt_low": float((O < L).mean()),
            "high_lt_low": float((H < L).mean()),
        }
        res[sym] = {"n_bars": int(len(df)),
                    "violations_declared_OHLC": declared,
                    "violations_alt_OCLH": alt}
        del df
    return res


def part_b(sym="USDJPY", d=None, n_show=5):
    """Direct field-by-field decode vs the CSV, using a locally cached M1 day
    (data/price_taker/m1_sample/raw/{SYM}_BID_{date}.npy, columns key,f1,f2,f3,f4)
    so the check is reproducible offline."""
    cache = Path(__file__).resolve().parents[2] / "data" / "price_taker" / "m1_sample" / "raw"
    files = sorted(cache.glob(f"{sym}_BID_*.npy"))
    if not files:
        raise FileNotFoundError(f"no cached M1 day for {sym}")
    f0 = files[len(files) // 2] if d is None else cache / f"{sym}_BID_{d.isoformat()}.npy"
    d = date.fromisoformat(f0.stem.split("_")[-1])
    arr = np.load(f0)
    recs = {}
    for key, f1, f2, f3, f4 in arr:
        m = int(key) % 1440
        recs[f"{d.year}.{d.month:02d}.{d.day:02d} {m//60:02d}:{m%60:02d}"] = (
            int(f1), int(f2), int(f3), int(f4))
    rows = []
    with open(SRC / FILES[sym]) as f:
        for row in csv.DictReader(f):
            if row["datetime"] in recs:
                rows.append(row)
            elif rows:
                break
    match = {"csv_high_eq_raw_f2": 0, "csv_close_eq_raw_f4": 0,
             "csv_high_eq_raw_f4": 0, "csv_close_eq_raw_f2": 0,
             "csv_low_eq_raw_f3": 0, "csv_open_eq_raw_f1": 0, "n": 0}
    samples = []
    for row in rows:
        f1, f2, f3, f4 = recs[row["datetime"]]
        p = [round(x / 1000.0, 2) for x in (f1, f2, f3, f4)]
        match["n"] += 1
        match["csv_open_eq_raw_f1"] += float(row["open"]) == p[0]
        match["csv_high_eq_raw_f2"] += float(row["high"]) == p[1]
        match["csv_close_eq_raw_f4"] += float(row["close"]) == p[3]
        match["csv_high_eq_raw_f4"] += float(row["high"]) == p[3]
        match["csv_close_eq_raw_f2"] += float(row["close"]) == p[1]
        match["csv_low_eq_raw_f3"] += float(row["low"]) == p[2]
        if len(samples) < n_show:
            samples.append({"dt": row["datetime"], "raw_f1_f2_f3_f4": p,
                            "csv_o_h_l_c": [float(row[k]) for k in ("open", "high", "low", "close")]})
    for k in list(match):
        if k != "n":
            match[k] = round(match[k] / max(match["n"], 1), 6)
    return {"symbol": sym, "day": d.isoformat(), "match_rates": match, "samples": samples}


if __name__ == "__main__":
    out = {"part_a_internal_consistency": part_a()}
    try:
        out["part_b_direct_decode"] = part_b()
    except Exception as e:                                   # noqa: BLE001
        out["part_b_direct_decode"] = {"error": f"{type(e).__name__}: {e}"}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))

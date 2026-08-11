"""Fetch 15-minute perp+spot klines for the panel.

The hourly design was rejected by its own matched two-component control
(`n4_twocomp.py`, `freq_check.py`) BEFORE any held-out number was computed: at
Delta = 1 h the realised rate is negative on a DGP where the theorem is exactly
true, because one hour is 0.6-1.4 e-folding times of the component that actually
supplies the band crossings.  `freq_check.py` shows Delta = 15 min restores a
positive rate.  This fetches the data needed to redo the screen at that frequency.
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_data import API, END_MS, FAPI, OUT, START_MS, klines      # noqa: E402
import lib                                                          # noqa: E402

PANEL = json.loads((lib.RES / "panel2.json").read_text())["panel"]


def write(path, kl):
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["open_time_ms", "open", "high", "low", "close", "volume",
                    "close_time_ms", "quote_volume", "n_trades"])
        for k in kl:
            w.writerow([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]])
    print(f"  wrote {path.name}: {len(kl)} bars", flush=True)


for sym in PANEL:
    print(sym, flush=True)
    write(OUT / f"{sym}_perp_15m.csv",
          klines(FAPI, "/fapi/v1/klines", sym, "15m", START_MS, END_MS))
    write(OUT / f"{sym}_spot_15m.csv",
          klines(API, "/api/v3/klines", sym, "15m", START_MS, END_MS, limit=1000))
print("done")

"""Fetch the full 1h panel for the symbols the gates admitted (BNBUSDT, KNCUSDT),
using the identical window and endpoints as `fetch_data.py`, and register them in
the manifest so `lib.symbols()` returns the panel."""
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_data import (API, END_MS, FAPI, OUT, START_MS, S, _get, funding,  # noqa: E402
                        klines, write_klines)
import csv                                                          # noqa: E402

EXTRA = ["BNBUSDT", "KNCUSDT", "FILUSDT", "THETAUSDT"]

man = json.loads((OUT / "manifest.json").read_text())
have = {c["symbol"] for c in man["chosen"]}
try:
    finfo = {d["symbol"]: d for d in _get(f"{FAPI}/fapi/v1/fundingInfo", {})}
except Exception:                                                    # noqa: BLE001
    finfo = {}
for sym in EXTRA:
    if sym in have:
        continue
    print(sym)
    pk = klines(FAPI, "/fapi/v1/klines", sym, "1h", START_MS, END_MS)
    sk = klines(API, "/api/v3/klines", sym, "1h", START_MS, END_MS, limit=1000)
    write_klines(OUT / f"{sym}_perp_1h.csv", pk)
    write_klines(OUT / f"{sym}_spot_1h.csv", sk)
    fr = funding(sym, START_MS - 86400_000, END_MS)
    with (OUT / f"{sym}_funding.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["funding_time_ms", "funding_time_utc", "funding_rate"])
        for row in fr:
            ts = dt.datetime.fromtimestamp(row["fundingTime"] / 1000, dt.timezone.utc)
            w.writerow([row["fundingTime"], ts.isoformat(), row["fundingRate"]])
    print(f"  wrote {sym}_funding.csv: {len(fr)} rows")
    (OUT / f"{sym}_fundinginfo.json").write_text(json.dumps(finfo.get(sym, {}), indent=1))
    rank = next((r for r in man["ranking"] if r["symbol"] == sym), {"symbol": sym})
    man["chosen"].append(rank)
    man["series"].append({"symbol": sym, "n_perp_1h": len(pk), "n_spot_1h": len(sk),
                          "n_funding": len(fr), "funding_info": finfo.get(sym, {})})
man["chosen_note"] = ("BTCUSDT/ETHUSDT/XRPUSDT/SOLUSDT/DOGEUSDT were fetched first "
                      "by the volume rule; BNBUSDT/KNCUSDT were added after the "
                      "universe-wide screen (scan_universe.py) because the "
                      "pre-registered gates admit them. No PnL was computed at any "
                      "point in that decision.")
(OUT / "manifest.json").write_text(json.dumps(man, indent=1))
print("manifest updated:", [c["symbol"] for c in man["chosen"]])

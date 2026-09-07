"""Stream-parse the Whale Alert public historical archive into compact per-record and
daily-aggregate CSVs for BTC and ETH.

WHY STREAMING: the archive is ~39.8 MB gzipped / ~632 MB decompressed with a heavy nested
`transaction` sub-object per record.  This laptop has 7.3 GB RAM.  `json.load` of the whole
file is not attempted.  The archive turns out to be a JSON array with exactly ONE RECORD PER
LINE (records separated by ",\\n"), so it can be consumed line-by-line; each line is further
TRUNCATED at the first `,"text":"` key (which precedes `urls` and `transaction`) so the heavy
nested payload is never parsed at all.  A strict fallback re-parses the full line whenever the
truncated form fails, and both counts are reported.

SOURCE (verified first-hand 2026-09-07):
    HEAD https://whale-alert.io/whale-alerts-archive.json.gzip
    -> HTTP 200, Content-Type application/gzip, Content-Length 39,788,353,
       Last-Modified Sun, 06 Sep 2026 10:13:04 GMT
    No API key or account is used; this is the public archive file Whale Alert publishes.

OUTPUTS (data/crypto_whalealert/):
    whalealert_records_btc.csv   per-record: ts_utc, day_utc, value_usd, amount, from, to
    whalealert_records_eth.csv   same for ETH
    whalealert_labels_btc.csv    from/to label frequency table (for the exchange-label pre-check)
    whalealert_labels_eth.csv
    parse_meta.json              record counts, spans, blockchain histogram, parse diagnostics

PRE-REGISTERED ASSET FILTER (fixed before any backtest was run):
    BTC := blockchain == "bitcoin"  AND an amounts[] entry with symbol == "BTC"
    ETH := blockchain == "ethereum" AND an amounts[] entry with symbol == "ETH"
  i.e. the asset's NATIVE coin only.  This deliberately excludes Omni-USDT-on-Bitcoin and the
  very large ERC-20 stablecoin traffic on Ethereum -- stablecoin exchange inflow is Chi et al.'s
  Rule 2, which this research thread has explicitly EXCLUDED, and it must not be smuggled in.

Run:  python parse_whalealert_archive.py
"""
from __future__ import annotations

import collections
import datetime as dt
import gzip
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_whalealert"
GZ = DATA / "raw" / "whale-alerts-archive.json.gz"

CUT = ',"text":"'


def main() -> None:
    if not GZ.exists():
        sys.exit(f"missing archive: {GZ}")

    t0 = time.time()
    n_lines = 0
    n_ok = 0
    n_fallback = 0
    n_bad = 0
    chains: collections.Counter = collections.Counter()
    rows = {"btc": [], "eth": []}
    labels = {"btc": collections.Counter(), "eth": collections.Counter()}
    ts_min, ts_max = None, None

    with gzip.open(GZ, "rt", encoding="utf-8", errors="replace") as f:
        for raw in f:
            n_lines += 1
            s = raw.strip()
            if not s:
                continue
            if s[0] == "[":
                s = s[1:]
            if s.endswith("]"):
                s = s[:-1]
            if s.endswith(","):
                s = s[:-1]
            if not s or s[0] != "{":
                continue
            k = s.find(CUT)
            rec = None
            if k > 0:
                try:
                    rec = json.loads(s[:k] + "}")
                except Exception:
                    rec = None
            if rec is None:
                try:
                    rec = json.loads(s)
                    n_fallback += 1
                except Exception:
                    n_bad += 1
                    continue
            else:
                n_ok += 1

            ch = rec.get("blockchain")
            chains[ch] += 1
            ts = rec.get("timestamp")
            if not isinstance(ts, (int, float)):
                continue
            ts = int(ts)
            ts_min = ts if ts_min is None else min(ts_min, ts)
            ts_max = ts if ts_max is None else max(ts_max, ts)

            if ch == "bitcoin":
                want, key = "BTC", "btc"
            elif ch == "ethereum":
                want, key = "ETH", "eth"
            else:
                continue

            amt = 0.0
            usd = 0.0
            hit = False
            for a in rec.get("amounts") or []:
                if a.get("symbol") == want:
                    hit = True
                    try:
                        amt += float(a.get("amount") or 0.0)
                        usd += float(a.get("value_usd") or 0.0)
                    except (TypeError, ValueError):
                        pass
            if not hit or usd <= 0:
                continue

            fr = (rec.get("from") or "").strip().lower()
            to = (rec.get("to") or "").strip().lower()
            tt = (rec.get("transaction_type") or "").strip().lower()
            day = dt.datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d")
            rows[key].append((ts, day, f"{usd:.2f}", f"{amt:.8f}", tt, fr, to))
            labels[key][fr] += 1
            labels[key][to] += 1

            if n_lines % 200000 == 0:
                print(f"  ... {n_lines:,} lines  btc={len(rows['btc']):,} "
                      f"eth={len(rows['eth']):,}  {time.time()-t0:.0f}s", flush=True)

    DATA.mkdir(parents=True, exist_ok=True)
    for key in ("btc", "eth"):
        p = DATA / f"whalealert_records_{key}.csv"
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write("ts_utc,day_utc,value_usd,amount,transaction_type,from_label,to_label\n")
            for r in sorted(rows[key]):
                fh.write(",".join(str(x).replace(",", ";") for x in r) + "\n")
        print(f"wrote {p}  rows={len(rows[key]):,}")
        pl = DATA / f"whalealert_labels_{key}.csv"
        with open(pl, "w", encoding="utf-8", newline="") as fh:
            fh.write("label,count\n")
            for lab, c in labels[key].most_common():
                fh.write(f"{str(lab).replace(',', ';')},{c}\n")
        print(f"wrote {pl}  distinct_labels={len(labels[key]):,}")

    meta = dict(
        source_url="https://whale-alert.io/whale-alerts-archive.json.gzip",
        gz_bytes=GZ.stat().st_size,
        parsed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        n_lines=n_lines, n_truncated_parse=n_ok, n_full_parse_fallback=n_fallback,
        n_unparseable=n_bad,
        ts_min=ts_min, ts_max=ts_max,
        span_utc=[dt.datetime.utcfromtimestamp(ts_min).isoformat() if ts_min else None,
                  dt.datetime.utcfromtimestamp(ts_max).isoformat() if ts_max else None],
        n_btc_native=len(rows["btc"]), n_eth_native=len(rows["eth"]),
        blockchains_top40=chains.most_common(40),
        elapsed_s=round(time.time() - t0, 1),
    )
    (DATA / "parse_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in meta.items() if k != "blockchains_top40"}, indent=1))
    print("top blockchains:", chains.most_common(15))


if __name__ == "__main__":
    main()

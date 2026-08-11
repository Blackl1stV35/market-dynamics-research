"""
Fetch free daily US-equity bars for the problem-7 round-4 (structurally pinned beta) test.

UNIVERSE RULE -- FROZEN BEFORE THE FIRST FETCH.
==============================================
Round 3 (applications/problem7_statarb_realpair_results.md, section 9.3) prescribed the
next instrument class in its own words:

    "an instrument whose beta_0 is structurally pinned (dual listings, ETF vs
     sub-basket) yet still estimated"

The rule implemented here, fixed before any price series was downloaded:

    A candidate is an unordered pair {A, B} of US-exchange-listed equity securities
    such that
      (R1) A and B are two share classes of ONE issuer, or the two legs of one
           dual-listed-company (DLC) structure;
      (R2) both are quoted in USD on NYSE / NYSE American / NASDAQ and trade in the
           same regular session (09:30-16:00 ET), so the two closes are simultaneous;
      (R3) their per-share cash-flow entitlements stand in a CONTRACTUALLY FIXED
           proportion (equal dividends, a fixed dividend multiple, a fixed
           equalisation ratio, or a fixed conversion ratio).

(R3) is the structural pin.  Two perpetual claims on the same issuer whose per-share
cash flows are in a fixed proportion r have log prices that differ by ln r plus a
bounded quantity, so the log-price cointegrating vector is EXACTLY (1, -1) -- i.e.
beta_0 = 1 with the proportion absorbed into the OU mean mu.  beta_0 cannot drift,
because r is a term of the charter or of the equalisation agreement.  It is still
ESTIMATED by the Engle-Granger trader, which is the non-negotiable design constraint
inherited from round 3.

(R2) is what closes test 1's defect class (traded series != modelled series): one
venue, one currency, one session, no expiry, no roll, no re-basing, no FX leg and no
non-synchronous close.

The enumeration below was written from a standing list of US dual-class / DLC tickers
BEFORE any download.  No pair has been added or removed after seeing any price data.
Pairs that turn out to have no usable history are reported as such, not replaced.

REJECTED IN ADVANCE, with reasons (so the class cannot be widened after the fact):
  * ADR vs home-exchange listing (RIO.L/RIO, TSM/2330.TW, BABA/9988.HK, ...): beta_0
    is pinned by the ADR conversion ratio, which is what round 3 asked for, but the
    two closes are NOT simultaneous (LSE 11:30 ET, TWSE/HKEX overnight) and an FX leg
    must be spliced in.  Both re-open exactly test 1's modelled-vs-traded wedge.
    Excluded on (R2).  This is a design choice, not a data-access finding.
  * ETF vs index future (SPY/ES, QQQ/NQ): the future rolls quarterly -- test 1's
    defect class verbatim.  Excluded on (R2).
  * ETF vs its own disclosed basket: the weights are contractual, so beta is NOT
    estimated at all; that is the reason rounds 1-2 could not test attempt 2.
  * Common vs preferred of one issuer (PBR/PBR-A, ...): the cash-flow proportion is
    NOT contractually fixed (preferred dividends are capped/prioritised, not a fixed
    multiple of the common's), so (R3) fails.  Excluded.

Sample: max available daily history through 2026-08-01, Yahoo Finance v8 chart API
(keyless public endpoint), interval 1d, regular-hours session only.  Stored per ticker
as .npz with epoch seconds, split-adjusted close/high/low/volume and the
dividend-adjusted close.  Raw data is gitignored; the manifest is committed.
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error

import numpy as np

# ---------------------------------------------------------------------------
# The frozen enumeration.  (tag, ticker_A, ticker_B, structural pin)
# ---------------------------------------------------------------------------
UNIVERSE = [
    ("GOOG_GOOGL", "GOOG", "GOOGL", "Alphabet C (non-voting) vs A (1 vote); identical dividend and liquidation rights"),
    ("FOX_FOXA", "FOX", "FOXA", "Fox Corp B (voting) vs A (non-voting); equal dividends"),
    ("NWS_NWSA", "NWS", "NWSA", "News Corp B (voting) vs A (non-voting); equal dividends"),
    ("BRKA_BRKB", "BRK-A", "BRK-B", "Berkshire A convertible 1:1500 into B; fixed conversion ratio"),
    ("CCL_CUK", "CCL", "CUK", "Carnival DLC: Carnival Corp vs Carnival plc ADS, 1:1 equalisation agreement"),
    ("HEI_HEIA", "HEI", "HEI-A", "HEICO common vs Class A (1/10 vote); equal per-share dividends"),
    ("LEN_LENB", "LEN", "LEN-B", "Lennar A vs B (10 votes); equal per-share dividends"),
    ("MOGA_MOGB", "MOG-A", "MOG-B", "Moog A vs B (voting); fixed dividend relation"),
    ("BFA_BFB", "BF-A", "BF-B", "Brown-Forman A (voting) vs B (non-voting); equal dividends"),
    ("GEF_GEFB", "GEF", "GEF-B", "Greif A vs B; charter-fixed 1.5:1 dividend proportion"),
    ("BIO_BIOB", "BIO", "BIO-B", "Bio-Rad A vs B (voting); equal dividends"),
    ("CENT_CENTA", "CENT", "CENT-A", "Central Garden & Pet common vs Class A (non-voting); equal dividends"),
    ("CWEN_CWENA", "CWEN", "CWEN-A", "Clearway Energy C vs A; equal dividends"),
    ("Z_ZG", "Z", "ZG", "Zillow A vs C; identical economics, no dividend"),
    ("RUSHA_RUSHB", "RUSHA", "RUSHB", "Rush Enterprises A vs B (voting); equal dividends"),
    ("CRDA_CRDB", "CRD-A", "CRD-B", "Crawford & Co A (non-voting) vs B (voting); charter dividend relation"),
    ("HVT_HVTA", "HVT", "HVT-A", "Haverty common vs Class A; charter-fixed dividend relation"),
    ("AGM_AGMA", "AGM", "AGM-A", "Farmer Mac C vs A; equal dividends"),
    ("STZ_STZB", "STZ", "STZ-B", "Constellation Brands A vs B (10 votes); charter dividend relation"),
    ("WSO_WSOB", "WSO", "WSO-B", "Watsco common vs Class B; equal dividends"),
    ("TAP_TAPA", "TAP", "TAP-A", "Molson Coors B vs A (voting); equal dividends"),
    ("LGFA_LGFB", "LGF-A", "LGF-B", "Lionsgate A (voting) vs B (non-voting); equal dividends"),
    ("UHAL_UHALB", "UHAL", "UHAL-B", "U-Haul Holding N/V vs voting; equal dividends"),
    ("PARAA_PARA", "PARAA", "PARA", "Paramount A (voting) vs B (non-voting); equal dividends"),
    ("SNFCA_SNFC", "SNFCA", "SNFCA", "placeholder-drop"),          # dropped: single class
    ("EQS_EQSA", "EQS", "EQS", "placeholder-drop"),                # dropped: single class
]
# The two placeholder rows above were in the standing list by mistake (single-class
# issuers).  They are left visible and skipped rather than silently deleted.
UNIVERSE = [u for u in UNIVERSE if u[3] != "placeholder-drop"]

END_TS = 1785542400          # 2026-08-01T00:00:00Z
START_TS = 0                 # ask for everything
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                   "data", "pinnedpair")
BASE = "https://query1.finance.yahoo.com/v8/finance/chart/"
UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
      "Accept": "application/json,text/plain,*/*"}


def fetch(ticker, tries=5):
    url = (f"{BASE}{urllib.parse.quote(ticker)}?period1={START_TS}&period2={END_TS}"
           f"&interval=1d&includeAdjustedClose=true&events=div%7Csplit")
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except Exception as e:                                   # noqa: BLE001
            last = e
            time.sleep(2.0 * (k + 1))
    raise RuntimeError(f"{ticker}: {last}")


def main():
    os.makedirs(OUT, exist_ok=True)
    tickers = sorted({t for _, a, b, _ in UNIVERSE for t in (a, b)})
    manifest = {}
    for t in tickers:
        path = os.path.join(OUT, t.replace("-", "_") + ".npz")
        if os.path.exists(path):
            d = np.load(path)
            manifest[t] = {"n": int(d["ts"].size), "cached": True}
            print(f"{t:8s} cached n={d['ts'].size}")
            continue
        try:
            d = fetch(t)
            res = d["chart"]["result"][0]
            ts = np.asarray(res["timestamp"], dtype=np.int64)
            q = res["indicators"]["quote"][0]
            close = np.asarray(q["close"], dtype=np.float64)
            high = np.asarray(q["high"], dtype=np.float64)
            low = np.asarray(q["low"], dtype=np.float64)
            vol = np.asarray(q["volume"], dtype=np.float64)
            adj = np.asarray(res["indicators"]["adjclose"][0]["adjclose"],
                             dtype=np.float64)
            np.savez_compressed(path, ts=ts, close=close, high=high, low=low,
                                volume=vol, adjclose=adj)
            manifest[t] = {"n": int(ts.size), "first": int(ts[0]), "last": int(ts[-1]),
                           "cached": False}
            print(f"{t:8s} OK   n={ts.size}  {ts[0]} .. {ts[-1]}")
        except Exception as e:                                   # noqa: BLE001
            manifest[t] = {"error": repr(e)}
            print(f"{t:8s} FAIL {e}")
        time.sleep(1.2)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results", "fetch_manifest.json"), "w") as f:
        json.dump({"universe": [list(u) for u in UNIVERSE], "tickers": manifest},
                  f, indent=1)
    print("wrote manifest")


if __name__ == "__main__":
    import urllib.parse
    main()

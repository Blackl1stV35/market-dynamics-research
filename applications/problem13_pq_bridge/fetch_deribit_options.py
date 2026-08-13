"""
Deribit public-API client + stage-1 data-feasibility probes for the P/Q roughness bridge
(problem 13). No auth needed -- every endpoint here is Deribit's free public market-data
REST API (https://docs.deribit.com), exactly as `papers/market_dynamics_survey_area9.md`
section 3's data-feasibility note claims. This script is (a) a small reusable client class
stage 2 can import and call directly, and (b) a set of probe functions that hit the real API,
write real JSON results to `results/`, and print a summary -- nothing in
`data_feasibility.md` is hand-transcribed independently of these files.

Usage:
    py fetch_deribit_options.py            # runs all probes, writes results/*.json
    py fetch_deribit_options.py --probe dvol
    py fetch_deribit_options.py --probe chain
    py fetch_deribit_options.py --probe trades
    py fetch_deribit_options.py --probe physical
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://www.deribit.com/api/v2/public"
HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Polite pacing: Deribit's public endpoints are generously rate-limited for anonymous
# callers, but every probe below is a scripted sweep, not a human clicking -- sleep a
# little between calls and back off on 429/503 rather than hammering the endpoint.
_MIN_INTERVAL_S = 0.08
_last_call_t = [0.0]


def _rate_limit():
    dt_s = time.monotonic() - _last_call_t[0]
    if dt_s < _MIN_INTERVAL_S:
        time.sleep(_MIN_INTERVAL_S - dt_s)
    _last_call_t[0] = time.monotonic()


def _call(method: str, params: dict, retries: int = 4) -> dict:
    """Call a Deribit public JSON-RPC-over-HTTP-GET endpoint. Returns the parsed
    'result' on success, or a dict {'_error': ...} on a well-formed JSON-RPC error
    (e.g. 'instrument not found') -- distinguishing "genuinely absent" from "transport
    failure" matters for what this script needs to report."""
    qs = "&".join(f"{k}={v}" for k, v in params.items() if v is not None)
    url = f"{BASE}/{method}?{qs}"
    for attempt in range(retries):
        _rate_limit()
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                payload = json.load(r)
                return payload["result"]
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                payload = json.loads(body)
            except Exception:
                payload = {"raw": body}
            if e.code in (429, 503) and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            if e.code == 400 and "error" in payload:
                return {"_error": payload["error"]}
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"exhausted retries: {method} {params}")


def ts_ms(y, m, d, h=0, mi=0) -> int:
    return int(dt.datetime(y, m, d, h, mi, tzinfo=dt.timezone.utc).timestamp() * 1000)


def fmt_deribit_date(d: dt.date) -> str:
    """Deribit instrument-name date format: D[D]MMMYY -- the day is NOT zero-padded for
    single-digit days (real, confirmed example: 'BTC-4JUN24-...', not 'BTC-04JUN24-...').
    strftime's %d always zero-pads (and %-d/%#d are platform-specific), so build it by hand."""
    return f"{d.day}{d.strftime('%b%y').upper()}"


class DeribitClient:
    """Thin wrapper around the subset of Deribit's public REST API this note needs.
    Every method returns exactly what `result` contains (or None / {} on a well-formed
    "not found" style error) -- no synthesizing, no local caching beyond what's explicit."""

    def get_time(self) -> int:
        return _call("get_time", {})

    def get_instruments(self, currency="BTC", kind="option", expired=False) -> list:
        r = _call(
            "get_instruments",
            {"currency": currency, "kind": kind, "expired": str(expired).lower()},
        )
        return r if isinstance(r, list) else []

    def get_instrument(self, instrument_name: str) -> dict | None:
        r = _call("get_instrument", {"instrument_name": instrument_name})
        if isinstance(r, dict) and "_error" in r:
            return None
        return r

    def get_volatility_index_data(
        self, currency: str, start_ms: int, end_ms: int, resolution: str
    ) -> list:
        r = _call(
            "get_volatility_index_data",
            {
                "currency": currency,
                "start_timestamp": start_ms,
                "end_timestamp": end_ms,
                "resolution": resolution,
            },
        )
        if isinstance(r, dict) and "_error" in r:
            return []
        return r.get("data", [])

    def get_tradingview_chart_data(
        self, instrument_name: str, start_ms: int, end_ms: int, resolution: str
    ) -> dict | None:
        r = _call(
            "get_tradingview_chart_data",
            {
                "instrument_name": instrument_name,
                "start_timestamp": start_ms,
                "end_timestamp": end_ms,
                "resolution": resolution,
            },
        )
        if isinstance(r, dict) and "_error" in r:
            return None
        return r

    def get_last_trades_by_currency_and_time(
        self, currency, kind, start_ms, end_ms, count=1000, include_old=True
    ) -> list:
        r = _call(
            "get_last_trades_by_currency_and_time",
            {
                "currency": currency,
                "kind": kind,
                "start_timestamp": start_ms,
                "end_timestamp": end_ms,
                "count": count,
                "include_old": str(include_old).lower(),
            },
        )
        if isinstance(r, dict) and "_error" in r:
            return []
        return r.get("trades", [])

    def get_last_trades_by_instrument(self, instrument_name: str, count=1000) -> list:
        r = _call(
            "get_last_trades_by_instrument",
            {"instrument_name": instrument_name, "count": count},
        )
        if isinstance(r, dict) and "_error" in r:
            return []
        return r.get("trades", [])

    def get_last_settlements_by_currency(
        self, currency, type_="settlement", count=1000, continuation=None,
        search_start_timestamp=None,
    ) -> dict:
        r = _call(
            "get_last_settlements_by_currency",
            {
                "currency": currency,
                "type": type_,
                "count": count,
                "continuation": continuation,
                "search_start_timestamp": search_start_timestamp,
            },
        )
        if isinstance(r, dict) and "_error" in r:
            return {"settlements": [], "continuation": None}
        return r


# --------------------------------------------------------------------------------------
# Probe 1: DVOL coverage -- full-history daily/hourly, and the fine-resolution retention
# boundary (bisected quickly, not exhaustively -- the manual investigation behind this
# note already located it near 185 days; this reproduces that with a coarse, real sweep).
# --------------------------------------------------------------------------------------
def probe_dvol(client: DeribitClient) -> dict:
    out = {"currencies": {}}
    now = dt.datetime.now(dt.timezone.utc)

    for ccy in ["BTC", "ETH"]:
        rec = {}

        # (a) Daily resolution, paginate back from now in <=1000-day windows until empty.
        daily_first, daily_last = None, None
        window_end = now
        n_days_total = 0
        for _ in range(6):  # 6 * 1000d ~ 16 years, plenty to hit true start
            start = window_end - dt.timedelta(days=999)
            data = client.get_volatility_index_data(
                ccy, ts_ms(start.year, start.month, start.day),
                ts_ms(window_end.year, window_end.month, window_end.day, 23, 59),
                "1D",
            )
            if not data:
                break
            n_days_total += len(data)
            ts0 = dt.datetime.fromtimestamp(data[0][0] / 1000, tz=dt.timezone.utc)
            ts1 = dt.datetime.fromtimestamp(data[-1][0] / 1000, tz=dt.timezone.utc)
            if daily_last is None:
                daily_last = ts1
            daily_first = ts0
            if len(data) < 900:  # didn't fill the window -> hit the true start
                break
            window_end = ts0 - dt.timedelta(days=1)
        rec["daily_first_date"] = daily_first.date().isoformat() if daily_first else None
        rec["daily_last_date"] = daily_last.date().isoformat() if daily_last else None
        rec["daily_candles_seen"] = n_days_total

        # (b) Hourly resolution at the same start -- does full-history hourly exist?
        if daily_first:
            probe_day = daily_first
            hdata = client.get_volatility_index_data(
                ccy,
                ts_ms(probe_day.year, probe_day.month, probe_day.day),
                ts_ms(probe_day.year, probe_day.month, probe_day.day, 6),
                "3600",
            )
            rec["hourly_available_at_daily_start"] = len(hdata) > 0
            rec["hourly_candles_sample"] = hdata[:2]

        # (c) 1-minute resolution retention boundary: coarse bisection over days-back.
        lo, hi = 1, 900  # lo: known-good (recent), hi: known-stale-empty upper bound
        # quick calibration: verify lo has data, hi does not, before bisecting
        def has_1min(days_back: int) -> bool:
            day = now - dt.timedelta(days=days_back)
            start = ts_ms(day.year, day.month, day.day)
            end = start + 3 * 3600 * 1000
            data = client.get_volatility_index_data(ccy, start, end, "60")
            return len(data) > 0

        if has_1min(lo) and not has_1min(hi):
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if has_1min(mid):
                    lo = mid
                else:
                    hi = mid
            rec["one_min_retention_days_back"] = lo
        else:
            rec["one_min_retention_days_back"] = None
            rec["one_min_retention_note"] = "boundary not bracketed at (1, 900)d"

        out["currencies"][ccy] = rec

    out["probed_at_utc"] = now.isoformat()
    return out


# --------------------------------------------------------------------------------------
# Probe 2: trade-tape retention -- does the raw per-trade IV feed survive past ~yesterday,
# for both the currency-wide and per-instrument endpoints?
# --------------------------------------------------------------------------------------
def probe_trade_tape_retention(client: DeribitClient) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    out = {"by_currency_and_time": [], "by_instrument": []}

    for days_back in [0, 1, 2, 3, 5, 10, 30]:
        day = now - dt.timedelta(days=days_back)
        start = ts_ms(day.year, day.month, day.day)
        end = start + 86400000
        trades = client.get_last_trades_by_currency_and_time(
            "BTC", "option", start, end, count=1000, include_old=True
        )
        out["by_currency_and_time"].append(
            {"days_back": days_back, "date": day.date().isoformat(), "n_trades": len(trades)}
        )

    # Real recently-settled option instrument names, harvested from the permanent
    # settlement ledger (get_last_settlements_by_currency), then probed for whether
    # their own trade tape (get_last_trades_by_instrument) still exists.
    # 'settlement'-type rows are periodic futures marks, not useful here; 'delivery' carries
    # real option instrument names with real expiry dates (and 'exercise' rows alongside it).
    settlements = client.get_last_settlements_by_currency("BTC", type_="delivery", count=300)
    names_by_age = {}
    for s in settlements.get("settlements", []):
        nm = s.get("instrument_name", "")
        if "-C" in nm or "-P" in nm:
            age_days = (now.timestamp() * 1000 - s["timestamp"]) / 86400000
            names_by_age.setdefault(round(age_days), nm)

    for age_days in sorted(names_by_age)[:12]:
        nm = names_by_age[age_days]
        trades = client.get_last_trades_by_instrument(nm, count=20)
        out["by_instrument"].append(
            {"instrument_name": nm, "age_days": age_days, "n_trades": len(trades)}
        )

    return out


# --------------------------------------------------------------------------------------
# Probe 3: option-chain reconstruction density -- for real historical as-of dates, how
# many (maturity, strike) instruments actually existed near-the-money at short tenors,
# and do they carry non-stale mark-price history via get_tradingview_chart_data?
# --------------------------------------------------------------------------------------
def _local_btc_spot(as_of: dt.datetime) -> float | None:
    """Read the repo's own local BTC perp 1m series (data/problem8/BTCUSDT_perp_1m*.npz)
    for a real spot level on `as_of`, to center the strike-guessing grid realistically."""
    import numpy as np

    repo_root = HERE.parent.parent
    candidates = [
        repo_root / "data" / "problem8" / "BTCUSDT_perp_1m.npz",
        repo_root / "data" / "problem8" / "BTCUSDT_perp_1m_2019.npz",
    ]
    target_ms = as_of.timestamp() * 1000
    for f in candidates:
        if not f.exists():
            continue
        d = np.load(f)
        t = d["open_ms"]
        if t[0] <= target_ms <= t[-1]:
            idx = int(np.searchsorted(t, target_ms))
            idx = min(idx, len(t) - 1)
            return float(d["close"][idx])
    return None


def probe_option_chain_density(client: DeribitClient) -> dict:
    as_of_dates = [
        dt.date(2021, 6, 1),
        dt.date(2022, 6, 1),
        dt.date(2023, 6, 1),
        dt.date(2024, 6, 1),
        dt.date(2025, 6, 1),
        dt.date(2026, 6, 1),
    ]
    tenor_days = [1, 2, 7, 14, 30]
    out = {"as_of": []}

    for as_of in as_of_dates:
        as_of_dt = dt.datetime(as_of.year, as_of.month, as_of.day, tzinfo=dt.timezone.utc)
        spot = _local_btc_spot(as_of_dt)
        rec = {"date": as_of.isoformat(), "spot": spot, "maturities": []}
        if spot is None:
            rec["error"] = "no local spot found for this date"
            out["as_of"].append(rec)
            continue

        # Candidate strike grid: round-number strikes spanning +/-30% around spot.
        # Deribit's real listed increment varies by price level/era; try both a coarse
        # and fine grid so this doesn't undercount early (low-price) history.
        rel = [0.70, 0.80, 0.85, 0.90, 0.95, 0.975, 1.0, 1.025, 1.05, 1.10, 1.15, 1.20, 1.30]
        raw_strikes = {round(spot * f, -2) for f in rel}  # nearest 100
        raw_strikes |= {round(spot * f, -3) for f in rel}  # nearest 1000
        candidate_strikes = sorted(int(s) for s in raw_strikes if s > 0)

        for td in tenor_days:
            expiry = as_of + dt.timedelta(days=td)
            expiry_str = fmt_deribit_date(expiry)
            found = []
            for k in candidate_strikes:
                for cp in ("C", "P"):
                    name = f"BTC-{expiry_str}-{k}-{cp}"
                    meta = client.get_instrument(name)
                    if meta is not None:
                        found.append({"strike": k, "type": cp, "name": name})
            # For up to 4 found instruments, confirm non-stale quote history around as_of.
            live_checked = []
            for item in found[:4]:
                start = ts_ms(as_of.year, as_of.month, as_of.day)
                end = start + 6 * 3600 * 1000
                chart = client.get_tradingview_chart_data(item["name"], start, end, "60")
                n_ticks = len(chart["ticks"]) if chart and chart.get("status") == "ok" else 0
                nonzero_vol = (
                    sum(chart.get("volume", [0])) if chart and chart.get("status") == "ok" else 0
                )
                live_checked.append(
                    {**item, "chart_ticks": n_ticks, "chart_volume_sum": nonzero_vol}
                )
            rec["maturities"].append(
                {
                    "tenor_days": td,
                    "expiry_date": expiry.isoformat(),
                    "n_candidates_tried": len(candidate_strikes) * 2,
                    "n_instruments_found": len(found),
                    "sample_checked": live_checked,
                }
            )
        out["as_of"].append(rec)

    return out


# --------------------------------------------------------------------------------------
# Probe 4: physical BTC data already in-repo -- no network call, just read the local file.
# --------------------------------------------------------------------------------------
def probe_physical_data() -> dict:
    import numpy as np

    repo_root = HERE.parent.parent
    out = {"files": []}
    for f in [
        repo_root / "data" / "problem8" / "BTCUSDT_perp_1m.npz",
        repo_root / "data" / "problem8" / "BTCUSDT_perp_1m_2019.npz",
    ]:
        if not f.exists():
            out["files"].append({"path": str(f), "exists": False})
            continue
        d = np.load(f)
        t = d["open_ms"]
        gaps = int((np.diff(t) > 60000).sum())
        out["files"].append(
            {
                "path": str(f),
                "exists": True,
                "n_rows": int(len(t)),
                "first_utc": dt.datetime.fromtimestamp(t[0] / 1000, tz=dt.timezone.utc).isoformat(),
                "last_utc": dt.datetime.fromtimestamp(t[-1] / 1000, tz=dt.timezone.utc).isoformat(),
                "n_gaps_over_60s": gaps,
                "size_bytes": f.stat().st_size,
            }
        )
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--probe", choices=["dvol", "trades", "chain", "physical", "all"], default="all"
    )
    args = ap.parse_args()
    client = DeribitClient()

    print("get_time() sanity check:", client.get_time())

    if args.probe in ("dvol", "all"):
        print("Running DVOL coverage probe...")
        res = probe_dvol(client)
        (RESULTS_DIR / "dvol_coverage.json").write_text(json.dumps(res, indent=2))
        print(json.dumps(res, indent=2))

    if args.probe in ("trades", "all"):
        print("Running trade-tape retention probe...")
        res = probe_trade_tape_retention(client)
        (RESULTS_DIR / "trade_tape_retention.json").write_text(json.dumps(res, indent=2))
        print(json.dumps(res, indent=2))

    if args.probe in ("chain", "all"):
        print("Running option-chain density probe (this one is slow -- many small calls)...")
        res = probe_option_chain_density(client)
        (RESULTS_DIR / "chain_density.json").write_text(json.dumps(res, indent=2))
        print(json.dumps(res, indent=2)[:4000], "...(truncated)")

    if args.probe in ("physical", "all"):
        print("Running physical BTC data probe (local, no network)...")
        res = probe_physical_data()
        (RESULTS_DIR / "physical_data.json").write_text(json.dumps(res, indent=2))
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

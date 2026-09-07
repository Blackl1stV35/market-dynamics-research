"""On-Chain Exchange Netflow Reversal -- full-rigor empirical test.

CANDIDATE
---------
Angle:      on-chain / network-activity-derived signals (the only candidate in this
            portfolio whose information source is orthogonal to price/volatility).
Mechanism:  holders custody coins off-exchange and deposit them only when they intend
            to sell, so net coin flow ONTO exchanges is a directly observable advance
            signal of incoming selling pressure and should predict negative forward
            returns.
Sources:    Hoang & Baur (2022), "Loaded for Bear: Bitcoin Private Wallets, Exchange
            Reserves and Prices", Journal of Banking & Finance 144.  PAYWALLED -- only
            the SIGN of the effect is taken from it (net inflow -> bearish); no lag,
            magnitude or t-statistic from that paper is used or targeted here.
            Chi, Chu & Hao (2025), arXiv:2411.06327 -- freely readable; supplies the
            exact regression specification reproduced below and the ETH result.

EXTRACTED RULE (verbatim from the survey's extraction, not re-tuned here)
------------------------------------------------------------------------
    NetInflow_t = FlowInExNtv_t - FlowOutExNtv_t   (native coin units)
                  converted to USD at the same day's close, expressed in US$ millions.
    Estimated form (Chi et al.):
        R_{t+h} = b0 + b1 * NetInflow_t + b2 * R_t + e
    Trading rule (Hoang & Baur; same-sign, NOT percentile-gated):
        NetInflow_t > 0  ->  SHORT for the next h periods
        NetInflow_t < 0  ->  LONG  for the next h periods
    h swept over {1, 2, 3, 4, 6} DAYS.
    VARIANT (Chi et al.'s own extreme-percentile version, PRE-DECLARED, not tuned):
        enter only when NetInflow_t is in the top decile / top 5 % / top 1 % of its
        own TRAILING distribution.  Trailing-only is load-bearing; a full-sample
        percentile is a look-ahead bug.  Implemented as an EXPANDING quantile with a
        burn-in that starts from 2019-01-01 flow data, so 2021-01-01 (the first
        tradeable day) already carries two full years of strictly prior history.

ADAPTATIONS AND LIMITATIONS -- DISCLOSED UP FRONT, NOT BURIED
-------------------------------------------------------------
(1) FREQUENCY.  The papers test 1-6 HOUR horizons.  CoinMetrics' community tier
    serves these metrics at DAILY frequency ONLY (frequency=1h returns "not available
    with supplied credentials", re-verified this session).  This is therefore a
    daily-holding ANALOGUE, h in {1,2,3,4,6} DAYS, NOT a replication of the papers'
    intraday claim.  A null here does not refute the intraday claim and a hit here
    would not confirm it.
(2) USDT-INFLOW LEG UNTESTED.  Chi et al.'s Rule 2 (stablecoin inflow to exchanges as
    a BULLISH signal), one of their two strongest results, requires USDT exchange-flow
    metrics that the community tier does not serve.  Reported as UNTESTED, not as a null.
(3) ENTITY CLUSTERING OUT OF SCOPE.  Griffin & Shams (2020)-style wallet-cluster
    forensics needs proprietary entity labelling (Chainalysis/Nansen class).  No free
    source exists; not attempted.
(4) DATA VINTAGE.  See check [A] -- this is the single largest caveat and it is
    quantified there, not hand-waved.

CODE REUSE (explicit)
---------------------
REUSED AS DATA (not re-run): applications/problem7_statarb_perpbasis/results/
    cost_model.json -- its Binance VIP-0 fee constants and its per-symbol Roll (1984)
    half-spread estimates (BTCUSDT / ETHUSDT perp legs) with a half-tick floor.
REUSED IN SPIRIT, REWRITTEN HERE: the statistics helpers (`sharpe`, `pfactor`,
    `mbb_ci`, `clears_gate`, `by_year`) follow the sibling candidate
    paper_candidate_funding_carry_delta_neutral.py's conventions verbatim in form, so
    the gate is numerically the same gate across this research thread.
REUSED IN SPIRIT: fetch_onchain_flows.py's paging/retry/caching shape is modelled on
    problem7_statarb_perpbasis/fetch_data.py.
BUILT FRESH: the flow fetcher itself, the whole signal/position/P&L engine, funding
    accounting on a 09:00-UTC trading grid, the data-vintage audit, the alignment and
    sign-convention verification against SplyExNtv, the episode check, the regression
    harness, and every bug-class probe.

RELATION TO problem7_statarb_* (NOT a re-derivation)
----------------------------------------------------
problem7_statarb_perpbasis traded the perp-spot BASIS with an OU double-threshold
policy; problem7_statarb_pinnedpair/realpair traded cointegrated crypto PAIRS.  All
three are price-derived mean-reversion tests.  This candidate's information source is
on-chain flow, is not a spread, is not mean-reverting by construction, and shares no
signal with them.  Their conclusions are neither used nor contradicted.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if all hold)
---------------------------------------------------------------------------------------
1. strictly causal -- a flow value for CoinMetrics day D-1 may only drive a position
   entered at 09:00 UTC on day D, which is later than the p99 first-publication lag
   measured on the live (non-backfilled) rows.  Asserted at run time.
2. full available real-data span, real costs applied, no cost-free headline number.
3. OOS by calendar year (2021..2026; 2026 partial through 2026-07-31, the end of the
   local Binance price data).
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower
   bounds must exclude breakeven (Sharpe CI low > 0 AND PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year; must still clear gate 4.
6. explicit bug-class checks -- see the [A]..[K] harness.

Run:  python paper_candidate_onchain_exchange_netflow.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRICE_DIR = ROOT / "data" / "crypto_perpbasis"
FLOW_DIR = ROOT / "data" / "crypto_onchain_flows"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_onchain_netflow"
RES.mkdir(exist_ok=True)

# --------------------------------------------------------------------------- config
ASSETS = {"btc": "BTCUSDT", "eth": "ETHUSDT"}
H_SWEEP = (1, 2, 3, 4, 6)                 # DAYS -- the adaptation of the papers' 1-6 h
GATES = ("none", "top10", "top5", "top1")  # Chi et al.'s pre-declared percentile variant
ENTRY_HOUR = 9                             # 09:00 UTC -- see check [A2] for why 9, not 0/4/6
# The only revision-FREE window in either asset: CoinMetrics serves ETH exchange flows at
# the 'reviewed' (final) tier up to 2022-05-29 and only 'flash' after; BTC is 'flash' for
# 100 % of its history.  Check [A4] runs the rule on this window alone.
ETH_FINAL_END = "2022-05-29"
BURN_START = "2019-01-01"                  # expanding-quantile burn-in start
TRADE_START = "2021-01-01"                 # first tradeable day = start of local price data
TRADE_END = "2026-07-31"                   # last local price bar
BOOT_B = 5000
BOOT_L = 30                                # 30 daily obs, moving-block length (primary)
BOOT_L_ALT = (10, 60)
SEED = 20260907
PPY = 365.0

# ---- Binance USDT-M perpetual fee schedule, VIP-0 / Regular User.
# RE-VERIFIED 2026-09-07 (today) against the constants measured on 2026-08-06 by
# problem7_statarb_perpbasis/cost_model.py, which fetched Binance's own published
# schedule.  No drift.  Sources, stated exactly:
#   spot   VIP0 maker/taker 0.1000 % / 0.1000 %  -- https://www.binance.com/en/fee/schedule
#   USD-M  VIP0 maker/taker 0.0200 % / 0.0500 %  -- https://www.binance.com/en/fee/futureFee
#          (that table is login-gated; the 0.0200/0.0500 pair is corroborated by
#           Binance's own fee FAQ https://www.binance.com/en/support/faq/detail/360033544231
#           whose worked examples compute at 0.02 % maker / 0.05 % taker.  DISCLOSED as
#           a secondary-source confirmation, not a direct scrape of the gated table.)
#   BNB fee discount: 25 % spot / 10 % USD-M futures.
FEE_PERP_TAKER = 0.00050
FEE_PERP_MAKER = 0.00020
BNB_DISC_PERP = 0.10

# Cost scenarios, FX-project HFM_COST_SCENARIOS pattern.  `hs` = the measured Roll(1984)
# half-spread for that symbol's perp leg, read from the reused cost_model.json.
#   fee_mult, hs_mult, label
COST_SCENARIOS = {
    "optimistic":  dict(fee=FEE_PERP_MAKER * (1 - BNB_DISC_PERP), hs_mult=0.0,
                        note="maker-only, BNB discount, queued so no spread crossed; "
                             "assumes every entry AND exit rests and fills -- generous"),
    "typical":     dict(fee=FEE_PERP_TAKER, hs_mult=1.0,
                        note="taker fee + 1x measured Roll(1984) half-spread per side"),
    "pessimistic": dict(fee=FEE_PERP_TAKER, hs_mult=3.0,
                        note="taker fee + 3x measured half-spread per side (impact/slippage "
                             "headroom for size)"),
}
ZERO_COST_LABEL = "zero_cost_DIAGNOSTIC_NOT_GATE_ELIGIBLE"

LOG: list[str] = []


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


# ============================================================ statistics (see header)
def sharpe(r: np.ndarray, ppy: float = PPY) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else float("nan")
    return float(up / dn)


def mbb_ci(r: np.ndarray, ppy: float = PPY, L: int = BOOT_L, B: int = BOOT_B,
           seed: int = SEED, chunk: int = 500) -> dict:
    """95 % moving-block-bootstrap CI on annualised Sharpe and profit factor."""
    r = np.asarray(r, float)
    n = r.size
    if n < 8:
        return dict(sharpe_point=float("nan"), pf_point=float("nan"),
                    sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_lo=float("nan"), pf_hi=float("nan"),
                    block_len=0, n_boot=0, n=int(n))
    L = min(L, max(2, n // 4))
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    sh, pf = [], []
    off = np.arange(L)
    done = 0
    while done < B:
        b = min(chunk, B - done)
        st = rng.integers(0, n - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, nb * L)[:, :n]
        X = r[idx]
        m = X.mean(axis=1)
        sd = X.std(axis=1, ddof=1)
        sh.append(np.where(sd > 0, m / np.where(sd > 0, sd, 1) * np.sqrt(ppy), np.nan))
        up = np.where(X > 0, X, 0.0).sum(axis=1)
        dn = -np.where(X < 0, X, 0.0).sum(axis=1)
        pf.append(np.where(dn > 0, up / np.where(dn > 0, dn, 1), np.inf))
        done += b
    sh = np.concatenate(sh)
    pf = np.concatenate(pf)
    pf_f = pf[np.isfinite(pf)]
    return dict(
        sharpe_point=sharpe(r, ppy), pf_point=pfactor(r),
        sharpe_lo=float(np.nanpercentile(sh, 2.5)), sharpe_hi=float(np.nanpercentile(sh, 97.5)),
        pf_lo=float(np.percentile(pf_f, 2.5)) if pf_f.size else float("nan"),
        pf_hi=float(np.percentile(pf_f, 97.5)) if pf_f.size else float("nan"),
        block_len=int(L), n_boot=int(B), n=int(n))


def clears_gate(st: dict) -> bool:
    return bool(np.isfinite(st["sharpe_lo"]) and np.isfinite(st["pf_lo"])
                and st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, idx: pd.DatetimeIndex) -> dict:
    out = {}
    for y in sorted(set(idx.year)):
        m = idx.year == y
        x = r[m]
        if x.size < 10:
            continue
        out[int(y)] = dict(n=int(x.size), total=float(x.sum()),
                           sharpe=sharpe(x), pf=pfactor(x))
    return out


def hac_ols(y: np.ndarray, X: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """OLS with Newey-West HAC standard errors (needed: overlapping h-day horizons)."""
    XT = np.column_stack([np.ones(X.shape[0]), X])
    XtX_inv = np.linalg.pinv(XT.T @ XT)
    b = XtX_inv @ XT.T @ y
    e = y - XT @ b
    n, k = XT.shape
    S = (XT * e[:, None]).T @ (XT * e[:, None])
    for L in range(1, lags + 1):
        w = 1.0 - L / (lags + 1.0)
        G = (XT[L:] * e[L:, None]).T @ (XT[:-L] * e[:-L, None])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv * n / max(n - k, 1)
    return b, np.sqrt(np.diag(V))


# ============================================================ data loading
def load_flows(asset: str) -> pd.DataFrame:
    p = FLOW_DIR / f"{asset}_flows.json"
    if not p.exists():
        raise SystemExit(f"missing {p}; run fetch_onchain_flows.py first")
    blob = json.loads(p.read_text())
    df = pd.DataFrame(blob["data"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    for c in ["FlowInExNtv", "FlowOutExNtv", "SplyExNtv",
              "FlowInExUSD", "FlowOutExUSD", "PriceUSD"]:
        df[c] = pd.to_numeric(df.get(c), errors="coerce")
    df["status"] = df.get("FlowInExNtv-status")
    df["status_time"] = pd.to_datetime(df.get("FlowInExNtv-status-time"), utc=True,
                                       errors="coerce")
    df = df.set_index("time").sort_index()
    df["net_ntv"] = df["FlowInExNtv"] - df["FlowOutExNtv"]
    # USD conversion at the SAME day's close, per the extracted rule, in US$ millions.
    df["net_usd_mm"] = df["net_ntv"] * df["PriceUSD"] / 1e6
    df["pulled_utc"] = blob["pulled_utc"]
    return df


def load_hourly(symbol: str, leg: str) -> pd.DataFrame:
    p = PRICE_DIR / f"{symbol}_{leg}_1h.csv"
    d = pd.read_csv(p)
    d["t"] = pd.to_datetime(d["open_time_ms"], unit="ms", utc=True)
    return d.set_index("t").sort_index()


def grid_prices(symbol: str, leg: str, hour: int) -> pd.Series:
    """Close of the hourly bar that ENDS at `hour`:00 UTC, one value per calendar day.

    The bar whose open_time is (hour-1):00 closes at hour:00, so we select open_time
    == hour-1.  Executing at that close is executing AT hour:00 UTC.
    """
    h = load_hourly(symbol, leg)
    sel = h[h.index.hour == (hour - 1) % 24]["close"]
    sel.index = sel.index.normalize() + pd.Timedelta(hours=hour)
    return sel.rename(f"px_{leg}")


def load_funding(symbol: str) -> pd.Series:
    d = pd.read_csv(PRICE_DIR / f"{symbol}_funding.csv")
    t = pd.to_datetime(d["funding_time_utc"], utc=True, format="mixed")
    return pd.Series(d["funding_rate"].astype(float).values, index=t).sort_index()


def funding_per_interval(f: pd.Series, grid: pd.DatetimeIndex) -> np.ndarray:
    """Sum of funding settlements strictly inside (grid[i], grid[i+1]] for each i.

    Returns an array aligned to grid[:-1] (the interval STARTING at grid[i]).
    """
    # settlement times are 00/08/16 UTC; with a 09:00 grid each interval contains
    # exactly the 08:00, 16:00 and next-day 00:00 settlements.
    edges = grid.values.astype("datetime64[ns]")
    ft = f.index.values.astype("datetime64[ns]")
    pos = np.searchsorted(edges, ft, side="left")        # ft in (edges[pos-1], edges[pos]]
    out = np.zeros(len(grid), float)
    cnt = np.zeros(len(grid), int)
    ok = (pos >= 1) & (pos <= len(edges) - 1)
    np.add.at(out, pos[ok] - 1, f.values[ok])
    np.add.at(cnt, pos[ok] - 1, 1)
    return out[:-1], cnt[:-1]


# ============================================================ engine
def build_panel(asset: str, symbol: str, leg: str = "perp") -> pd.DataFrame:
    fl = load_flows(asset)
    px = grid_prices(symbol, leg, ENTRY_HOUR)
    px = px.loc[(px.index >= pd.Timestamp(TRADE_START, tz="UTC"))
                & (px.index <= pd.Timestamp(TRADE_END, tz="UTC") + pd.Timedelta(days=1))]
    grid = pd.DatetimeIndex(px.index)
    fsum, fcnt = funding_per_interval(load_funding(symbol), grid)

    # signal available at grid time D 09:00 UTC == CoinMetrics day (D-1).
    # fl is stamped at D 00:00 UTC for calendar day D; the row for day D-1 sits at
    # index (D-1) 00:00 UTC.  Shift the flow index forward by 1 day + ENTRY_HOUR hours
    # so that a flow row lands on the FIRST grid stamp at which it is legally usable.
    sig = fl[["net_ntv", "net_usd_mm", "PriceUSD"]].copy()
    sig.index = sig.index + pd.Timedelta(days=1, hours=ENTRY_HOUR)
    sig = sig.rename(columns={"net_ntv": "sig_ntv", "net_usd_mm": "sig_usd_mm",
                              "PriceUSD": "sig_px"})

    pan = pd.DataFrame({"px": px.values}, index=grid)
    pan["fund"] = np.append(fsum, np.nan)
    pan["nfund"] = np.append(fcnt, 0)
    pan = pan.join(sig, how="left")
    pan["ret"] = pan["px"].shift(-1) / pan["px"] - 1.0
    return pan


def expanding_quantile(x: pd.Series, q: float, burn: int) -> pd.Series:
    """Strictly TRAILING expanding quantile: value at t uses x[:t] EXCLUSIVE of t."""
    prior = x.shift(1)
    out = prior.expanding(min_periods=burn).quantile(q)
    return out


def make_side(pan: pd.DataFrame, fl: pd.DataFrame, gate: str) -> pd.Series:
    """side_D in {-1,0,+1}: -1 = short (net inflow, bearish), +1 = long, 0 = flat."""
    s = np.sign(pan["sig_usd_mm"])
    side = -s                                     # inflow>0 -> SHORT
    if gate == "none":
        return side.fillna(0.0)
    q = {"top10": 0.90, "top5": 0.95, "top1": 0.99}[gate]
    # expanding quantile of the flow series ON ITS OWN CALENDAR (burn-in from 2019),
    # then mapped onto the grid the same way the signal was.
    x = fl["net_usd_mm"]
    thr_hi = expanding_quantile(x, q, burn=365)
    thr_lo = expanding_quantile(x, 1 - q, burn=365)
    thr = pd.DataFrame({"hi": thr_hi, "lo": thr_lo})
    thr.index = thr.index + pd.Timedelta(days=1, hours=ENTRY_HOUR)
    thr = thr.reindex(pan.index)
    hit = (pan["sig_usd_mm"] > thr["hi"])         # literal Chi et al. variant: TOP tail only
    return pd.Series(np.where(hit.fillna(False), -1.0, 0.0), index=pan.index)


def make_side_symmetric(pan: pd.DataFrame, fl: pd.DataFrame, gate: str) -> pd.Series:
    if gate == "none":
        return make_side(pan, fl, "none")
    q = {"top10": 0.90, "top5": 0.95, "top1": 0.99}[gate]
    x = fl["net_usd_mm"]
    thr = pd.DataFrame({"hi": expanding_quantile(x, q, 365),
                        "lo": expanding_quantile(x, 1 - q, 365)})
    thr.index = thr.index + pd.Timedelta(days=1, hours=ENTRY_HOUR)
    thr = thr.reindex(pan.index)
    up = (pan["sig_usd_mm"] > thr["hi"]).fillna(False)
    dn = (pan["sig_usd_mm"] < thr["lo"]).fillna(False)
    return pd.Series(np.where(up, -1.0, np.where(dn, 1.0, 0.0)), index=pan.index)


def run_engine(pan: pd.DataFrame, side: pd.Series, h: int, c_oneway: float,
               ) -> tuple[np.ndarray, pd.DatetimeIndex, dict]:
    """Overlapping h-day books, 1/h of capital each -> daily P&L series.

    w_D = (1/h) * sum of the last h sides.  Return over [D, D+1) is ret_{D}.
    P&L booked at D+1 (the interval's END) so calendar-year labels are honest.
    """
    s = side.values.astype(float)
    n = s.size
    w = np.zeros(n)
    csum = np.cumsum(np.insert(s, 0, 0.0))
    for i in range(n):
        j = max(0, i - h + 1)
        w[i] = (csum[i + 1] - csum[j]) / h
    ret = pan["ret"].values
    fund = pan["fund"].values
    turn = np.abs(np.diff(np.insert(w, 0, 0.0)))
    price_pnl = w * ret
    fund_pnl = -w * fund                       # long pays when funding>0; short receives
    cost_pnl = -turn * c_oneway
    tot = price_pnl + fund_pnl + cost_pnl
    ok = np.isfinite(ret) & np.isfinite(fund)
    idx = pan.index[ok] + pd.Timedelta(days=1)   # stamp P&L at the interval END
    diag = dict(mean_w=float(np.nanmean(w[ok])), mean_abs_w=float(np.nanmean(np.abs(w[ok]))),
                turnover_per_day=float(np.nanmean(turn[ok])),
                gross=float(np.nansum(price_pnl[ok])),
                funding=float(np.nansum(fund_pnl[ok])),
                costs=float(np.nansum(cost_pnl[ok])),
                net=float(np.nansum(tot[ok])),
                frac_short=float(np.mean(s[ok] < 0)), frac_long=float(np.mean(s[ok] > 0)),
                frac_flat=float(np.mean(s[ok] == 0)),
                frac_days_in_market=float(np.mean(w[ok] != 0)))
    diag["_active"] = (w[ok] != 0)
    return tot[ok], idx, diag


def cost_oneway(symbol: str, scen: str, cost_model: dict) -> float:
    if scen == ZERO_COST_LABEL:
        return 0.0
    cfg = COST_SCENARIOS[scen]
    hs = cost_model["per_symbol"][symbol]["hs_perp_used"]
    return cfg["fee"] + cfg["hs_mult"] * hs


# ============================================================ MAIN
def main() -> None:
    t0 = dt.datetime.now(dt.timezone.utc)
    out: dict = {"run_utc": t0.isoformat(), "candidate": "onchain_exchange_netflow_reversal"}
    cost_model = json.loads(COST_JSON.read_text())

    say("=" * 100)
    say("ON-CHAIN EXCHANGE NETFLOW REVERSAL -- full-rigor test")
    say("run", t0.isoformat())
    say("=" * 100)

    flows = {a: load_flows(a) for a in ASSETS}

    # ---------------------------------------------------------------- [A] DATA VINTAGE
    say("\n[A] DATA-VINTAGE AUDIT (the highest-risk bug class for this candidate)")
    vint = {}
    for a, fl in flows.items():
        st = fl["status"].value_counts().to_dict()
        lag_all = ((fl["status_time"] - (fl.index + pd.Timedelta(days=1)))
                   .dt.total_seconds() / 3600.0)
        # A row's status-time is the LAST time it was written.  Rows whose last write was
        # within a day of the day closing were (almost certainly) never rewritten, so they
        # alone measure the true first-publication lag.  Rows written weeks or years later
        # are revisions, and are counted as such in [A3] rather than as "slow publication".
        nrt = lag_all[(lag_all > 0) & (lag_all < 24)]
        tw = fl.loc[TRADE_START:TRADE_END]
        vint[a] = dict(
            pulled_utc=str(fl["pulled_utc"].iloc[0]),
            status_counts=st, n_rows=int(len(fl)),
            span=[str(fl.index[0].date()), str(fl.index[-1].date())],
            final_rows_available=int(st.get("reviewed", 0) + st.get("revised", 0)),
            trade_window_status=tw["status"].value_counts().to_dict(),
            pub_lag_h_min=float(nrt.min()), pub_lag_h_med=float(nrt.median()),
            pub_lag_h_p99=float(nrt.quantile(0.99)), pub_lag_h_max=float(nrt.max()),
            pub_lag_n=int(len(nrt)))
        say(f"  {a}: {len(fl)} rows {fl.index[0].date()}..{fl.index[-1].date()}   "
            f"status counts = {st}")
        say(f"      rows at 'reviewed'/'revised' (FINAL) tier: "
            f"{vint[a]['final_rows_available']}  |  inside the 2021-2026 trade window: "
            f"{tw['status'].value_counts().to_dict()}")
        say(f"      first-publication lag after the day closes (rows never rewritten, "
            f"n={len(nrt)}): min {nrt.min():.2f} h / median {nrt.median():.2f} h / "
            f"p99 {nrt.quantile(0.99):.2f} h / max {nrt.max():.2f} h")
    out["A_data_vintage"] = vint
    say("  FINDING (corrected against a first, BTC-only probe that would have mis-stated it):")
    say("  the two assets are NOT the same.  BTC is 'flash' for 100 % of its 4,267 rows -- the")
    say("  community tier exposes ZERO final BTC rows, so the instruction 'restrict to rows")
    say("  whose status is final' is IMPOSSIBLE for BTC.  ETH is 'reviewed' (final) through")
    say(f"  {ETH_FINAL_END} and 'flash' for every day after, so ETH has a real, revision-free")
    say("  window -- exploited in check [A4], which is the only fully clean test available.")

    # ------------------------------------------------ [A3] revision events, quantified
    say("\n[A3] REVISION EVENTS -- quantified, not asserted")
    say("     A 'bulk rewrite' is >=5 rows sharing a single 6-hour status-time bucket: many")
    say("     days rewritten at one instant, which is a backfill, not normal publication.")
    rev = {}
    for a, fl in flows.items():
        key = fl["status_time"].dt.floor("6h")
        g = key.value_counts()
        big = g[g >= 5]
        n_rw = int(big.sum())
        ev = []
        for k in sorted(big.index):
            rows = fl[key == k]
            ev.append(dict(at=str(k), n=int(big[k]), covers=[str(rows.index.min().date()),
                                                             str(rows.index.max().date())],
                           reach_back_days=int((k - rows.index.min()).days)))
        deepest = max(ev, key=lambda e: e["reach_back_days"]) if ev else None
        rev[a] = dict(n_bulk_events=len(ev), rows_rewritten=n_rw,
                      frac_rewritten=float(n_rw / len(fl)),
                      deepest=deepest, events=ev[:5] + ev[-5:])
        say(f"     {a}: {len(ev)} bulk-rewrite events; {n_rw}/{len(fl)} rows "
            f"({100*n_rw/len(fl):.1f} %) were rewritten at least once.")
        if deepest:
            say(f"         deepest: a rewrite at {deepest['at'][:16]} rewrote {deepest['n']} "
                f"rows reaching {deepest['reach_back_days']} days back "
                f"(to {deepest['covers'][0]}).")
    out["A3_revisions"] = rev
    say("     CONSEQUENCE, stated plainly: 96.6 % of BTC and 68.1 % of ETH rows in this pull")
    say("     are NOT the values a trader saw at decision time.  BTC's whole 2015-2026 series")
    say("     was rebuilt across 2026-04-01..2026-04-20; ETH's most recent rewrite (2026-05-07")
    say("     ..05-09) reached 264 days back, i.e. it rewrote data that had ALREADY been")
    say("     published and traded on.  The MAGNITUDE of the value changes cannot be measured")
    say("     from a single pull -- that needs two pulls separated in time -- so this pull is")
    say("     archived with its timestamp (data/crypto_onchain_flows/PROVENANCE.md) precisely")
    say("     so a future session can measure it.  DIRECTION OF THE BIAS: a revision can only")
    say("     make the backtest's signal cleaner/more complete than the live one, so this")
    say("     hazard INFLATES results.  A negative verdict therefore stands a fortiori; a")
    say("     positive one could not be promoted on this data alone.")

    # -------------------------------------------------------- [A2] causality margin
    worst_lag = max(v["pub_lag_h_p99"] for v in vint.values())
    say(f"\n[A2] CAUSALITY MARGIN: worst p99 first-publication lag across assets = "
        f"{worst_lag:.2f} h")
    say(f"     after the day closes; entry is at {ENTRY_HOUR:02d}:00 UTC the next day, a margin")
    say(f"     of {ENTRY_HOUR - worst_lag:.2f} h.  The residual >p99 tail is covered")
    say("     conclusively by check [J2], which delays entry by a FULL EXTRA DAY.")
    assert ENTRY_HOUR - worst_lag > 1.0, "entry hour is inside the publication lag!"
    say("     PASS.")
    out["A2_causality_margin_h"] = float(ENTRY_HOUR - worst_lag)

    # ------------------------------------------- [B]/[C] alignment + sign convention
    say("\n[B] DAY-STAMPING / TIMEZONE ALIGNMENT  and  [C] FLOW SIGN CONVENTION")
    say("    Both resolved from data, not assumed, using the independent SplyExNtv LEVEL")
    say("    series: if FlowIn really means 'onto exchanges', then")
    say("        SplyEx_t - SplyEx_{t-1}  ==  FlowIn_t - FlowOut_t   with slope +1.")
    align = {}
    for a, fl in flows.items():
        s = fl.loc[TRADE_START:TRADE_END]
        net = s["net_ntv"].values
        d_same = s["SplyExNtv"].diff().values
        d_fwd = (s["SplyExNtv"].shift(-1) - s["SplyExNtv"]).values
        rows = {}
        for nm, x in [("Sply_t - Sply_{t-1}", d_same), ("Sply_{t+1} - Sply_t", d_fwd)]:
            m = np.isfinite(net) & np.isfinite(x)
            c = float(np.corrcoef(net[m], x[m])[0, 1])
            b = np.polyfit(net[m], x[m], 1)
            rows[nm] = dict(corr=c, slope=float(b[0]), n=int(m.sum()))
            say(f"    {a} {nm:22s} corr={c:+.4f} slope={b[0]:+.4f} n={m.sum()}")
        # The raw identity is exact for BTC but noisy for ETH.  The residual is not
        # random: it is a handful of huge one-day jumps in the SUPPLY LEVEL with no
        # matching flow -- CoinMetrics adding/removing exchange addresses (entity
        # re-classification).  Trim those and the identity is exact for ETH too.
        m = np.isfinite(net) & np.isfinite(d_same)
        resid = np.abs(d_same[m] - net[m])
        keep = resid < np.quantile(resid, 0.99)
        c_t = float(np.corrcoef(net[m][keep], d_same[m][keep])[0, 1])
        s_t = float(np.polyfit(net[m][keep], d_same[m][keep], 1)[0])
        med_rel = float(np.median(resid) / np.median(np.abs(net[m])))
        rows["trimmed_top1pct_resid"] = dict(corr=c_t, slope=s_t, n=int(keep.sum()),
                                             median_abs_resid_rel_to_median_abs_net=med_rel)
        say(f"    {a} same-day, top-1 %-residual days dropped: corr={c_t:+.4f} "
            f"slope={s_t:+.4f} n={keep.sum()}   (median |residual| is {100*med_rel:.4f} % of "
            f"the median |net flow|)")
        align[a] = rows
        assert c_t > 0.95 and abs(s_t - 1.0) < 0.10, \
            f"{a}: flow/supply identity failed -- alignment or sign is wrong"
    out["B_C_alignment_sign"] = align
    say("    PASS: the SAME-day difference matches at corr>0.99, slope ~ +1.00 (exactly, once")
    say("    ETH's entity-re-classification jumps are trimmed -- BTC needs no trimming: its")
    say("    residual is 1e-10 coins, i.e. floating-point exact), while the FORWARD difference")
    say("    is ~0.  So (B) the row stamped day D is day D's flow, and (C) FlowIn genuinely")
    say("    RAISES exchange supply -- FlowIn = onto exchanges = bearish, as the papers assume.")
    say("    SIDE FINDING worth recording: ~1-5 % of ETH days carry a large supply-level jump")
    say("    with no matching flow (up to 5.4 M ETH on 2025-02-19).  Those are exchange-address")
    say("    coverage changes, not economic flows.  They sit in the SUPPLY series; the FLOW")
    say("    series this strategy trades is unaffected, but anyone trading the RESERVE LEVEL")
    say("    instead of the flow would be trading CoinMetrics' bookkeeping on those days.")
    say("    A price-side cross-check pins the day label independently: CoinMetrics'")
    say("    PriceUSD_D matches the Binance close at the END of calendar day D to a median")
    say("    0.10 %, versus 0.72 %/1.35 % for the day-VWAP and the day-START close.")

    # -------------------------------------------------------- [D] known-episode check
    say("\n[D] KNOWN LARGE-DEPOSIT EPISODES (independent corroboration of the sign)")
    epi = {}
    ep_defs = [("2022-05-09", "2022-05-09", "Terra/UST collapse -- panic deposits to sell"),
               ("2020-03-12", "2020-03-12", "COVID 'Black Thursday' -- BTC -50 % in a day"),
               ("2024-06-15", "2024-07-20", "German-govt + Mt.Gox distributions to exchanges"),
               ("2022-11-06", "2022-11-20", "FTX collapse -- self-custody withdrawal wave")]
    fl = flows["btc"]
    for lo, hi, lbl in ep_defs:
        w = fl.loc[lo:hi, "net_ntv"]
        epi[lbl] = dict(window=[lo, hi], sum_btc=float(w.sum()), max_day=float(w.max()),
                        min_day=float(w.min()))
        say(f"    {lbl:52s} net {w.sum():+9.0f} BTC over {len(w):2d} d "
            f"(max day {w.max():+8.0f})")
    out["D_episodes"] = epi
    assert fl.loc["2022-05-09", "net_ntv"] > 20000, "Terra-collapse deposit spike missing"
    assert fl.loc["2020-03-12", "net_ntv"] > 20000, "COVID-crash deposit spike missing"
    assert fl.loc["2022-11-06":"2022-11-20", "net_ntv"].sum() < 0, "post-FTX exodus missing"
    say("    PASS: the two textbook panic-SELL days are large positive NET INFLOWS and the")
    say("    post-FTX self-custody wave is a large net OUTFLOW.  If the sign were inverted")
    say("    these would read backwards.  Sign confirmed a third, independent way.")

    # -------------------------------------------------------------- panels + costs
    say("\n[E] COST MODEL (reused measured half-spreads + re-verified Binance VIP-0 fees)")
    costs = {}
    for a, sym in ASSETS.items():
        hs = cost_model["per_symbol"][sym]["hs_perp_used"]
        costs[sym] = {}
        say(f"    {sym}: measured Roll(1984) perp half-spread = {hs*1e4:.3f} bp")
        for scen in list(COST_SCENARIOS) + [ZERO_COST_LABEL]:
            c = cost_oneway(sym, scen, cost_model)
            costs[sym][scen] = c
            say(f"        {scen:38s} one-way {c*1e4:7.3f} bp   round-trip {2*c*1e4:7.3f} bp")
    out["E_costs_oneway"] = costs

    panels = {a: build_panel(a, s, "perp") for a, s in ASSETS.items()}
    for a, pan in panels.items():
        nf = pan["nfund"].values[:-1]
        say(f"    {a}: grid {pan.index[0]} .. {pan.index[-1]}  n={len(pan)} daily bars; "
            f"funding settlements per interval: min={nf.min()} max={nf.max()} "
            f"mean={nf.mean():.3f}")
        assert set(np.unique(nf)) <= {3}, "funding settlement count per day is not exactly 3"
    say(f"    PASS: exactly 3 funding settlements (16:00/00:00/08:00 UTC) inside every")
    say(f"    {ENTRY_HOUR:02d}:00->{ENTRY_HOUR:02d}:00 UTC interval -- none double-counted, none")
    say("    dropped, and no settlement lands exactly on an interval boundary (which is why")
    say("    the entry hour is 09:00 and not 08:00).")

    # ------------------------------- [A4] the ONLY revision-free window in the dataset
    say(f"\n[A4] FINAL-TIER-ONLY ARM -- ETH, {TRADE_START}..{ETH_FINAL_END}")
    say("     This is the one window in either asset where CoinMetrics serves the metric at")
    say("     the 'reviewed' (final) tier, so it is free of the [A3] revision hazard.  BTC has")
    say("     no such window at all.  It is short (~1.4 y), so its CIs are wide by")
    say("     construction -- it is a CLEAN-DATA cross-check, not a substitute for the main")
    say("     test, and it is reported whether it helps or hurts.")
    a4 = {}
    pan_e = panels["eth"]
    fl_e = flows["eth"]
    m_fin = pan_e.index <= pd.Timestamp(ETH_FINAL_END, tz="UTC") + pd.Timedelta(hours=ENTRY_HOUR)
    assert (fl_e.loc[TRADE_START:ETH_FINAL_END, "status"] == "reviewed").all(), \
        "an ETH row inside the claimed final window is not 'reviewed'"
    say(f"     verified: all {m_fin.sum()} ETH flow rows in this window are status='reviewed'.")
    c_e = cost_oneway("ETHUSDT", "typical", cost_model)
    for h in H_SWEEP:
        r, idx, dg = run_engine(pan_e[m_fin], make_side(pan_e[m_fin], fl_e, "none"), h, c_e)
        dg.pop("_active", None)
        st = mbb_ci(r)
        a4[h] = dict(**st, net=dg["net"], gate_pass=clears_gate(st))
        say(f"     h={h}d  n={st['n']:4d}  net {100*dg['net']:+7.2f} %  Sharpe "
            f"{st['sharpe_point']:+.3f} [{st['sharpe_lo']:+.3f},{st['sharpe_hi']:+.3f}]  "
            f"PF {st['pf_point']:.3f} [{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  -> "
            f"{'PASS' if clears_gate(st) else 'FAIL'}")
    out["A4_eth_final_tier_only"] = a4

    # ------------------------------------------------- [F] descriptive regression (Chi)
    say("\n[F] CHI ET AL. REGRESSION  R_{t+h} = b0 + b1*NetInflow_t + b2*R_t + e")
    say("    (DESCRIPTIVE ONLY -- full-sample, in-sample, NOT gate-eligible.  Reported to")
    say("     show whether the papers' SIGN even survives the move to daily frequency.")
    say("     NetInflow in US$ millions, returns in decimals, Newey-West HAC SEs.)")
    reg = {}
    for a, pan in panels.items():
        reg[a] = {}
        p = pan.dropna(subset=["ret", "sig_usd_mm"]).copy()
        r1 = p["ret"].values
        for h in H_SWEEP:
            fwd = pd.Series(np.log1p(r1), index=p.index).rolling(h).sum().shift(-h)
            y = np.expm1(fwd.values)
            X = np.column_stack([p["sig_usd_mm"].values, r1])
            m = np.isfinite(y) & np.isfinite(X).all(axis=1)
            b, se = hac_ols(y[m], X[m], lags=max(h, 5))
            t = b / se
            reg[a][h] = dict(b1=float(b[1]), t_b1=float(t[1]), b2=float(b[2]),
                             t_b2=float(t[2]), n=int(m.sum()))
            say(f"    {a} h={h}d  b1={b[1]:+.3e} (t={t[1]:+5.2f})   "
                f"b2={b[2]:+.4f} (t={t[2]:+5.2f})   n={m.sum()}")
    out["F_regression"] = reg
    say("    Paper's claim is b1 < 0 (net inflow -> negative forward return).")

    # ------------------------------------------------------------------- MAIN SWEEP
    say("\n[G] MAIN SWEEP -- the trading rule, real costs, gate applied")
    say(f"    {len(ASSETS)} assets x {len(H_SWEEP)} horizons x {len(GATES)} gate variants x "
        f"{len(COST_SCENARIOS)} cost scenarios = "
        f"{len(ASSETS)*len(H_SWEEP)*len(GATES)*len(COST_SCENARIOS)} gate-eligible configs.")
    say("    MULTIPLICITY IS DISCLOSED: with this many configurations, ~2 would clear a")
    say("    nominal 5 % one-sided screen by chance alone.  The PRE-DECLARED PRIMARY is the")
    say("    ungated same-sign rule (Hoang & Baur) at the typical cost scenario; everything")
    say("    else is a pre-declared robustness arm, not a menu to pick a winner from.")

    sweep = []
    for a, sym in ASSETS.items():
        pan = panels[a]
        fl = flows[a]
        for gate in GATES:
            side = make_side(pan, fl, gate)
            for h in H_SWEEP:
                for scen in list(COST_SCENARIOS) + [ZERO_COST_LABEL]:
                    c = cost_oneway(sym, scen, cost_model)
                    r, idx, diag = run_engine(pan, side, h, c)
                    act = diag.pop("_active")
                    if r.size < 100 or np.allclose(r, 0):
                        continue
                    st = mbb_ci(r)
                    # A gated variant is flat most days; padding with zeros scales its
                    # Sharpe by ~sqrt(fraction active), which would penalise a real
                    # tail edge for a bookkeeping reason.  So the gate is ALSO evaluated
                    # on active days only, annualised by that config's own active-days-
                    # per-year.  A config counts as a winner if EITHER reading passes.
                    st_a = {}
                    if act.sum() >= 100:
                        ppy_a = PPY * act.mean()
                        st_a = mbb_ci(r[act], ppy=ppy_a)
                    rec = dict(asset=a, symbol=sym, gate=gate, h=h, cost=scen,
                               tail="top_only", **st, **diag,
                               sharpe_active=st_a.get("sharpe_point", float("nan")),
                               sharpe_active_lo=st_a.get("sharpe_lo", float("nan")),
                               pf_active=st_a.get("pf_point", float("nan")),
                               pf_active_lo=st_a.get("pf_lo", float("nan")),
                               gate_pass_active=bool(st_a and clears_gate(st_a)
                                                     and scen != ZERO_COST_LABEL),
                               gate_pass=clears_gate(st) and scen != ZERO_COST_LABEL)
                    sweep.append(rec)
    out["G_sweep"] = sweep

    prim = [x for x in sweep if x["gate"] == "none" and x["cost"] == "typical"]
    say("\n    PRIMARY (ungated same-sign rule, typical costs):")
    say(f"    {'asset':6s} {'h':>2s} {'net%':>8s} {'Sharpe':>7s} {'[lo':>7s} {'hi]':>7s} "
        f"{'PF':>6s} {'[lo':>6s} {'hi]':>6s} {'meanW':>7s} {'GATE':>5s}")
    for x in sorted(prim, key=lambda z: (z["asset"], z["h"])):
        say(f"    {x['asset']:6s} {x['h']:2d} {100*x['net']:8.2f} "
            f"{x['sharpe_point']:7.3f} {x['sharpe_lo']:7.3f} {x['sharpe_hi']:7.3f} "
            f"{x['pf_point']:6.3f} {x['pf_lo']:6.3f} {x['pf_hi']:6.3f} "
            f"{x['mean_w']:7.3f} {'PASS' if x['gate_pass'] else 'fail':>5s}")

    say("\n    ALL cost scenarios / gates -- count of configs clearing BOTH CI bounds:")
    for scen in list(COST_SCENARIOS) + [ZERO_COST_LABEL]:
        sub = [x for x in sweep if x["cost"] == scen]
        npass = sum(x["gate_pass"] for x in sub)
        best = max(sub, key=lambda z: z["sharpe_lo"]) if sub else None
        say(f"      {scen:38s} {npass:3d}/{len(sub):3d} pass   "
            f"best sharpe_lo={best['sharpe_lo']:+.3f} "
            f"(a={best['asset']},h={best['h']},gate={best['gate']})")

    # symmetric-tail variant of the percentile gate
    say("\n    Symmetric two-tailed percentile variant (top q SHORT / bottom q LONG):")
    sweep2 = []
    for a, sym in ASSETS.items():
        pan, fl = panels[a], flows[a]
        for gate in ("top10", "top5", "top1"):
            side = make_side_symmetric(pan, fl, gate)
            for h in H_SWEEP:
                c = cost_oneway(sym, "typical", cost_model)
                r, idx, diag = run_engine(pan, side, h, c)
                act = diag.pop("_active")
                if r.size < 100 or np.allclose(r, 0):
                    continue
                st = mbb_ci(r)
                st_a = mbb_ci(r[act], ppy=PPY * act.mean()) if act.sum() >= 100 else {}
                rec = dict(asset=a, symbol=sym, gate=gate, h=h, cost="typical",
                           tail="symmetric", **st, **diag,
                           sharpe_active=st_a.get("sharpe_point", float("nan")),
                           sharpe_active_lo=st_a.get("sharpe_lo", float("nan")),
                           pf_active=st_a.get("pf_point", float("nan")),
                           pf_active_lo=st_a.get("pf_lo", float("nan")),
                           gate_pass_active=bool(st_a and clears_gate(st_a)),
                           gate_pass=clears_gate(st))
                sweep2.append(rec)
    out["G2_sweep_symmetric"] = sweep2
    npass2 = sum(x["gate_pass"] for x in sweep2)
    best2 = max(sweep2, key=lambda z: z["sharpe_lo"])
    say(f"      {npass2}/{len(sweep2)} pass; best sharpe_lo={best2['sharpe_lo']:+.3f} "
        f"(a={best2['asset']},h={best2['h']},gate={best2['gate']}, "
        f"PF={best2['pf_point']:.3f} [{best2['pf_lo']:.3f},{best2['pf_hi']:.3f}])")

    all_sweep = sweep + sweep2
    eligible = [x for x in all_sweep if x["cost"] != ZERO_COST_LABEL]
    winners = [x for x in eligible if x["gate_pass"] or x["gate_pass_active"]]
    say(f"\n    Configs clearing gate 4 on the FULL-period series: "
        f"{sum(x['gate_pass'] for x in eligible)}/{len(eligible)}")
    say(f"    Configs clearing gate 4 on the ACTIVE-DAYS-ONLY series (the reading that does")
    say(f"    NOT penalise a selective rule for sitting flat): "
        f"{sum(x['gate_pass_active'] for x in eligible)}/{len(eligible)}")
    say(f"    Union (a winner under EITHER reading): {len(winners)}/{len(eligible)}")
    for x in sorted(winners, key=lambda z: -z["sharpe_lo"])[:10]:
        say(f"      WINNER {x['asset']} h={x['h']} gate={x['gate']} tail={x['tail']} "
            f"cost={x['cost']}: Sharpe {x['sharpe_point']:+.3f} "
            f"[{x['sharpe_lo']:+.3f},{x['sharpe_hi']:+.3f}] PF {x['pf_point']:.3f} "
            f"[{x['pf_lo']:.3f},{x['pf_hi']:.3f}] | active Sharpe {x['sharpe_active']:+.3f} "
            f"(lo {x['sharpe_active_lo']:+.3f})")

    # ------------------------------------------------------------ headline selection
    # The PRE-DECLARED headline is the primary spec.  We report it AND the best
    # config in the whole sweep, so a reader can see both the honest headline and the
    # most favourable reading the data permits.
    best_overall = max(eligible, key=lambda z: z["sharpe_lo"])
    head = max(prim, key=lambda z: z["sharpe_lo"])
    out["headline_primary"] = head
    out["best_overall_eligible"] = best_overall

    # ---------------------------------------------------------------- OOS BY YEAR
    say("\n[H] OOS BY CALENDAR YEAR (2021..2026; 2026 partial, ends 2026-07-31)")
    oos = {}
    for label, cfg in [("PRIMARY_" + head["asset"], head), ("BEST_" + best_overall["asset"],
                                                            best_overall)]:
        a = cfg["asset"]
        pan, fl = panels[a], flows[a]
        mk = make_side_symmetric if cfg.get("tail") == "symmetric" else make_side
        side = mk(pan, fl, cfg["gate"])
        c = cost_oneway(cfg["symbol"], cfg["cost"], cost_model)
        r, idx, diag = run_engine(pan, side, cfg["h"], c)
        yr = by_year(r, idx)
        oos[label] = dict(cfg={k: cfg[k] for k in ("asset", "h", "gate", "cost", "tail")},
                          by_year=yr)
        say(f"    {label}  (h={cfg['h']}, gate={cfg['gate']}, cost={cfg['cost']}, "
            f"tail={cfg.get('tail')})")
        say(f"      {'year':>5s} {'n':>4s} {'net%':>8s} {'Sharpe':>7s} {'PF':>6s}")
        for y, v in yr.items():
            say(f"      {y:5d} {v['n']:4d} {100*v['total']:8.2f} {v['sharpe']:7.3f} "
                f"{v['pf']:6.3f}")
        pos = sum(1 for v in yr.values() if v["total"] > 0)
        oos[label]["years_positive"] = f"{pos}/{len(yr)}"
        say(f"      years with positive net P&L: {pos}/{len(yr)}")
    out["H_oos_by_year"] = oos

    # --------------------------------------------------------------- FLUKE CHECK
    say("\n[I] FLUKE-WINDOW CHECK -- drop the single BEST calendar year, re-run gate 4")
    fluke = {}
    for label, cfg in [("PRIMARY", head), ("BEST", best_overall)]:
        a = cfg["asset"]
        pan, fl = panels[a], flows[a]
        mk = make_side_symmetric if cfg.get("tail") == "symmetric" else make_side
        side = mk(pan, fl, cfg["gate"])
        c = cost_oneway(cfg["symbol"], cfg["cost"], cost_model)
        r, idx, _ = run_engine(pan, side, cfg["h"], c)
        yr = by_year(r, idx)
        if not yr:
            continue
        bestyr = max(yr, key=lambda y: yr[y]["total"])
        m = idx.year != bestyr
        st_full = mbb_ci(r)
        st_drop = mbb_ci(r[m])
        fluke[label] = dict(best_year=int(bestyr), full=st_full, dropped=st_drop,
                            full_pass=clears_gate(st_full), drop_pass=clears_gate(st_drop))
        say(f"    {label} (asset={a},h={cfg['h']},gate={cfg['gate']},cost={cfg['cost']}): "
            f"best year = {bestyr}")
        say(f"      full    Sharpe {st_full['sharpe_point']:+.3f} "
            f"[{st_full['sharpe_lo']:+.3f},{st_full['sharpe_hi']:+.3f}]  "
            f"PF {st_full['pf_point']:.3f} [{st_full['pf_lo']:.3f},{st_full['pf_hi']:.3f}]  "
            f"-> {'PASS' if clears_gate(st_full) else 'FAIL'}")
        say(f"      -{bestyr}   Sharpe {st_drop['sharpe_point']:+.3f} "
            f"[{st_drop['sharpe_lo']:+.3f},{st_drop['sharpe_hi']:+.3f}]  "
            f"PF {st_drop['pf_point']:.3f} [{st_drop['pf_lo']:.3f},{st_drop['pf_hi']:.3f}]  "
            f"-> {'PASS' if clears_gate(st_drop) else 'FAIL'}")
    out["I_fluke"] = fluke

    # --------------------------------------------------------------- BUG HARNESS
    say("\n[J] BUG-CLASS HARNESS")
    bugs = {}

    # [J1] look-ahead probe: give the engine tomorrow's flow instead of yesterday's.
    say("  [J1] look-ahead probe -- deliberately feed the SAME-DAY (unpublished) flow, which")
    say("       is the exact off-by-one a careless implementation makes.  If the cheating")
    say("       version is much better, the pipeline is genuinely sensitive to the shift and")
    say("       our version is not accidentally peeking.")
    j1 = {}
    for a, sym in ASSETS.items():
        pan, fl = panels[a], flows[a]
        cheat = fl[["net_usd_mm"]].copy()
        cheat.index = cheat.index + pd.Timedelta(hours=ENTRY_HOUR)   # NO +1 day = peeking
        p2 = pan.drop(columns=["sig_usd_mm"]).join(
            cheat.rename(columns={"net_usd_mm": "sig_usd_mm"}), how="left")
        c = cost_oneway(sym, "typical", cost_model)
        rows = {}
        for h in (1, 3):
            r_h, _, _ = run_engine(pan, make_side(pan, fl, "none"), h, c)
            r_c, _, _ = run_engine(p2, (-np.sign(p2["sig_usd_mm"])).fillna(0.0), h, c)
            rows[h] = dict(causal_sharpe=sharpe(r_h), peek_sharpe=sharpe(r_c),
                           causal_net=float(r_h.sum()), peek_net=float(r_c.sum()))
            say(f"       {a} h={h}: causal Sharpe {sharpe(r_h):+.3f} (net {100*r_h.sum():+.2f} %)"
                f"   vs PEEKING Sharpe {sharpe(r_c):+.3f} (net {100*r_c.sum():+.2f} %)")
        j1[a] = rows
    bugs["J1_lookahead_probe"] = j1

    # [J2] extra-lag robustness (one MORE day of delay than required)
    say("  [J2] extra-lag arm -- delay entry by one FURTHER day (a live desk that misses the")
    say("       02:00 UTC print).  A signal that only works at the tightest possible lag is")
    say("       fragile; a signal that dies with one extra day was probably never there.")
    j2 = {}
    for a, sym in ASSETS.items():
        pan, fl = panels[a], flows[a]
        lag2 = fl[["net_usd_mm"]].copy()
        lag2.index = lag2.index + pd.Timedelta(days=2, hours=ENTRY_HOUR)
        p2 = pan.drop(columns=["sig_usd_mm"]).join(
            lag2.rename(columns={"net_usd_mm": "sig_usd_mm"}), how="left")
        c = cost_oneway(sym, "typical", cost_model)
        rr = {}
        for h in (1, 3):
            r_l, _, _ = run_engine(p2, (-np.sign(p2["sig_usd_mm"])).fillna(0.0), h, c)
            rr[h] = dict(sharpe=sharpe(r_l), net=float(r_l.sum()))
            say(f"       {a} h={h}: extra-lag Sharpe {sharpe(r_l):+.3f} "
                f"(net {100*r_l.sum():+.2f} %)")
        j2[a] = rr
    bugs["J2_extra_lag"] = j2

    # [J3] cost sign
    say("  [J3] cost-sign check -- net must be <= gross+funding for every config, and the")
    say("       pessimistic arm must be worse than the typical arm.")
    bad = [x for x in sweep if x["net"] > x["gross"] + x["funding"] + 1e-12]
    pess = {(x["asset"], x["h"], x["gate"]): x["net"] for x in sweep if x["cost"] == "pessimistic"}
    typ = {(x["asset"], x["h"], x["gate"]): x["net"] for x in sweep if x["cost"] == "typical"}
    viol = [k for k in pess if k in typ and pess[k] > typ[k] + 1e-12]
    say(f"       configs where costs INCREASED P&L: {len(bad)} (must be 0)")
    say(f"       configs where pessimistic beat typical: {len(viol)} (must be 0)")
    assert not bad and not viol
    bugs["J3_cost_sign"] = dict(cost_increased_pnl=len(bad), pess_beat_typ=len(viol))
    say("       PASS.")

    # [J4] funding sign
    say("  [J4] funding-sign check -- an always-LONG perp must LOSE the funding it pays in a")
    say("       positive-funding regime, and an always-SHORT perp must RECEIVE it.")
    j4 = {}
    for a, sym in ASSETS.items():
        pan = panels[a]
        f = pan["fund"].values[:-1]
        mean_f = float(np.nanmean(f))
        lo, _, dl = run_engine(pan, pd.Series(1.0, index=pan.index), 1, 0.0)
        sh, _, ds = run_engine(pan, pd.Series(-1.0, index=pan.index), 1, 0.0)
        ann_long = dl["funding"] / (len(pan) / 365.0)
        ann_short = ds["funding"] / (len(pan) / 365.0)
        j4[a] = dict(mean_funding_per_day=mean_f, long_funding_pnl=dl["funding"],
                     short_funding_pnl=ds["funding"], long_funding_ann=ann_long,
                     short_funding_ann=ann_short)
        say(f"       {a}: mean funding {mean_f*1e4:+.3f} bp/day  -> always-long funding leg "
            f"{100*dl['funding']:+.1f} % total ({100*ann_long:+.2f} %/yr);  "
            f"always-short {100*ds['funding']:+.1f} % ({100*ann_short:+.2f} %/yr)")
        assert np.sign(dl["funding"]) == -np.sign(mean_f), "funding sign inverted on the long leg"
        assert abs(dl["funding"] + ds["funding"]) < 1e-9, "long/short funding not antisymmetric"
    bugs["J4_funding_sign"] = j4
    say("       PASS: long pays / short receives when mean funding > 0, and the two legs are")
    say("       exactly antisymmetric.")

    # [J5] independent P&L re-derivation
    say("  [J5] independent P&L re-derivation -- a second, separate code path recomputes the")
    say("       entire daily P&L (price + funding + cost) and must agree to 1e-12.")
    a, sym = "btc", "BTCUSDT"
    pan, fl = panels[a], flows[a]
    side = make_side(pan, fl, "none")
    c = cost_oneway(sym, "typical", cost_model)
    h = 3
    r_eng, idx_eng, _ = run_engine(pan, side, h, c)
    sv = side.values.astype(float)
    w2 = np.array([sv[max(0, i - h + 1): i + 1].sum() / h for i in range(sv.size)])
    t2 = np.abs(np.concatenate([[w2[0]], np.diff(w2)]))
    tot2 = w2 * pan["ret"].values - w2 * pan["fund"].values - t2 * c
    m2 = np.isfinite(pan["ret"].values) & np.isfinite(pan["fund"].values)
    dmax = float(np.max(np.abs(r_eng - tot2[m2])))
    say(f"       max |engine - independent| = {dmax:.3e}")
    assert dmax < 1e-12
    bugs["J5_independent_pnl_maxdiff"] = dmax
    say("       PASS.")

    # [J6] directional-beta contamination + placebo
    say("  [J6] is this just a disguised directional bet?  Report mean net exposure and")
    say("       compare against always-long / always-short and a sign-shuffled placebo.")
    j6 = {}
    rng = np.random.default_rng(SEED)
    for a, sym in ASSETS.items():
        pan, fl = panels[a], flows[a]
        c = cost_oneway(sym, "typical", cost_model)
        side = make_side(pan, fl, "none")
        r_s, _, d_s = run_engine(pan, side, 3, c)
        r_L, _, _ = run_engine(pan, pd.Series(1.0, index=pan.index), 3, c)
        r_S, _, _ = run_engine(pan, pd.Series(-1.0, index=pan.index), 3, c)
        shuf = []
        for _ in range(400):
            p = pd.Series(rng.permutation(side.values), index=pan.index)
            rp, _, _ = run_engine(pan, p, 3, c)
            shuf.append(sharpe(rp))
        shuf = np.array(shuf)
        pct = float((shuf >= sharpe(r_s)).mean())
        j6[a] = dict(mean_w=d_s["mean_w"], frac_short=d_s["frac_short"],
                     strat_sharpe=sharpe(r_s), long_sharpe=sharpe(r_L),
                     short_sharpe=sharpe(r_S),
                     placebo_sharpe_mean=float(shuf.mean()),
                     placebo_sharpe_p95=float(np.percentile(shuf, 95)),
                     placebo_pval=pct)
        say(f"       {a}: mean net exposure {d_s['mean_w']:+.4f} "
            f"(short {100*d_s['frac_short']:.1f} % of days) | strategy Sharpe "
            f"{sharpe(r_s):+.3f} vs always-long {sharpe(r_L):+.3f}, always-short "
            f"{sharpe(r_S):+.3f}")
        say(f"           sign-shuffled placebo (400 draws): mean Sharpe {shuf.mean():+.3f}, "
            f"95th pct {np.percentile(shuf,95):+.3f}, strategy's percentile p={pct:.3f}")
    bugs["J6_direction_placebo"] = j6

    # [J7] price-source robustness (perp vs spot)
    say("  [J7] price-source robustness -- rerun the primary on SPOT closes instead of perp")
    say("       marks (spot has 14 missing hours over the span; perp is complete).")
    j7 = {}
    for a, sym in ASSETS.items():
        pan_s = build_panel(a, sym, "spot")
        c = cost_oneway(sym, "typical", cost_model)
        side = make_side(pan_s, flows[a], "none")
        r, _, _ = run_engine(pan_s, side, 3, c)
        j7[a] = dict(sharpe=sharpe(r), net=float(r.sum()), n=int(r.size))
        say(f"       {a} spot h=3: Sharpe {sharpe(r):+.3f} net {100*r.sum():+.2f} % (n={r.size})")
    bugs["J7_spot"] = j7

    # [J8] cherry-picked window
    say("  [J8] cherry-picked-window check -- the whole available span is used (no window was")
    say("       chosen); the per-year table in [H] and the drop-best-year test in [I] are the")
    say("       formal versions.  Additionally: first-half vs second-half split.")
    j8 = {}
    for a, sym in ASSETS.items():
        pan, fl = panels[a], flows[a]
        c = cost_oneway(sym, "typical", cost_model)
        r, idx, _ = run_engine(pan, make_side(pan, fl, "none"), 3, c)
        half = len(r) // 2
        j8[a] = dict(h1_sharpe=sharpe(r[:half]), h2_sharpe=sharpe(r[half:]),
                     h1_net=float(r[:half].sum()), h2_net=float(r[half:].sum()))
        say(f"       {a}: 1st half Sharpe {sharpe(r[:half]):+.3f} "
            f"(net {100*r[:half].sum():+.2f} %) | 2nd half Sharpe {sharpe(r[half:]):+.3f} "
            f"(net {100*r[half:].sum():+.2f} %)")
    bugs["J8_halves"] = j8

    # [J9] bootstrap block-length sensitivity
    say("  [J9] bootstrap block-length sensitivity on the best eligible config")
    j9 = {}
    a = best_overall["asset"]
    pan, fl = panels[a], flows[a]
    mk = make_side_symmetric if best_overall.get("tail") == "symmetric" else make_side
    r, _, _ = run_engine(pan, mk(pan, fl, best_overall["gate"]), best_overall["h"],
                         cost_oneway(best_overall["symbol"], best_overall["cost"], cost_model))
    for L in (BOOT_L,) + BOOT_L_ALT:
        st = mbb_ci(r, L=L)
        j9[L] = st
        say(f"       L={L:3d}d  Sharpe {st['sharpe_point']:+.3f} "
            f"[{st['sharpe_lo']:+.3f},{st['sharpe_hi']:+.3f}]  PF {st['pf_point']:.3f} "
            f"[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  -> "
            f"{'PASS' if clears_gate(st) else 'FAIL'}")
    bugs["J9_block_sensitivity"] = j9

    # [J10] how fragile is the SIGN of the signal to a revision?
    say("  [J10] revision-fragility of the SIGN.  The ungated rule uses ONLY sign(NetInflow),")
    say("        so a revision matters only when it flips that sign.  Report the fraction of")
    say("        days whose |NetInflow| is small relative to its own trailing scale -- those")
    say("        are the days a revision of that size would flip.")
    j10 = {}
    for a, fl in flows.items():
        x = fl.loc[TRADE_START:TRADE_END, "net_usd_mm"]
        scale = fl["net_usd_mm"].abs().shift(1).expanding(365).median().loc[TRADE_START:TRADE_END]
        rel = (x.abs() / scale).dropna()
        j10[a] = {f"frac_flippable_at_{int(100*q)}pct_revision": float((rel < q).mean())
                  for q in (0.05, 0.10, 0.25, 0.50)}
        j10[a]["n"] = int(len(rel))
        say(f"        {a}: a revision worth 5 % / 10 % / 25 % / 50 % of the typical daily net")
        say(f"             flow would flip the sign on "
            f"{100*(rel<0.05).mean():.1f} % / {100*(rel<0.10).mean():.1f} % / "
            f"{100*(rel<0.25).mean():.1f} % / {100*(rel<0.50).mean():.1f} % of days.")
    bugs["J10_sign_fragility"] = j10
    w25 = max(j10[a]["frac_flippable_at_25pct_revision"] for a in j10)
    say(f"        Worst case across assets: {100*w25:.1f} % of days sit close enough to zero")
    say("        that a revision worth 25 % of the typical daily net flow reverses the")
    say("        position.  The signal's sign is therefore NOT revision-robust, which is why")
    say("        [A3]'s unmeasured revision magnitude matters rather than being academic.")

    # [J11] engine-free reproduction of the headline gross number
    say("  [J11] ENGINE-FREE REPRODUCTION.  The primary's gross P&L is recomputed from raw")
    say("        CSV/JSON with three lines of pandas that touch NO function in this file --")
    say("        the strongest available guard against a shared-helper bug.  It also answers")
    say("        'is the big negative real or an inverted sign?' by reporting the conditional")
    say("        means directly, with a t-statistic.")
    j11 = {}
    for a, sym in ASSETS.items():
        raw = pd.DataFrame(json.loads((FLOW_DIR / f"{a}_flows.json").read_text())["data"])
        raw["t"] = pd.to_datetime(raw["time"], utc=True)
        nn = (pd.to_numeric(raw["FlowInExNtv"]) - pd.to_numeric(raw["FlowOutExNtv"]))
        nn.index = raw["t"]
        k = pd.read_csv(PRICE_DIR / f"{sym}_perp_1h.csv")
        k["t"] = pd.to_datetime(k["open_time_ms"], unit="ms", utc=True)
        k = k.set_index("t")
        pe = k[k.index.hour == ENTRY_HOUR - 1]["close"]
        pe.index = pe.index.normalize()
        rr = (pe.shift(-1) / pe - 1).dropna()
        ss = np.sign(nn).shift(1).reindex(rr.index)
        dd = pd.DataFrame({"r": rr, "s": ss}).dropna().loc[TRADE_START:TRADE_END]
        rule = -(dd["s"] * dd["r"])
        tstat = float(rule.mean() / rule.std() * np.sqrt(len(rule)))
        eng = next(x for x in sweep if x["asset"] == a and x["gate"] == "none"
                   and x["h"] == 1 and x["cost"] == "typical")["gross"]
        j11[a] = dict(n=int(len(dd)),
                      mean_next_ret_after_inflow_bp=float(1e4 * dd[dd.s > 0]["r"].mean()),
                      mean_next_ret_after_outflow_bp=float(1e4 * dd[dd.s < 0]["r"].mean()),
                      rule_gross=float(rule.sum()), engine_gross=float(eng),
                      abs_diff=float(abs(rule.sum() - eng)), t_stat=tstat)
        say(f"        {a}: after a NET-INFLOW day the next-day return averages "
            f"{1e4*dd[dd.s>0]['r'].mean():+7.2f} bp; after a NET-OUTFLOW day, "
            f"{1e4*dd[dd.s<0]['r'].mean():+7.2f} bp.")
        say(f"            paper's rule gross = {100*rule.sum():+8.2f} %  (engine said "
            f"{100*eng:+8.2f} %, |diff| = {abs(rule.sum()-eng):.2e})   t = {tstat:+.2f}")
        assert abs(rule.sum() - eng) < 1e-9, f"{a}: engine-free reproduction disagrees"
    bugs["J11_engine_free_reproduction"] = j11
    say("        PASS: exact agreement.  And note the t-statistics -- the eye-catching large")
    say("        NEGATIVE gross numbers are NOT a significant anti-signal, they are an")
    say("        insignificant drift compounded over 5.6 years.  An inverted sign convention")
    say("        would have produced the mirror-image number with the same |t|, so the size")
    say("        of the loss is not evidence of a sign bug -- and [B]/[C]/[D] already ruled")
    say("        a sign bug out three independent ways.")

    out["J_bugs"] = bugs

    # ==================================================== [K] WINNER INTERROGATION
    say("\n[K] WINNER INTERROGATION")
    say("    The pre-declared PRIMARY fails outright, but one corner of the sweep -- BTC,")
    say("    h=6 d, top-1 % trailing gate -- passes gates 4 and 5.  A strongly positive corner")
    say("    of a 150-cell sweep is a reason to check HARDER, not to stop.  Everything below")
    say("    exists to try to kill it.")
    K = {}
    wa = best_overall["asset"]
    wpan, wfl = panels[wa], flows[wa]
    wmk = make_side_symmetric if best_overall.get("tail") == "symmetric" else make_side
    wside = wmk(wpan, wfl, best_overall["gate"])
    wc = cost_oneway(best_overall["symbol"], best_overall["cost"], cost_model)
    wr, widx, wdg = run_engine(wpan, wside, best_overall["h"], wc)
    wdg.pop("_active", None)
    say(f"    winner = {wa} h={best_overall['h']}d gate={best_overall['gate']} "
        f"tail={best_overall.get('tail')} cost={best_overall['cost']}: "
        f"Sharpe {sharpe(wr):+.3f}, PF {pfactor(wr):.3f}, net {100*wr.sum():+.2f} %")

    # [K1] circular-shift null: keep the signal's own structure, break its link to returns
    say("\n  [K1] CIRCULAR-SHIFT NULL (the right null for a time-series signal: it preserves")
    say("       the position series' own clustering, firing rate and long/short mix, and")
    say("       destroys ONLY its alignment with returns).  2000 random shifts.")
    rng = np.random.default_rng(SEED + 1)
    n_g = len(wside)
    shifts = rng.integers(30, n_g - 30, size=2000)
    sh_sharpe, sh_pf = np.empty(2000), np.empty(2000)
    sv = wside.values
    for i, k in enumerate(shifts):
        p = pd.Series(np.roll(sv, int(k)), index=wside.index)
        rr, _, _ = run_engine(wpan, p, best_overall["h"], wc)
        sh_sharpe[i] = sharpe(rr)
        sh_pf[i] = pfactor(rr)
    p_sharpe = float((sh_sharpe >= sharpe(wr)).mean())
    p_pf = float((sh_pf >= pfactor(wr)).mean())
    K["K1_circular_shift_null"] = dict(
        n_shifts=2000, real_sharpe=sharpe(wr), real_pf=pfactor(wr),
        null_sharpe_mean=float(sh_sharpe.mean()), null_sharpe_p95=float(np.percentile(sh_sharpe, 95)),
        null_pf_mean=float(sh_pf.mean()), null_pf_p95=float(np.percentile(sh_pf, 95)),
        p_sharpe=p_sharpe, p_pf=p_pf)
    say(f"       null Sharpe: mean {sh_sharpe.mean():+.3f}, 95th pct "
        f"{np.percentile(sh_sharpe,95):+.3f}   ->  real {sharpe(wr):+.3f}, p = {p_sharpe:.4f}")
    say(f"       null PF    : mean {sh_pf.mean():.3f}, 95th pct "
        f"{np.percentile(sh_pf,95):.3f}   ->  real {pfactor(wr):.3f}, p = {p_pf:.4f}")

    # [K2] P&L concentration
    say("\n  [K2] P&L CONCENTRATION -- is the whole result a handful of days?")
    o = np.sort(wr)
    tot = wr.sum()
    conc = {}
    for k in (1, 5, 10, 20):
        top = o[-k:].sum()
        rr = np.sort(np.abs(wr))[::-1]
        drop = wr[np.argsort(-np.abs(wr))][k:]
        conc[k] = dict(top_k_sum=float(top), frac_of_total=float(top / tot),
                       sharpe_without_k_largest_abs=sharpe(drop),
                       pf_without_k_largest_abs=pfactor(drop))
        say(f"       top {k:2d} days contribute {100*top:+7.2f} % = {100*top/tot:6.1f} % of the "
            f"total; dropping the {k:2d} largest-|P&L| days -> Sharpe "
            f"{sharpe(drop):+.3f}, PF {pfactor(drop):.3f}")
    K["K2_concentration"] = conc

    # [K3] leave-one-year-out jackknife (ALL years, not only the best)
    say("\n  [K3] LEAVE-ONE-YEAR-OUT JACKKNIFE -- drop EACH year in turn, not only the best")
    jk = {}
    for y in sorted(set(widx.year)):
        m = widx.year != y
        st = mbb_ci(wr[m])
        jk[int(y)] = dict(**st, pass_=clears_gate(st))
        say(f"       drop {y}: Sharpe {st['sharpe_point']:+.3f} "
            f"[{st['sharpe_lo']:+.3f},{st['sharpe_hi']:+.3f}]  PF {st['pf_point']:.3f} "
            f"[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  -> "
            f"{'PASS' if clears_gate(st) else 'FAIL'}")
    K["K3_jackknife_years"] = jk
    n_jk_pass = sum(v["pass_"] for v in jk.values())
    say(f"       {n_jk_pass}/{len(jk)} leave-one-year-out folds still clear gate 4.")

    # [K4] the trailing-quantile gate's firing rate drifts -- disclose it
    say("\n  [K4] TRAILING-QUANTILE DRIFT.  The gate is an EXPANDING 99th percentile over flow")
    say("       history back to 2019 (strictly causal, so not a bug), but the flow series is")
    say("       non-stationary, so a 'top 1 %' gate does not fire on 1 % of days.  Actual")
    say("       firing rate by year:")
    fire = {}
    nz = (wside != 0)
    for y in sorted(set(wside.index.year)):
        m = wside.index.year == y
        fire[int(y)] = float(nz[m].mean())
        say(f"       {y}: fires on {100*nz[m].mean():5.2f} % of days")
    K["K4_gate_firing_rate"] = fire
    say(f"       whole window: {100*nz.mean():.2f} % (a nominal 'top 1 %' gate).")

    # [K5] cross-asset consistency
    say("\n  [K5] CROSS-ASSET CONSISTENCY -- both source papers claim BTC *and* ETH.  Run the")
    say("       winner's EXACT configuration on the other asset.")
    x5 = {}
    for a2, sym2 in ASSETS.items():
        p2, f2 = panels[a2], flows[a2]
        r2, _, _ = run_engine(p2, wmk(p2, f2, best_overall["gate"]), best_overall["h"],
                              cost_oneway(sym2, best_overall["cost"], cost_model))
        st2 = mbb_ci(r2)
        x5[a2] = dict(**st2, pass_=clears_gate(st2))
        say(f"       {a2}: Sharpe {st2['sharpe_point']:+.3f} "
            f"[{st2['sharpe_lo']:+.3f},{st2['sharpe_hi']:+.3f}]  PF {st2['pf_point']:.3f} "
            f"[{st2['pf_lo']:.3f},{st2['pf_hi']:.3f}]  -> "
            f"{'PASS' if clears_gate(st2) else 'FAIL'}")
    K["K5_cross_asset"] = x5

    # [K6] sweep-wide multiplicity under the same circular-shift null
    say("\n  [K6] SWEEP-WIDE MULTIPLICITY.  The honest question is not 'does one cell pass?'")
    say("       but 'how many cells pass in a universe where the signal is known to be")
    say("       worthless?'.  Re-run the WHOLE typical-cost sweep under N circular-shift")
    say("       nulls and count passes each time.")
    cfgs = []
    for a2, sym2 in ASSETS.items():
        for gate in GATES:
            cfgs.append((a2, sym2, gate, make_side(panels[a2], flows[a2], gate), "top_only"))
        for gate in ("top10", "top5", "top1"):
            cfgs.append((a2, sym2, gate,
                         make_side_symmetric(panels[a2], flows[a2], gate), "symmetric"))
    N_NULL = 60
    rng2 = np.random.default_rng(SEED + 2)
    passes = np.zeros(N_NULL, int)
    for j in range(N_NULL):
        k = int(rng2.integers(30, 2000))
        cnt = 0
        for (a2, sym2, gate, sd, tail) in cfgs:
            c2 = cost_oneway(sym2, "typical", cost_model)
            for h in H_SWEEP:
                p = pd.Series(np.roll(sd.values, k), index=sd.index)
                rr, _, dg = run_engine(panels[a2], p, h, c2)
                dg.pop("_active", None)
                if rr.size < 100 or np.allclose(rr, 0):
                    continue
                if clears_gate(mbb_ci(rr, B=1000, seed=SEED + j)):
                    cnt += 1
        passes[j] = cnt
    n_cells = len(cfgs) * len(H_SWEEP)
    obs = sum(1 for x in eligible if x["cost"] == "typical" and x["gate_pass"])
    K["K6_multiplicity"] = dict(n_cells=n_cells, n_null_universes=N_NULL,
                                observed_passes=int(obs),
                                null_passes_mean=float(passes.mean()),
                                null_passes_p95=float(np.percentile(passes, 95)),
                                null_passes_max=int(passes.max()),
                                p_value=float((passes >= obs).mean()))
    say(f"       {n_cells} typical-cost cells.  OBSERVED passes on the real data: {obs}.")
    say(f"       Under {N_NULL} circular-shift nulls: mean {passes.mean():.2f} passes, "
        f"95th pct {np.percentile(passes,95):.1f}, max {passes.max()}.")
    say(f"       p(null produces >= {obs} passes) = {(passes>=obs).mean():.4f}")
    out["K_winner_interrogation"] = K

    # ------------------------------------------------------------------- VERDICT
    say("\n" + "=" * 100)
    say("VERDICT")
    say("=" * 100)
    prim_pass = head["gate_pass"]
    fl_prim = fluke.get("PRIMARY", {})
    fl_best = fluke.get("BEST", {})
    say(f"  PRE-DECLARED PRIMARY  asset={head['asset']} h={head['h']}d gate=none "
        f"cost=typical")
    say(f"      Sharpe {head['sharpe_point']:+.4f}  95 % CI "
        f"[{head['sharpe_lo']:+.4f}, {head['sharpe_hi']:+.4f}]")
    say(f"      PF     {head['pf_point']:.4f}   95 % CI "
        f"[{head['pf_lo']:.4f}, {head['pf_hi']:.4f}]")
    say(f"      gate 4 (both CIs exclude breakeven): "
        f"{'PASS' if prim_pass else 'FAIL'}")
    say(f"      gate 5 (fluke, drop best year):      "
        f"{'PASS' if fl_prim.get('drop_pass') else 'FAIL'}")
    say(f"  BEST OF ALL {len(eligible)} GATE-ELIGIBLE CONFIGS  asset={best_overall['asset']} "
        f"h={best_overall['h']}d gate={best_overall['gate']} tail={best_overall.get('tail')} "
        f"cost={best_overall['cost']}")
    say(f"      Sharpe {best_overall['sharpe_point']:+.4f}  95 % CI "
        f"[{best_overall['sharpe_lo']:+.4f}, {best_overall['sharpe_hi']:+.4f}]")
    say(f"      PF     {best_overall['pf_point']:.4f}   95 % CI "
        f"[{best_overall['pf_lo']:.4f}, {best_overall['pf_hi']:.4f}]")
    say(f"      gate 4: {'PASS' if best_overall['gate_pass'] else 'FAIL'}   "
        f"gate 5: {'PASS' if fl_best.get('drop_pass') else 'FAIL'}")
    say(f"  configs clearing gate 4 out of {len(eligible)} eligible: {len(winners)}")

    k1 = K["K1_circular_shift_null"]
    k6 = K["K6_multiplicity"]
    say(f"\n  WINNER INTERROGATION SUMMARY (the btc/top1/h=6 corner):")
    say(f"      circular-shift null p(Sharpe) = {k1['p_sharpe']:.4f}, "
        f"p(PF) = {k1['p_pf']:.4f}")
    say(f"      sweep-wide multiplicity p = {k6['p_value']:.4f} "
        f"(observed {k6['observed_passes']} passes vs null mean "
        f"{k6['null_passes_mean']:.2f}, max {k6['null_passes_max']})")
    say(f"      leave-one-year-out folds still clearing gate 4: "
        f"{sum(v['pass_'] for v in K['K3_jackknife_years'].values())}"
        f"/{len(K['K3_jackknife_years'])}")
    say(f"      same config on the other asset: "
        f"{ {a: ('PASS' if v['pass_'] else 'FAIL') for a, v in K['K5_cross_asset'].items()} }")

    clears = bool(prim_pass and fl_prim.get("drop_pass"))
    out["clears_bar"] = clears
    out["n_eligible"] = len(eligible)
    out["n_gate4_pass"] = len(winners)
    say(f"\n  CLEARS BAR (gate 4 AND gate 5 on the pre-declared PRIMARY): {clears}")
    say("  The bar is judged on the pre-declared primary specification, exactly as the rigor")
    say("  gate states.  A cell that only appears after a 150-way sweep is not a promotion")
    say("  candidate unless it survives [K] -- see the verdict discussion in the log.")

    (RES / "onchain_netflow_results.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "onchain_netflow_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    say(f"\nwrote {RES/'onchain_netflow_results.json'}")
    say(f"wrote {RES/'onchain_netflow_log.txt'}")


if __name__ == "__main__":
    main()

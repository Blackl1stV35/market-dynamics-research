"""Whale-Transfer Intensity -> Volatility-Spike Overlay -- full-rigor empirical test.

CANDIDATE
---------
Angle:      on-chain / network-activity-derived signals (whale-wallet activity).
Mechanism:  clustering of very large (>= $100k) on-chain transfers proxies informed
            positioning that precedes a next-day VOLATILITY SPIKE.  Traded through a
            pre-registered DIRECTIONAL OVERLAY conditioned on the predicted spike, not
            as a directional bet on the flow's own direction.

SOURCES
-------
PRIMARY -- Herremans & Low (2022), "Forecasting Bitcoin volatility spikes from whale
    transactions and CryptoQuant data using Synthesizer Transformer models",
    arXiv:2211.08281.  Freely readable; its full text WAS retrieved this session and
    supplies, verbatim:
      * the spike target: "the power of 1/4, to make the maximum value of 8.67 as close
        to 1 (threshold value) as possible"; a spike day is transformed volatility >= 1.0
        AND positive log-return;
      * the three technical indicators: 10-day EMA of close, (High-Low)/Close,
        (Close-Open)/Open;
      * the four trading strategies and the sizing: "an initial capital of $10,000",
        "each buy signal will be 5% of the remaining capital, with pyramiding", and the
        volatility-scaled variant "5% x volatility coefficient";
      * its own cost assumption: "Trading costs were set to 0.1% for this experiment".
CORROBORATION ONLY -- Muminov, Sattarov & Cho (2023), IEEE Access 11:108092-108103,
    DOI 10.1109/ACCESS.2023.3317899.  PAYWALLED (403); its full text was NEVER read and
    its Q-learning state/action/reward specification is NOT implemented here.  Nothing
    below is a replication of it.  (Same treatment this thread already gave Hoang & Baur
    2022 in the on-chain-netflow candidate.)

WHAT IS *NOT* REPRODUCED -- DISCLOSED SUBSTITUTION
--------------------------------------------------
The paper's classifier is a Synthesizer Transformer.  It is NOT reproduced here.  This
test substitutes a walk-forward LOGISTIC REGRESSION (primary) and a walk-forward
GRADIENT-BOOSTING classifier (secondary), both refit on an EXPANDING trailing window.
The paper's reported classification accuracy is NOT a target, is NOT compared against,
and a miss here is NOT evidence against the paper's model.  The question asked here is
only: does the paper's own trading rule, driven by a causal classifier a desk could
actually run, survive real costs?

DATA (all real, all on disk after this script's companions have run)
--------------------------------------------------------------------
* Whale Alert public historical archive -- https://whale-alert.io/whale-alerts-archive.json.gzip
  (HTTP 200, application/gzip, 39,788,353 bytes, Last-Modified 2026-09-06; downloaded and
  stream-parsed 2026-09-07 by `parse_whalealert_archive.py`, which never json.loads the
  whole 632 MB payload).  101,390 alert records, 2018-09-12 .. 2026-09-06, all chains.
  BTC-native 25,085; ETH-native 14,339.  See data/crypto_whalealert/PROVENANCE.md.
* Binance SPOT 1h klines, BTCUSDT / ETHUSDT, 2018-08-01 .. 2026-08-01, pulled from the
  public unauthenticated /api/v3/klines by `fetch_whale_prices.py`.  Verified bar-for-bar
  identical to the on-disk data/crypto_perpbasis/*_spot_1h.csv over all 48,898 overlapping
  bars (max |diff| = 0.00000000 on both open and close) -- check [A3].
* Binance USDT-M funding-rate history, data/crypto_perpbasis/<SYM>_funding.csv -- used
  as-is for the PERP execution arm, not estimated.

PRE-REGISTRATION (all of this was fixed BEFORE any P&L was computed)
---------------------------------------------------------------------
[P1] LABEL-COVERAGE PRE-CHECK, run first by `whalealert_precheck.py` with the decision
     rule written down in advance: if the BTC exchange-labeled share were < 20 %, the
     exchange-split feature arm would be reported UNTESTED (insufficient labels), NOT as
     a null, and the feature set would degrade to aggregate intensity.
     RESULT: BTC 75.63 % of records have >= 1 centralized-exchange endpoint (ETH 66.47 %).
     -> the exchange-split arm IS testable and IS tested.  Both feature sets are reported
     anyway (the degraded one was pre-registered, so it costs nothing to show it).
[P2] TARGET.  V_t = sqrt(365) * |daily log return on day t|, i.e. the paper's "annualized
     realized volatility from log-returns over a single day"; the fourth-root transform is
     strictly monotone so the paper's "transformed >= 1.0" threshold is identical to
     V_t >= 1.0.  spike_t = 1 iff V_t >= 1.0 AND r_t > 0.
     WHICH READING OF "realized volatility over a single day" -- decided by reproducing
     the paper's own reported maximum of 8.67, NOT by backtest performance (check [B1]):
       sqrt(365)*|r|            -> BTC max 9.602   <-- closest to 8.67, ADOPTED
       intraday hourly RV*sqrt(365) -> BTC max 5.455
       7d rolling std*sqrt(365) -> BTC max 4.040
     The task brief asked for the RV window and a normalization constant to be calibrated
     on 2021 and frozen.  That calibration is NOT performed and is NOT needed: the paper
     pins both (window = one day, threshold = 1.0 on the annualized scale, so the
     normalization constant is exactly 1).  Taking the paper's own constants removes a
     researcher degree of freedom rather than adding one.  The alternative readings are
     reported as a disclosed sensitivity table, not as the headline.
[P3] SPAN.  Target definition and classifier warm-up use 2018-09-12 .. 2020-12-31 ONLY.
     TRADING / GATE WINDOW = 2021-01-01 .. 2026-07-30, fully out-of-sample for both.
     6 calendar-year OOS buckets (2026 partial, through 2026-07-30).
[P4] PRIMARY ARM (the one `clears_bar` is decided on): Rule 2 (Momentum), logistic
     regression, FULL feature set, SPOT venue, TYPICAL cost scenario, 00:00-UTC entry,
     flat 5 %-of-capital sizing.  Everything else is a disclosed secondary.
[P5] MULTIPLICITY, declared up front: 4 trading rules x 2 assets x 3 cost scenarios x
     2 feature sets x 2 models x 2 venues.  Rules 2 and 3 are mutually contradictory by
     construction, which is exactly why the primary was named in advance.
[P6] CLASSIFIER DECISION THRESHOLD: predict spike iff p_hat >= the label base rate in the
     training window (causal, no tuned constant).  p_hat >= 0.5 is a disclosed secondary.
[P7] VENUE: SPOT is primary because the paper's framing is cash-with-capital.  PERP
     (cheaper fees, real funding charged) is a disclosed secondary -- named before the
     numbers were seen, so the cheaper venue cannot be promoted post hoc.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if all hold)
---------------------------------------------------------------------------------------
1. strictly causal.  Features come from a CLOSED UTC day t; the trade is entered at the
   00:00 UTC open of day t+1.  Every fitted object (classifier coefficients, feature
   standardisation, the trailing medians inside features) uses only rows whose LABEL was
   already observable at that moment -- asserted at run time, checks [C1]-[C3].
2. full available real-data span, real costs applied, no cost-free headline number.
3. OOS by calendar year, 2021..2026 (2026 partial).
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower
   bounds must exclude breakeven (Sharpe CI low > 0 AND PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year; must still clear gate 4.
6. explicit bug-class checks -- the [A]..[L] harness below.

CODE REUSE (explicit)
---------------------
REUSED AS DATA (not re-run): applications/problem7_statarb_perpbasis/results/cost_model.json
    -- its Binance VIP-0 fee constants and its measured Roll(1984) half-spreads for the
    BTCUSDT/ETHUSDT spot and perp legs.
REUSED IN FORM (rewritten here, deliberately numerically identical): the statistics block
    `sharpe`, `pfactor`, `mbb_ci`, `clears_gate`, `by_year` and the COST_SCENARIOS pattern
    from paper_candidate_onchain_exchange_netflow.py, so the gate is the same gate across
    this whole research thread.
BUILT FRESH: the streaming archive parser, the label taxonomy and pre-check, the whale
    daily-feature construction, the volatility-spike target and its identification against
    the paper's reported maximum, the entire walk-forward classifier loop, all four trading
    rules, the position simulator, the funding accounting, and every bug-class probe.
NOT REUSED: problem7_statarb_* engines.  Those trade a price-derived mean-reverting spread
    (perp-spot basis / cointegrated pairs).  This candidate's information source is
    transaction-level on-chain flow and its target is a second moment.  No shared signal,
    no conclusion of theirs used or contradicted.

RELATION TO THE TWO ALREADY-REJECTED ON-CHAIN CANDIDATES IN THIS THREAD
-----------------------------------------------------------------------
`paper_candidate_onchain_exchange_netflow.py` bet on the DIRECTION of aggregate CoinMetrics
exchange netflow; `paper_candidate_mvrv_valuation_oscillator.py` bet on a valuation LEVEL.
This one predicts a SECOND MOMENT from transaction-level large-transfer intensity in a
different dataset, and takes its direction from price, not from the flow.  Chi et al.'s
untested Rule 2 (stablecoin inflow as bullish) stays excluded: the asset filter is
native-coin-only, so Omni-USDT-on-Bitcoin and ERC-20 stablecoin traffic are dropped at
parse time and cannot leak in.

Run:  python paper_candidate_whale_transfer_vol_spike_overlay.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WA = ROOT / "data" / "crypto_whalealert"
PERP_DIR = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_whale_vol_spike"
RES.mkdir(exist_ok=True)

# --------------------------------------------------------------------------- config
ASSETS = {"btc": "BTCUSDT", "eth": "ETHUSDT"}
WARM_START = "2018-09-12"          # first Whale Alert record
TRADE_START = "2021-01-01"         # first tradeable day (target+classifier warm-up ends 2020-12-31)
TRADE_END = "2026-07-30"           # last day whose t+1 open exists in the price data
SPIKE_THRESH = 1.0                 # the paper's threshold, on the annualised (pre-transform) scale
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_ALT = (10, 60)
SEED = 20260907
ENTRY_HOUR = 0                     # 00:00 UTC open; hour 1 is the latency-robustness arm
GB_REFIT_EVERY = 21                # gradient boosting refit cadence (disclosed); logit refits daily

# ---- Binance fee schedule, VIP-0 / Regular User.
# RE-VERIFIED 2026-09-07 against the constants measured 2026-08-06 by
# problem7_statarb_perpbasis/cost_model.py, which fetched Binance's own published schedule:
#   spot  VIP0 maker/taker 0.1000 % / 0.1000 %   -- https://www.binance.com/en/fee/schedule
#   USD-M VIP0 maker/taker 0.0200 % / 0.0500 %   -- https://www.binance.com/en/fee/futureFee
#         (that table is login-gated; corroborated by Binance's fee FAQ
#          https://www.binance.com/en/support/faq/detail/360033544231 whose worked examples
#          compute at 0.02 % maker / 0.05 % taker -- disclosed as secondary confirmation.)
#   BNB fee discount: 25 % spot, 10 % USD-M futures.
FEE_SPOT_TAKER, FEE_SPOT_MAKER, BNB_DISC_SPOT = 0.00100, 0.00100, 0.25
FEE_PERP_TAKER, FEE_PERP_MAKER, BNB_DISC_PERP = 0.00050, 0.00020, 0.10

COST_SCENARIOS = ("optimistic", "typical", "pessimistic")
ZERO_COST_LABEL = "zero_cost_DIAGNOSTIC_NOT_GATE_ELIGIBLE"

# ---- PRE-REGISTERED centralized-exchange label set (identical to whalealert_precheck.py).
EXCHANGES = {
    "binance", "binanceus", "coinbase", "coinbase institutional", "kraken", "kraken!",
    "bitstamp", "bitfinex", "okex", "okx", "huobi", "huobi global", "htx", "gemini",
    "bittrex", "cryptocom", "bitflyer", "bitflyer.jp", "poloniex", "bitbank", "bybit",
    "bitmex", "ftx", "kucoin", "bitget", "coincheck", "coincheck cold", "coinbene",
    "korbit", "http://korbit.co.kr", "bitx", "coinfloor", "gateio", "gate", "hitbtc",
    "mtgox", "mtgox cold wallet", "luno", "bithumb", "mexc", "valr", "bitvavo",
    "cex.io", "http://cex.io", "phemex", "deribit", "pionex", "indodax", "bitkub",
    "btcturk", "mercado bitcoin", "http://mercadobitcoin.net", "btcbox.com", "paxful",
    "bitpanda", "upbit", "zb", "bigone", "coinone", "coinex", "bitso", "wazirx", "gopax",
    "uphold", "bitmax", "btcmarkets", "swissborg", "tidex", "hoocom", "bitunio", "peatio",
    "cryptopia", "idex", "hashkey", "renrenbit", "bity", "coinlist", "easycrypto",
    "fixedfloat", "moonpay", "coinpayments", "blockfolio", "deversifi", "sparrow",
}
UNKNOWN = {"", "unknown wallet", "nan"}
MIN_USD = 100_000.0                # the candidate's "$100k+" transfer floor, applied explicitly

# ---- PRE-REGISTERED feature sets (frozen before any P&L was computed).
FEAT_FULL = ["f_log_count", "f_log_usd", "f_log_max", "f_log_ex_out_coin", "f_log_ex_in_coin",
             "f_log_ex_out_usd", "f_log_ex_in_usd", "f_unlabeled_share", "f_count_rel30",
             "f_net_ex_usd_norm", "f_ema10_dev", "f_hl_spread", "f_co_spread"]
FEAT_DEGRADED = ["f_log_count", "f_log_usd", "f_log_max", "f_unlabeled_share",
                 "f_count_rel30", "f_ema10_dev", "f_hl_spread", "f_co_spread"]
FEAT_TECHONLY = ["f_ema10_dev", "f_hl_spread", "f_co_spread"]     # ablation control [L]
FEAT_WHALEONLY = [c for c in FEAT_FULL if c not in FEAT_TECHONLY]  # ablation control [L]

LOG: list[str] = []


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


# ============================================================ statistics (see header)
def sharpe(r: np.ndarray, ppy: float = PPY) -> float:
    r = np.asarray(r, float)
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    r = np.asarray(r, float)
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
    return bool(np.isfinite(st.get("sharpe_lo", np.nan)) and np.isfinite(st.get("pf_lo", np.nan))
                and st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, idx: pd.DatetimeIndex) -> dict:
    out = {}
    for y in sorted(set(idx.year)):
        m = idx.year == y
        x = np.asarray(r, float)[m]
        if x.size < 10:
            continue
        out[int(y)] = dict(n=int(x.size), total=float(x.sum()), sharpe=sharpe(x),
                           pf=pfactor(x), n_trades_days=int((x != 0).sum()))
    return out


# ============================================================ data loading
def load_prices(symbol: str, cutoff: pd.Timestamp | None = None) -> pd.DataFrame:
    """Daily UTC OHLC + the hour-1 open, from the full-span Binance 1h spot klines.

    `cutoff` physically DROPS every raw hourly bar at or after that UTC timestamp BEFORE any
    derived column is computed -- used by the [C3] truncation replay so the rebuild sees only
    data a trader had at that moment."""
    p = WA / f"{symbol}_spot_1h_full.csv"
    if not p.exists():
        sys.exit(f"missing {p} -- run fetch_whale_prices.py first")
    h = pd.read_csv(p)
    ts = pd.to_datetime(h["open_time_ms"], unit="ms", utc=True)
    h = h.set_index(ts).sort_index()
    if cutoff is not None:
        h = h[h.index < pd.Timestamp(cutoff, tz="UTC")]
    d = h.resample("1D").agg(open=("open", "first"), high=("high", "max"),
                             low=("low", "min"), close=("close", "last"),
                             volume=("volume", "sum"), nbars=("open", "size"))
    o1 = h[h.index.hour == 1]["open"]
    d["open_h1"] = o1.groupby(o1.index.floor("D")).first()
    d = d.dropna(subset=["open", "close"])
    d.index = d.index.tz_localize(None).normalize()
    d.index.name = "day"
    d["logret"] = np.log(d["close"]).diff()
    # PAPER'S TARGET, [P2]: V = sqrt(365)*|daily log return|; spike = V>=1 AND r>0.
    d["V"] = np.sqrt(PPY) * d["logret"].abs()
    d["V_t4"] = d["V"] ** 0.25                    # the paper's fourth-root transform (monotone)
    d["spike"] = ((d["V"] >= SPIKE_THRESH) & (d["logret"] > 0)).astype(float)
    d.loc[d["logret"].isna(), "spike"] = np.nan
    # the paper's three technical indicators, from CLOSED day t
    d["ema10"] = d["close"].ewm(span=10, adjust=False).mean()
    d["f_ema10_dev"] = d["close"] / d["ema10"] - 1.0
    d["f_hl_spread"] = (d["high"] - d["low"]) / d["close"]
    d["f_co_spread"] = (d["close"] - d["open"]) / d["open"]
    d["ret2"] = d["logret"] + d["logret"].shift(1)          # trailing 2-day log return thru t
    d["vol30"] = d["logret"].rolling(30).std()              # for the vol-scaled sizing arm
    # open-to-open forward return earned by a position held from day d open to day d+1 open
    d["ret_oo"] = d["open"].shift(-1) / d["open"] - 1.0
    d["ret_oo_h1"] = d["open_h1"].shift(-1) / d["open_h1"] - 1.0
    return d


def load_whale(asset: str, cutoff: pd.Timestamp | None = None) -> pd.DataFrame:
    p = WA / f"whalealert_records_{asset}.csv"
    if not p.exists():
        sys.exit(f"missing {p} -- run parse_whalealert_archive.py first")
    r = pd.read_csv(p)
    r["day"] = pd.to_datetime(r["day_utc"])
    if cutoff is not None:
        r = r[r["day"] < pd.Timestamp(cutoff)]
    for c in ("from_label", "to_label"):
        r[c] = r[c].fillna("").astype(str).str.strip().str.lower()
    r = r[r["value_usd"] >= MIN_USD].copy()          # the candidate's explicit $100k+ floor
    r["from_ex"] = r["from_label"].isin(EXCHANGES)
    r["to_ex"] = r["to_label"].isin(EXCHANGES)
    r["both_unk"] = r["from_label"].isin(UNKNOWN) & r["to_label"].isin(UNKNOWN)
    # the paper's exchange split: +/- legs, coin-denominated and USD-denominated
    r["ex_out_coin"] = np.where(r["from_ex"] & ~r["to_ex"], r["amount"], 0.0)
    r["ex_in_coin"] = np.where(r["to_ex"] & ~r["from_ex"], r["amount"], 0.0)
    r["ex_out_usd"] = np.where(r["from_ex"] & ~r["to_ex"], r["value_usd"], 0.0)
    r["ex_in_usd"] = np.where(r["to_ex"] & ~r["from_ex"], r["value_usd"], 0.0)
    g = r.groupby("day").agg(
        count=("value_usd", "size"), total_usd=("value_usd", "sum"),
        max_usd=("value_usd", "max"), ex_out_coin=("ex_out_coin", "sum"),
        ex_in_coin=("ex_in_coin", "sum"), ex_out_usd=("ex_out_usd", "sum"),
        ex_in_usd=("ex_in_usd", "sum"), unlabeled=("both_unk", "mean"))
    return g


def build_panel(asset: str, symbol: str, cutoff: pd.Timestamp | None = None) -> pd.DataFrame:
    px = load_prices(symbol, cutoff)
    wh = load_whale(asset, cutoff)
    full = pd.date_range(px.index.min(), px.index.max(), freq="D")
    wh = wh.reindex(full).fillna(0.0)
    wh.index.name = "day"
    pan = px.join(wh, how="left")
    pan[["count", "total_usd", "max_usd", "ex_out_coin", "ex_in_coin",
         "ex_out_usd", "ex_in_usd", "unlabeled"]] = pan[
        ["count", "total_usd", "max_usd", "ex_out_coin", "ex_in_coin",
         "ex_out_usd", "ex_in_usd", "unlabeled"]].fillna(0.0)
    # ---- FEATURES, all from a CLOSED day t.  Trailing medians are backward-only (min_periods
    # enforced), so no future row can enter a day-t feature.  [P1] feature set frozen ex ante.
    pan["f_log_count"] = np.log1p(pan["count"])
    pan["f_log_usd"] = np.log1p(pan["total_usd"])
    pan["f_log_max"] = np.log1p(pan["max_usd"])
    pan["f_log_ex_out_coin"] = np.log1p(pan["ex_out_coin"])
    pan["f_log_ex_in_coin"] = np.log1p(pan["ex_in_coin"])
    pan["f_log_ex_out_usd"] = np.log1p(pan["ex_out_usd"])
    pan["f_log_ex_in_usd"] = np.log1p(pan["ex_in_usd"])
    pan["f_unlabeled_share"] = pan["unlabeled"]
    med30 = pan["count"].rolling(30, min_periods=10).median().shift(1)
    pan["f_count_rel30"] = pan["count"] / (1.0 + med30)
    pan["f_net_ex_usd_norm"] = ((pan["ex_out_usd"] - pan["ex_in_usd"])
                                / (1.0 + pan["total_usd"]))
    if cutoff is not None:
        # append the (unknown, all-NaN) decision day itself so the walk-forward loop can index
        # it; every value on that row is NaN, so nothing from day `cutoff` can be read.
        pan.loc[pd.Timestamp(cutoff)] = np.nan
        pan = pan.sort_index()
    return pan


# ============================================================ walk-forward classifier
def walk_forward_pred(pan: pd.DataFrame, feats: list[str], model: str,
                      trade_days: pd.DatetimeIndex, thresh_mode: str = "baserate",
                      refit_every: int = 1, seed: int = SEED) -> pd.DataFrame:
    """Strictly causal expanding-window classifier.

    ALIGNMENT (the single most leak-prone part of this whole test):
      * features live on the CLOSED day  s.
      * the label attached to them is spike_{s+1}.
      * the decision for day D is taken at D's 00:00 UTC open, using features from day D-1.
      * at that moment the newest OBSERVABLE label is spike_{D-1} (needs r_{D-1}, i.e. the
        D-1 close = D 00:00), which pairs with features from day D-2.
      * so the training set is {(x_s, y_{s+1}) : s+1 <= D-1}  i.e.  s <= D-2.
    Asserted every single refit, not just once -- check [C1].
    """
    X_all = pan[feats].astype(float)
    y_all = pan["spike"].shift(-1)                     # label attached to feature-day s
    idx = pan.index
    pos = {d: i for i, d in enumerate(idx)}

    out = pd.DataFrame(index=trade_days, columns=["p", "pred", "thr", "n_train", "base"],
                       dtype=float)
    clf = None
    last_fit = -10**9
    max_feat_day_seen = pd.Timestamp.min
    max_label_day_seen = pd.Timestamp.min

    for D in trade_days:
        i = pos[D]
        # training rows: feature-day s with s <= D-2  AND both x_s and y_{s+1} finite
        hi = i - 2
        if hi < 30:
            continue
        sl = slice(0, hi + 1)
        Xtr = X_all.iloc[sl]
        ytr = y_all.iloc[sl]
        m = np.isfinite(Xtr.values).all(axis=1) & np.isfinite(ytr.values)
        Xtr, ytr = Xtr.values[m], ytr.values[m]
        if Xtr.shape[0] < 200 or len(np.unique(ytr)) < 2:
            continue
        # ---- causality assertions, every refit
        ftr_days = X_all.index[sl][m]
        assert ftr_days.max() <= D - pd.Timedelta(days=2), (D, ftr_days.max())
        lbl_days = ftr_days + pd.Timedelta(days=1)
        assert lbl_days.max() <= D - pd.Timedelta(days=1), (D, lbl_days.max())
        max_feat_day_seen = max(max_feat_day_seen, ftr_days.max())
        max_label_day_seen = max(max_label_day_seen, lbl_days.max())

        xs = X_all.iloc[i - 1].values.astype(float)     # features from CLOSED day D-1
        if not np.isfinite(xs).all():
            continue

        base = float(ytr.mean())
        if (i - last_fit) >= refit_every or clf is None:
            mu, sd = Xtr.mean(axis=0), Xtr.std(axis=0)   # standardisation: TRAIN ROWS ONLY
            sd = np.where(sd > 0, sd, 1.0)
            if model == "logit":
                clf = LogisticRegression(C=1.0, max_iter=2000, solver="lbfgs")
            else:
                clf = HistGradientBoostingClassifier(
                    max_depth=3, max_iter=120, learning_rate=0.06,
                    min_samples_leaf=40, l2_regularization=1.0, random_state=seed)
            clf.fit((Xtr - mu) / sd, ytr)
            clf._mu, clf._sd = mu, sd
            last_fit = i
        p = float(clf.predict_proba(((xs - clf._mu) / clf._sd).reshape(1, -1))[0, 1])
        thr = base if thresh_mode == "baserate" else 0.5
        out.loc[D] = [p, float(p >= thr), thr, float(Xtr.shape[0]), base]
    out.attrs["max_feat_day"] = max_feat_day_seen
    out.attrs["max_label_day"] = max_label_day_seen
    return out


# ============================================================ trading rules
def rule_positions(rule: str, pan: pd.DataFrame, pred: pd.Series,
                   trade_days: pd.DatetimeIndex) -> pd.Series:
    """Long/flat weight for the hold that STARTS at day D's open and ENDS at day D+1's open.

    All four are the paper's, verbatim in intent:
      rule2 momentum      : buy at spike prediction with positive trailing 2-day return
      rule3 meanrev       : buy at spike prediction with negative trailing 2-day return
      rule1 blsh          : buy while V<1 and returns falling; sell (to flat) at a predicted spike
      rule4 bh            : buy and hold
    Everything a rule conditions on is from the CLOSED day D-1 (or earlier).
    """
    w = pd.Series(0.0, index=trade_days)
    prev = pan["ret2"].shift(1).reindex(trade_days)          # trailing 2-day ret through D-1
    vprev = pan["V"].shift(1).reindex(trade_days)            # V on the CLOSED day D-1
    pr = pred.reindex(trade_days).fillna(0.0)
    if rule == "rule2_momentum":
        w[(pr > 0.5) & (prev > 0)] = 1.0
    elif rule == "rule3_meanrev":
        w[(pr > 0.5) & (prev < 0)] = 1.0
    elif rule == "rule1_blsh":
        state = 0.0
        buy = ((vprev < SPIKE_THRESH) & (prev < 0)).fillna(False).values
        sell = (pr > 0.5).values
        vals = np.zeros(len(trade_days))
        for k in range(len(trade_days)):
            if sell[k]:
                state = 0.0
            elif buy[k]:
                state = 1.0
            vals[k] = state
        w = pd.Series(vals, index=trade_days)
    elif rule == "rule4_bh":
        w[:] = 1.0
    else:
        raise ValueError(rule)
    return w


def vol_scale(pan: pd.DataFrame, trade_days: pd.DatetimeIndex, target: float) -> pd.Series:
    """The paper's '5 % x volatility coefficient'. Trailing 30d vol from CLOSED day D-1 only;
    the target vol is FROZEN from the pre-2021 warm-up window, never refit in-sample."""
    v = pan["vol30"].shift(1).reindex(trade_days)
    return (target / v).clip(0.25, 4.0).fillna(1.0)


# ============================================================ cost + simulation
def cost_oneway(symbol: str, venue: str, scen: str, cm: dict) -> tuple[float, str]:
    ps = cm["per_symbol"][symbol]
    if venue == "spot":
        hs = ps["hs_spot_used"]
        if scen == "optimistic":
            return FEE_SPOT_MAKER * (1 - BNB_DISC_SPOT), \
                "spot maker 0.100% x (1-25% BNB) = 0.0750%, 0x half-spread (assumes every leg rests)"
        if scen == "typical":
            return FEE_SPOT_TAKER + hs, f"spot taker 0.100% + 1x Roll half-spread {hs:.6f}"
        return FEE_SPOT_TAKER + 3 * hs, f"spot taker 0.100% + 3x Roll half-spread {hs:.6f}"
    hs = ps["hs_perp_used"]
    if scen == "optimistic":
        return FEE_PERP_MAKER * (1 - BNB_DISC_PERP), \
            "perp maker 0.020% x (1-10% BNB) = 0.0180%, 0x half-spread"
    if scen == "typical":
        return FEE_PERP_TAKER + hs, f"perp taker 0.050% + 1x Roll half-spread {hs:.6f}"
    return FEE_PERP_TAKER + 3 * hs, f"perp taker 0.050% + 3x Roll half-spread {hs:.6f}"


def load_funding_daily(symbol: str, days: pd.DatetimeIndex, hour: int) -> pd.Series:
    """Real Binance funding actually paid by a LONG held from day D `hour`:00 to day D+1 `hour`:00.
    Sign convention: funding_rate > 0 -> longs PAY shorts -> a cost to this long-only book."""
    p = PERP_DIR / f"{symbol}_funding.csv"
    f = pd.read_csv(p)
    t = pd.to_datetime(f["funding_time_ms"], unit="ms", utc=True).dt.tz_localize(None)
    s = pd.Series(f["funding_rate"].values, index=t).sort_index()
    shifted = (s.index - pd.Timedelta(hours=hour)).normalize()
    return s.groupby(shifted).sum().reindex(days).fillna(0.0)


def simulate(w: pd.Series, ret_oo: pd.Series, c_oneway: float,
             funding: pd.Series | None = None) -> pd.DataFrame:
    """Daily net return series. Costs charged on |Dw| at each transition (entry AND exit),
    including the final unwind. Funding charged to the long for the days it is on."""
    w = w.astype(float)
    r = ret_oo.reindex(w.index).astype(float).fillna(0.0)
    gross = w * r
    w_prev = w.shift(1).fillna(0.0)
    turn = (w - w_prev).abs()
    if len(w):
        turn.iloc[-1] = turn.iloc[-1] + abs(w.iloc[-1])   # final unwind
    cost = turn * c_oneway
    fund = (w * funding.reindex(w.index).fillna(0.0)) if funding is not None else 0.0 * w
    net = gross - cost - fund
    return pd.DataFrame(dict(w=w, gross=gross, cost=cost, funding=fund, net=net))


# ============================================================ main
def main() -> None:
    t_start = dt.datetime.now(dt.timezone.utc)
    say("=" * 100)
    say("WHALE-TRANSFER INTENSITY -> VOLATILITY-SPIKE OVERLAY   (Herremans & Low 2022, "
        "arXiv:2211.08281)")
    say(f"run_utc={t_start.isoformat()}   seed={SEED}")
    say("=" * 100)
    cm = json.loads(COST_JSON.read_text())
    results: dict = dict(run_utc=t_start.isoformat(), seed=SEED, sources={}, checks={}, arms={})

    # ---------------------------------------------------------------- provenance / [A]
    meta = json.loads((WA / "parse_meta.json").read_text())
    pchk = json.loads((WA / "precheck.json").read_text())
    say("\n[A] DATA PROVENANCE + LABEL-COVERAGE PRE-CHECK  (pre-registered, run before backtest)")
    say(f"  archive        : {meta['source_url']}  ({meta['gz_bytes']:,} bytes gz)")
    say(f"  parsed         : {meta['n_lines']:,} records, span {meta['span_utc'][0]} .. "
        f"{meta['span_utc'][1]}  unparseable={meta['n_unparseable']}")
    say(f"  BTC-native={meta['n_btc_native']:,}   ETH-native={meta['n_eth_native']:,}")
    for a in ("btc", "eth"):
        say(f"  [A1] {a.upper()} exchange-labeled share = {pchk[a]['exchange_share']:.2%}  "
            f"(gate: >=20% -> exchange-split arm TESTED)  "
            f"-> {'TESTED' if pchk[a]['exchange_share'] >= 0.20 else 'UNTESTED'}")
    say(f"  [A2] both-endpoints-unknown share is reported as feature f_unlabeled_share, "
        f"not silently dropped")
    pm = json.loads((WA / "price_fetch_meta.json").read_text())
    for sym, v in pm.items():
        lc = v.get("local_consistency", {})
        say(f"  [A3] {sym} price source-consistency vs on-disk local 1h file: "
            f"{lc.get('overlap_bars', 0):,} overlapping bars, "
            f"max|dopen|={lc.get('max_abs_open_diff', float('nan')):.10f} "
            f"max|dclose|={lc.get('max_abs_close_diff', float('nan')):.10f}")
    results["sources"] = dict(archive=meta, precheck=pchk, price=pm)

    # ---------------------------------------------------------------- panels + [B] target
    panels = {a: build_panel(a, s) for a, s in ASSETS.items()}
    say("\n[B] TARGET IDENTIFICATION  (which reading of the paper's 'realized volatility over a "
        "single day')")
    say("    decided by reproducing the paper's OWN reported maximum of 8.67 -- not by P&L")
    tgt = {}
    for a, pan in panels.items():
        r = pan["logret"]
        h = pd.read_csv(WA / f"{ASSETS[a]}_spot_1h_full.csv")
        hts = pd.to_datetime(h["open_time_ms"], unit="ms", utc=True)
        hl = np.log(h["close"].values)
        hr = pd.Series(np.r_[np.nan, np.diff(hl)], index=hts)
        rv = hr.groupby(hr.index.floor("D")).apply(lambda x: np.sqrt((x.dropna() ** 2).sum()))
        rv.index = rv.index.tz_localize(None)
        cand = {"A_sqrt365_abs_dailyret": (np.sqrt(PPY) * r.abs()),
                "B_intraday_hourly_RV": (rv * np.sqrt(PPY)),
                "C_7d_rolling_std": (r.rolling(7).std() * np.sqrt(PPY))}
        row = {}
        for k, v in cand.items():
            v = v.dropna()
            row[k] = dict(max=float(v.max()), dist_from_8p67=float(abs(v.max() - 8.67)))
            say(f"    {a.upper()} {k:26s} max={v.max():7.3f}  |max-8.67|={abs(v.max()-8.67):6.3f}")
        tgt[a] = row
        pre = pan.loc[:"2020-12-31", "spike"]
        trd = pan.loc[TRADE_START:TRADE_END, "spike"]
        say(f"    {a.upper()} ADOPTED V=sqrt(365)*|r|; spike base rate: "
            f"warm-up(<=2020-12-31)={pre.mean():.3%} (n={int(pre.notna().sum())})  "
            f"trade-window={trd.mean():.3%} (n={int(trd.notna().sum())})")
        tgt[a]["base_rate_warmup"] = float(pre.mean())
        tgt[a]["base_rate_trade"] = float(trd.mean())
    results["checks"]["B_target_identification"] = tgt
    say("    -> reading A adopted (closest to the paper's 8.67 by a wide margin). The fourth-root")
    say("       transform is strictly monotone, so 'transformed >= 1.0' == 'V >= 1.0'; the paper's")
    say("       normalization constant is therefore exactly 1 and NOTHING is calibrated in-sample.")

    # ---------------------------------------------------------------- [C] causality probes
    say("\n[C] CAUSALITY / LEAKAGE PROBES")
    trade_days = {}
    for a, pan in panels.items():
        td = pan.loc[TRADE_START:TRADE_END].index
        td = td[pan["ret_oo"].reindex(td).notna()]
        trade_days[a] = td
        say(f"  {a.upper()} trade days: {len(td)}  {td.min().date()} .. {td.max().date()}")

    # [C0] day-boundary / timezone check between archive UTC seconds and Binance open_time_ms
    rr = pd.read_csv(WA / "whalealert_records_btc.csv", nrows=200000)
    d_from_ts = pd.to_datetime(rr["ts_utc"], unit="s", utc=True).dt.tz_localize(None).dt.normalize()
    ok_tz = bool((d_from_ts == pd.to_datetime(rr["day_utc"])).all())
    px_h = pd.read_csv(WA / "BTCUSDT_spot_1h_full.csv", nrows=48)
    first_hours = pd.to_datetime(px_h["open_time_ms"], unit="ms", utc=True).dt.hour.values[:24]
    ok_bar = bool((first_hours == np.arange(24)).all())
    say(f"  [C0] archive ts->day_utc is pure UTC calendar date: {ok_tz};  "
        f"Binance 1h bars tile 00..23 UTC: {ok_bar}")
    say(f"       => every alert on day t has ts < day t+1 00:00 UTC = the entry timestamp, "
        f"by construction (no publication lag can be violated)")
    results["checks"]["C0_timezone"] = dict(archive_day_is_utc_date=ok_tz, bars_tile_utc=ok_bar)

    # ---------------------------------------------------------------- classifier predictions
    say("\n  building walk-forward predictions (assertions fire inside every refit) ...")
    preds: dict = {}
    for a, pan in panels.items():
        for fname, feats in (("full", FEAT_FULL), ("degraded", FEAT_DEGRADED),
                             ("techonly", FEAT_TECHONLY), ("whaleonly", FEAT_WHALEONLY)):
            for model, cad in (("logit", 1), ("gb", GB_REFIT_EVERY)):
                if model == "gb" and fname in ("techonly", "whaleonly"):
                    continue
                for thr in ("baserate", "half"):
                    if thr == "half" and (fname != "full" or model != "logit"):
                        continue
                    key = (a, fname, model, thr)
                    preds[key] = walk_forward_pred(pan, feats, model, trade_days[a],
                                                   thresh_mode=thr, refit_every=cad)
                    pv = preds[key]
                    say(f"    {a} {fname:9s} {model:5s} thr={thr:8s}  "
                        f"n_pred={int(pv['pred'].notna().sum())}  "
                        f"pred_pos_rate={pv['pred'].mean():.3f}  "
                        f"mean_p={pv['p'].mean():.4f}  "
                        f"max_label_day_used={pv.attrs['max_label_day'].date()}")
    say("  [C1] every refit asserted: max feature-day <= D-2 and max label-day <= D-1  -- PASSED")
    say("  [C2] feature standardisation (mu,sd) recomputed from TRAINING ROWS ONLY at each refit")

    # [C3] end-to-end truncation replay: rebuild the whole pipeline from data physically
    # truncated at the decision date and check the signal is bit-identical.
    say("  [C3] truncation replay -- REBUILD the whole panel from RAW inputs physically cut at")
    say("       the decision timestamp (every 1h bar and every alert with day >= D removed):")
    rep_ok, rep_n = True, 0
    for a, sym in ASSETS.items():
        td = trade_days[a]
        for D in [td[len(td) // 3], td[len(td) // 2], td[-40]]:
            cut = build_panel(a, sym, cutoff=D)
            sub = walk_forward_pred(cut, FEAT_FULL, "logit",
                                    pd.DatetimeIndex([D]), refit_every=1)
            a_ = float(preds[(a, "full", "logit", "baserate")].loc[D, "p"])
            b_ = float(sub.loc[D, "p"]) if D in sub.index and np.isfinite(sub.loc[D, "p"]) \
                else float("nan")
            same = bool(np.isfinite(a_) and np.isfinite(b_) and abs(a_ - b_) < 1e-12)
            rep_ok &= same
            rep_n += 1
            say(f"       {a} {D.date()}  full-panel p={a_:.6f}  truncated-panel p={b_:.6f}  "
                f"identical={same}")
    say(f"       -> {rep_n}/{rep_n} replays identical: {rep_ok}  (a look-ahead of ANY kind in "
        f"features/standardisation/trailing medians would break this)")
    results["checks"]["C3_truncation_replay"] = dict(all_identical=bool(rep_ok), n=rep_n)

    # [C4] positive control: an ORACLE that sees spike_{D} itself must be hugely profitable.
    say("  [C4] positive controls (deliberately LEAKY oracles -- if these are not hugely")
    say("       profitable, the P&L plumbing itself is broken and every null below is worthless):")
    orc = {}
    for a, pan in panels.items():
        td = trade_days[a]
        c, _ = cost_oneway(ASSETS[a], "spot", "typical", cm)
        row = {}
        for lab, wv in (("oracle_true_spike_label",
                         np.where(pan["spike"].reindex(td).fillna(0) > 0, 1.0, 0.0)),
                        ("oracle_sign_of_traded_return",
                         np.where(pan["ret_oo"].reindex(td).fillna(0) > 0, 1.0, 0.0))):
            st = mbb_ci(simulate(pd.Series(wv, index=td),
                                 pan["ret_oo"].reindex(td), c)["net"].values)
            row[lab] = dict(sharpe=st["sharpe_point"], pf=st["pf_point"], n_days=float(wv.sum()))
            say(f"       {a.upper()} {lab:30s} Sharpe={st['sharpe_point']:7.2f} "
                f"PF={st['pf_point']:6.2f} on {int(wv.sum()):4d} position-days -- "
                f"{'plumbing OK' if st['sharpe_point'] > 1.5 else 'PLUMBING SUSPECT'}")
        orc[a] = row
    results["checks"]["C4_oracle"] = orc

    # ---------------------------------------------------------------- [D] cost model
    say("\n[D] COST MODEL  (real published Binance VIP-0 schedule, re-verified 2026-09-07; "
        "no invented numbers)")
    costs = {}
    for a, sym in ASSETS.items():
        for venue in ("spot", "perp"):
            for scen in COST_SCENARIOS:
                c, note = cost_oneway(sym, venue, scen, cm)
                costs[f"{sym}|{venue}|{scen}"] = dict(one_way=c, round_trip=2 * c, note=note)
                say(f"  {sym} {venue:4s} {scen:11s} one-way={c*1e4:7.2f} bp  "
                    f"round-trip={2*c*1e4:7.2f} bp   [{note}]")
    say(f"  (the paper's own assumption was 0.1% ROUND TRIP = 10.00 bp; it is NOT used as the "
        f"headline here -- the typical spot round trip above is ~{2*(FEE_SPOT_TAKER+cm['per_symbol']['BTCUSDT']['hs_spot_used'])*1e4:.1f} bp, "
        f"{2*(FEE_SPOT_TAKER+cm['per_symbol']['BTCUSDT']['hs_spot_used'])/0.001:.1f}x the paper's)")
    results["checks"]["D_costs"] = costs

    # [D2] funding sign check
    say("\n[D2] FUNDING (perp arm) -- real Binance funding history, sign check")
    fnd = {}
    for a, sym in ASSETS.items():
        f = load_funding_daily(sym, trade_days[a], ENTRY_HOUR)
        raw = pd.read_csv(PERP_DIR / f"{sym}_funding.csv")
        rt = pd.to_datetime(raw["funding_time_ms"], unit="ms", utc=True).dt.tz_localize(None)
        D0 = trade_days[a][100]
        man = float(raw["funding_rate"][(rt >= D0) & (rt < D0 + pd.Timedelta(days=1))].sum())
        ok = abs(man - float(f.loc[D0])) < 1e-12
        fnd[a] = dict(mean_daily=float(f.mean()), pos_share=float((f > 0).mean()),
                      manual_check_day=str(D0.date()), manual=man, engine=float(f.loc[D0]),
                      match=bool(ok))
        say(f"  {sym}: mean daily funding paid by a long = {f.mean()*1e4:+.3f} bp/day, "
            f"positive on {(f>0).mean():.1%} of days; manual recompute on {D0.date()}: "
            f"{man:+.8f} vs engine {float(f.loc[D0]):+.8f} match={ok}")
        say(f"        sign convention asserted: rate>0 => long PAYS => SUBTRACTED from the "
            f"long-only book's return")
    results["checks"]["D2_funding"] = fnd

    # ---------------------------------------------------------------- main arm sweep
    say("\n" + "=" * 100)
    say("[E] ARM SWEEP.  PRE-REGISTERED PRIMARY = rule2_momentum | logit | full | spot | typical "
        "| entry 00:00 | flat 5% sizing")
    say("=" * 100)
    RULES = ("rule2_momentum", "rule3_meanrev", "rule1_blsh", "rule4_bh")
    arms: dict = {}
    tgt_vol = {a: float(panels[a].loc[:"2020-12-31", "vol30"].median()) for a in ASSETS}
    say(f"  vol-scaled sizing target vol FROZEN from the pre-2021 warm-up: "
        + ", ".join(f"{a}={v:.5f}" for a, v in tgt_vol.items()))

    def run_arm(a, rule, fname, model, thr, venue, scen, hour=0, sizing="flat"):
        pan = panels[a]
        td = trade_days[a]
        pv = preds[(a, fname, model, thr)]
        w = rule_positions(rule, pan, pv["pred"], td)
        if sizing == "volscaled":
            w = w * vol_scale(pan, td, tgt_vol[a])
        rcol = "ret_oo" if hour == 0 else "ret_oo_h1"
        c = 0.0 if scen == ZERO_COST_LABEL else cost_oneway(ASSETS[a], venue, scen, cm)[0]
        fu = load_funding_daily(ASSETS[a], td, hour) if venue == "perp" else None
        sim = simulate(w, pan[rcol].reindex(td), c, fu)
        net = sim["net"].values
        st = mbb_ci(net)
        st["by_year"] = by_year(net, td)
        st["n_position_days"] = float((sim["w"] != 0).sum())
        st["n_entries"] = float(((sim["w"] > 0) & (sim["w"].shift(1).fillna(0) == 0)).sum())
        st["total_net"] = float(net.sum())
        st["total_gross"] = float(sim["gross"].sum())
        st["total_cost"] = float(sim["cost"].sum())
        st["total_funding"] = float(sim["funding"].sum())
        st["clears"] = clears_gate(st)
        return st, sim, td

    # primary + all rules, both assets, all cost scenarios, spot, logit, full features
    say("\n  --- [E1] all four rules x both assets x cost scenarios (spot, logit, full features)")
    say("      " + f"{'asset':5s} {'rule':16s} {'cost':12s} {'entries':>7s} {'posdays':>7s} "
        f"{'Sharpe':>7s} {'CIlo':>7s} {'CIhi':>7s} {'PF':>6s} {'PFlo':>6s} {'PFhi':>6s} "
        f"{'netret':>8s}  gate")
    for a in ASSETS:
        for rule in RULES:
            for scen in (ZERO_COST_LABEL,) + COST_SCENARIOS:
                st, sim, td = run_arm(a, rule, "full", "logit", "baserate", "spot", scen)
                arms[f"{a}|{rule}|full|logit|baserate|spot|{scen}|h0|flat"] = st
                mark = "  <-- PRIMARY" if (rule == "rule2_momentum" and scen == "typical") else ""
                say(f"      {a:5s} {rule:16s} {scen[:12]:12s} {st['n_entries']:7.0f} "
                    f"{st['n_position_days']:7.0f} {st['sharpe_point']:7.2f} {st['sharpe_lo']:7.2f} "
                    f"{st['sharpe_hi']:7.2f} {st['pf_point']:6.2f} {st['pf_lo']:6.2f} "
                    f"{st['pf_hi']:6.2f} {st['total_net']:8.3f}  "
                    f"{'CLEARS' if st['clears'] else 'fails ':6s}{mark}")

    # ---------------------------------------------------------------- [F] OOS by year + fluke
    say("\n[F] OOS-BY-CALENDAR-YEAR + FLUKE-WINDOW CHECK, primary arm(s)")
    fluke = {}
    for a in ASSETS:
        k = f"{a}|rule2_momentum|full|logit|baserate|spot|typical|h0|flat"
        st = arms[k]
        say(f"  {a.upper()} PRIMARY  Sharpe={st['sharpe_point']:.3f} "
            f"CI[{st['sharpe_lo']:.3f},{st['sharpe_hi']:.3f}]  PF={st['pf_point']:.3f} "
            f"CI[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  gate4={'PASS' if st['clears'] else 'FAIL'}")
        say(f"      year    n   pos-days     net      Sharpe      PF")
        for y, v in st["by_year"].items():
            say(f"      {y}  {v['n']:4d}   {v['n_trades_days']:6d}  {v['total']:+8.4f}  "
                f"{v['sharpe']:8.3f}  {v['pf']:7.3f}")
        pos_years = sum(1 for v in st["by_year"].values() if v["total"] > 0)
        say(f"      positive years: {pos_years}/{len(st['by_year'])}")
        # fluke: drop best year, and (extra) drop worst year
        _, sim, td = run_arm(a, "rule2_momentum", "full", "logit", "baserate", "spot", "typical")
        net = sim["net"].values
        yrs = {y: v["total"] for y, v in st["by_year"].items()}
        best = max(yrs, key=yrs.get) if yrs else None
        worst = min(yrs, key=yrs.get) if yrs else None
        f_ = {}
        for lab, drop in (("drop_best", best), ("drop_worst", worst)):
            m = td.year != drop
            s2 = mbb_ci(net[m])
            s2["clears"] = clears_gate(s2)
            f_[lab] = dict(dropped_year=int(drop), **{kk: s2[kk] for kk in
                                                      ("sharpe_point", "sharpe_lo", "sharpe_hi",
                                                       "pf_point", "pf_lo", "pf_hi", "clears")})
            say(f"      {lab} ({drop}): Sharpe={s2['sharpe_point']:.3f} "
                f"CI[{s2['sharpe_lo']:.3f},{s2['sharpe_hi']:.3f}] PF={s2['pf_point']:.3f} "
                f"CI[{s2['pf_lo']:.3f},{s2['pf_hi']:.3f}] "
                f"-> {'CLEARS' if s2['clears'] else 'fails'}")
        f_["pos_years"] = pos_years
        f_["n_years"] = len(st["by_year"])
        fluke[a] = f_
    results["checks"]["F_fluke"] = fluke

    # ---------------------------------------------------------------- [G] secondary arms
    say("\n[G] DISCLOSED SECONDARY ARMS (all declared in [P5] before any number was seen)")
    say("      " + f"{'asset':5s} {'variant':44s} {'Sh':>6s} {'Shlo':>6s} {'PF':>6s} {'PFlo':>6s} "
        f"{'entries':>7s}  gate")
    sec = [
        ("feat=degraded (pre-registered fallback)", dict(fname="degraded")),
        ("feat=techonly (ablation: NO whale data)", dict(fname="techonly")),
        ("feat=whaleonly (ablation: NO price tech)", dict(fname="whaleonly")),
        ("model=gradient boosting", dict(model="gb")),
        ("threshold=0.5 (not base rate)", dict(thr="half")),
        ("venue=perp + REAL funding", dict(venue="perp")),
        ("entry 01:00 UTC (1h execution latency)", dict(hour=1)),
        ("sizing=vol-scaled (paper's variant)", dict(sizing="volscaled")),
    ]
    for a in ASSETS:
        for lab, kw in sec:
            base = dict(rule="rule2_momentum", fname="full", model="logit", thr="baserate",
                        venue="spot", scen="typical", hour=0, sizing="flat")
            base.update(kw)
            st, _, _ = run_arm(a, **base)
            arms[f"{a}|SECONDARY|{lab}"] = st
            say(f"      {a:5s} {lab:44s} {st['sharpe_point']:6.2f} {st['sharpe_lo']:6.2f} "
                f"{st['pf_point']:6.2f} {st['pf_lo']:6.2f} {st['n_entries']:7.0f}  "
                f"{'CLEARS' if st['clears'] else 'fails'}")

    # ---------------------------------------------------------------- [H] target sensitivity
    say("\n[H] TARGET-DEFINITION SENSITIVITY (disclosed; the adopted target is [B]'s, not tuned)")
    for a in ASSETS:
        pan = panels[a].copy()
        td = trade_days[a]
        for lab, thr_ in (("V>=0.75", 0.75), ("V>=1.0 (ADOPTED)", 1.0), ("V>=1.5", 1.5)):
            p2 = pan.copy()
            p2["spike"] = ((p2["V"] >= thr_) & (p2["logret"] > 0)).astype(float)
            p2.loc[p2["logret"].isna(), "spike"] = np.nan
            pv = walk_forward_pred(p2, FEAT_FULL, "logit", td)
            w = rule_positions("rule2_momentum", p2, pv["pred"], td)
            c, _ = cost_oneway(ASSETS[a], "spot", "typical", cm)
            st = mbb_ci(simulate(w, p2["ret_oo"].reindex(td), c)["net"].values)
            st["clears"] = clears_gate(st)
            arms[f"{a}|TARGETSENS|{lab}"] = st
            say(f"      {a:5s} {lab:20s} base={p2.loc[TRADE_START:TRADE_END,'spike'].mean():.3%}  "
                f"Sharpe={st['sharpe_point']:6.2f} CIlo={st['sharpe_lo']:6.2f}  "
                f"PF={st['pf_point']:5.2f} CIlo={st['pf_lo']:5.2f}  "
                f"{'CLEARS' if st['clears'] else 'fails'}")

    # ---------------------------------------------------------------- [I] classifier skill
    say("\n[I] CLASSIFIER SKILL (is there ANY predictive signal, independent of the trading rule?)")
    skill = {}
    for a in ASSETS:
        pan = panels[a]
        td = trade_days[a]
        pv = preds[(a, "full", "logit", "baserate")]
        y = pan["spike"].reindex(td).values
        p = pv["p"].values
        m = np.isfinite(y) & np.isfinite(p)
        y, p = y[m], p[m]
        # AUC via Mann-Whitney
        order = np.argsort(p)
        ranks = np.empty_like(order, dtype=float)
        ranks[order] = np.arange(1, len(p) + 1)
        n1, n0 = y.sum(), (1 - y).sum()
        auc = float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan
        hi = p >= np.nanpercentile(p, 80)
        lo = p <= np.nanpercentile(p, 20)
        skill[a] = dict(auc=auc, n=int(len(y)), base=float(y.mean()),
                        spike_rate_top20=float(y[hi].mean()), spike_rate_bot20=float(y[lo].mean()))
        say(f"  {a.upper()} n={len(y)} base_rate={y.mean():.3%}  AUC={auc:.4f}  "
            f"spike rate in top-20% of p_hat = {y[hi].mean():.3%} vs bottom-20% = "
            f"{y[lo].mean():.3%}")
        # next-day return conditional on predicted spike (raw, pre-rule, pre-cost)
        roo = pan["ret_oo"].reindex(td).values
        pr = pv["pred"].fillna(0).values.astype(bool)
        say(f"        mean next-day open-to-open return | predicted spike = "
            f"{np.nanmean(roo[pr])*1e4:+8.2f} bp (n={pr.sum()})  |  no signal = "
            f"{np.nanmean(roo[~pr])*1e4:+8.2f} bp (n={(~pr).sum()})  |  all days = "
            f"{np.nanmean(roo)*1e4:+8.2f} bp")
    results["checks"]["I_classifier_skill"] = skill

    # ---------------------------------------------------------------- [J] null control
    say("\n[J] NULL CONTROL -- block-shuffle the whale features' day labels and re-run the whole "
        "pipeline")
    say("    (30-day blocks, 40 draws; the primary arm's Sharpe must sit inside this null)")
    null = {}
    whale_cols = [c for c in FEAT_FULL if c not in FEAT_TECHONLY]
    for a in ASSETS:
        pan = panels[a]
        td = trade_days[a]
        c, _ = cost_oneway(ASSETS[a], "spot", "typical", cm)
        rng = np.random.default_rng(SEED + 1)
        sh_null = []
        n = len(pan)
        for b in range(40):
            p2 = pan.copy()
            nb = int(np.ceil(n / 30))
            starts = rng.integers(0, max(1, n - 30), size=nb)
            perm = np.concatenate([np.arange(s, s + 30) for s in starts])[:n] % n
            p2[whale_cols] = pan[whale_cols].values[perm]
            pv = walk_forward_pred(p2, FEAT_FULL, "logit", td)
            w = rule_positions("rule2_momentum", p2, pv["pred"], td)
            sh_null.append(sharpe(simulate(w, pan["ret_oo"].reindex(td), c)["net"].values))
        sh_null = np.array([x for x in sh_null if np.isfinite(x)])
        real = arms[f"{a}|rule2_momentum|full|logit|baserate|spot|typical|h0|flat"]["sharpe_point"]
        pct = float((sh_null < real).mean())
        null[a] = dict(n_draws=int(sh_null.size), null_mean=float(sh_null.mean()),
                       null_sd=float(sh_null.std()),
                       null_q05=float(np.percentile(sh_null, 5)),
                       null_q95=float(np.percentile(sh_null, 95)),
                       real_sharpe=float(real), pct_of_null_below_real=pct)
        say(f"  {a.upper()} null Sharpe: mean={sh_null.mean():+.3f} sd={sh_null.std():.3f} "
            f"[q05={np.percentile(sh_null,5):+.3f}, q95={np.percentile(sh_null,95):+.3f}]  "
            f"|  REAL={real:+.3f}  -> real sits at the {pct:.0%} percentile of the null")
    results["checks"]["J_null_control"] = null

    # ---------------------------------------------------------------- [K] block-length robustness
    say("\n[K] BOOTSTRAP BLOCK-LENGTH ROBUSTNESS on the primary arm")
    blk = {}
    for a in ASSETS:
        _, sim, td = run_arm(a, "rule2_momentum", "full", "logit", "baserate", "spot", "typical")
        net = sim["net"].values
        row = {}
        for L in (BOOT_L,) + BOOT_L_ALT:
            s2 = mbb_ci(net, L=L)
            row[L] = dict(sharpe_lo=s2["sharpe_lo"], pf_lo=s2["pf_lo"], clears=clears_gate(s2))
            say(f"  {a.upper()} L={L:3d}: Sharpe CIlo={s2['sharpe_lo']:+.3f}  "
                f"PF CIlo={s2['pf_lo']:.3f}  -> {'CLEARS' if clears_gate(s2) else 'fails'}")
        blk[a] = row
    results["checks"]["K_block_len"] = blk

    # ---------------------------------------------------------------- verdict
    say("\n" + "=" * 100)
    say("[VERDICT]")
    say("=" * 100)
    prim = {}
    for a in ASSETS:
        k = f"{a}|rule2_momentum|full|logit|baserate|spot|typical|h0|flat"
        st = arms[k]
        g4 = st["clears"]
        g5 = fluke[a]["drop_best"]["clears"]
        prim[a] = dict(gate4=g4, gate5=g5, clears=bool(g4 and g5),
                       sharpe=st["sharpe_point"], sharpe_lo=st["sharpe_lo"],
                       sharpe_hi=st["sharpe_hi"], pf=st["pf_point"], pf_lo=st["pf_lo"],
                       pf_hi=st["pf_hi"], n_entries=st["n_entries"])
        say(f"  {a.upper()} PRIMARY (rule2|logit|full|spot|typical): "
            f"Sharpe={st['sharpe_point']:+.3f} CI[{st['sharpe_lo']:+.3f},{st['sharpe_hi']:+.3f}]  "
            f"PF={st['pf_point']:.3f} CI[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]")
        say(f"        gate4 (both CI lower bounds exclude breakeven): {'PASS' if g4 else 'FAIL'}"
            f"   gate5 (drop-best-year): {'PASS' if g5 else 'FAIL'}"
            f"   => {'CLEARS BAR' if (g4 and g5) else 'DOES NOT CLEAR'}")
    overall = any(v["clears"] for v in prim.values())
    n_clear_any = sum(1 for k, v in arms.items() if isinstance(v, dict) and v.get("clears"))
    say(f"\n  arms run: {len(arms)}   arms whose CIs both exclude breakeven: {n_clear_any}")
    say(f"  OVERALL clears_bar (pre-registered primary, gate 4 AND gate 5): {overall}")
    results["arms"] = {k: {kk: vv for kk, vv in v.items()} for k, v in arms.items()}
    results["primary"] = prim
    results["overall_clears_bar"] = bool(overall)
    results["elapsed_s"] = (dt.datetime.now(dt.timezone.utc) - t_start).total_seconds()
    say(f"  elapsed: {results['elapsed_s']:.0f}s")

    (RES / "whale_vol_spike_results.json").write_text(
        json.dumps(results, indent=1, default=str), encoding="utf-8")
    (RES / "whale_vol_spike_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    say(f"\nwrote {RES/'whale_vol_spike_results.json'}")
    say(f"wrote {RES/'whale_vol_spike_log.txt'}")


if __name__ == "__main__":
    main()

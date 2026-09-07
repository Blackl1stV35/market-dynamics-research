"""PRE-REGISTERED label-coverage + data-quality pre-check on the parsed Whale Alert archive.

Run BEFORE any backtest.  Its only job is to decide -- on a rule fixed in advance -- whether the
paper's EXCHANGE-SPLIT feature arm is testable at all:

    if exchange-labeled share of BTC records < 20 %  ->  exchange-split arm = UNTESTED
                                                          (insufficient labels, NOT a null)
                                                          primary features degrade to aggregate
                                                          large-transfer intensity
    else                                             ->  exchange-split arm is tested

Also measures the archive's own coverage drift (records/day and the minimum published USD
notional, by year), because Whale Alert's public alert threshold is not documented as constant.

Run:  python whalealert_precheck.py
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data" / "crypto_whalealert"

# ---- PRE-REGISTERED centralized-exchange label set -------------------------------------
# Built by reading the FULL distinct-label tables (109 BTC / 132 ETH labels) emitted by the
# parser, and keeping only centralized trading VENUES (places a coin can be sold on an order
# book).  Deliberately EXCLUDED: OTC desks / market makers (cumberland, b2c2, falconx,
# wintermute, jump trading, genesis trading, galaxy digital), custodians (xapo, ceffu, copper),
# brokers/payment apps (robinhood, paypal, cashapp, fidelity), lenders (blockfi, celsius, nexo),
# miners/pools (antpool, f2pool, miningpoolhub), DeFi (aave, compound, uniswap, lido, ...),
# hack/ICO/treasury wallets, and every "unknown wallet"/blank endpoint.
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
UNKNOWN = {"", "unknown wallet"}


def load(asset: str) -> pd.DataFrame:
    df = pd.read_csv(DATA / f"whalealert_records_{asset}.csv")
    df["day_utc"] = pd.to_datetime(df["day_utc"])
    for c in ("from_label", "to_label"):
        df[c] = df[c].fillna("").astype(str).str.strip().str.lower()
    return df


def main() -> None:
    out = {}
    for asset in ("btc", "eth"):
        df = load(asset)
        n = len(df)
        fr_ex = df["from_label"].isin(EXCHANGES)
        to_ex = df["to_label"].isin(EXCHANGES)
        fr_unk = df["from_label"].isin(UNKNOWN)
        to_unk = df["to_label"].isin(UNKNOWN)
        any_ex = fr_ex | to_ex
        print(f"\n===== {asset.upper()}  n_records={n:,}  "
              f"span {df.day_utc.min().date()} -> {df.day_utc.max().date()}")
        print(f"  endpoints unknown/blank          : "
              f"{(fr_unk.sum()+to_unk.sum())/(2*n):6.2%}")
        print(f"  records with >=1 EXCHANGE endpoint: {any_ex.mean():6.2%}   "
              f"(PRE-REGISTERED GATE: >=20% -> exchange-split arm TESTED)")
        print(f"    from=exchange (outflow leg)     : {fr_ex.mean():6.2%}")
        print(f"    to  =exchange (inflow  leg)     : {to_ex.mean():6.2%}")
        print(f"  records with BOTH ends unknown    : {(fr_unk & to_unk).mean():6.2%}")

        # restricted to the backtest span
        m = (df.day_utc >= "2021-01-01") & (df.day_utc <= "2026-07-31")
        d2 = df[m]
        a2 = d2["from_label"].isin(EXCHANGES) | d2["to_label"].isin(EXCHANGES)
        print(f"  [2021-01-01..2026-07-31] n={len(d2):,}  exchange-labeled={a2.mean():6.2%}")

        print("  per-year: n_rec  rec/day  min_usd     med_usd     max_usd   ex_share")
        for y, g in df.groupby(df.day_utc.dt.year):
            days = g.day_utc.dt.normalize().nunique()
            ex = (g["from_label"].isin(EXCHANGES) | g["to_label"].isin(EXCHANGES)).mean()
            print(f"    {y}  {len(g):6,}  {len(g)/max(days,1):6.2f}  "
                  f"{g.value_usd.min():11,.0f} {g.value_usd.median():11,.0f} "
                  f"{g.value_usd.max():13,.0f}  {ex:6.2%}")
        out[asset] = dict(n=n, exchange_share=float(any_ex.mean()),
                          exchange_share_backtest_span=float(a2.mean()),
                          unknown_endpoint_share=float((fr_unk.sum() + to_unk.sum()) / (2 * n)),
                          min_usd=float(df.value_usd.min()),
                          n_backtest_span=int(len(d2)))
    (DATA / "precheck.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    gate = out["btc"]["exchange_share"] >= 0.20
    print(f"\nPRE-REGISTERED DECISION: BTC exchange-labeled share = "
          f"{out['btc']['exchange_share']:.2%} -> exchange-split arm "
          f"{'TESTED' if gate else 'UNTESTED (insufficient labels)'}")


if __name__ == "__main__":
    main()

"""
Real-data scoping, step 1: establish what taker_buy, count and the bookdepth columns ARE, from the data itself.

Read-only.  Tests (each printed and stored):
  perp_1m:
   T1  units of volume / taker_buy: base asset (coin) or quote (USDT)?  -> lot-step granularity (BTC/ETH USDT-M
       perp lot step is 0.001 coin) and the size of volume/count (average trade size).
   T2  taker_buy <= volume, taker_buy/volume distribution.
   T3  count: number of trades?  volume/count against the minimum lot; count==0 vs volume==0.
   T4  bar time alignment: is open_ms the bar OPEN time?  |open_{t+1} - close_t|; OHLC consistency.
   T5  sign convention of taker_buy: correlation of (2*taker_buy - volume) with the same-minute return
       (positive is what aggressive buying pushing price up implies; a negative value would say the
        column is the opposite side).
  bookdepth:
   T6  are bid1/ask1/bid2/ask2 prices?  Are bid2 >= bid1 and ask2 >= ask1 (cumulative depth to a wider band)?
   T7  ratio bid1/bid1_qty and ask1/ask1_qty against the concurrent perp close (implied average price of the band).
   T8  bid1_qty / ask1_qty: coin quantity?  (bid1/bid1_qty ~ price means bid1 is notional and bid1_qty is coin size)
Output: results/rd1_column_semantics.json
"""
import json
import os

import numpy as np

from rd_common import DATA, OUT_DIR, MS_DAY, utc

out = {}


def perp_tests(sym):
    z = np.load(os.path.join(DATA, f"{sym}_perp_1m.npz"), allow_pickle=False)
    t, o, h, l, c = z["open_ms"], z["open"], z["high"], z["low"], z["close"]
    v, tb, cnt = z["volume"], z["taker_buy"], z["count"]
    r = {}
    r["dtype_and_first_row"] = {"open_ms": utc(t[0]), "open": float(o[0]), "close": float(c[0]), "volume": float(v[0]),
                                "taker_buy": float(tb[0]), "count": float(cnt[0])}
    pos = v > 0
    r["T1_volume_quantiles(min,1%,50%,99%,max)_coin_or_usdt"] = np.quantile(v[pos], [0, .01, .5, .99, 1]).tolist()
    # lot step granularity: volume*1000 should be an integer if volume is in coins with 0.001 lot step
    frac = np.abs(v[pos] * 1000 - np.round(v[pos] * 1000))
    frac_tb = np.abs(tb[tb > 0] * 1000 - np.round(tb[tb > 0] * 1000))
    r["T1_share_volume_x1000_within_1e-6_of_integer"] = float((frac < 1e-6).mean())
    r["T1_share_takerbuy_x1000_within_1e-6_of_integer"] = float((frac_tb < 1e-6).mean())
    r["T1_share_volume_x1000_within_1e-6_of_integer_control_volume_x_price"] = float(
        (np.abs(v[pos] * c[pos] - np.round(v[pos] * c[pos])) < 1e-6).mean())
    with np.errstate(divide="ignore", invalid="ignore"):
        avg = v[cnt > 0] / cnt[cnt > 0]
    r["T3_avg_trade_size_volume_over_count_quantiles(min,1%,50%,99%,max)"] = np.quantile(avg[avg > 0], [0, .01, .5, .99, 1]).tolist()
    r["T3_min_volume_over_count_among_volume_gt0"] = float(np.min(v[pos & (cnt > 0)] / cnt[pos & (cnt > 0)]))
    r["T3_count_eq_0_rows"] = int((cnt == 0).sum())
    r["T3_volume_eq_0_and_count_eq_0"] = int(((v == 0) & (cnt == 0)).sum())
    r["T3_count_is_integer_valued_share"] = float((cnt == np.round(cnt)).mean())
    r["T3_count_quantiles(min,1%,50%,99%,max)"] = np.quantile(cnt[pos], [0, .01, .5, .99, 1]).tolist()
    r["T3_corr_log_volume_log_count_among_volume_gt0"] = float(np.corrcoef(np.log(v[pos & (cnt > 0)]), np.log(cnt[pos & (cnt > 0)]))[0, 1])
    r["T2_taker_buy_gt_volume_rows"] = int((tb > v).sum())
    share = tb[pos] / v[pos]
    r["T2_taker_buy_over_volume_quantiles(min,1%,5%,50%,95%,99%,max)"] = np.quantile(share, [0, .01, .05, .5, .95, .99, 1]).tolist()
    r["T2_taker_buy_over_volume_mean_volume_weighted"] = float(tb.sum() / v.sum())
    r["T2_taker_buy_over_volume_share_exactly_0_or_1_among_volume_gt0"] = float(((share == 0) | (share == 1)).mean())
    # T4 alignment
    consec = np.diff(t) == 60_000
    gap_oc = np.abs(o[1:][consec] - c[:-1][consec])
    r["T4_open_next_equals_close_prev_share"] = float((gap_oc == 0).mean())
    r["T4_open_next_minus_close_prev_abs_quantiles(50%,90%,99%,max)_price_units"] = np.quantile(gap_oc, [.5, .9, .99, 1]).tolist()
    r["T4_open_ms_is_multiple_of_60000_share"] = float((t % 60_000 == 0).mean())
    r["T4_ohlc_inconsistent_rows(high<max(o,c) or low>min(o,c) or high<low)"] = int(
        ((h < np.maximum(o, c)) | (l > np.minimum(o, c)) | (h < l)).sum())
    # T5 sign: same-minute return vs signed flow on clean rows
    filler = (v == 0) | (cnt <= 1)
    ok = np.r_[False, consec] & (~filler) & np.r_[True, ~filler[:-1]]
    ret = np.full(len(t), np.nan)
    ret[1:] = np.log(c[1:] / c[:-1])
    x = 2 * tb - v
    xr, yr = x[ok], ret[ok]
    r["T5_n_clean_rows"] = int(ok.sum())
    r["T5_corr_signed_flow_vs_same_minute_return"] = float(np.corrcoef(xr, yr)[0, 1])
    # sign-flipped control: next-minute return, and taker_SELL construction (tb - v/2 sign flipped) gives negative of it
    nxt = np.r_[ret[1:], np.nan]
    ok2 = ok & np.r_[ok[1:], False]
    r["T5_corr_signed_flow_vs_NEXT_minute_return"] = float(np.corrcoef(x[ok2], nxt[ok2])[0, 1])
    r["T5_spearman_like_share_same_sign"] = float((np.sign(xr) == np.sign(yr))[(xr != 0) & (yr != 0)].mean())
    return r


def bookdepth_tests(sym):
    z = np.load(os.path.join(DATA, f"{sym}_bookdepth.npz"), allow_pickle=False)
    ts = z["ts_ms"][::3]
    zp = np.load(os.path.join(DATA, f"{sym}_perp_1m.npz"), allow_pickle=False)
    t1, c1 = zp["open_ms"], zp["close"]
    idx = np.searchsorted(t1, (ts // 60_000) * 60_000)
    okp = idx < len(t1)
    price = np.full(len(ts), np.nan)
    price[okp] = c1[idx[okp]]
    cols = {k: z[k][::3] for k in ("bid1", "ask1", "bid2", "ask2", "bid1_qty", "ask1_qty")}
    r = {"n_subsample_every_3rd_row": int(len(ts))}
    r["T6_share_bid2_ge_bid1"] = float((cols["bid2"] >= cols["bid1"]).mean())
    r["T6_share_ask2_ge_ask1"] = float((cols["ask2"] >= cols["ask1"]).mean())
    r["T6_median_bid2_over_bid1"] = float(np.median(cols["bid2"] / cols["bid1"]))
    r["T6_median_ask2_over_ask1"] = float(np.median(cols["ask2"] / cols["ask1"]))
    rb = cols["bid1"] / cols["bid1_qty"] / price
    ra = cols["ask1"] / cols["ask1_qty"] / price
    rb2 = cols["bid2"] / cols["bid1_qty"] / price
    m = np.isfinite(rb) & np.isfinite(ra)
    r["T7_(bid1/bid1_qty)/perp_close_quantiles(1%,5%,50%,95%,99%)"] = np.quantile(rb[m], [.01, .05, .5, .95, .99]).tolist()
    r["T7_(ask1/ask1_qty)/perp_close_quantiles(1%,5%,50%,95%,99%)"] = np.quantile(ra[m], [.01, .05, .5, .95, .99]).tolist()
    r["T7_(bid2/bid1_qty)/perp_close_median_control"] = float(np.nanmedian(rb2))
    r["T7_share_within_2pct_of_price_bid1_notional_per_qty"] = float((np.abs(rb[m] - 1) < 0.02).mean())
    r["T7_share_within_2pct_of_price_ask1_notional_per_qty"] = float((np.abs(ra[m] - 1) < 0.02).mean())
    r["T8_bid1_qty_quantiles(min,1%,50%,99%,max)_coins"] = np.quantile(cols["bid1_qty"], [0, .01, .5, .99, 1]).tolist()
    r["T8_bid1_notional_quantiles(min,1%,50%,99%,max)_usd"] = np.quantile(cols["bid1"], [0, .01, .5, .99, 1]).tolist()
    r["rows_with_bid1_notional_below_1e5_usd"] = int((cols["bid1"] < 1e5).sum())
    # depth by UTC hour (median, coins) for later use
    hr = ((ts // 3_600_000) % 24).astype(int)
    tot = cols["bid1_qty"] + cols["ask1_qty"]
    r["median_total_1pct_depth_coins_by_utc_hour"] = [float(np.median(tot[hr == h])) for h in range(24)]
    return r


for sym in ("BTCUSDT", "ETHUSDT"):
    out[sym] = {"perp_1m": perp_tests(sym), "bookdepth": bookdepth_tests(sym)}
    print(sym, json.dumps(out[sym], indent=1)[:6000], flush=True)

with open(os.path.join(OUT_DIR, "rd1_column_semantics.json"), "w") as fh:
    json.dump(out, fh, indent=2)

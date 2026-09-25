# Extra table blocks for rd6_make_tables.py (exec'd from there, sharing its namespace):
# T2sem (column-semantics summary from rd1), T7bench (rd7 benchmark), T9pooled (pooled-only mean-channel diagnostic).

begin("T2sem")
w("### T2. Column-semantics tests (rd1)\n")
w("| test | BTCUSDT | ETHUSDT |\n|---|---|---|")


def _fmt(v):
    if isinstance(v, list):
        return "[" + ", ".join(f"{u:.4g}" for u in v) + "]"
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


rows2 = [
    ("volume x 1000 within 1e-6 of an integer (coin lot step 0.001), share of rows with volume > 0", "perp_1m", "T1_share_volume_x1000_within_1e-6_of_integer"),
    ("same for taker_buy", "perp_1m", "T1_share_takerbuy_x1000_within_1e-6_of_integer"),
    ("control: volume x close within 1e-6 of an integer (quote-volume hypothesis), share", "perp_1m", "T1_share_volume_x1000_within_1e-6_of_integer_control_volume_x_price"),
    ("volume quantiles min/1%/50%/99%/max", "perp_1m", "T1_volume_quantiles(min,1%,50%,99%,max)_coin_or_usdt"),
    ("volume/count (average trade size) quantiles min/1%/50%/99%/max", "perp_1m", "T3_avg_trade_size_volume_over_count_quantiles(min,1%,50%,99%,max)"),
    ("count integer-valued share; rows with count = 0", "perp_1m", None),
    ("corr(log volume, log count), volume > 0", "perp_1m", "T3_corr_log_volume_log_count_among_volume_gt0"),
    ("rows with taker_buy > volume", "perp_1m", "T2_taker_buy_gt_volume_rows"),
    ("taker_buy/volume quantiles min/1%/5%/50%/95%/99%/max", "perp_1m", "T2_taker_buy_over_volume_quantiles(min,1%,5%,50%,95%,99%,max)"),
    ("volume-weighted taker_buy/volume", "perp_1m", "T2_taker_buy_over_volume_mean_volume_weighted"),
    ("share of bars with open_(t+1) == close_t", "perp_1m", "T4_open_next_equals_close_prev_share"),
    ("OHLC-inconsistent rows", "perp_1m", "T4_ohlc_inconsistent_rows(high<max(o,c) or low>min(o,c) or high<low)"),
    ("corr(2*taker_buy - volume, same-minute return)", "perp_1m", "T5_corr_signed_flow_vs_same_minute_return"),
    ("corr(2*taker_buy - volume, NEXT-minute return)", "perp_1m", "T5_corr_signed_flow_vs_NEXT_minute_return"),
    ("bookdepth: share of rows with bid2 >= bid1 ; ask2 >= ask1", "bookdepth", "bid2"),
    ("bookdepth: median bid2/bid1 ; ask2/ask1", "bookdepth", "ratio2"),
    ("bookdepth: (bid1/bid1_qty)/perp_close quantiles 5% / 50% / 95%", "bookdepth", "bidq"),
    ("bookdepth: (ask1/ask1_qty)/perp_close quantiles 5% / 50% / 95%", "bookdepth", "askq"),
    ("bookdepth: bid1_qty quantiles min/1%/50%/99%/max (coins)", "bookdepth", "T8_bid1_qty_quantiles(min,1%,50%,99%,max)_coins"),
    ("bookdepth: bid1 quantiles min/1%/50%/99%/max (USD)", "bookdepth", "T8_bid1_notional_quantiles(min,1%,50%,99%,max)_usd"),
    ("bookdepth: rows with bid1 below 1e5 USD (in the every-3rd-row subsample)", "bookdepth", "rows_with_bid1_notional_below_1e5_usd"),
    ("bookdepth: median total +/-1% coin depth by UTC hour, min / max over the 24 hours", "bookdepth", "hourly"),
]
for lab, part, key in rows2:
    cells = []
    for sym in SYMS:
        d = r1[sym][part]
        if key == "bid2":
            cells.append(f"{d['T6_share_bid2_ge_bid1']:.4f} ; {d['T6_share_ask2_ge_ask1']:.4f}")
        elif key == "ratio2":
            cells.append(f"{d['T6_median_bid2_over_bid1']:.3f} ; {d['T6_median_ask2_over_ask1']:.3f}")
        elif key == "bidq":
            q_ = d["T7_(bid1/bid1_qty)/perp_close_quantiles(1%,5%,50%,95%,99%)"]
            cells.append(f"{q_[1]:.4f} / {q_[2]:.4f} / {q_[3]:.4f}")
        elif key == "askq":
            q_ = d["T7_(ask1/ask1_qty)/perp_close_quantiles(1%,5%,50%,95%,99%)"]
            cells.append(f"{q_[1]:.4f} / {q_[2]:.4f} / {q_[3]:.4f}")
        elif key == "hourly":
            h_ = d["median_total_1pct_depth_coins_by_utc_hour"]
            cells.append(f"{min(h_):.0f} / {max(h_):.0f} (ratio {max(h_) / min(h_):.3f})")
        elif key is None:
            cells.append(f"{d['T3_count_is_integer_valued_share']:.3f}; {d['T3_count_eq_0_rows']} (of which volume = 0: {d['T3_volume_eq_0_and_count_eq_0']})")
        else:
            cells.append(_fmt(d[key]))
    w(f"| {lab} | {cells[0]} | {cells[1]} |")

begin("T7bench")
w("### T7c. Width of the 95% interval of b~: block bootstrap on the data against i.i.d. Gaussian shocks with the same sample sizes and the same estimated variance-ratio eigenvalues (rd7; true b~ = 0.45, c~ = 0.20; 400 Wishart draws)\n")
r7 = J("rd7_gaussian_iid_benchmark.json")
w("| symbol | design | n per regime | eigenvalues lo, hi | real bootstrap width of b~ | iid-Gaussian width (labelling A) | ratio real / Gaussian | iid-Gaussian width (labelling B) |\n|---|---|---|---|---|---|---|---|")
for rw in r7["rows"]:
    a_ = rw["price_shock_ratio=lo,flow_shock_ratio=hi"]
    b_ = rw["price_shock_ratio=hi,flow_shock_ratio=lo"]
    w(f"| {rw['sym']} | {rw['design']} | {rw['n'][0]:,}, {rw['n'][1]:,} | {rw['eigenvalues_lo_hi'][0]:.3f}, {rw['eigenvalues_lo_hi'][1]:.3f} | {rw['real_bootstrap_width_b']:.2f} | {a_['width']:.3f} | {rw['real_width_over_gaussian_width_(labelling 1)']:.1f} | {b_['width']:.3f} |")

begin("T9pooled")
w("### T9b. Proposition D mean-channel diagnostic, pooled sample only (NOT curvature estimates); (p~, q~) dimensionless strengths, dm_f / dm_r structural-shock mean differences in structural sd; point [bootstrap 95%]\n")
w("| symbol | design | p~ | q~ | dm_f (sd) | dm_r (sd) |\n|---|---|---|---|---|---|")
for s_ in SYMS:
    for dn_ in DESIGNS:
        d_ = r5[s_]["designs"][dn_]["pooled"]
        if "skipped" in d_ or d_["point"] is None:
            continue
        pt_ = d_["point"]

        def cc2(k, nd=3, d_=d_, pt_=pt_):
            b_ = d_.get(f"boot_{k}")
            return f"{pt_[k]:+.{nd}f} " + (f"[{b_['CI95'][0]:+.{nd}f}, {b_['CI95'][1]:+.{nd}f}]" if b_ else "")

        w(f"| {s_} | {dn_} | {cc2('p_diag')} | {cc2('q_diag')} | {cc2('dm_flow_shock_over_sd', 4)} | {cc2('dm_return_shock_over_sd', 4)} |")

begin("T3z")
w("### T3c. Reduced-form rank-condition proxy: z = ln(flow var ratio / return var ratio) / bootstrap sd, pooled sample (abs(z) < 2 means the two variance ratios are not distinguishable at the 5% level)\n")
w("| symbol | design | pair | z | abs(z) < 2 ? |\n|---|---|---|---|---|")
_cnt = {}
for s_ in SYMS:
    for dn_ in DESIGNS:
        e_ = r3[s_]["designs"][dn_]["pooled"]
        if "skipped" in e_:
            continue
        for pk_, p_ in e_["pairs"].items():
            sd_ = (p_["log_ratio_of_ratios_CI95"][2] - p_["log_ratio_of_ratios_CI95"][0]) / 3.92
            z_ = p_["log_ratio_of_ratios_flow_over_return"] / sd_
            _cnt.setdefault(s_, []).append(abs(z_) < 2)
            w(f"| {s_} | {dn_} | {pk_} | {z_:+.1f} | {'yes' if abs(z_) < 2 else 'no'} |")
w("")
for s_ in SYMS:
    w(f"{s_}: {sum(_cnt[s_])} of {len(_cnt[s_])} pooled pair rows have abs(z) < 2.")

begin("T7usable")
w("### T7d. How often is the slope interval finite, and do the two three-regime designs agree? (code-derived from rd5)\n")
w("Cells = design x stratum (pooled + 4 years, skipped strata excluded). 'narrow' = 95% bootstrap interval of b~ (and separately of c~) no wider than 0.5.\n")
w("| symbol | design | cells | b~ narrow | c~ narrow |\n|---|---|---|---|---|")
for s_ in SYMS:
    for dn_ in DESIGNS:
        cells_ = [r5[s_]["designs"][dn_][st_] for st_ in STRATA if "skipped" not in r5[s_]["designs"][dn_][st_]]
        nb_ = sum((c_["boot_b"]["CI95"][1] - c_["boot_b"]["CI95"][0]) <= 0.5 for c_ in cells_ if c_["boot_b"])
        nc_ = sum((c_["boot_c"]["CI95"][1] - c_["boot_c"]["CI95"][0]) <= 0.5 for c_ in cells_ if c_["boot_c"])
        w(f"| {s_} | {dn_} | {len(cells_)} | {nb_} | {nc_} |")
w("")
w("sessions3 versus trailvol3: do the 95% bootstrap intervals overlap? (b~ ; c~)\n")
w("| symbol | stratum | sessions3 b~ CI | trailvol3 b~ CI | overlap b~ | sessions3 c~ CI | trailvol3 c~ CI | overlap c~ |\n|---|---|---|---|---|---|---|---|")
for s_ in SYMS:
    for st_ in STRATA:
        a_ = r5[s_]["designs"]["sessions3"][st_]
        b_ = r5[s_]["designs"]["trailvol3"][st_]
        ab, bb_ = a_["boot_b"]["CI95"], b_["boot_b"]["CI95"]
        ac, bc_ = a_["boot_c"]["CI95"], b_["boot_c"]["CI95"]
        ovb = max(ab[0], bb_[0]) <= min(ab[1], bb_[1])
        ovc = max(ac[0], bc_[0]) <= min(ac[1], bc_[1])
        w(f"| {s_} | {st_} | [{ab[0]:.2f}, {ab[1]:.2f}] | [{bb_[0]:.2f}, {bb_[1]:.2f}] | {'yes' if ovb else 'NO'} | [{ac[0]:.2f}, {ac[1]:.2f}] | [{bc_[0]:.2f}, {bc_[1]:.2f}] | {'yes' if ovc else 'NO'} |")

begin("T5c")
w("### T5c. How much more data would verify a zero differential drift to a third of the 10% tolerance? (arithmetic on T5b: required multiple of independent blocks = (3 se / T)^2; pooled rows, flow drift)\n")
w("| symbol | design | se/T (note strength) | data multiple, note strength | se/T (sqrt-law kappa at h = 0.03) | data multiple, sqrt-law h = 0.03 |\n|---|---|---|---|---|---|")
for row_ in B["rows"]:
    if row_["stratum"] != "pooled":
        continue
    a_ = row_["ratio_se_over_T_flow"]["note_h=0.03"]
    b2_ = row_["ratio_se_over_T_flow"]["sqrt-law_h=0.03"]
    w(f"| {row_['sym']} | {row_['design']} | {a_:.2f} | {(3 * a_) ** 2:.1f} | {b2_:.2f} | {(3 * b2_) ** 2:.0f} |")

"""
V1: assemble a single, clean, well-labelled JSON for the results chart.

This script computes NOTHING.  It reads the committed outputs of
run_inst_signals.py, run_inst_portfolio.py, run_inst_filter.py and
run_inst_eth.py and folds them into one file with explicit units, explicit
ex-ante/ex-post labels, and explicit caveat strings attached to the series that
must not be plotted without them.
"""
import json
import os

from p19e_deribit import RES, dump_log, log

VARIANT, BUNDLE = "futlock", "fees_funding"


def rd(name):
    p = os.path.join(RES, name)
    if not os.path.exists(p):
        log(f"    MISSING (skipped): {name}")
        return None
    with open(p) as f:
        return json.load(f)


sig = rd("inst_signals_btc.json")
por = {b: rd(f"inst_portfolio_{VARIANT}_{b}.json")
       for b in ("fees_only", "fees_funding", "harshest")}
flt = rd(f"inst_filter_{VARIANT}_{BUNDLE}.json")
eth = rd(f"inst_eth_{BUNDLE}.json")

P = por["fees_funding"]

viz = dict(
    meta=dict(
        title="Problem 19 institutional synthesis -- BTC forward-start "
              "superhedge as a diversified book",
        units="all P&L figures are BASIS POINTS OF NOTIONAL unless labelled",
        headline_variant=VARIANT, headline_bundle=BUNDLE,
        source="rounds 2-4 committed per-trial records; no new data fetched",
        governing_caveat=(
            "This is the P&L of a desk SELLING at the frictionless model-free "
            "upper bound sup.  Round 2 measured sup-inf at 33x the quoted "
            "bid-ask of a listed BTC option at the same maturity, so no "
            "counterparty would pay it.  These series answer 'does "
            "diversification fix the risk', NOT 'is there money here'."),
        structure=dict(entry_cadence_days=P["cadence_d"],
                       position_life_days=P["life_d"],
                       book_notional_units=P["book_notional"],
                       positions_in_flight=P["concurrency"]),
    ),

    # ---- panel A: the per-trial P&L series (the raw book) -----------------
    per_trial=dict(
        dates=P["trial_dates"],
        pnl_bp=P["trial_pnl_bp"],
        frictionless_bp=P["trial_frictionless_bp"],
        cumulative_bp=P["cum_pnl_bp"],
        note="pnl = frictionless superhedge slack on the realised path minus "
             "round 3's real Deribit cost bundle; recognised at settlement "
             "(t+60d), NOT marked to market -- no historical option chain "
             "exists to mark against (round 2 audit item A3)."),

    # ---- panel B: loss rate, single trial vs filtered vs portfolio --------
    loss_rate_comparison=[
        dict(label="single trial, frictionless (round 2)",
             loss_rate=P["single_trial_frictionless"]["loss_rate"],
             n=P["single_trial_frictionless"]["n"], kind="reference"),
        dict(label="single trial, net of real costs (round 4)",
             loss_rate=P["single_trial"]["loss_rate"],
             n=P["single_trial"]["n"], kind="baseline"),
        dict(label="+ ex-ante filter, skip 50%",
             loss_rate=[r for r in flt["sweeps"]["xa_nu_mean"]["rows"]
                        if r["q"] == 50][0]["loss_rate"],
             n=[r for r in flt["sweeps"]["xa_nu_mean"]["rows"]
                if r["q"] == 50][0]["n"], kind="ex_ante_filter"),
        dict(label="+ ORACLE filter, skip 50% (reads the future)",
             loss_rate=[r for r in flt["sweeps"]["xp_slack"]["rows"]
                        if r["q"] == 50][0]["loss_rate"],
             n=[r for r in flt["sweeps"]["xp_slack"]["rows"]
                if r["q"] == 50][0]["n"], kind="oracle_NOT_TRADEABLE"),
        dict(label="diversified book, 1 month (k=4 settlements)",
             loss_rate=[r for r in P["aggregation"] if r["k"] == 4][0]["p_loss"],
             n=[r for r in P["aggregation"] if r["k"] == 4][0]["n_windows"],
             kind="portfolio"),
        dict(label="diversified book, 1 quarter (k=13 settlements)",
             loss_rate=[r for r in P["aggregation"] if r["k"] == 13][0]["p_loss"],
             n=[r for r in P["aggregation"] if r["k"] == 13][0]["n_windows"],
             kind="portfolio"),
        dict(label="filter + book, 1 month (calendar buckets)",
             loss_rate=[r for r in flt["combined_calendar"]
                        if r["signal"] == "xa_nu_mean" and r["q"] == 50
                        and r["months"] == 1][0]["p_loss"],
             n=[r for r in flt["combined_calendar"]
                if r["signal"] == "xa_nu_mean" and r["q"] == 50
                and r["months"] == 1][0]["n_buckets"], kind="combined"),
    ],

    # ---- panel C: aggregation curve, actual vs iid null -------------------
    aggregation=dict(
        rows=P["aggregation"],
        note="p_loss_iid reshuffles the same 275 trial P&Ls into random order; "
             "the gap between p_loss and p_loss_iid is the price of overlap. "
             "VIF = Var(sum of k)/(k Var(1)); N_eff = k/VIF."),

    # ---- panel D: the realised correlation profile ------------------------
    correlation=dict(
        lags=list(range(len(P["autocorr_net"]))),
        overlap_days=[max(0, P["life_d"] - L * P["cadence_d"])
                      for L in range(len(P["autocorr_net"]))],
        rho_net=P["autocorr_net"], rho_frictionless=P["autocorr_frictionless"],
        overlap_lag=P["overlap_lag"],
        sum_rho_overlap=P["sum_rho_overlap"],
        sum_rho_beyond=P["sum_rho_beyond"],
        note="positions at lag <= overlap_lag share part of the same 60-day "
             "path; the profile is nevertheless flat past lag 1."),

    # ---- panel E: the threshold sweep ------------------------------------
    threshold_sweep={
        k: dict(kind=v["kind"], label=v["label"],
                rows=[dict(skip_pct=r["q"], n_taken=r["n"],
                           n_loss=r["n_loss"], loss_rate=r["loss_rate"],
                           mean_bp=r["mean_bp"], p5_bp=r["p5_bp"],
                           worst_bp=r["worst_bp"], total_bp=r["total_bp"])
                      for r in v["rows"]])
        for k, v in flt["sweeps"].items()},
    threshold_sweep_note=(
        "kind == 'ORACLE' rows read information not available at trial start "
        "(run_inst_signals.py S1: the signal moves by up to 1879 bp under a "
        "corrupted future while sup/inf/E_nu[slack] move by exactly 0). They "
        "are the CEILING, not a tradeable rule, and must be labelled as such "
        "in any chart."),
    informativeness=flt["informativeness"],
    walk_forward=flt["walk_forward"],
    split_sample=[dict(signal=r["signal"], q=r["q"], kind=r["kind"],
                       thr=r["thr"], IS_n=r["IS"]["n"],
                       IS_loss=r["IS"]["loss_rate"], OOS_n=r["OOS"]["n"],
                       OOS_loss=r["OOS"]["loss_rate"],
                       OOS_mean_bp=r["OOS"]["mean_bp"],
                       OOS_base_loss=r["OOS_base"]["loss_rate"])
                  for r in flt["split_sample"]],
    combined_calendar=flt["combined_calendar"],

    # ---- panel F: risk statistics and their intervals ---------------------
    risk=dict(
        max_drawdown_bp=P["max_drawdown_bp"], max_drawdown_at=P["max_drawdown_at"],
        sharpe_iid=P["sharpe_iid"], sharpe_nw_overlap=P["sharpe_nw_overlap"],
        sharpe_nw17=P["sharpe_nw17"], yearly=P["yearly"],
        bootstrap=P["bootstrap"], bootstrap_block=P["bootstrap_block"],
        n_eff_obs=P["n_eff_obs"],
        note="sharpe_iid is NOT usable (overlap); the NW-lag-8 figure and the "
             "disjoint-63-day-block figure agree to two decimals."),
    variant_sweep=P["variant_sweep"],
    bundle_books={b: dict(single_trial=v["single_trial"],
                          aggregation=v["aggregation"],
                          max_drawdown_bp=v["max_drawdown_bp"],
                          sharpe_nw_overlap=v["sharpe_nw_overlap"],
                          cum_pnl_bp=v["cum_pnl_bp"])
                  for b, v in por.items() if v},

    # ---- panel G: the ex-ante signal panel --------------------------------
    ex_ante_signal=dict(
        thresholds_bp=sig["thresholds_bp"],
        dates=[r["t"] for r in sig["records"]],
        dvol=[r["dvol"] for r in sig["records"]],
        nu_mean_bp=[1e4 * r["xa_nu_mean"] for r in sig["records"]],
        nu_p5_bp=[1e4 * r["xa_nu_p5"] for r in sig["records"]],
        nu_mass_29bp=[r["xa_nu_mass"][4] for r in sig["records"]],
        nu_mass_0p1bp=[r["xa_nu_mass"][0] for r in sig["records"]],
        lookahead_audit=sig["s1"],
        note="the contact-set mass is stable date to date (round 4 measured "
             "3.40-3.57% at 0.1 bp across 69 dates); that stability is WHY "
             "the filter has nothing to discriminate on."),
)

if eth:
    viz["eth"] = dict(
        dates=eth["eth_dates"], pnl_bp=eth["eth_pnl_bp"],
        frictionless_bp=eth["eth_frictionless_bp"],
        single_trial=eth["single_trial"], aggregation=eth["eth_aggregation"],
        autocorr=eth["eth_autocorr"], cross=eth["cross"],
        joint_aggregation=eth["joint_aggregation"], tolerance=eth["tolerance"],
        note="ETH is BIWEEKLY (round 2 A7d) so its book carries 60/14 = 4.3 "
             "positions, and it inherits round 2's one-day-look-ahead forward "
             "(round 4 section 1.4) because run_fee_backtest.py hard-codes it; "
             "the like-for-like BTC row is round 3's r2, not round 4's futlock.")

log("V1  visualization payload assembled")
for k, v in viz.items():
    if isinstance(v, dict):
        log(f"    {k:24} dict, {len(v)} keys")
    elif isinstance(v, list):
        log(f"    {k:24} list, {len(v)} entries")
with open(os.path.join(RES, "inst_viz.json"), "w") as f:
    json.dump(viz, f, indent=1, default=float)
sz = os.path.getsize(os.path.join(RES, "inst_viz.json"))
log(f"    -> results_crypto/inst_viz.json  ({sz/1024:.0f} KB)")
dump_log("inst_viz_log.txt")

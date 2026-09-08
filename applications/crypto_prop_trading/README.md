# Crypto Proprietary Trading Strategy Research

Started 2026-09-07. Empirical, literature-first strategy derivation for crypto proprietary
trading, mirroring the sibling xauusd_system project's own literature-search-then-test
methodology (which found one real, 2x-verified FX edge -- cointegration pairs trading -- after
six other automated approaches failed). Full rigor gate applies here identically: real costs
(documented exchange fee schedules + real funding-rate history, not estimates), causal-only
signals, OOS-by-period breakdown, 95% block-bootstrap CI on both PF and Sharpe, fluke-window
check, explicit bug-class audits, 2x independent adversarial verification before anything counts
as CONFIRMED.

## Scope note

This is a SEPARATE research thread from `applications/problem7_statarb_*`, which explored crypto
perp-basis/pairs stat-arb under a different (pure statistical-power) framing. Code there may be
reused where genuinely applicable (fetch scripts, cost models) -- always disclosed explicitly when
it is. Do not assume this thread's conclusions and problem7's are the same question answered
twice; check problem7's own results before treating a stat-arb candidate as untested ground.

## Angles covered (comprehensive first pass, 2026-09-07)

1. Perpetual funding-rate / cash-and-carry basis trade
2. Statistical arbitrage / cointegration among crypto assets
3. Systematic volatility risk premium harvesting via options (Deribit)
4. Cross-exchange price/basis arbitrage
5. On-chain / network-activity-derived signals
6. Crypto-specific momentum/trend-following
7. Options skew / term-structure relative-value trades
8. Order-book-depth / short-horizon microstructure strategies (crypto exchanges expose real
   public L2 depth, unlike retail FX brokers -- a genuinely open angle here)

## Model-assignment policy ("corpus sizing")

**Refined twice on 2026-09-07.** First escalated to Fable across the board after Fable's capacity
constraint was confirmed resolved, then narrowed the same day ("bring back opus model policy, set
fable for specific tough tasks") to a per-candidate difficulty tier instead of a uniform one:

- **Sonnet**: survey/literature-search agents (high-volume, lower-complexity scanning) -- unchanged
  throughout both revisions.
- **Opus**: the default for triage/synthesis, strategy implementation+backtest, and adversarial
  verification.
- **Fable**: reserved for candidates the triage step itself explicitly tags `difficulty: "tough"`
  (novel/non-standard statistical methodology, multi-asset or multi-venue cost/notional
  accounting, a mechanism this project hasn't implemented before, delta-hedging/options-Greeks
  bookkeeping) -- both that candidate's Test and Verify stages escalate to Fable together, not
  independently. "Standard" candidates (single-asset/same-quote-currency mechanisms this project's
  existing patterns already cover) stay on Opus.
- Round 1 (`wf_3ff9b554-189`) already ran on the pre-escalation policy (Opus for
  triage/test/verify, no Fable, no difficulty tiering) before either revision landed -- not
  retroactively changed, only round 2 onward uses this tiered policy.

## Autonomous loop

Driven by `crypto_research_state.json` in this directory (read+updated by the orchestrating
session each cycle, not by the Workflow script itself -- workflow scripts have no filesystem
access) and a recurring local session wake (`ScheduleWakeup`, NOT a cloud routine -- cloud
routines cannot see this desktop's local data/files, which conflicts with running this against
real local crypto data). Each cycle: read prior KPIs from the state file, decide whether to widen
category coverage, escalate model tier, or hold steady, run another research round, update the
state file, log a KPI row.

## KPIs tracked (see `crypto_research_kpi_log.csv`)

- candidates_surveyed, candidates_triaged, candidates_tested, candidates_confirmed (per round)
- confirmation_rate (cumulative confirmed / cumulative tested)
- angles_covered vs. angles_remaining
- rounds_run_this_cycle

## Standing practice: visualization (added 2026-09-08, user request)

After every cycle completes and its results are reviewed, the orchestrating session updates the
**Crypto Edge Scan** chart (all candidates plotted by Sharpe vs. profit factor, confirmed ones
ringed and labeled) with that cycle's newly-tested candidates -- real PF/Sharpe point estimates
pulled from the actual results JSON/log files, never estimated -- and republishes it to the SAME
artifact URL each time (an evolving dashboard, not a new chart per round):

- Artifact: https://claude.ai/code/artifact/fb2522cb-fd93-4d82-81d4-8efe16fcf609
- Source file: `D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\crypto_edge_scan.html`

This is a session-orchestrator responsibility, not something the Workflow script itself does --
workflow scripts have no filesystem or Artifact-tool access (see the comment above `MAX_ROUNDS` in
the workflow script for the same note at the point it matters).

## Status

Round 1 (all 8 angles, comprehensive first pass) launched 2026-09-07 as Workflow `wf_3ff9b554-189`.
Results not yet in as of this file's creation -- see `crypto_research_kpi_log.csv` for the
first logged row once it completes.

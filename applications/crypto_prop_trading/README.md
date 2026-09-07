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

**Escalated 2026-09-07** ("the limits on fable corpus has been resolved already, freely to
escalate now") -- policy is now tiered by task size/stakes, not uniform:

- **Sonnet**: survey/literature-search agents (high-volume, lower-complexity scanning).
- **Fable**: triage/synthesis, strategy implementation+backtest, and ALL adversarial verification
  (higher-stakes, higher-complexity work) -- the tier Fable held before an earlier capacity
  crunch forced a substitution to Opus. Opus is no longer the default anywhere in this policy.
- Round 1 (`wf_3ff9b554-189`) already ran on the prior policy (Opus for triage/test/verify) before
  this escalation landed -- not retroactively changed, only future rounds use Fable.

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

## Status

Round 1 (all 8 angles, comprehensive first pass) launched 2026-09-07 as Workflow `wf_3ff9b554-189`.
Results not yet in as of this file's creation -- see `crypto_research_kpi_log.csv` for the
first logged row once it completes.

# Market Dynamics — Mathematical Framework Research

An independent theoretical research thread, deliberately decoupled from the applied
XAUUSD/USDJPY/GBPJPY trading system at `d:\xauusd_system`. That project's Phase 1/Phase 2
research (see its `research/` directory) found that the specific trading system's edge does
not survive realistic transaction costs, and recommended pausing live trading. This repo is
not an attempt to rescue that system — it's a separate, open-ended exploration of the
underlying mathematics of market dynamics, run on its own terms.

## Scope

- Not limited to FX/gold or any single asset class — equities, rates, crypto, futures, and
  cross-asset phenomena are all in scope where relevant to the mathematics.
- Grounded in the published literature (market microstructure theory, rough volatility,
  agent-based/statistical-mechanics models of markets, stochastic control, martingale theory
  under frictions, etc.) — ordinary background research and named results, not a search for
  a pre-existing solution to any single named conjecture.
- Goal: identify genuine open problems in this space, understand *why* they're open, and
  attempt real (possibly partial) progress on whichever looks most tractable — with the same
  discipline as the xauusd_system project: adversarial verification before any claim is
  trusted, explicit CONFIRMED / DOWNGRADED / REFUTED labeling, and no manufactured
  "solved" headlines. A partial result or an honest "still open, here's why" is a valid,
  reportable outcome, not a failure.
- Independent of the trading project's outcome — findings here are not required to produce
  a tradeable strategy, though they may eventually inform one.

## Structure

- `papers/` — literature notes, summaries of key papers/results being built on
- `notes/` — working notes, problem formulations, proof attempts
- `research/` — scripts, numerical experiments, simulations
- `scripts/` — reusable tooling

## Status

2026-08-01 — repo created. First pass: survey of genuine open problems in market dynamics
mathematics, to scope what's actually tractable before committing to a specific target.

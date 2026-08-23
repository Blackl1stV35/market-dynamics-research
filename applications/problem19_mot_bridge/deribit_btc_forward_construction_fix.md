# Problem 19, applied bridge — the forward-construction fix: does a better carry estimator recover the pathwise hedge guarantee?

Branch `applications/problem19-btc-forward-construction`, off round 3's
`applications/problem19-btc-fee-aware-costs`. Data: round 1's committed Deribit pull
(`applications/problem19_mot_bridge/data_crypto/`, 2026-08-23, public + unauthenticated) reused
verbatim, **plus a new fetch of Deribit's historical dated-futures prices** (§2.3). Code:
`p19h_*.py`, `run_fwd_*.py`. Machine output: `results_crypto/`.

Rounds under test: `deribit_btc_shortchain_backtest.md` (round 2, 2× audited, CONFIRMED) and
`deribit_btc_fee_aware_check.md` (round 3, 2× audited, CONFIRMED) — their payoff, LP,
walk-forward harness, hedge construction and **real Deribit cost model are imported and not
re-implemented**.

---

> **VERDICT: (pending — this is a skeleton committed early per the round's output-management
> discipline; every section below is filled in as it is measured.)**

---

## 0. Why this round exists

*(to be written)*

## 1. The diagnosis: exactly how round 2 builds its forward

*(to be written)*

## 2. The two candidate fixes

### 2.1 Candidate A — a trailing N-day mean funding rate

*(to be written)*

### 2.2 Candidate B — Deribit's own maturity-matched dated future

*(to be written)*

### 2.3 The dated-futures data, and how it was obtained

*(to be written)*

## 3. The funding-forecast error, re-derived cleanly

*(to be written)*

## 4. The full cost-adjusted walk-forward, per candidate

*(to be written)*

## 5. No-look-ahead

*(to be written)*

## 6. Is the problem more fundamental than the estimator?

*(to be written)*

## 7. Honest audit

*(to be written)*

## 8. Verdict

*(to be written)*

## 9. Reproducing this

*(to be written)*

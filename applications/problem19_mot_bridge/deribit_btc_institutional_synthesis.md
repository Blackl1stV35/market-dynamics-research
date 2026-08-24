# Problem 19, applied bridge — the institutional synthesis: does portfolio diversification plus signal-driven sizing rescue a structure whose single-trade guarantee is gone?

Branch `applications/problem19-institutional-synthesis`, off round 4's
`applications/problem19-btc-forward-construction`. Data: **no new fetch** — rounds 2, 3 and 4's
committed per-trial records (`results_crypto/fwd_backtest_btc.json`,
`shortchain_backtest_eth.json`, `fwd_tightness_btc.json`) reused verbatim. Code: `p19i_*.py`,
`run_inst_*.py`. Machine output: `results_crypto/`.

Rounds under test: `deribit_btc_shortchain_backtest.md` (round 2), `deribit_btc_fee_aware_check.md`
(round 3), `deribit_btc_forward_construction_fix.md` (round 4) — all 2× audited, all CONFIRMED.
Their payoff, LP, walk-forward harness, cost model and forward variants are **imported and not
re-implemented**.

---

*(verdict block — written last)*

---

## 0. Why this round exists

*(skeleton — sections filled in incrementally)*

## 1. The look-ahead audit of the proposed signal

## 2. The adaptive filter sweep

## 3. The diversified rolling portfolio

## 4. Filter + portfolio combined

## 5. ETH and the joint book

## 6. Honest audit

## 7. Verdict

## 8. Reproducing this

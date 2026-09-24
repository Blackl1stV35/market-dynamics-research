# Problem 27 -- joint tail-adaptive and regime-adaptive regret for heavy-tailed bandits
# A two-sided bound with an explicit residual gap, a survey premise checked (true for bandits, with five qualifications), a computational barrier for the natural lower-bound constructions, and three retracted early hypotheses

*Branch `attempts/problem27-heavy-tailed-regime-adaptive-bandit-regret` (from `survey/area11-financial-ml-theory`).
Written 2026-09-25, attacking candidate 4 of `papers/market_dynamics_survey_area11.md` ("joint tail-adaptive +
regime-adaptive regret for heavy-tailed piecewise-stationary bandits"). Code and every number quoted below:
`research/problem27_heavy_tailed_regime_adaptive_bandit_regret/` (`p27_*.py`, `results/*.json`, `results/*.log`, chart
`p27_summary_2026-09-25.png`). Numbers are read from those JSON/log files; the only hand arithmetic is in Sections 5.4 and 6,
labelled as such.*

*Verification status: **self-verified, then independently refereed once** (Section 10: two required adversarial rounds, plus one
MC re-check that caught a real bug in my own experiment; then one independent referee round on 2026-09-25, verdict
MINOR_ISSUES, no material findings, see Section R). The referee did NOT re-run the author's Monte Carlo, pooling DP or LP, did
not re-derive BB1, and did not read the theorem statements of the closest prior papers beyond abstracts and this note's
quotations (full list in Section R.3). Three early hypotheses of mine were wrong and are retracted in Section 10 (C2, C3, C5).
Edits made in response to the referee are tagged `[REFEREE 2026-09-25]` throughout; none alters Theorem 1, Theorem 2, a proof
or a number that was already in the note, but three of them NARROW a stated scope (the Corollary's `T`-range, the XAUUSD
real-data headline, the reach of the pooling-DP certificate), and Section R says so. Two other-than-referee additions of mine
are labelled as such (the XAU Hill-heterogeneity sensitivity and the reproducible script).*

---

## R. Independent referee round (2026-09-25)

Inserted after the referee's report; the numbered sections below are unchanged. Everything tagged `[REFEREE 2026-09-25]` elsewhere
in the note traces back to this section.

### R.1 Verdict and what the referee did

Verdict **MINOR_ISSUES**. The referee could not refute any stated theorem, rate or conclusion. **Material findings: none. Minor
findings: four** (below). The referee re-derived Theorem 1(a), Theorem 1(b) (Lemma B1) and Theorem 2 by hand in fresh notation and
found the proofs valid with the constants as stated; ran fresh code for a pure explore-`n`-then-commit learner against the whole
`p`-family (`F/T^d = 0.33-0.36`, `F/(c_a T^d) = 7.1-9.1` for `T = 1e3..1e7`, consistent with this note's `6.9-8.7x`); checked the
Lemma B1 Bayes minimum for `L = 1..199`, `1000`, `5000`; recomputed the `eps = 1` exponent table (max gap `1/6` at `beta = 1/3`,
`0` at `beta = 1`); and confirmed the bylines and arXiv IDs of 2505.20051, 2607.29460, 2607.27073v3, 2310.02975, 2410.03284,
2101.08980 and 1209.1727 through the arXiv API, and that 2605.20269 is a low-rank-bandit paper (correctly non-relevant). Its own web
searches found no bandit paper with unknown tail parameters and change points jointly, consistent with Section 1.5. The
referee found the gap claim not overstated: the note says the sandwich is not closed and claims no new joint minimax rate.

### R.2 Findings and how the note now treats each (numerics recomputed by me: `p27_referee_recompute.py`, `results/p27_referee_recompute.log`)

| # | severity | referee finding | my recomputation | treatment now |
|---|---|---|---|---|
| 1 | minor | The Corollary (stationary tightness) states `c_a T^d <= F*(T,0)`, dropping the `min{T/64, .}` guard of Theorem 1(a). | **Confirmed.** `c_a T^d <= T/64` iff `T^{eps/(1+2eps)} >= 64 c_a`; `64 c_a = 2^{(1+4eps)/(1+2eps)}` exactly, so the pure form holds iff `T >= 2^{4+1/eps}` = **32** (`eps = 1`), **64** (`0.5`), **256** (`0.25`), `16384` (`0.1`), with equality at the threshold (float brute-force scan agrees, up to `16385` vs `16384` at `eps = 0.1` from equality rounding). The referee's `~33 / ~256` came from rounded `64 c_a`; `eps = 1` is exactly `32`. | Corollary (Sec. 2.2) and Sec. 5.4 restated with the `min` and the threshold. **Narrows** the Corollary's lower half from "all `T`" to "`T >= 2^{4+1/eps}`" (the `min` form is valid for all `T`). Asymptotic statements (`F*(T,0) = Theta~(T^d)`, Sec. 0 and 11) are unaffected. |
| 2 | minor | Headline "scale drifts by 2.5x (XAU)" is driven by one partial year (2026, Jan-Jun, `n = 2772`); the hygiene paragraph reports the partial year but Sec. 0 and Sec. 9 headlines do not flag the dependence. | **Confirmed, and it reaches further than the referee stated.** XAU scale max/min `2.505` (2026 vs 2023) becomes **`1.473`** on the six full years (2020 `0.002010` / 2023 `0.001364`; the referee's `~1.48` used rounded log digits), max/median `2.136` becomes **`1.291`**. The 2026 scale (`0.003417`) is not a single-bar artefact (dropping the largest `|r|^1.5` term changes it by `1.7%`), so it may be a genuine H1-2026 regime; this data cannot tell an incomplete-window effect from a real regime. **Extension by me, not a referee finding:** the XAU Hill-heterogeneity statistic `Q = 16.8` (df 6, `p = 0.010`) is also 2026-driven: full years only, `Q = 7.49` (df 5, **`p = 0.187`**), Hill range `2.50-3.02`. BTC is not affected: extremes are full years (2021 max, 2023 min), `2.163` unchanged; full years 2019-2025 `Q = 21.80` (df 6, `p = 0.0013`). (Same per-year bootstrap SEs reused; reproduces the note's all-years `16.81 / 0.0100` and `29.93 / 2.2e-4`.) | Sec. 0 real-data row and Sec. 9 (table footnote and Reading) carry the full-year figures. **Narrows** the XAU headline (the `2.5x` scale drift and "statistically visible" tail-index drift depend on 2026); BTC statements unchanged. The vol-tercile ratio `1.74` (XAU) was **not** recomputed without 2026. |
| 3 | minor | Barrier argument 7.1(iii) and Proposition 4 cover only the common-`p` hidden-tail family; heterogeneous-scale epochs (different `p_j` with `D_j p_j^{-a}` equalised) are only argued away informally, so Conjecture 5 is genuinely open. | Agreed; no new computation. The note already labels 7.1(iii) informal and Prop 4 a computation, but Sec. 0 listed "independent scales" next to the exp5 result as if covered by it. | Sec. 0 row, 7.1(iii), Prop 4, 7.2 and the Sec. 11 barrier row now state the reach explicitly: exp5 covers one common `p` for all on-epochs, one pooling learner, a 70-point `p` grid, `m <= 64`, `L <= 2e4`. **Narrows** what the certificate is claimed to cover; no heterogeneous-`p_j` family has been tested by me or by the referee. Conjecture 5 stays conjectural. |
| 4 | minor | Theorem 2's explicit bound is vacuous at realistic `T` (below `2 s T` only for `T > ~3e10`, `eps = 1`, `Upsilon = 1`); only the exponent is informative. Also, the `eps = 1` RMETC rate `Upsilon^{1/4} T^{3/4}` is weaker than the restarted-UCB-style `Upsilon^{1/3} T^{2/3}` in the bounded case, because scale-unaware ETC is used. | Already stated by the note itself (Sec. 0 row, Sec. 6 "Vacuity", C5). The referee checked structural consistency of the vacuity constants with Sec. 5.2, not the thresholds themselves. I recomputed the exponent gap by hand: `(3+beta)/4 - (2+beta)/3 = (1-beta)/12` (`0.083` at `beta = 0`, `0` at `beta = 1`), the standard restart calculation, my arithmetic, no theorem cited. | No claim changed. One `[REFEREE]` sentence added to Sec. 6 quantifying the gap as the price of scale-unaware ETC (cf. C5). |

*Chart not regenerated.* Panel (4) of `p27_summary_2026-09-25.png` still carries the all-years title ("moment scale drifts ~2-2.5x across years; Hill 2.1-3.0, Q = 17 (df 6), 30 (df 8)"); its x-axis label already flags 2026 as partial, but the title is superseded for XAUUSD by finding 2 above. Left as is to keep this round to text edits.

Referee items that were **checked and survived** (no edit): Theorem 1(a) two-instance coupling and side conditions; its numerics;
Theorem 1(b)/Lemma B1 including the conditioning-on-history step; Theorem 2 constants and exponent algebra (`d a = eps/(1+2eps)`,
`2-d = (1+3eps)/(1+2eps)`, `1-1/(2-d) = eps/(1+3eps)`, `2-a' = (3+5eps)/(3+3eps)`, `(3+eps)/(3+3eps) >= 2/3` iff `eps <= 1`,
`Upsilon = 0` reproducing Genalti-Metelli's `T^{(3+eps)/(3(1+eps))}`); the Sec. 6 exponent table; the byline/ID checks; the
survey-premise verdict and its five qualifications; the three labelled retractions (C2, C3, C5); the real-data hygiene numbers
against `results/p27_real_data_check.log`.

### R.3 Not independently checked (the referee's `not_checked` list, plus what I resolved or added)

The referee did **not** check, and this note is therefore still self-verified only on:

1. The author's RMETC Monte Carlo (exp2/exp3), the pooling DP (exp5) and the LP of adversarial round 1 were not re-run. The referee used independent light code only for the two-point ETC comparison and the Lemma B1 Bayes minimum.
2. The proof of BCL13 Lemma 2 (BB1) was not re-derived; the referee recalled its statement from memory (it matches BB1) but did not open the paper.
3. The theorem statements of Genalti-Metelli Thm 4/7 and Genalti et al. 2025 Thm 2.5 were not read beyond abstracts and this note's quotations. The referee's arXiv listing search was rate-limited (HTTP 429), so its literature search used web search and abstracts, not a systematic arXiv keyword sweep; journal-only or September 2026 papers are not excluded.
4. Aggarwal's OCO result, Wei-Srivastava and the other cited papers were not opened (title, authors, abstract only for Aggarwal, Wei-Srivastava, Genalti et al. 2025).
5. Real-data numerics (Hill estimates, block-bootstrap `Q`, `p`-values) were not recomputed by the referee, only checked for internal consistency. *Resolved by me, in part:* the weekend-filler rule is `tick_volume <= 1` in the code (`p27_real_data_check.py` lines 28-29, counted and dropped with the same predicate), matching this note; the docstring on line 11 of that script says `==1` and is stale (script left untouched). *Added by me:* the all-years `Q` values were reproduced from the stored per-year Hill estimates and SEs (item 2 above), but the bootstrap itself and the raw-data pipeline were not re-run in this round.
6. Conjecture 5 and the `H` heuristic (scale-free detector power) were not attacked with a new construction; no heterogeneous-`p_j` lower-bound family was tested.
7. The vacuity thresholds (`2.9e10` etc.) were not recomputed, only checked for structural consistency with Sec. 5.2. **Not recomputed by me in this round either.**

Also not checked by anyone in this round: the XAU volatility-tercile ratio without 2026; the Corollary's upper half at small `T` (it inherits assumption A6); `K > 2`.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is the gap real, or already closed? | **Real for bandits, with qualifications; not closed.** The survey's premise ("one paper solves unknown-regime/known-tails, the other known-regime/unknown-tails, neither attempts the conjunction") is **true as far as my searches reach** (Section 1.5): Genalti-Bhatt-Gatti-Metelli (arXiv:2505.20051) needs known `(eps, v)` and an epoch-length assumption, and names unknown `(v, eps)` as future work; Genalti-Metelli (arXiv:2607.29460, July 2026) resolves unknown `(eps, u)` for the STATIONARY problem only. Five qualifications (C0, Section 10): the "solves" is too strong for the first paper; "known-regime" is really "no regime at all"; the impossibility in the second paper is without truncated non-positivity; the **online-convex-optimisation analogue of the conjunction IS closed** (Aggarwal, arXiv:2607.27073, July 2026) but with full-information gradient feedback, where no exploration price exists; heavy-tailed non-stationary bandits with known variation budget exist only for `eps = 1` (Wei-Srivastava 2021). |
| Residue attacked | The minimax **u-unaware** (unknown moment scale `u`) regret over piecewise-stationary (PS) instances with `Upsilon` switches, `K = 2`, `eps` known, and its `eps`-unknown variant. |
| The precise claim | Let `F*(T, Upsilon)` be the smallest moment-free rate (`E R_T <= u^{1/(1+eps)} F` for every `u > 0` and every PS instance with at most `Upsilon` switches whose reward laws all have `E|X|^{1+eps} <= u`). **Theorem 1 (lower bounds):** `F* >= max{ min(T/64, c_a T^{(1+eps)/(1+2 eps)}), (3/16) (Upsilon+1)^{eps/(1+eps)} T^{1/(1+eps)} }`, valid even if the learner is told `Upsilon`, the switch times and `eps`. **Theorem 2 (upper bound):** an algorithm that never sees `u`, never sees `eps` (second form), never detects anything, obtains `F* <= C (Upsilon+1)^{eps/(1+3 eps)} T^{(1+2 eps)/(1+3 eps)} (ln T)^{eps/(1+eps)}` (`eps` known) and `(Upsilon+1)^{2 eps/(3+5 eps)} T^{(3+3 eps)/(3+5 eps)}` (`eps` unknown), `Upsilon` needed only to tune a restart length. For `Upsilon = 0` the two bounds match up to a log: the u-unaware stationary rate for `K = 2` is `T^{(1+eps)/(1+2 eps)}`. |
| What the sandwich says about "does joint adaptation cost more than either alone?" | **Not decided.** Between the proved bounds the exponent gap of `T` is at most `0.167` (`eps = 1`, `Upsilon = T^{1/3}`), `0.100` (`eps = 0.5`). What IS shown: every natural lower-bound construction I tried (hidden rare-event epochs: single epoch, Bayes mixture with common scale, independent scales) yields only `max` of the two bounds, and on that whole family a scale-pooling learner has worst-case ratio `0.33-0.53` of that max (Section 7, exact DP, `m <= 64`, `L <= 2e4`): **none of the hidden-tail constructions I analysed (7.1, 7.2) produces a super-additive price**. *[REFEREE 2026-09-25, scope stated plainly: the exact DP behind the `0.33-0.53` covers only the common-`p` family (one `p` for all on-epochs), one specific pooling learner and a 70-point `p` grid. "Independent scales" (epochs with different `p_j`) is treated only by the informal argument of 7.1(iii); no heterogeneous-`p_j` family has been computed or proved either way.]* I conjecture the truth is the additive rate (Conjecture 5). Unproved. |
| Key mechanism | The u-unaware price is a *hidden-mass* price: a rare event of probability `p` and size `2D/p` moves the mean by `D` but is invisible to any learner that pulls the arm fewer than `~1/p` times, while the moment budget `u^{1/(1+eps)}` it is allowed to lose grows like `p^{-eps/(1+eps)}`. Exploration needed in the null instance is `~(T/F)^{(1+eps)/eps}`, which forces `F >= T^{(1+eps)/(1+2 eps)}`. Switching adds the known-scale price `Upsilon^{eps/(1+eps)} T^{1/(1+eps)}`. |
| Proved? | Theorem 1 and Theorem 2: yes, elementary (Section 3-5). One black box: median-of-means concentration (Bubeck-Cesa-Bianchi-Lugosi 2013, Lemma 2), statement read, proof not re-derived. Proposition 4 (barrier) is a **computation** (grid-limited, one specific learner), not a theorem. |
| Independent rederivation status | Theorem 1(a) is the free-rate content of Genalti-Metelli's frontier (their Thm 4 with eq. (5) and Section 6 remark "best possible ... unaware of u"); Theorem 1(b) is the raw-moment version of Genalti et al. 2025 Thm 2.5. I re-prove both with different, elementary arguments and explicit constants; neither is claimed as new. Theorem 2 is a routine restart reduction; the explicit **joint (unknown eps, unknown u) PS rate** `Upsilon^{2eps/(3+5eps)} T^{(3+3eps)/(3+5eps)}` is, to my knowledge, not stated in the literature, but is not deep. |
| Retracted | (C2) "adapting jointly provably costs more" (rate `H`): not established; the natural constructions I analysed do not support it as a *forced* price. (C3) "change detection with false-alarm control is impossible under unknown `u`": false for distribution-free (rank/permutation) tests. (C5) "the restart price is a heavy-tail phenomenon": exp2 shows the restart worst case is visible switches of bounded arms; it is an artefact of obliviousness. |
| Numerics | Exact two-point LP/DP agree with the closed forms and sit 6.4x-8.7x above the proof's constants (Sec. 8); analytic restart-ETC on the hard family fits exponents `0.77-0.87` versus proved `0.75-0.82` (log factors); MC found an off-by-one in my own `P_pick` (C1, fixed). |
| Verification | Two adversarial rounds (fresh notation, fresh code, fresh RNGs, LP/enumeration/MC), plus a literature-refutation search (50 distinct arXiv hits, 25 title/abstract candidates, none closes the conjunction for bandits). No refutation of any theorem. Six labelled corrections C0-C5 (Section 10). **Then one independent referee round (Section R): MINOR_ISSUES, no material findings, four minor findings folded in, referee's not-checked list in R.3.** Self-verified, then independently refereed once; not more. |
| Real data | Hourly XAUUSD (2020-2026) and BTCUSDT (2018-2026), hygiene reported: moment scale drifts `2.5x` / `2.2x` (max/min year), Hill index `2.1-3.0`, year-heterogeneity `Q = 16.8` (df 6, `p = 0.010`) / `29.9` (df 8, `p = 2e-4`) under a 24-hour block bootstrap. Tests only "does scale/tail index drift across regimes", not any regret bound. **[REFEREE 2026-09-25, narrowing of the XAUUSD figures]: the XAUUSD `2.5x` (and its `Q = 16.8`, `p = 0.010`) depend on 2026, a PARTIAL year (Jan-Jun, `n = 2772`); on the six full years 2020-2025 the XAU max/min scale ratio is `1.47` (max/median `1.29`), Hill range `2.50-3.02`, and `Q = 7.49` (df 5, `p = 0.19`, not significant). BTCUSDT is unaffected (its `2.16x` is 2021 vs 2023, both full years; full-years `Q = 21.8`, df 6, `p = 0.0013`). Recomputed in `p27_referee_recompute.py`.** |
| Where bounds are vacuous | Theorem 2's explicit constant makes the bound smaller than the trivial `2 s T` only for `T > 2.9e10` (`eps = 1`), `1.6e12` (`eps = 0.5`), `1e16` (`eps = 0.25`). Theorem 1's constants (`c_a = 0.050, 0.044, 0.039`) are valid at every `T` in the `min{T/64, c_a T^d}` form of Theorem 1(a) [REFEREE 2026-09-25: the pure `c_a T^d` form needs `T >= 2^{4+1/eps}`, see Corollary] but 7-9x below the exact value on their own two instances. |
| What is NOT covered | `K > 2`; a matching bound; high-probability bounds; dependent data (returns are dependent, problem 25); a scale-free change detector with a regret proof; unknown-`eps` lower bound with switches; the truncated-non-positivity subclass. |

---

## 1. Survey and premise check

Bibliographic details were read off the arXiv API (`p27_lit_check.py`, `p27_adv2_premise_refutation_search.py`, outputs
`results/p27_literature_check.json`, `results/p27_adv2_premise_search.json`) or Crossref on 2026-09-25, not from memory.
"Read" = I downloaded the PDF and read the model, the theorem statements I cite and the remarks; "abstract only" = abstract or
title only.

### 1.1 Directly on the joint question (all read)

1. **Genalti, G., Bhatt, S., Gatti, N., Metelli, A. M., "Catoni-Style Change Point Detection for Regret Minimization in
   Non-Stationary Heavy-Tailed Bandits", arXiv:2505.20051 (May 2025); AISTATS 2026 per the reference list of 1.1.2.**
   Model: piecewise-stationary, `Upsilon` breakpoints fixed before the trial, each epoch's laws satisfy `E|X - EX|^{1+eps} <= v`
   (CENTRED moment). Thm 2.5: minimax lower bound `>= (1/25) (K Upsilon)^{eps/(1+eps)} (v T)^{1/(1+eps)}` (I read the exponents
   off the extracted text; `Upsilon` is dropped by the text extractor). Robust-CPD-UCB = uniform forced exploration + a
   Catoni-FCS change detector + a stationary heavy-tailed UCB (Robust UCB, needs `(eps, v)`). Thm 4.8 / Cor 4.9-4.11: upper bound
   under **Assumption 4.7** (each epoch long enough for the forced exploration to visit every arm `L_j` times, `L_j` depending on
   `v, eps` and the smallest change), instance-independent form (Eq. 11) further needs `Delta_min` bounded below.
   Their conclusion: "An interesting future direction would be to study the HTPS MAB problem when `v` and `eps` are unknown."
2. **Genalti, G., Metelli, A. M., "Parameter-Free Heavy-Tailed Bandits", arXiv:2607.29460 (July 2026).** Stationary only (the
   only occurrence of "piecewise" is the reference to 1.1.1). Class `H_{eps,u}: E|X|^{1+eps} <= u` (RAW moment, the class I
   use). Thm 1 (Bubeck et al. lower bound `c u^{1/(1+eps)} K^{eps/(1+eps)} T^{1/(1+eps)}`), **Thm 4** (for any strategy unaware
   of `u`: `rate_dep * rate_free^{(1+eps)/eps} >= c T^{(1+eps)/eps}`), Thms 5-6 (AdaR-ETC attains the frontier; balanced
   `T^{(1+eps)/(1+2 eps)}`, "the best possible distribution-free guarantee ... by any algorithm unaware of `u`"), **Thm 7** (a
   single strategy independent of both `u, eps`: `T^{(3+eps)/(3(1+eps))}` for every fixed `eps > 0`), **Thm 8** (pairwise lower
   bound across moment orders), **Cor 9** (no uniform sublinear regret over `eps in (0,1]`). Their normalisation
   `U(nu) = max_i (E|X_i|^{1+eps})^{1/(1+eps)}` (eq. 15) is exactly my "moment-free" normalisation.
3. **Genalti, G., Marsigli, L., Gatti, N., Metelli, A. M., "(eps, u)-Adaptive Regret Minimization in Heavy-Tailed Bandits",
   arXiv:2310.02975.** Stationary. Thms 2 and 3 (u-adaptive / eps-adaptive minimax lower bounds), **Assumption 1 (truncated
   non-positivity, for rewards: `E[X 1{|X|>M}] <= 0` for the optimal arm)**, under which AdaR-UCB matches the non-adaptive rate;
   Thm 4 (Assumption 1 does not lower the non-adaptive minimax bound). *Reading caveat:* eq. (5) of Thm 2 is printed as
   `sup_u sup R/u^{1/(1+eps)} = +infinity`, which I could not reconcile literally with the uniform bound of 1.1.2 (Thm 5); I read
   it as normalised by `T^{1/(1+eps)}` and do not use it.
4. **Chen, Y., Huang, J., Dai, Y., Huang, L., "uniINF: Best-of-Both-Worlds Algorithm for Parameter-Free Heavy-Tailed MABs",
   arXiv:2410.03284.** Adversarial-or-stochastic, unknown `(sigma, alpha)`, STATIC regret, under truncated non-negativity
   (losses). (Abstract, Assumption 1/2, Table 2 read; proofs not.) Its Table 2 states: without Assumption 1 and with unknown
   parameters "No BoBW possible" (Genalti et al. 2024 Thms 2, 3).
5. **Aggarwal, V., "Parameter-Free Dynamic Regret under Heavy-Tailed Noise", arXiv:2607.27073v3 (July-Sept 2026).** Online convex
   optimisation, one unbiased stochastic subgradient per round with `p`-th central moment `sigma^p`, `p in (1,2]` UNKNOWN, path
   length `P_T` UNKNOWN, `G, sigma` unknown: `E R_T <= min{ C0 G D sqrt(T P) + C_p D T^{1/p} P^{(p-1)/p}, G D T }`, `P = 1 + P_T/D`, with a
   matching lower bound on every bounded convex domain. (Abstract, Table 1, eqs. (1.2)-(1.3) read; proofs not.) **This is the
   conjunction, solved, for full-information-type gradient feedback**: no exploration is needed to see a gradient noise sample,
   so the hidden-mass price of Section 2.2 does not arise. It does not transfer to bandit feedback.
6. **Wei, L., Srivastava, V., "Nonstationary Stochastic Multiarmed Bandits: UCB Policies and Minimax Regret", arXiv:2101.08980.**
   Variation-budget model, known `V_T`; heavy tails only in the finite-variance case (`Assumption 2: E X^2 <= 1`, "we restrict
   our discussion to eps = 1"); resetting/sliding-window Robust MOSS with `O((K V_T)^{1/3} T^{2/3})` (Thms 7, 11 statements
   read). So heavy-tailed non-stationary bandits with `eps = 1` and known budget predate 2025; `eps < 1` first appears in 1.1.1.
7. **Bubeck, S., Cesa-Bianchi, N., Lugosi, G., "Bandits with heavy tail", arXiv:1209.1727.** Read: **Lemma 2** (median-of-means:
   `k = floor(8 ln(e^{1/8}/delta))` blocks, with prob `>= 1 - delta`, `MoM <= mu + (12 v)^{1/(1+eps)} (16 ln(e^{1/8}/delta)/n)^{eps/(1+eps)}`,
   `v` the centred `(1+eps)`-moment; in the arXiv v1 text the moment is called `u` in the lemma statement and `v` in the bound, a
   typo I resolve as `v`), and Thm 3. This is the note's one black box (Section 2.4).

### 1.2 Non-stationary bandits, bounded/sub-Gaussian rewards (abstract only unless stated)

Besbes-Gur-Zeevi, arXiv:1405.3316 (NeurIPS 2014 version) and arXiv:1307.5449 (Oper. Res. 63(5), 2015, DOI 10.1287/opre.2015.1408);
Auer-Gajane-Ortner, "Adaptively tracking the best bandit arm with an unknown number of distribution changes", COLT 2019
(**byline read from the reference list of arXiv:2505.20051; not found on arXiv or Crossref by title, so not independently
verified**); Wei-Luo, arXiv:2102.05406 (MASTER; **I did not read its theorem statements; that it needs a base algorithm whose
stationary regret bound is known to the meta-algorithm and bounded rewards is from memory and unverified**); Mukherjee-Maillard,
arXiv:1905.13159; Cao-Wen-Kveton-Xie, arXiv:1802.03692 (Monitored-UCB); Liu-Lee-Shroff, arXiv:1711.03539 (CUSUM-UCB);
Suk-Kpotufe, arXiv:2112.13838; Chen-Lee-Luo-Wei, arXiv:1902.00980; Cheung-Simchi-Levi-Zhu, arXiv:1810.03024; Zhang-Lu-Zhou (Ader),
arXiv:1810.10815; Hadiji-Stoltz, arXiv:2006.03378 (adaptation to the range).

### 1.3 Heavy-tailed bandits, stationary or adversarial (abstract only)

Lee-Yang-Lim-Oh, arXiv:2010.12866; Huang-Dai-Huang (HTINF), arXiv:2201.11921; Cheng-Zhou-Ji, "Taming Heavy-Tailed Losses in
Adversarial Bandits and the Best-of-Both-Worlds Setting", NeurIPS 2024, DOI 10.52202/079017-1524 (Crossref); Tajdini-Scarlett-Jamieson,
arXiv:2506.04775 (linear); Lugosi-Mendelson survey, arXiv:1906.04280. Adjacent, skimmed, not a joint result: Huang-Golubchik-Huang,
arXiv:2303.01745 (queueing; EXP3.S extended to unbounded feedback); Peng et al., arXiv:2608.08424 and Cho-Kirch, arXiv:1910.12486
(distribution-free / heavy-tailed changepoint statistics, no bandit regret).

### 1.4 Classical background (cited, not re-proved)

Bahadur-Savage (no non-trivial confidence interval for a mean over a moment-free class; used only as intuition in Section 7 and
C3); Bernoulli's inequality `(1-p)^n >= 1 - np`; convexity of `|x|^{1+eps}`; Jensen. **I did not verify lemma numbers of any
classical result.**

### 1.5 Premise verdict and the residue

Fifteen differently worded arXiv queries (heavy-tailed x {piecewise-stationary, non-stationary, dynamic regret, change point,
switching, drift, restart, variation budget, infinite variance, corruption, parameter-free, unknown moment, tail index}) returned 50
distinct hits, 25 with heavy-tail and non-stationarity words in title/abstract. Opened: 2505.20051, 2607.27073, 2101.08980,
2303.01745, 2605.20269. **None is a bandit regret theory with unknown tail parameters and change points jointly.** The premise
stands, with the five qualifications of row 1 of Section 0. The **residue** is therefore the minimax rate itself.

---

## 2. Setting, precise claims, assumptions, black boxes

### 2.1 Setting (S)

* `K = 2` arms, horizon `T`, rewards independent across time and arms. A **piecewise-stationary (PS) instance** is a partition of
  `{1..T}` into at most `Upsilon + 1` consecutive epochs; within an epoch the two reward laws are fixed. Class
  `I(eps, u, Upsilon)`: every reward law of every epoch has `E|X|^{1+eps} <= u` (RAW moment). By Jensen `|mu| <= s := u^{1/(1+eps)}`,
  so every gap is `<= 2 s`.
* Regret = expected pseudo-regret against the best arm of each epoch: `R_T(pi, nu) = E sum_t (max_i mu_i(t) - mu_{I_t}(t))`
  (dynamic regret, the standard choice for PS bandits; the same object as Def. 2.4 of 1.1.1).
* **Moment-free PS rate.** A strategy `pi` has moment-free PS rate `F = F_pi(T, Upsilon)` if `R_T(pi, nu) <= u^{1/(1+eps)} F` for
  **every** `u > 0` and every `nu in I(eps, u, Upsilon)`. `pi` may not depend on `u`. `F*(T, Upsilon) := inf_pi F_pi`. (This is the
  scale-uniform raw-moment guarantee of eqs. (15)-(16) of 1.1.2; at `Upsilon = 0` it is theirs.)
* `d := (1+eps)/(1+2 eps)`, `m := Upsilon + 1`.

### 2.2 Claims

**Theorem 1 (lower bounds; `K = 2`, `eps in (0,1]`).** Let `pi` have moment-free PS rate `F`. `pi` may know `eps`, `Upsilon` and
the switch times. Then

* **(a)** `F >= min{ T/64 , c_a T^d }`, `c_a = 8^{-eps/(1+2eps)} 32^{-(1+eps)/(1+2eps)}` (`c_a = 0.0496, 0.0442, 0.0394` for `eps = 1, 0.5, 0.25`); holds for every `Upsilon >= 0`, in particular `Upsilon = 0`.
* **(b)** If `m | T`, `F >= (3/16) m^{eps/(1+eps)} T^{1/(1+eps)}`.

**Theorem 2 (upper bound: restarted median-of-means explore-then-commit, "RMETC").** Split `{1..T}` into blocks of length `H`. In
each block pull each arm `n = ceil(H^zeta)` times (round robin), compute for each arm the median of `k_H` equal-size block means
(`k_H = 1 + 8 ln H` rounded down to odd), commit to the arm with the larger value (ties: arm 1) for the rest of the block, restart.
RMETC uses neither `u` nor (for `zeta = 2/3`) `eps`, and never tests for change.

* **(i)** For every `u`, every `nu in I(eps, u, Upsilon)`, every `H` with `2n <= H` and `n >= 2 k_H`, with `s = u^{1/(1+eps)}`, `L_H = 1/8 + ln H`:
  `R_T <= s [ (T/H + 1) ( 2n + 8 + 48 H (16 L_H / n)^{eps/(1+eps)} ) + 2 Upsilon H ]`.
* **(ii)** `eps` known, `zeta = d`, `H = ceil((T/max(Upsilon,1))^{1/(2-d)})`: `F* <= 900 max(Upsilon,1)^{eps/(1+3 eps)} T^{(1+2 eps)/(1+3 eps)} L_H^{eps/(1+eps)}`. For `Upsilon = 0` (`H = T`): `F* <= 410 T^d L_T^{eps/(1+eps)}`.
* **(iii)** `eps` unknown, `zeta = 2/3`: exponent `a' = (3+eps)/(3(1+eps))`, `H = ceil((T/max(Upsilon,1))^{1/(2-a')})`: `F* <= C max(Upsilon,1)^{2 eps/(3+5 eps)} T^{(3+3 eps)/(3+5 eps)} L_H^{eps/(1+eps)}` (`C = 900`).

**Corollary (stationary tightness, `K = 2`).** `min{T/64, c_a T^d} <= F*(T,0) <= 410 T^d (1/8 + ln T)^{eps/(1+eps)}`, and `c_a T^d <= F*(T,0)` once `T >= 2^{4+1/eps}` (`= 32, 64, 256` for `eps = 1, 0.5, 0.25`; equality of `c_a T^d` and `T/64` at that `T`).
*[REFEREE 2026-09-25: the Corollary was previously stated as `c_a T^d <= F*(T,0) <= ...` with no `T`-range, dropping the `min{T/64, .}` guard of Theorem 1(a); as written it was not implied for `T < 2^{4+1/eps}`. This edit NARROWS the pure `c_a T^d` lower half to `T >= 2^{4+1/eps}`; the `min` form holds for every `T`. The asymptotic statement `F*(T,0) = Theta~(T^d)` is unaffected. Recomputed: `p27_referee_recompute.py`.]*

**Proposition 3 (exponent arithmetic).** With `Upsilon = T^beta` and the exponent of `T` in each rate: lower `max{d, (1+beta eps)/(1+eps)}`,
upper (ii) `(1+2eps+beta eps)/(1+3eps)`; the gap is `0.083` at `beta = 0`, maximal `0.167` at `beta = 1/3` (`eps = 1`), `0.050 / 0.100`
(`eps = 0.5`), `0.024 / 0.043` (`eps = 0.25`), and `0` at `beta = 1`. Table in Section 6.

**Proposition 4 (barrier certificate; a COMPUTATION, not a theorem).** Let `G(p, S)` be the hidden-rare-event family of Section 7.2
(arm 1 constant, arm 2 in the on-epochs `S` equal to `M = 2/p` w.p. `p`; [REFEREE 2026-09-25: ONE common `p` for all on-epochs, no heterogeneous `p_j`]), with the moment-free normalisation. For `eps in {1, 0.5}`,
`L in {2000, 20000}`, `m in {1, 4, 16, 64}` the value of the game restricted to `G` is at most `0.33-0.53` times
`max{T^d, m^{eps/(1+eps)} T^{1/(1+eps)}}` (exact DP for a specific pooling learner; `p` on a 70-point grid).

**Conjecture 5 (open).** `F*(T, Upsilon) = Theta~( T^{(1+eps)/(1+2 eps)} + (Upsilon+1)^{eps/(1+eps)} T^{1/(1+eps)} )`, for known and
unknown switch times alike ("A" in Section 6): the unknown-scale price is paid once, not once per regime, and adaptation to `Upsilon` is free.

### 2.3 Assumptions I added (all of them)

* **A1** `K = 2`. **A2** in-expectation pseudo-regret, raw-moment class, moment-free (scale-uniform) guarantee (the normalisation of
  1.1.2, not the centred `v` of 1.1.1). **A3** `eps` known in Thm 1 and 2(ii); unknown in 2(iii). **A4** `Upsilon` enters Thm 2 only through
  the tuning of `H`; the lower bounds hold even if `Upsilon` and the switch times are known. **A5** `m | T` in Thm 1(b) (otherwise use
  `m floor(T/m)`, a constant factor). **A6** `H` large enough for `n >= 2 k_H`, `2n <= H` in Thm 2. **A7** The lower-bound instances have
  two-point reward laws `{0, 2D/p}`; they violate truncated non-positivity (Assumption 1 of 1.1.3: the optimal arm carries a
  positive rare mass), so **Theorem 1 does not contradict adaptivity results proved under that assumption**, and says nothing about that subclass.
  **A8** RMETC ties are broken towards arm 1; irrelevant to the bounds.

### 2.4 Black boxes

* **BB1 (median-of-means, BCL13 Lemma 2).** For iid `X_1..X_n` with mean `mu` and `E|X - mu|^{1+eps} = v`, `delta in (0,1)`,
  `k = floor(8 ln(e^{1/8}/delta)) <= n/2`, `N = floor(n/k)`: with prob `>= 1 - delta` the median of the `k` block means is
  `<= mu + (12 v)^{1/(1+eps)} (16 ln(e^{1/8}/delta) / n)^{eps/(1+eps)}`. Statement read in the source; proof not re-derived. The lower
  tail follows by applying it to `-X` (median of block means commutes with negation for odd `k`). *Numerical support:* round 1 (A4)
  finds 0 violations of the `2 delta` two-sided coverage on centred Pareto data for 12 settings (`eps in {1, .5, .25}`, `n in {200, 2000}`,
  `delta in {.1, .01}`, 4000 repetitions each, `v` inflated by 10%). The bound is conservative there, so this is weak evidence.
* No other black box: Bernoulli's inequality, Markov, independence and convexity are used as textbook facts.

---

## 3. Proof of Theorem 1(a)

Units: multiply all rewards by `1/D`; take `D = 1`. Fix a strategy with moment-free rate `F` and suppose `F <= T/64`. Put

`p := max{ (32 F/T)^{(1+eps)/eps} , 1/T }`, `n_* := floor(1/(2p))`.

Then `p <= 1/2` (because `32 F/T <= 1/2` and `(1+eps)/eps >= 2`, and `T >= 2`), so `n_* >= 1`; `p >= 1/T` gives `n_* <= T/2`; and
`p^{eps/(1+eps)} >= 32 F/T`. Two instances (stationary, so members of `I(eps, u, Upsilon)` for every `Upsilon`):

* `nu0`: arm 1 `= 1` deterministic, arm 2 `= 0` deterministic. `u0 = 1`. Regret `R0 = E0[N_2]` (each arm-2 pull costs 1).
* `nu1`: arm 1 `= 1`; arm 2 `= M := 2/p` w.p. `p`, else `0`. Mean `2`; `E|X_2|^{1+eps} = p M^{1+eps} = 2^{1+eps} p^{-eps}`, `>= 1`, so
  `u1^{1/(1+eps)} = 2 p^{-eps/(1+eps)}`. Regret `R1 = E1[N_1]` (each arm-1 pull costs 1).

The guarantee gives `R0 <= F` and `R1 <= 2 p^{-eps/(1+eps)} F`.

**Coupling.** Let `U` be the learner's internal randomness and `Y_1, Y_2, ...` iid `Bernoulli(p)` (the `j`-th arm-2 pull under `nu1` returns
`M Y_j`; under `nu0` it returns 0). Let `A = {Y_1 = ... = Y_{n_*} = 0}` and `E = {N_2 <= n_*}` computed in the `nu0` run. `nu0` is deterministic
given the learner's choices, so `E` is a function of `U` alone and `A` is independent of `E`. On `A`, the `nu1` run coincides step by step with
the `nu0` run until the learner makes its `(n_*+1)`-th arm-2 pull. Hence on `A cap E` the `nu1` run has `N_2 <= n_*`, so `N_1 >= T - n_* >= T/2`.

`P(A) = (1-p)^{n_*} >= 1 - n_* p >= 1/2` (Bernoulli). **Case 1:** `E0[N_2] <= (n_*+1)/4`. Markov: `P(E^c) <= E0[N_2]/(n_*+1) <= 1/4`, so
`P(A cap E) = P(A) P(E) >= 3/8` and `R1 >= (T/2)(3/8) = 3T/16`. Combined with `R1 <= 2 p^{-eps/(1+eps)} F` this gives
`p^{eps/(1+eps)} <= 32 F/(3T)`, contradicting `p^{eps/(1+eps)} >= 32 F/T`. **Case 2** therefore holds: `E0[N_2] > (n_*+1)/4 > 1/(8p)`, and
`F >= R0 = E0[N_2] > 1/(8p) = min{ (1/8)(T/(32F))^{(1+eps)/eps}, T/8 }`.
Since `F <= T/64 < T/8`, the minimum must be the first entry: `F^{(1+2eps)/eps} > (1/8) 32^{-(1+eps)/eps} T^{(1+eps)/eps}`, i.e. `F > c_a T^d`.
If instead `F > T/64` the claim `F >= min{T/64, ...}` is trivial. `QED`.

*What this uses about the learner:* nothing except the guarantee on the two instances. It is allowed to know `p`, `M`, `eps`, `Upsilon`.

---

## 4. Proof of Theorem 1(b)

`D = 1`, `L := T/m`, `p := 1/L`, `M := 2L`. For `S subset {1..m}` let `nu^S` have arm 1 `= 1`, arm 2 `= 0` in epochs `j notin S`, and
arm 2 `= M` w.p. `p` (else 0) in epochs `j in S`. It has at most `m - 1 = Upsilon` switches. For `S != empty`: `E|X_2|^{1+eps} = (1/L)(2L)^{1+eps} = 2^{1+eps} L^{eps}`, so
`u_S^{1/(1+eps)} = 2 L^{eps/(1+eps)}`; for `S = empty`, `u = 1` and `R <= F <= 2 L^{eps/(1+eps)} F`. So **every** `S` satisfies `R_T(nu^S) <= 2 L^{eps/(1+eps)} F`.

**Lemma B1 (one epoch).** Let `S` be uniform on `{0,1}^m`. For any learner and any epoch `j`, `E[regret in epoch j | history before j] >= 3L/8`.
*Proof.* Given the history before `j` and `U`, let `Nbar in {0..L}` be the number of arm-2 pulls the learner would make in epoch `j` if every arm-2
pull returned 0 (this is a function of the past and `U` only). If epoch `j` is off, the run is exactly this run and regret `= Nbar`. If it is on, let
`Z` be the event that none of the first `Nbar` arm-2 pulls returns `M` (prob `(1-p)^{Nbar}`, independent of the past and `U`): on `Z` the run
coincides with the off run, so it makes `L - Nbar` arm-1 pulls, each costing 1. The on/off indicator of epoch `j` is independent of the past. Hence
`E[regret_j | past] >= (1/2) Nbar + (1/2)(L - Nbar)(1-p)^{Nbar} >= (1/2)[ L(1 - Nbar p) + Nbar^2 p ] = (1/2)[ L - Nbar + Nbar^2/L ] >= (1/2)(3L/4)`,
using Bernoulli and minimising over `Nbar` (minimum at `Nbar = L/2`). `QED`

Summing over epochs (tower property): `E_S E_{nu^S}[R_T] >= 3T/8`. Since every `S` obeys `R_T(nu^S) <= 2 L^{eps/(1+eps)} F`, the average does too, so
`F >= (3/16) T L^{-eps/(1+eps)} = (3/16) m^{eps/(1+eps)} T^{1/(1+eps)}`. `QED`

*Note.* The learner may use everything it saw in earlier epochs, including earlier revealed `M`-values; Lemma B1 holds conditionally on all of it.
The bound is the known-scale price: it is the bound one gets if `p` and `M` are known.

---

## 5. Proof of Theorem 2

### 5.1 Ingredients

*Central moment.* `v := E|X - mu|^{1+eps} <= 2^eps (E|X|^{1+eps} + |mu|^{1+eps}) <= 2^{1+eps} u` (convexity of `|x|^{1+eps}`, Jensen), so
`(12 v)^{1/(1+eps)} <= 2 . 12^{1/(1+eps)} s <= 24 s`. (Checked numerically on 20000 random discrete laws: 0 violations, adversarial round 1, A4.)

*One block.* In a block of length `H` with no switch, take `delta = 1/H`. By BB1 (both tails, both arms) with prob `>= 1 - 4 delta`, both MoM estimates lie within
`e_n := 24 s (16 L_H / n)^{eps/(1+eps)}` of the true means (`k_H` is `floor(8 ln(e^{1/8} H))` up to parity, i.e. the lemma's block count). If `Delta` is the gap and `Delta > 2 e_n`, the commit is correct with that probability.
Regret of the block: exploration `<= n Delta <= 2 s n`; commit stage `<= H Delta 1{Delta <= 2 e_n} + 4 delta H Delta <= 2 H e_n + 8 s`. So a clean block costs
`<= s[ 2n + 8 + 48 H (16 L_H/n)^{eps/(1+eps)} ]`. (If `n` exceeds `H/2` the block regret is `<= 2 s H`; this is the only place `2n <= H` is used.)

*Contaminated blocks.* A block containing a switch has regret `<= 2 s H` (gaps `<= 2s`). At most `Upsilon` blocks are contaminated.

*Odd block count.* If `k_H` is even I use `k_H - 1` blocks; then the failure probability in BB1 is at most `e^{1/8} delta` (the proof's `exp(-k/8)` loses `e^{1/8}`), i.e. `4 delta` becomes `4.6 delta`, a change absorbed in the constants (not re-derived; BB1's proof is not reproduced).

Summing: `R_T <= (T/H + 1) B(H) + 2 s Upsilon H` with `B(H) = s[2n + 8 + 48 H (16 L_H/n)^{eps/(1+eps)}]`: this is 2(i).

### 5.2 Rates

*(ii)* With `n = ceil(H^d)` the two exploration/estimation terms are `2 H^d` and `48 (16 L_H)^{eps/(1+eps)} H^{1 - d eps/(1+eps)}`; the exponents coincide (`= d`). Using
`16^{eps/(1+eps)} <= 4` and `n >= H^d`: `B(H) <= s[10 + 2H^d + 192 L_H^{eps/(1+eps)} H^d] <= 204 s L_H^{eps/(1+eps)} H^d` (for `H >= 8`). Tune `H^{2-d} = T/Upsilon`, so that `T H^{d-1} = Upsilon H`:
`R_T <= s L_H^{eps/(1+eps)} [204 (T H^{d-1} + H^d) + 2 Upsilon H] <= 410 s L_H^{eps/(1+eps)} Upsilon H` (`H^d <= Upsilon H` for `Upsilon >= 1`). `Upsilon H = Upsilon^{1 - 1/(2-d)} T^{1/(2-d)}`, and `1/(2-d) = (1+2eps)/(1+3eps)`, `1 - 1/(2-d) = eps/(1+3eps)`. Rounding `H` up costs at most a factor 2 (hence 900). For `Upsilon = 0` take `H = T`: `T/H + 1 = 2`.

*(iii)* With `n = ceil(H^{2/3})` (no `eps`): the terms are `H^{2/3}` and `H^{1 - 2 eps/(3(1+eps))} = H^{(3+eps)/(3(1+eps))}`, and `(3+eps)/(3+3eps) >= 2/3` iff `eps <= 1`. So `a' = (3+eps)/(3(1+eps))`, `2 - a' = (3+5eps)/(3+3eps)`, `1 - 1/(2-a') = 2eps/(3+5eps)`. The constants are as in (ii). The exponent `a'` is the one of Genalti-Metelli Thm 7, obtained here in one line. `QED`

### 5.3 What RMETC does and does not show

It shows an achievable jointly-adaptive rate. It does **not** show that heavy tails or unknown scale cost anything beyond the stationary price: exp2 (Section 8) shows the worst case of RMETC is attained by *bounded* arms with visible switches (each switch costs a whole block, `2sH`), i.e. by its obliviousness. See C5.

### 5.4 The consistency check of Theorem 1 and 2 (hand arithmetic, labelled)

For `Upsilon = 0`: `c_a T^d <= F* <= 410 T^d L_T^{eps/(1+eps)}` [REFEREE 2026-09-25: the lower half for `T >= 2^{4+1/eps}`, otherwise `T/64`, see the Corollary]; the constants differ by `~ 410 L_T^{eps/(1+eps)}/0.05 ~ 10^4`, of which a factor `7-9` is lossy proof constants in (a) (Section 8), and the rest are the BB1 constants (`12, 16`) and the `4 delta` union bounds in (ii). The rates match.

---

## 6. Exponents, the three candidate rates, and vacuity

Write `Upsilon = T^beta`. Exponents of `T` (`results/p27_exp4_exponent_table.json`; `H`-rate and `A`-rate are conjectural, `R` is Theorem 2):

* **LB** `= max{d, (1+beta eps)/(1+eps)}` (Theorem 1). **A** (Conjecture 5) has the same exponent as LB (sum of the two terms).
* **H** `= (1+eps+beta eps)/(1+2eps)`: `Upsilon^{eps/(1+2eps)} T^d`, the rate of *independent per-epoch u-unaware exploration with known switch times*, and (Section 7.3) of forced-exploration detection with a scale-free detector.
* **R** `= (1+2eps+beta eps)/(1+3eps)` (Theorem 2(ii)); **R'** for `eps` unknown `= (3+3eps+2 beta eps)/(3+5eps)`.

| `eps = 1` | `beta = 0` | `0.1` | `0.25` | `1/3` | `0.5` | `0.75` | `1` |
|---|---|---|---|---|---|---|---|
| LB (= A) | 0.667 | 0.667 | 0.667 | 0.667 | 0.750 | 0.875 | 1 |
| H | 0.667 | 0.700 | 0.750 | 0.778 | 0.833 | 0.917 | 1 |
| R (proved) | 0.750 | 0.775 | 0.812 | 0.833 | 0.875 | 0.938 | 1 |
| gap R - LB | 0.083 | 0.108 | 0.146 | **0.167** | 0.125 | 0.062 | 0 |

For `eps = 0.5`: LB `0.750, 0.750, 0.750, 0.778, 0.833, 0.917, 1`; H `0.750, 0.775, 0.812, 0.833, 0.875, 0.938, 1`; R `0.800, 0.820, 0.850, 0.867, 0.900, 0.950, 1`; R' `0.818, 0.836, 0.864, 0.879, 0.909, 0.955, 1`; max gap `0.100` at `beta = 0.25`.
Order relations (checked on 200000 random `(eps, T, Upsilon)`, adversarial round 2, S5): `LB-terms sum <= 2 H` and `H <= R`. By hand, `H/R = (Upsilon/T)^{eps^2/((1+2eps)(1+3eps))}`.

**Vacuity of the explicit Theorem 2 bound** (constants of 5.2; `p27_exp4_exponent_table.py`): the bound falls below the trivial regret `2 s T` only for `T > 2.9e10` (`eps = 1`, `Upsilon = 1`), `2.9e11` (`Upsilon = 10`), `1.6e12 / 1.5e13` (`eps = 0.5`, known), `3.2e13 / 3.1e14` (`eps = 0.5`, unknown), `1.1e16` (`eps = 0.25`, known), `4e19` (`eps = 0.25`, unknown). At realistic sizes (`T <= 1e7` hourly bars) **the bound is vacuous; only the exponent is informative.**
*[REFEREE 2026-09-25, no claim changed; quantifies a cost this note already attributes to obliviousness (C5).] The referee agrees
the bound is vacuous at realistic `T` and checked only that the vacuity constants match Section 5.2, not the thresholds above (which
I did not recompute in this round either). It also observes that at `eps = 1` the RMETC rate `Upsilon^{1/4} T^{3/4}` is weaker than
the restarted-UCB-style `Upsilon^{1/3} T^{2/3}` available when the scale is known (bounded case). Hand arithmetic, not a cited
theorem: with `Upsilon = T^beta` the `T`-exponents differ by `(3+beta)/4 - (2+beta)/3 = (1-beta)/12`, i.e. `0.083` at `beta = 0`,
`0` at `beta = 1` (`p27_referee_recompute.py`, part 3). This gap is the price of the scale-unaware ETC, not evidence about heavy
tails.*

---

## 7. Why the sandwich is not closed: a barrier analysis

### 7.1 What the natural lower-bound constructions give ((i) a proved inequality, (ii) an exact computation, (iii) an informal argument)

(i) *One hidden on-epoch.* Repeat the proof of Theorem 1(a) inside epoch `j` (history before `j` is identical under `nu0` and the alternative that switches arm 2 on only in epoch `j`): `E0[N_2^{(j)}] > 1/(8 p_j)`, `p_j = max{(32F/L)^{(1+eps)/eps}, 1/L}`. Summing over `m` epochs: `F >= sum_j E0[N_2^{(j)}] >= (m/8)(L/(32F))^{(1+eps)/eps} = m^{-1/eps}(T/(32F))^{(1+eps)/eps}/8`, i.e. `F >= c m^{-1/(1+2eps)} T^d`: **decreasing in `m`**, weaker than Theorem 1(a). (A shorter epoch has less at stake, hence a less binding alternative.)

(ii) *Bayes mixture with known `(p, M)`* (Theorem 1(b)): exact per-epoch Bayes risk `(1/2) min_n [n + (L-n)(1-p)^n]`; taking `p = 1/L` gives the known-scale rate; smaller `p` has bigger budget `p^{-eps/(1+eps)}` and gains nothing.

(iii) *Scale-varying epochs (informal argument, not a proof).* The budget of an instance is set by its largest scale, i.e. by the smallest `p_j` present; epochs with larger `p_j` are cheaper to handle and only enlarge the slack. Mixing scales therefore cannot beat a common smallest scale.
*[REFEREE 2026-09-25: this is the ONLY treatment of heterogeneous-scale epochs in the note and it is informal. The exact DP of 7.2 (Proposition 4) covers only the common-`p` family. Epochs with different `p_j` and `D_j p_j^{-a}` equalised are argued away here but neither proved nor computed; the referee found no counterexample and did not test such a family. Conjecture 5 is therefore genuinely open, not "barrier-certified" for heterogeneous hidden structure.]*

### 7.2 Computational certificate (Proposition 4)

Family `G(p, S)`, `m` known epochs of length `L`: arm 1 `= 1`; arm 2 `= 0` (off) or `M = 2/p` w.p. `p` (on, epochs in `S`); the adversary chooses `p` and `S`; normalisation `2 p^{-eps/(1+eps)}` (or 1 for `S = empty`). **Pooling learner** `Lrn(nbar)`: in every epoch pull arm 2 `nbar` times first, then commit to arm 1; at the **first revealed** rare event it learns `(p, M)` and from then on plays the Bayes-optimal per-epoch rule for known `p` (`n*(p) = argmin_n [n + (L-n)(1-p)^n]`). Its expected regret on `(p, S)` is computed **exactly** (DP over (epoch, number of on-epochs so far), then maximised over `S`; verified against an exhaustive enumeration of all `2^7` on-sets and against Monte Carlo, Section 10). `V := min_{nbar} max{ m nbar, max_p max_S R/b }` is an upper bound on the value of the game restricted to `G`.

`results/p27_exp5_pooling_family_value.json`: `V / max{T^d, m^{eps/(1+eps)} T^{1/(1+eps)}}` = 0.36, 0.43, 0.48, 0.51 for `m = 1, 4, 16, 64` (`eps = 1`, `L = 20000`) and 0.34, 0.41, 0.45, 0.39 (`eps = 0.5`); `V/H` falls from 0.37 to 0.13 (`eps = 1`) and 0.34 to 0.17 (`eps = 0.5`). **On this family the value is `Theta(max{.,.})`, not `H`.**

*Limits of the certificate.* One specific learner; one family (common `p` across on-epochs); a 70-point `p` grid; `m <= 64`, `L <= 2e4`; the learner is designed for the family and is not a valid strategy for the whole class. It certifies an *upper* bound on what this family can prove, nothing about other families. *[REFEREE 2026-09-25: in particular nothing about heterogeneous-`p_j` families; see the note after 7.1(iii).]*

### 7.3 Where `H` and `A` come from (heuristics, not proofs)

* **`H`** is what one gets if every epoch pays the stationary u-unaware price independently: `sum_j L_j^d = m^{eps/(1+2eps)} T^d`. It is achieved with known switch times by per-epoch ETC, and (heuristic) by forced exploration at rate `r` plus a scale-free detector: a relative change `rho = |Delta|/s` needs `~rho^{-(1+eps)/eps}` samples of the arm (Hölder: `|Delta| <= (2u)^{1/(1+eps)}(2 TV)^{eps/(1+eps)}`, tight for two-point laws), so regret `~ r T + T rho + Upsilon rho^{-1/eps}/r`, minimised at `rho^{(1+eps)/eps} = Upsilon/(r T)`, `r ~ (Upsilon/T)^{eps/(1+2eps)}`, value `Upsilon^{eps/(1+2eps)} T^d = H` (numerical optimum of this function: `r* = 0.534 (Upsilon/T)^{eps/(1+2 eps)}` for `eps = 0.7`, matching the calculus constant, adversarial round 2 S5). The power theorem of the scale-free detector is **assumed**, not proved.
* **`A`** is what pooling of scale information across epochs would give: pay `T^d` once to learn the scale, then the known-scale price per epoch. Exp5 shows this works on `G`; a general proof needs a learner whose confidence widths do not need `u`, i.e. exactly the object that does not exist yet.

### 7.4 What would close it

(1) A scale-free change detector with a regret proof (distribution-free rank/permutation tests give exact false-alarm control, C3; the missing piece is power against mean shifts at the `rho^{-(1+eps)/eps}` sample size for **all** laws in the class, plus a time-uniform union bound). (2) A lower-bound family with heterogeneous hidden structure that a pooling learner cannot exploit; 7.1 suggests none exists inside the hidden-rare-event class. (3) Either would move the sandwich; `A` versus `H` versus something between is the open question.

---

## 8. Numerics (light, all after the proofs)

* **exp1** (`p27_exp1_two_point_exact.py`). Exact two-instance minimax value `F2pt` (mixtures of exploration lengths, exact) vs the closed-form bound of Theorem 1(a): ratio `6.9-7.2` (`eps = 1`), `7.4-7.8` (`0.5`), `8.4-8.7` (`0.25`), `T in {200,...,20000}`; `F2pt / T^d = 0.32-0.36`. Exact Bayes DP of the on/off epoch equals the closed form `(1/2) min_n h(n)` and satisfies `>= 3L/8` with minimum ratio `1.000` (`L = 2`, tight) and `1.04-1.07` for `L >= 3`.
* **exp2** (`p27_exp2_restart_etc_hard_family.py`, analytic). RMETC worst case on the hard family: fitted `T`-exponent `0.77-0.80` (`eps = 1`), `0.81-0.82` (`0.5`, known), `0.84-0.87` (`0.5`, unknown) against proved `0.75, 0.80, 0.818`; fitted `Upsilon`-exponent `0.23 / 0.18` vs `0.25 / 0.20`. `F/LB` between `16.7` and `131.6`. Deviations from the proved exponents are log factors and the `Upsilon`-range; the worst case is dominated by **visible switches on bounded arms** (5.3, C5).
* **exp3** (`p27_exp3_mc_validation.py`, real random draws). (i) analytic block-decision probability `P_pick` vs 20000-draw MC on 9 settings: all within `~1.3` standard errors after correction C1 (before it, `0.070` vs `0.042` at `(n,p) = (500, .07)`). (ii) RMETC vs an **oracle that restarts at the true switch points**, centred Pareto (`alpha = eps + 1.1`), `T = 2e4-4e5`, `Upsilon in {2, 8}`, 16 seeds: RMETC regret is `1.9x-3.7x` the oracle's and `7%-27%` of the trivial `0.5 T`; the ratio grows slowly with `T` (`2.9 -> 3.7` at `eps = 1`, `Upsilon = 2`), as `T^{1/12}` would predict. Benign instance, **not** a worst case.
* **exp4** (`p27_exp4_exponent_table.py`): Section 6.
* **exp5** (`p27_exp5_pooling_family_value.py`): Section 7.2.

---

## 9. Real-data check (optional; only the piece it can test)

`p27_real_data_check.py`, `results/p27_real_data_check.{json,log}`. **Question:** do the moment scale and the tail index of real financial returns drift across regimes (the premise behind needing joint adaptation)? **Not tested:** any regret bound; returns are not bandit rewards and are dependent (problem 25).

**Hygiene (lesson of problem 24).** *XAUUSD:* `bars_2020_2026.csv`, 3,382,560 one-minute rows, of which 1,114,101 (33%) are weekend filler bars (`tick_volume <= 1`) and are dropped (documented quirk of problems 20/25); resampled to hourly last; 4 duplicate hour stamps merged; 38,128 hourly bars 2020-01-02 to 2026-06-23 (2026 is partial); 95.6% of consecutive gaps are exactly 1 hour; 346 returns spanning gaps `> 6` hours (weekends/holidays; maximum gap 77 h) are excluded; zero-return share 0.15%; largest `|r|` 5.9%. *BTCUSDT:* `BTCUSDT_spot_1h_full.csv`, 70,059 hourly bars 2018-08-01 to 2026-08-01, no duplicates, 99.97% of gaps exactly 1 hour, 22 returns over gaps `> 1` hour excluded (maximum gap 11 h), largest `|r|` 20.1%. **Single-observation dominance:** share of the largest `|r|^2` in the year's second-moment sum: XAU 1.2%-2.9% except **2026: 6.8%**; BTC 0.8%-7.1% (**2020: 7.1%**, the March crash; 2018: 4.6%); removing the single largest observation changes the 1.5-moment scale by `< 1.7%` in every year (`0.983-0.998` ratio), so the scale results are not driven by one bar.

**Results** (regimes = calendar years with `>= 800` returns; scale `s = (E|r|^{1.5})^{1/1.5}`; Hill index of `|r|` at the top 5%; 300-replicate 24-hour block bootstrap):

| | max/min year scale | max/median | high-/low-vol tercile scale | Hill by year | heterogeneity `Q` (df) | `p` |
|---|---|---|---|---|---|---|
| XAUUSD | 2.50 | 2.14 | 1.74 | 2.50, 2.64, 2.56, 2.71, 2.89, 3.02, 2.12 (SE 0.14-0.18) | 16.8 (6) | 0.010 |
| BTCUSDT | 2.16 | 1.41 | 1.93 | 2.11, 2.23, 2.19, 2.91, 2.57, 2.40, 2.73, 2.65, 2.77 (SE 0.11-0.20) | 29.9 (8) | 2e-4 |

*[REFEREE 2026-09-25, partial-year sensitivity (`p27_referee_recompute.py`, `results/p27_referee_recompute.log`).]* The XAUUSD row's
`2.50` and `2.14` use 2026 as one of the "years", but 2026 is a partial year (Jan-Jun, `n = 2772`; largest-observation share of the
second-moment sum `6.8%`, `2.6%` at the 1.5-moment). Its scale (`0.003417`) is the maximum and 2023 (`0.001364`) the minimum. On the six
full years 2020-2025: max/min **`1.47`**, max/median **`1.29`**, Hill `2.50-3.02`, heterogeneity `Q = 7.49` (df 5, `p = 0.19`; not
significant, same per-year bootstrap SEs). Dropping the single largest bar changes 2026's scale by only `1.7%`, so the 2026 level is a
broad H1-2026 effect, and this data cannot say whether it is a genuine regime or an incomplete-window effect. The row as printed is
therefore correct but **its XAU headline depends on that one partial year**; the `1.74` tercile ratio was not recomputed without
2026. BTCUSDT: extremes are 2021 and 2023 (both full years), so `2.16` and `1.41` stand; full years 2019-2025 give `Q = 21.80`
(df 6, `p = 0.0013`), unchanged in conclusion.

(Vol regimes use the trailing 720-return RMS, shifted by one bar, so the label uses only past data; tercile scale ratios are compressed by construction.) **Reading.** The scale drifts by a factor `~2-2.5` across years, so in the uniform-`u` benchmark the calm regimes have `~2x` slack; tail-index drift is statistically visible but modest (`2.1-3.0`, Hill at 3%/5%/8% differ by up to 0.7 within a year, so the level is estimator-dependent). Hill under volatility clustering is biased and the block-bootstrap SE may be too small, so the `p`-values are indicative only. Every year's Hill point estimate exceeds 2 while several intervals reach 2: `eps = 1` (finite variance) is borderline for hourly returns in some years, which matters for which regime of the rates applies. The data do not decide between Conjecture 5 and `H`. *[REFEREE 2026-09-25, narrows the first sentences of this paragraph for XAUUSD only: "a factor `~2-2.5` across years", "`~2x` slack" and "statistically visible" tail-index drift hold for XAUUSD only if the partial year 2026 is counted; on full years XAUUSD scale drift is `~1.5x` (max/median `~1.3x`) and Hill heterogeneity is not significant (`p = 0.19`). The BTCUSDT statements (`2.16x`, `Q` significant) are unaffected. The intra-sample volatility-tercile ratio (`1.74` XAU, `1.93` BTC) still supports scale variation across volatility regimes, but the XAU tercile figure was not recomputed without 2026.]*

---

## 10. Verification: adversarial rounds and labelled corrections

### 10.1 Round 1 (fresh notation, fresh code, fresh RNG `PCG64DXSM(777001)`; `p27_adv1_fresh_rederivation.py`, `results/adv1.log`)

* **A1** Theorem 1(a)'s proof chain executed literally with a fresh LP over ALL exploration lengths `0..N` (`scipy linprog`): for `eps in {1, .5, .2}`, `N in {100, 400, 1500}`, `Phi in {.25,.5,.9,.999} x bound`, `V(q(Phi)) > Phi` in 36 of 36 cases, minimum `V/Phi = 6.36`; `sup_q V / bound = 6.8-10.5`. (The proof's constants are loose by `~7`.)
* **A2** Exact Bayes risk of the on/off epoch by brute-force enumeration of all `2^L` action strings, `L = 1..8`: equals the closed form to `1e-9`, `>= 3L/8` (tight at `L = 2`).
* **A3** A learner that raises its exploration after seeing reveals in earlier epochs (`m = 6`, `L = 40`, 4000 random on/off patterns): average regret `96.7 >= 90 = m 3L/8`.
* **A4** `v <= 2^{1+eps} u` (0 violations in 20000 random discrete laws); BB1 coverage (0 violations, conservative).
* **Outcome:** no refutation.

### 10.2 Round 2 (fresh RNG `Philox(20260925)`; `p27_adv2_premise_refutation_search.py`, `p27_adv2_stress.py`, `results/adv2_*.log`)

* **Premise refutation search:** Section 1.5. Found and read Wei-Srivastava (1.1.6), which qualifies the survey's premise (C0(v)); nothing closes the bandit conjunction.
* **S1** 200000 random `(eps, N, Phi)` with `Phi < min(N/64, c_a N^d)`: all side conditions of the proof hold (`q <= 1/2`, `1 <= n_* <= N/2`, `q^{eps/(1+eps)} >= 32 Phi/N`, `1/(8q) > Phi`), 0 violations; at `Phi = 1.05 x bound`, the contradiction fails in 1999/2000 draws, so the bound is where the argument stops.
* **S2** exhaustive enumeration over all `2^7` on-sets equals the DP maximum of exp5 (808.0456 both).
* **S3** Monte Carlo (60000 runs) of the pooling learner: `527.84` vs exact `528.48`.
* **S4** RMETC with real random draws on the hard family with random switch positions (`T = 2e5`, `Upsilon = 6`): normalised regret `438-13539` across `p in {.5, ..., 1e-4}`, all `>= 222 =` the Theorem 1 bound for these parameters.
* **S5** `LB <= 2H`, `H <= R` on 200000 random points, 0 violations; forced-exploration optimum matches calculus.
* **Outcome:** no refutation of any theorem or numeric. Round 2 also *attacked the conceptual claims* (Sections 7.1-7.3) by hand; see C2, C3, C5.

### 10.3 Labelled corrections

* **C0 (premise; survey text).** The survey says two papers "are literally complementary halves of the same stated open problem (one solves unknown-regime/known-tails, the other known-regime/unknown-tails, neither attempts the conjunction), one of them proves a real impossibility theorem in the strictly easier sub-case". Verified true in essence, with: (i) 1.1.1 does not "solve" its half: known `(eps, v)`, Assumption 4.7, `Delta_min`; (ii) 1.1.2 has no regime at all (`Upsilon = 0`), "known-regime" is a mislabel; (iii) its impossibility holds without truncated non-positivity (1.1.3), under which stationary adaptation is free and my Theorem 1 says nothing; (iv) the OCO analogue of the conjunction is solved (1.1.5), so the open question is specifically *bandit feedback*; (v) heavy-tailed non-stationary bandits with known budget exist for `eps = 1` (1.1.6).
* **C1 (bug in my own analytic experiment).** In `p27_exp2_restart_etc_hard_family.py`, `P_pick` used `binom.sf((B-1)//2 - 1, B, q)` for `P(Bin(B,q) >= (B+1)/2)`; the correct argument is `(B-1)//2`. Caught because the MC in exp3 disagreed (`0.070` vs `0.042`). Fixed; exp2 and exp3 rerun. Effect on reported fits: none beyond the third digit (the worst case is dominated by the null/visible-switch terms).
* **C2 (retracted hypothesis).** Early in the session I expected that adapting jointly to unknown `u` and to switches "provably costs more than either alone" (rate `H`, exponent excess `eps^2(1-beta)/((1+eps)(1+2eps))` over the known-scale term). The two proved lower bounds do not show it, the constructions of 7.1 do not show it, and exp5 shows a pooling learner defeats it on the family; I therefore do **not** claim it. `H` is kept only as "what per-epoch independent exploration gives".
* **C3 (retracted hypothesis).** I first believed change detection with uniform false-alarm control is impossible under unknown `u` (Bahadur-Savage). False for distribution-free tests (rank/permutation tests are exactly valid under exchangeability whatever the tail). What Bahadur-Savage forbids is power against a mean shift carried entirely by unseen mass; the regret normalisation already charges that. No claim in this note depends on it.
* **C4 (unreconciled reading).** Eq. (5) of Genalti et al. 2024 Thm 2 reads `sup_u sup R/u^{1/(1+eps)} = +infinity`, at odds with the uniform bound of Genalti-Metelli Thm 5 unless normalised by `T^{1/(1+eps)}`. Not relied upon.
* **C5 (retracted hypothesis).** I first read the restart rate `T^{(1+2eps)/(1+3eps)}` as the price of heavy tails plus switches. Exp2 shows RMETC's worst case is *bounded arms with visible switches* (each switch costs `2 s H` for an oblivious restart), so the rate is the price of obliviousness. A detection-based scheme could beat it, as the R-CPD-UCB paper does with known parameters.

### 10.4 Not checked

*[REFEREE 2026-09-25: the independent referee's own not-checked list, and what it leaves this note still self-verified on, is Section R.3.]* Proof of BB1; lemma numbers of any classical result; the theorem statements of Wei-Luo, Auer-Gajane-Ortner, Besbes-Gur-Zeevi, HTINF, uniINF (abstract-level only); Aggarwal's proofs; that no journal-only or very recent (Sep 2026) paper closes the bandit conjunction (arXiv keyword search only); `K > 2`; Thm 2's explicit constants were not optimised; the pooling learner of Section 7.2 was not tested outside family `G`.

---

## 11. Proved / conjectured / tested-and-failed / open

| item | status |
|---|---|
| Theorem 1(a): `F >= min{T/64, c_a T^d}` (u-unaware, any `Upsilon`) | **proved** (Sec. 3); exact LP check; re-derivation of a known frontier |
| Theorem 1(b): `F >= (3/16) m^{eps/(1+eps)} T^{1/(1+eps)}` | **proved** (Sec. 4); exact DP/enumeration; raw-moment version of a known bound |
| Theorem 2: RMETC `F <= C Upsilon^{eps/(1+3eps)} T^{(1+2eps)/(1+3eps)}`, unknown-`eps` form `Upsilon^{2eps/(3+5eps)} T^{(3+3eps)/(3+5eps)}` | **proved** modulo BB1 (Sec. 5); vacuous below `T ~ 1e10` |
| `F*(T,0) = Theta~(T^d)` for `K = 2` | **proved** (Corollary) |
| Barrier: the hidden-rare-event constructions analysed give only `max` of the two lower bounds | 7.1(i) **proved inequality**, 7.1(ii) exact computation, 7.1(iii) informal; 7.2 **computational** (grid-limited; [REFEREE 2026-09-25] common-`p` family and one pooling learner only, heterogeneous `p_j` informal) |
| Conjecture 5: `F* = Theta~(T^d + m^{eps/(1+eps)} T^{1/(1+eps)})` | **conjectured**, evidence exp5 + pooling heuristic |
| `H`-rate as a forced price of joint adaptation | **tested and failed** (C2) |
| Uniform false-alarm control impossible under unknown `u` | **tested and failed** (C3) |
| A scale-free change detector with a regret guarantee | **open** |
| Matching lower bound / upper bound in the gap (`<= 0.167` exponent) | **open** |
| Unknown-`eps` lower bound with switches (Genalti-Metelli Thm 8 analogue) | **open** |
| `K > 2`; dependent rewards; truncated non-positivity subclass; high probability | **open / not attempted** |

---

## 12. Files

`research/problem27_heavy_tailed_regime_adaptive_bandit_regret/`: `p27_arxiv_search.py`, `p27_lit_check.py`, `p27_adv2_premise_refutation_search.py` (literature);
`p27_exp1_two_point_exact.py`, `p27_exp2_restart_etc_hard_family.py`, `p27_exp3_mc_validation.py`, `p27_exp4_exponent_table.py`, `p27_exp5_pooling_family_value.py` (numerics);
`p27_real_data_check.py`; `p27_adv1_fresh_rederivation.py`, `p27_adv2_stress.py` (adversarial); `p27_referee_recompute.py` (referee round, Section R: Corollary threshold, partial-year sensitivity, exponent difference; reads only `results/p27_real_data_check.json`; output `results/p27_referee_recompute.log`); `p27_chart.py`, `p27_summary_2026-09-25.png`; `results/*.json`, `results/*.log`.
Machine discipline: one Python process at a time, `OMP/MKL/OPENBLAS_NUM_THREADS = 1`, all runs `< 3` minutes, no GPU, no network beyond the arXiv/Crossref APIs; free RAM `~1.3 GB` before each run.

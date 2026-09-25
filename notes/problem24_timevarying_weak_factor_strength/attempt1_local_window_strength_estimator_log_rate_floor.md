# Problem 24 — Time-varying weak-factor strength: an estimation theory for a smoothly drifting `alpha_k(t)`
# in the LATENT-factor setting. CONDITIONALLY (Theorem L1: a proof sketch by adaptation, resting on new high-level localised
# hypotheses), a local-window version of Chen–Lam's strength estimator attains their `O_p(1/log d)` rate; over an unknown-scale
# class that rate cannot be beaten (class-minimax, scope stated in Prop. 3), so, for Hölder exponents `beta <= 1`, smoothness of
# `alpha(t)` buys nothing but a polylog in `T`; an exact bias law with two regimes; and four self-caught errors in the first draft
# [title reworded 2026-09-25, second referee pass: the earlier "attains ... cannot be beaten" phrasing overstated L1 and Prop. 3, see C5–C7]

*Branch `attempts/problem24-timevarying-weak-factor-strength` (from `survey/area11-financial-ml-theory`, worktree
`D:/mdr-p24`). Written 2026-09-24, attacking that survey's candidate 8 ("weak-factor strength instability: no
estimation theory once `alpha_k` is allowed to vary over time"). The session was interrupted by a machine crash
after Experiments 1–4 had finished and before Experiment 5 wrote a result; everything on disk was re-validated
(all four surviving result files parse and match the console output recorded before the crash) and Experiment 5
was re-run from scratch in a lighter form (see §8, item 8).*

Code: `research/problem24_timevarying_weak_factor_strength/` (`p24_common.py`, `p24_exp1..exp6_*.py`, `p24_exp4b_gap_artefact_diagnostic.py`, `p24_exp4b_xcheck_v2.py`
(both added 2026-09-25, see Corrections), `p24_analysis1_first_principles.py`, `p24_analysis2_bias_lemma_checks.py`, `p24_make_tables.py`, `run_light.ps1`;
second-pass additions 2026-09-25: `p24_r2_check_deterministic_and_hygiene.py`, `p24_r2_check_v4loc_probe.py`).
Every number in §6–§7 (and every number quoted from the second-pass checks) is emitted by `p24_make_tables.py` from `results/*.json` (table text in
`results/p24_tables.md`); none is hand-transcribed.

> **CORRECTED 2026-09-25 — read the "Corrections" section (immediately below the citation box) first.** An independent referee found that
> the real-data reading in §7 (and in the "Applied check" row of §0) was an artefact of a data-construction bug in Experiment 4. That
> reading is **retracted**; §7 is rewritten, and §0, §8 and §10 carry labelled corrections. The first-round correction left §4–§6 (theory and
> simulations) untouched because none of it uses the real panel; **the second pass (next box) does change §0, §3, §4, §6–§10.**
>
> **SECOND-PASS CORRECTIONS 2026-09-25 (second independent referee, verdict MATERIAL_ISSUES; see Corrections C5–C10 and the subsection "Second referee pass").**
> (1) **Theorem L1 is downgraded from "proved by adaptation" to a conditional theorem with a proof sketch.** Its hypotheses (V3-loc), (V4-loc) and (R) are
> new, high-level, and not derived from Chen–Lam's global assumptions; in particular nothing here shows that a *whole-sample* `Qhat` attains the error rate
> at the *local* exponents when strengths drift. The window-size corollary and the upper half of the minimax statement inherit this. Nobody, including the
> referee, has found a counterexample: this is a change of *status*, not a claim that L1 is false.
> (2) Prop. 3's scope is restated (class-minimax; not claimed at the `alpha_1 ≡ 1, C ≡ 1` design used in every simulation; class check for all `u`).
> (3) The `(log d)^{1/beta}` polylog is meaningful only for `beta <= 1`. (4) The code label "L1" (= Prop. 1) is disambiguated and the ordering/no-crossing
> assumption made explicit. (5) The retracted Experiment-4 output is flagged inside its script docstring and JSON.
> **The round-5 edits (this box and C5–C10) have not been re-refereed.**

> **Citation integrity (per project rule 3).** Author lists below were checked against structured metadata, not
> memory: arXiv API (`export.arxiv.org/api/query`) for 2405.07294 (Weilin Chen, Clifford Lam), 2404.01546 (Bin Chen,
> Elynn Y. Chen, Stevenson Bolivar, Rong Chen), 2109.03773 (**Jushan Bai, Serena Ng** — I would not have guessed
> this byline unaided), 2405.02217 (M. Hashem Pesaran, Ron P. Smith), 2305.05934 (Jie Wei, Yonghui Zhang),
> 1612.06928 (Matteo Barigozzi, Haeran Cho, Piotr Fryzlewicz), 2307.10067 (Philipp Gersing, Matteo Barigozzi,
> Christoph Rust, Manfred Deistler); Crossref API for Bailey–Kapetanios–Pesaran (*J. Applied Econometrics* 36, 2021,
> DOI 10.1002/jae.2830: Natalia Bailey, George Kapetanios, M. Hashem Pesaran), Massacci (*J. Business & Economic
> Statistics* 43, 2025, DOI 10.1080/07350015.2024.2444344: Daniele Massacci; the working-paper version CSEF WP 685,
> Sept 2023, was read through its introduction, model and asset-pricing-implications sections, not its proofs or empirics) and Motta–Hafner–von Sachs (*Econometric Theory* 27, 2011, DOI
> 10.1017/s0266466611000053: Giovanni Motta, Christian M. Hafner, Rainer von Sachs). One relevant 2021 *J. Statistical
> Planning and Inference* paper on change-point latent factor models (title "Estimating change-point latent factor
> models for high-dimensional time series") is mentioned in §1 only as a pointer: its author list could not be
> retrieved from a structured source in this session, so it is deliberately **not attributed to anyone**. The
> "Chudik et al. (2011)" and "Pesaran–Smith (2021a,b)" references appear only as *quoted from Massacci's text*
> (I did not independently verify those two bylines). **[Added 2026-09-25, second pass]** The seven arXiv author lists and the three Crossref author lists above were re-queried
> in the second pass and match exactly (arXiv API, Crossref API; no other sources); the paper full texts were not re-read beyond Chen–Lam (Second referee pass, "Citations").

---

## Corrections (dated 2026-09-25; added after an independent referee's review; the original text elsewhere is amended only with labelled `[CORRECTED 2026-09-25]` tags)

Each referee finding was checked independently before anything was changed (fresh code, `p24_exp4b_gap_artefact_diagnostic.py`, which first
reproduces the stored Experiment 4 output to `1.3e-11` and then diagnoses and corrects it). Its numbers are in `results/p24_exp4b_gap_artefact_diagnostic.json`
and `results/p24_tables.md`.

**C1. The real-data reading of the 2026-09-24 draft is RETRACTED (referee finding: confirmed, with two numerical details that differ from the referee's report).**
*Retracted claims:* (i) "second factor `≈ 0.8` across mid-2022 to late 2023, falling below `0.3` from 2024"; (ii) the "stress-period" reading of that plateau;
(iii) "the qualitative pattern that motivated this problem"; (iv) the global (whole-sample) strengths `[0.869, 0.425, 0.251, 0.145]`; (v) the
`0.05–0.30` post-2024 range as a *contrast* with a high plateau (the post-2024 values themselves are re-estimated below).
*What was wrong.* Experiment 4 formed its panel as an inner join of dates over 169 symbols. Five of those symbols have holes in their daily history
(missing calendar days in the CSVs: FTTUSDT 310, CVCUSDT 153, LUNAUSDT 17, STRAXUSDT 7, QUICKUSDT 3; I did not check why, a halt or delisting is the obvious candidate), so the
join silently deleted 334 calendar days: the 1370 retained price rows span **1703 calendar days**, with gaps of **18** (2022-05-13→05-31), **311**
(2022-11-15→2023-09-22) and **8** (2024-03-20→03-28) days. `log(P[1:]/P[:-1])` then turned each gap into one "daily" return. After standardisation the 311-day row
has squared norm `12,801` against a median row of `92`, and its squared projection on the whole-sample second singular direction is `10,605`, i.e. **87.4% of that
direction's whole-sample sum of squares comes from this single row** (the second direction is essentially the cross-section of that one 311-day return; its largest-magnitude loadings are
QUICK, LAZIO, INJ, CFX, FET; only 0.09% of the row's squared norm is in the FTT column). Every 182-row window containing the row is therefore
dominated by it: in those windows the row supplies 96–98% of the second direction's window sum of squares, which is why the value is flat at `0.796–0.801`
(`log(10605/182)/log 169 ≈ 0.79`) in all of them.
*Verification (mine, fresh code).* Exact reproduction of the stored windows (max abs difference `1.3e-11`); the corrected V2 panel's 51 windows were reproduced by a second implementation (`p24_exp4b_xcheck_v2.py`: different loader logic, eigendecomposition of the covariance instead of an SVD, pandas date windows) to `1.4e-15` (same agent, same data files); the referee's numbers `12,801 / 92 / 10,605` and `T=1369` return rows (1370 price rows) over `1703` calendar days reproduce.
Leaving only that row out of the window sums (with the contaminated `Qhat` kept fixed) takes the direction-2 value from `0.796–0.801` to `0.179, 0.107, 0.100, 0.094, 0.022, 0.005, 0.011`
in the seven affected windows; the window-rank-2 value goes to `0.526` (first window, where a *different* direction, the third, takes over) and then `0.230–0.085`. The first window free of the row
(centre 2024-01-21) reads `0.13`. *Where I differ from the referee's report (details, not substance):* (a) I count **7** windows containing the row (centres 2022-08-19 … 2023-12-22 at 30-row steps), not 8;
(b) the referee's "`0.09–0.18` after removal" matches the first four windows only; the last three go lower, as above. The finding itself is fully confirmed.
*Not reported by the referee, found by my own check.* The other two gap rows are also spurious multi-day returns. The 18-day row (squared norm `3123`) supplies `31.7%` of the *third* direction's whole-sample sum of squares
and is the largest single day, at `55–66%` of that direction's window sum of squares, in each of the five windows that contain it (centres 2022-04-04 … 2022-08-19); the early-2022 window-rank-2 values `0.50–0.52` in the retracted table
(which are that third direction) were therefore also contaminated. The 8-day row (squared norm `1859`) has no comparable influence (`≤ 1.2%` of any direction's whole-sample sum of squares).
*What the corrected runs show* (details in the rewritten §7): on two gap-free panels (V1: 169 symbols, the 3 gap-spanning returns dropped; V2: the 164 complete-history symbols, 1703 consecutive daily returns,
no gap by construction) everything re-estimated, the global strengths are `[0.878, 0.258, 0.153, 0.126]` (V1) and `[0.876, 0.271, 0.142, 0.120]` (V2), and the window-rank-2 strength never exceeds
`0.46` (V1) / `0.51` (V2); there is **no plateau near `0.8`**. Consequently the statement that the second factor was "comparable in strength to the first" in a "stress period" has no support in this panel.
**C2. Mislabelled window width (my own check, not a referee finding).** §7 and the table caption said "local windows of half-width 182 days". The code uses `h = 0.5·182/T` in rescaled time, i.e. a window **182 rows wide (half-width ≈ 91)**;
the JSON field `T_eff = 182` was right, the words were wrong. Corrected in §7 and in the `p24_make_tables.py` caption; the Experiment 4 script now carries a header notice (its behaviour is deliberately unchanged so its stored JSON stays reproducible).
**C3. Caveat list of §7 was incomplete.** Caveat (g) covered a discrete regime change inside a window but not (h) data-construction integrity (calendar continuity of an inner-joined panel), nor (i) the fragility of a whole-sample-SVD `Qhat` to a
single observation, nor (j) single-day dominance that *remains* in gap-free windows. All three are now in §7. Lesson recorded: the whole-sample second direction was an outlier row, so a plateau *identical across windows* should have been read as a single-observation fingerprint at the time.
**C4. Effect on the rest of the note.** No effect on the *results* of §1–§6 and §9 (theory and simulations do not use the real panel; the §5 bullet about the first data loader is amended only to record that its fix was insufficient), and none on the status of Theorem L1 (see the amended §8 item 5: a referee's review of this note does not upgrade L1's status) **[SUPERSEDED 2026-09-25 by the second referee pass: this sentence, and §8 item 5's "L1's status is unchanged", are withdrawn; L1 is downgraded, see C5]**. Amended, with tags: §0 ("Applied check"), §5 (last "smaller items" bullet), §7 (rewritten), §8 (items 5 and 7 amended; new item 9 = round 4), §10 (last row).

**Second referee pass (round 5), corrections C5–C10.** Each was checked independently before any edit (fresh code where a number was involved, `p24_r2_check_*.py`; results in `results/p24_r2_check_*.json`, tables in `results/p24_tables.md`, Parts A–E). Overall verdict of that referee: MATERIAL_ISSUES (one material finding, four minor). The referee found no counterexample to anything; the disputes are about *status and scope*. The per-finding summary, the referee's "not checked" list and the resulting verification status are in the subsection "Second referee pass" at the end of this section.

**C5. Theorem L1 is DOWNGRADED to a conditional theorem with a proof sketch (second referee, finding 1, severity material; confirmed as a *status* finding. No counterexample to L1 was found by the referee or by me).**
*Retracted wording:* "Theorem L1 (proved by adaptation, under stated high-level assumptions)" (§0); "proved by adaptation of Chen–Lam's Thm 1" (§4 heading); "Proved by adaptation ... conditional on the localised high-level assumptions" (§10); "all localised copies of Chen–Lam's V2–V5, kept at the same high-level status as theirs" (§3); and the statements in C4 and §8 item 5 that L1's status was "unchanged" and that the only material finding relayed concerned §7.
*Why the label had to change.* (i) **(V4-loc)** asks a *whole-sample* `Qhat` (whole-sample is what "fixed `Q`" allows) to satisfy `||Qhat - Q|| = O_p(d^{alpha_r(u0) - alpha_1(u0)})` in the exponents *local* to `u0`. Chen–Lam's V4 is a high-level assumption in the *global* exponents, and I read (arXiv 2405.07294v1, the paragraph after V5) that they themselves say further technical assumptions may be needed for it to hold. With drifting strengths a whole-sample `Qhat` is governed by the time-averaged second moment, whose effective exponents are set by the strongest stretch of each path. Nothing in this note derives the local-exponent rate from global assumptions. (ii) **(V3-loc)** bounds a *sub-window* noise matrix; the whole-sample V3 gives only `||E_W'E_W/n|| = O_p(T/n + d/n)` (because `E_W'E_W ⪯ E'E`), weaker than `O_p(1 + d/n)` by the factor `T/n` on the "1" term. It holds for iid noise by random-matrix theory, but here it is an assumption, not a consequence of V3. (iii) **(R)** is derived nowhere. Chen–Lam's proof also uses it without stating it: I re-read their proof of Theorem 1 and confirm that they pass from `R_s = O_P(1)` to `|alphahat_j - alphatilde_j| = O_P(1/log d)` with no lower bound on `R_s`.
*What I re-checked and found right.* Steps (1)–(4) of the proof, re-derived by hand in fresh notation, are algebraically correct given (W), (V2-loc)–(V5-loc) and (R) (one constant repaired: step (1)'s "`r K`" must also carry the factors from comparing `d_j(t)` with `dbar_j` and `dbar_j` with `dbar_1`, i.e. powers of `K` and `c_hi/c_lo`; immaterial for `O_p`). Also right: `theta L h^beta <= log(K c_lo/c_hi)` is sufficient for (W); the corollary threshold follows from (W) and (V5-loc).
*Consequences inherited.* The Corollary (`T >~ d^gamma (log d)^{1/beta}`; sufficient for L1's hypotheses, never shown necessary) and the *upper* half of "minimax `≍ 1/log d`" are conditional on L1's hypotheses. The *lower* half (Prop. 3) does not use L1 (its own scope: C6).
*A remark from my re-derivation (my algebra; not referee-checked).* (V4-loc) enters step (2) only through `M = Q'Qhat`. For the *upper* bound `R = O_p(1)` it suffices that `|M_ij| = O_p((dbar_j/dbar_i)^{1/2})` for each `i` stronger than `j`, because `G ⪰ 0` gives `(M'GM)_jj = ||G^{1/2} M e_j||^2 <= (Σ_i |M_ij| G_ii^{1/2})^2`. That is *half* the exponent of (V4-loc) in the extreme pair: (V4-loc) is sufficient but stronger than the proof needs (the lower bound is (R), assumed). This does **not** show that a whole-sample `Qhat` meets either form when strengths drift.
*One numerical probe, one family (Part E of `results/p24_tables.md`; `p24_r2_check_v4loc_probe.py`; d = 300, r = 2, `alpha_1 ≡ 1`, `C ≡ 1`, iid Gaussian, sigma = 1, 5 seeds, `T` = 1000/4000/16000, `u0 = 0.5`, `h = 0.17`; three designs: constant `alpha_2 = 0.5` (Chen–Lam's boundary `alpha_r = alpha_1/2`), a V-shaped dip `alpha_2 = min(0.9, 0.5 + |u - 0.5|)` and a peak `max(0.5, 0.9 - |u - 0.5|)`).* Nothing the proof needs was violated: over all 45 runs `|M_12| <= 0.031` (`<= 0.011` in the constant control); the ratio `R_2 = Shat_22/dbar_2` had 5-seed means 0.95–1.06 (minimum over all runs 0.82); the local error was `+0.001..+0.010` (constant control) and, for the dip and the peak, the first-order cusp smoothing bias `≈ +0.09` and `≈ -0.08` (Prop. 1; means up to `0.55/log d`, `1/log d = 0.175`). Meanwhile the *total-norm* error `||Qhat_2 - Q_2||` in the constant control was 0.136 / 0.067 / 0.034 against the V4 rate `d^{-0.5} = 0.058` (ratios 2.4 / 1.15 / 0.58, falling like `T^{-1/2}`: `≈ 4.2–4.3/√T` versus the heuristic `sqrt(sigma^2 d^{1-alpha_2}/T) = 4.16/√T`), and 0.062 / 0.033 / 0.015 in the dip design against the same 0.058. So the norm form of V4 (hence of V4-loc) is not implied by V5's sample-size condition, while the estimator is fine — which is what the remark predicts. An `O_p` statement cannot be tested at a single `d`, and this is not a test of drift beyond one family. The second referee's own probe (`alpha_2` dipping to 0.3 at `u0`, `T` 4000–40000, `|M_12|` 0.005–0.009 against `d^{-0.7} = 0.0185`) also found no violation, but that design violates (V5-loc) (`alpha_2(u0) = 0.3 < alpha_1/2`), so it lies outside L1's hypotheses; I did not reproduce it.

**C6. Proposition 3: scope restated (second referee, finding 2, severity minor; confirmed, with an addition of mine).**
*What was wrong.* As written, the two-point pair required only `alpha_j(u0) <= 1 - kappa_0/theta`, but the class requires `alpha_j <= 1` at **every** `u` and the shift moves all `alpha_j` together, so the requirement is `sup_u alpha_1(u) <= 1 - kappa_0/theta`. The text also never said that this **excludes the strong-factor design `alpha_1 ≡ 1, C ≡ 1` used in every simulation of §6** (the partner would need `alpha_1 = 1 + kappa_0/theta > 1`), and the §0 sentence "unbeatable by any estimator over the unknown-scale class" and the §10 row carried no restriction.
*Checked (Part A).* The data law depends on `(alpha, C)` only through `d_j = C_j d^{alpha_j}`; both pairings below give identical `d_j` (max relative difference 4.1e-16 for `d` in {300, 3000, 1e6}, `kappa_0` in {0.25, 0.5, 1}).
*Addition of mine (not referee-checked).* A **mirror pair** covers `alpha_1 ≡ 1`: `(alpha, C ≡ e^{-kappa_0})` versus `(alpha - kappa_0/theta, C ≡ 1)`, both in the class as long as the shifted paths stay positive (and keep `alpha_r >= alpha_1/2` if the class imposes it). So the class-minimax lower bound `kappa_0/(2 theta)` holds for classes that contain `alpha_1 ≡ 1`, and the referee's remark that the minimax bound over the class survives is confirmed. What is **not** shown is a floor **at the corner member `(alpha_1 ≡ 1, C_1 ≡ 1)`**, the §6 design: no partner exists inside the class (the up-shift needs `alpha > 1`, the down-shift needs `C > 1`), and there the constraints `alpha <= 1`, `C <= 1` pin `alpha_1` down at the population level. "Unbeatable" is therefore a statement about the *class* (a sup over members), not about every member. The Prop. 3 text, §0, §6 and §10 are restated accordingly.

**C7. The `(log d)^{1/beta}` polylog is meaningful only for `beta <= 1` (second referee, finding 3, severity minor; confirmed).**
*What was wrong.* "Regularity `beta` only enters through a `(log d)^{1/beta}` factor" and "smoothness buys nothing but a polylog" invite the reading that smoother paths lower the exponent. But Hölder-`(beta, L)` in the sense used (`|alpha(u) - alpha(v)| <= L|u-v|^beta` for all `u, v`) contains only constants when `beta > 1`, and for a non-constant smooth path the effective `beta` is 1: by Prop. 2a the ramp's bias satisfies `theta * B = log(sinh x / x)`, `x = theta s h`, which is `O(1)` iff `x = O(1)`, i.e. the admissible window is `h ≍ 1/(theta s)` (Part B: `theta*B` = 0.16, 0.60, 1.92, 5.23 at `x` = 1, 2, 4, 8; its ratio to the quadratic law `x^2/6` falls from 0.97 at `x = 1` to 0.72 at `x = 4`, and `theta*B / x` tends to 1). Pointwise (A1) with `beta > 1` can hold only at stationary points of `alpha_j`, so "L1 at every interior `u0`" cannot use `beta > 1` for a non-constant path. *Now:* every `beta` statement is for `beta ∈ (0,1]`; smoother-than-Lipschitz paths do not lower the polylog exponent below 1. Edited: title, §0, §3, §4 Corollary, §10.

**C8. Label collision and an implicit ordering assumption (second referee, finding 4, severity minor; confirmed).**
(a) The code and result files call the Bias Lemma "L1" (and the ramp closed form "L3"): `p24_analysis2_bias_lemma_checks.py` (docstring and JSON keys `L1`, `L3_...`), `p24_make_tables.py`, `results/p24_tables.md`, and the docstring of `p24_exp6_asymmetric_and_cusp_bias.py`, while the note calls the Bias Lemma Prop. 1 and reserves L1 for the theorem. The docstrings and the regenerated table now say "script-local label, NOT Theorem L1 (= Prop. 1 / Prop. 2a)"; the stored JSON keys are unchanged so `results/` stays reproducible (verified: the regenerated `p24_tables.md` differs from the committed one only in that label line, an end-of-file newline, and the appended second-pass tables, Parts A–E).
(b) (V4-loc) fixes the column labelling implicitly: column `j` of the whole-sample `Qhat` is ordered by its own eigenvalues, i.e. by *time-averaged* strength, while `j` in L1 is ordered by *local* strength at `u0`. If the paths cross away from `u0` these orders can differ and the frame is permuted, so (V4-loc) fails by construction. The first draft only listed crossing as open (§9 item 4); it is now an explicit assumption (A2) in §3.

**C9. The retracted Experiment-4 output is flagged where it can be loaded (second referee, finding 5, severity minor, cosmetic; confirmed).**
The script's body docstring still described aim (iii) as "the kind of qualitative pattern that motivated this whole problem", and `results/p24_exp4_real_data_crypto_xsec.json` had no flag. Now: aim (iii) is struck in the docstring; the JSON has a top-level `"STATUS"` key (RETRACTED, do not cite, pointer to the corrected panels). Code and every computed value are unchanged (the JSON still parses; its consumers `p24_make_tables.py` and `p24_exp4b_gap_artefact_diagnostic.py` read only `config`, `rolling_local` and `global_alpha_top_r`).

**C10. Real-data hygiene added to §7 (project rule; the referee's V2 hygiene numbers reproduced by my own fresh loader).** See §7, "Hygiene added 2026-09-25". No claim of §7 changes.

### Second referee pass (2026-09-25; the second independent referee; edits made on branch `...-r2`)

*Verdict of the referee:* MATERIAL_ISSUES — "no retracted 0.8 or stress-period claim survives except in clearly labelled retraction blocks; the theory side of the first referee round was never applied". *Confirmed by the referee (its "checked and survived" list, in short):* the V0/V1/V2 real-data numbers reproduce from the CSVs with its own loader (row counts, gaps of 18/311/8 days, the 87.4% and 31.7% shares, global alphas, window ranges, 8 of 51 single-day-dominated V2 windows); the five holed symbols and their hole counts; V2 has no duplicate timestamps, zero-volume cells or `trades <= 1` cells (nine columns with 2–3% exactly-zero returns are tick rounding with real volume, not filler); the §7 no-plateau conclusion; L1's proof steps (1)–(4) are algebraically correct given V4-loc/V5-loc/(R); Prop. 1 (sandwich) is elementary and correct; Prop. 3's two-point argument is valid as a class-minimax bound.

| # | referee finding | severity | my independent check | how the note now treats it |
|---|---|---|---|---|
| 1 | L1 still labelled "proved by adaptation" in §0, §4 heading, §10; V3-loc/V4-loc/(R) new; whole-sample `Qhat` at local exponents not shown; minimax row and corollary inherit; §8 item 5's "only material finding concerned §7" contradicts the L1 findings relayed earlier | material | Re-derived steps (1)–(4): right given the hypotheses (one constant repaired). V3-loc not implied by V3 (factor `T/n`). Read Chen–Lam's V3–V5 and proof: V4 is their global-exponent high-level assumption, and `R_s` lower bound is implicit. One-family probe, no violation. I cannot verify where the L1 findings the second referee was given originated (I have only its summary), so §8 item 5's sentence is *withdrawn* rather than re-asserted | **Accepted.** L1 downgraded to a conditional theorem with a proof sketch everywhere (title, boxes, §0, §3, §4, §8, §10); dependence of the corollary and the minimax upper half stated plainly; remark that V4-loc is stronger than needed; new open item (§9 item 9). C5 |
| 2 | Prop. 3 excludes `alpha_1 = 1` (the simulation design) and checks the class bound at `u0` only | minor | Confirmed for the pair as written. Part A: identical `d_j` for both pairings. Found the mirror pair that covers `alpha_1 ≡ 1`; no pair exists at the corner `(alpha_1 ≡ 1, C ≡ 1)` | **Accepted, with an addition.** Prop. 3 restated as a class-minimax bound with both pairs and all-`u` conditions; no floor claimed at the corner; §0, §6, §10 carry the scope. C6 |
| 3 | `(log d)^{1/beta}` only meaningful for `beta <= 1`; smoothness "only a polylog" invites misreading | minor | Confirmed. Ramp: `theta B = log(sinh x/x)` is `O(1)` iff `x = O(1)`, so `h ≍ 1/(theta s)`, exponent 1 (Part B) | **Accepted.** `beta ∈ (0,1]` stated in title, §0, §3, §4, §10. C7 |
| 4 | "L1" used for two objects; V4-loc implicitly fixes column ordering, crossing only listed as open | minor | Confirmed by reading the code (`p24_analysis2_bias_lemma_checks.py`, `p24_make_tables.py`) | **Accepted.** Labels disambiguated in code and regenerated table; ordering/no-crossing now assumption (A2). C8 |
| 5 | Exp-4 script body docstring and JSON still carry the motivating framing, no flag in the JSON | minor (cosmetic) | Confirmed | **Accepted.** Docstring struck, `STATUS` key in the JSON, values unchanged. C9 |

*The referee's "not checked" list, and what happened to each item:*
- "Numerics of Exps 1–3, 5 and 6 (bias law, ramp closed form, step 0.7753)": **still not re-run** by me. I did recompute the two closed forms (ramp `log(sinh x/x)`, Part B; step: `log((d^0.55 + d^0.85)/2 + 4)/log d` at `d = 3000` = 0.77526) and re-emitted all tables from the stored JSON.
- Caveat numbers of §7 (rank-1 minus rank-2 spread, the Pearson correlations, the top-6 largest-norm days, the 20.7% and 6.5% shares, the V1 count of single-day windows): **recomputed** with an independent implementation in `p24_r2_check_deterministic_and_hygiene.py` (own SVD/window code; same agent and same data files, so this is not a second referee): V2 spread min/median/max `0.470 / 0.620 / 0.767`, V1 `0.509 / 0.638 / 0.769`; Pearson `0.794` (V2), `0.809` (V1); top-6 V2 days `2022-05-11, 2025-10-10, 2022-11-09, 2022-05-09, 2024-12-09, 2022-11-10`; direction-3 top day `2024-12-03` (20.7%), direction-2 top day `2022-05-11` (6.5%); windows with a single day above 0.30: V2 8 of 51, V1 11 of 37 used (the V1 count is new in §7); window alphas agree with the stored JSON to `1.7e-15` (V2) and exactly (V1).
- Citations: bylines **re-verified in this pass** through the arXiv API (all seven arXiv ids) and Crossref (the three DOIs); every author list matches the citation box. I read Chen–Lam's V3–V5 (and V4'/V5'), the statement of Theorem 1 and its proof (I did not read Theorem 2's proof or the matrix-factor sections), and re-ran the keyword search on their full text (no "time-varying", "rolling", "sub-period", "structural break", "change-point", "non-stationary", "local window"). **Still not checked:** Massacci's proofs and empirics (only intro/model/asset-pricing sections were read), the un-attributed JSPI change-point paper, and the "Chudik et al. (2011)" / "Pesaran–Smith (2021a,b)" references (quoted from Massacci, unverified); Motta–Hafner–von Sachs and B. Chen et al. remain abstract-level.
- "Whether V4-loc is provable from global assumptions": **not proved and not refuted**; one small family probed (C5, Part E).
- "Chart files: none found": correct, this note has no chart. `papers/market_dynamics_survey_area11.md` (candidate 8) I read: it describes the gap and ranks the problem; it makes no claim about this note's results.

*Verification status, exactly.* The theory (Props. 1–3) was derived and numerically checked by the author (rounds 1–3, same agent) and is **self-verified, refereed twice** (round 4: the real-data artefact; round 5: this pass). Theorem L1's *algebra* was re-derived by me and by the second referee; its *hypotheses* (V3-loc, V4-loc, (R)) are unverified. **The second-round edits (C5–C10 and every change to §0, §3, §4, §6–§10, the code labels and the JSON flag) have not been re-refereed.** The hygiene and probe numbers of this pass were produced by the same agent that wrote the note.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is time-varying factor strength in the **latent/PCA** setting already covered in the literature? | **No, as far as an explicit search (§1) shows.** Three literatures each do one piece: (i) fixed-`alpha` latent-factor estimation theory (Chen–Lam 2024: a fixed loading matrix and constant `alpha_j`; a text search of the full paper finds no "time-varying", "rolling", "sub-period" or "structural break"; the real-data example pools 2011–2021 and estimates once); (ii) smooth time-varying-*loadings* theory that, as far as abstract-level reading shows, is set in the strong-factor framework (Motta–Hafner–von Sachs 2011; B. Chen et al. 2024; not verified in full text); (iii) formal tests/evidence that strength *does* drift — but only for **observed** factors and a single discrete break (Massacci 2025; BKP 2021 and Pesaran–Smith rolling-window evidence). Nobody gives an estimation theory for a continuously drifting `alpha_k(t)` of a *latent* factor. |
| Best result | **Conditional Theorem L1 (proof sketch by adaptation of Chen–Lam's Thm 1) — [DOWNGRADED 2026-09-25, C5] from "proved by adaptation".** *If* the localised high-level hypotheses (A1), (W), (A2), (V2-loc)–(V5-loc), (R) hold — of which (V3-loc), (V4-loc) and (R) are **new and not derived from Chen–Lam's global assumptions**, and (V4-loc) needs a *whole-sample* `Qhat` to attain the error `d^{alpha_r(u0)-alpha_1(u0)}` in the *local* exponents, which is not shown — then the boxcar-window analogue of Chen–Lam's estimator has `|alphahat_j(u0;h) - alpha_j(u0)| = O_p(1/log d)` (their global rate) at every interior time `u0`, for any window with `c d^gamma/T <= h <= C(log d)^(-1/beta)`, `gamma = 1+alpha_1-2alpha_r`, `beta ∈ (0,1]`; that window interval is non-empty iff `T >~ d^gamma (log d)^(1/beta)`. No counterexample is known; the algebra (steps 1–4) was re-derived by me and by a second referee; the hypotheses are unverified. |
| Can smoothness of `alpha(t)` improve the rate? | **No, over the unknown-scale class (Prop. 3, scope restated in C6; + Cor.).** `1/log d` is a **class-minimax** floor (a two-point observational-equivalence argument, uniform in `u0`, `T`, `h`, `beta`). **[CORRECTED 2026-09-25]** It is *not* claimed at the corner member `alpha_1 ≡ 1, C ≡ 1` (the design of every §6 simulation), where no partner exists inside the class. Regularity `beta ∈ (0,1]` only enters the *required sample size*, through a `(log d)^(1/beta)` factor (conditional on L1's hypotheses); smoother-than-Lipschitz paths do **not** lower the exponent below 1, because a non-constant linear path already forces `h ≍ 1/(log d · s)` (C7). This is the honest content of "the classical bias–variance bandwidth trade-off degenerates". |
| Smoothing bias? | **Exact, elementary, and not what my first draft said.** Bias Lemma (Prop. 1): `|B| <= L h^beta + kappa/log d`, unconditionally and sharp on a cusp. Linear ramp + symmetric window: `B = (1/theta) log(sinh(theta s h)/(theta s h))`, `theta = log d` (Prop. 2) — quadratic `theta s^2 h^2/6` only while `theta s h <~ 1`, and **first order `s h` at fixed `h` as `d -> infinity`**. Exponential sensitivity `d^alpha` makes the estimator log-mean-exp-dominated by the *stronger* end of the window (step function: `0.775`, not the naive midpoint `0.70`, predicted to 3 digits). |
| Verification | Rounds 1–3 by the author (same agent): round 1 (fresh-notation re-derivation + independent deterministic checks, `analysis2`), round 2 (fresh code, RNG family and seeds, `exp5`), round 3 bonus (`exp6`, asymmetric window and non-smooth path) plus a first-principles re-prediction of Exps 2–3 (`analysis1`). They caught **four errors in my own first draft** (§5) and **one implicit step in the source paper's proof** (§4, Assumption R; **confirmed in the second pass by re-reading Chen–Lam's proof**). **[CORRECTED 2026-09-25] Exactly what is now true: self-verified, refereed twice by independent referees** (round 4: the real-data artefact, C1–C4; round 5: L1's status, Prop. 3's scope, the `beta` scope and labels, C5–C10). **The round-5 edits have not been re-refereed.** L1's algebra was re-derived by me and by the second referee; its hypotheses (V3-loc, V4-loc, R) are unverified. |
| Applied check | A real large-`N` panel exists (`data/crypto_xsec_vision`, 663 Binance spot pairs, daily; 169 symbols survive a common-history filter). **[CORRECTED 2026-09-25]** The 2026-09-24 text here reported "a striking descriptive pattern (2nd factor near `0.8` in mid-2022–late-2023, `<0.3` from 2024)" on 1369 days. **That pattern is RETRACTED: it was a single-observation artefact of a 311-day hole in the inner-joined panel (Corrections C1).** On gap-free panels (V1: 169 symbols, 3 gap-spanning returns dropped; V2: 164 complete-history symbols, 1703 consecutive daily returns) the window-rank-2 strength stays within `0.06–0.51` (V2; `0.07–0.46` V1) with no plateau near `0.8`, and several windows are dominated by a single day. Levels are identified only to `≈ 1/log d ≈ 0.2`; no regime claim is made. **Not** a test of the theorem; several assumptions are visibly violated there (§7). Filler/duplicate hygiene and the §7 caveat numbers were re-checked in the second pass (C10). |
| Not done / open | **[added 2026-09-25]** whether a whole-sample `Qhat` meets (V4-loc), or its half-exponent weakening, when strengths drift, and (V3-loc) beyond iid noise (§9 item 9); a floor at the corner member `alpha_1 ≡ 1, C ≡ 1` (§9 item 10). Also: matching lower bound for the *sampling* part; removing the conservative local rate condition (numerics say it is not binding in the fixed-`Q` design); drifting loading directions `Q(u)`; crossing strength paths; the faster known-constant regime (Chen–Lam Thm 2); data-driven bandwidth; the latent-factor analogue of Massacci's stability test. §9. |

---

## 1. Survey: what exists, and the precise gap

Searches run (web search + full-text reads of the three anchor papers): time-varying / local / locally-stationary
approximate factor models; factor strength estimation and instability; Bailey–Kapetanios–Pesaran follow-ups; change-point
latent factor models with unequal strengths. Read at text level: Chen–Lam (arXiv:2405.07294: model, assumptions V1–V5, Theorems 1–2,
the proof of Theorem 1, plus a keyword search of the whole text), Massacci (CSEF WP 685: introduction, model, asset-pricing implications).
Abstract/metadata level only: everything else (including the two "Time-Varying ... Factor" arXiv papers and Bai–Ng 2109.03773).

**(i) Fixed `alpha`, latent factors.** Chen & Lam (arXiv:2405.07294): `x_t = A f_t + eps_t`, `x_t in R^d`,
`A'A = D` diagonal with `d_jj ≍ d^{alpha_j}`, `0 < alpha_r <= ... <= alpha_1 <= 1`; estimator
`alphahat_j = log(dhat_jj)/log(d)` with `dhat_jj = (Qhat' Sigmahat_x Qhat)_jj`. **Theorem 1** (unknown constant `C` in
`||a_j||^2 = C d^{alpha_j}`): `|alphahat_j - alpha_j| = O_p(1/log d)`, and they remark this rate cannot be improved because
the *realized* strength `alphatilde_j = alpha_j + log C/log d` is what is identified. Assumptions: (V1) diagonal `A'A`,
(V2) factors with `E f f' = I`, (V3) `||E'E/T|| = O_p(1+d/T)`, (V4) `||Qhat - Q|| = O_p(d^{alpha_r-alpha_1})`,
(V5) `alpha_r >= alpha_1/2` and `d^{1+alpha_1-2alpha_r}/T = O(1)`. Their model has a single fixed `A`; the full text
contains no sub-period, rolling-window or break analysis (text search), and the NYC-taxi application (non-business-day series, 2011–2021) estimates strengths once (Table 5).
The BKP/Pesaran–Smith family (observed factors, multiple-testing-based strength estimators) likewise assumes stable
strength within the estimation window.

**(ii) Smooth time variation of the loadings, strong factors only.** Motta–Hafner–von Sachs (2011) — loadings smooth
in rescaled time `u = t/T`, local (kernel) covariance, eigenvectors as loading estimates, `N,T -> infinity`; B. Chen,
E. Chen, Bolivar, R. Chen (arXiv:2404.01546) — matrix version, local PCA. Both are, as far as their abstracts and summaries show, set in the
classical pervasive-factor framework (`||Lambda(u)||^2 ≍ N`): the *values* of loadings drift and the strength exponent does not enter.
**Caveat: I did not read their assumption lists in full text**, so "strong-factor only" is an inference from abstract-level information and Massacci's own
characterisation of the latent-factor break literature, not a verified fact for these two papers.

**(iii) Strength instability, observed factors, single break.** Massacci (WP 685 → JBES 2025). Model
`R_it = 1(t/T<=tau)(mu_1i + beta_1i' f_t) + 1(t/T>tau)(mu_2i + beta_2i' f_t) + e_it` with `f_t` **observable traded
factors**, `sum_i beta_jik^2 ≍ N^{alpha_jk}`; LM/Wald tests of `H0: alpha_1k = alpha_2k`, break fraction known or
estimated; multiple breaks by a sequential algorithm or by treating the model as a local window; the empirical work
(739 portfolios) uses rolling windows. His own words (WP p. 2–3, 6): "existing studies that allow for semi-strong and weak
factors assume that the factor strength is stable over the estimation period"; and, on latent-factor break work, "this
literature has mainly worked under the maintained assumption that all latent factors are strong. We explicitly focus on
the model in (1) with observable factors." Related but different: Barigozzi–Cho–Fryzlewicz (arXiv:1612.06928) and a 2021
JSPI change-point latent-factor paper (see the citation note) treat *discrete* loading changes.

**The gap (precise).** *No estimator with a consistency theory and a rate for a continuously (Hölder-) varying
`alpha_k(u)` of a latent factor, in terms of window/bandwidth, `d`, `T` and the smoothness of `alpha_k(·)`* — the object
the survey's candidate 8 asked for. Pattern-match to earlier problems: like problem 22, an omission between two literatures
(Chen–Lam's `alpha` machinery × Motta–Hafner–von Sachs's local-in-time machinery), not an author-flagged open problem;
per the survey's own caution, hedge accordingly. (This is a search-bounded statement: absence of a hit is not proof of
absence.)

## 2. The question

Q1. Is there a local-in-time estimator `alphahat_j(u0; h)` of `alpha_j(u0)` with a consistency theorem whose hypotheses are
Chen–Lam's global ones plus mild smoothness, and what rate does it get?
Q2. How does the rate depend on bandwidth `h` and the Hölder smoothness `beta` of `alpha_j(·)`? Is there a bias–variance
trade-off in the classical sense?
Q3. Is the rate improvable (minimax)? Are some kinds of drift observationally equivalent to a constant `alpha`?

## 3. Model, estimator, assumptions

**Model.** Rescaled time `u = t/T`. `x_t = Q Lambda_t f_t + eps_t`, `Q in R^{d x r}`, `Q'Q = I_r` **fixed in time**
(assumption TV1′ — only strengths drift, not which assets load on a factor; this is exactly the "gold safe-haven
exposure strengthens in a crisis" narrative and is a *real restriction*, flagged in §9), `Lambda_t^2 = D(t/T)`,
`D(u) = diag(d_1(u), ..., d_r(u))`, `d_j(u) = C_j(u) d^{alpha_j(u)}`, `c_lo <= C_j <= c_hi`. `theta := log d`.

**Estimator.** `Qhat` = top-`r` eigenvectors of the whole-sample second moment (valid because `Q` is fixed); `y_t = Qhat'x_t`;
for target `u0`, half-width `h`, window `W = {t: |t/T-u0| <= h}`, `n = |W|`:
`Shat(u0,h) = (1/n) sum_{t in W} y_t y_t'`, `alphahat_j(u0;h) = log(Shat_jj)/theta`. (`h = 1` is Chen–Lam's own estimator.)
Notation: `dbar_j := (1/n) sum_{t in W} d_j(t/T)`, `gamma := 1 + alpha_1(u0) - 2 alpha_r(u0)`.

**Assumptions for Theorem L1** (localised *versions* of Chen–Lam's V2–V5. **[CORRECTED 2026-09-25, C5]** The first draft called them "localised copies ... kept at the same high-level status as theirs"; that understated the difference: (V3-loc), (V4-loc) and (R) are *new* hypotheses, see the status paragraph after the list). Throughout, "Hölder-`(beta,L)`" means `|alpha(u)-alpha(v)| <= L|u-v|^beta` for all `u,v`, so `beta ∈ (0,1]` (only constants satisfy it for `beta > 1`; C7):
(A1) `|alpha_j(u)-alpha_j(u0)| <= L|u-u0|^beta` on the window; (W) bounded-ratio window: `d_j(t/T)/d_j(u0) in [1/K, K]` for
`t in W` — implied by `theta L h^beta <= log(K c_lo/c_hi)`; (V2-loc) `E f_t f_t' = I`, `||F_W'F_W/n|| = O_p(1)` and
`rho_j := (1/(n dbar_j)) sum_W d_j(t/T) f_tj^2 = Theta_p(1)`; (V3-loc) `||E_W'E_W/n|| = O_p(1+d/n)`; (V4-loc)
`||Qhat-Q|| = O_p(d^{alpha_r(u0)-alpha_1(u0)})`; (V5-loc) `alpha_r(u0) >= alpha_1(u0)/2` and `d^gamma/n = O(1)`;
**(R)** `Shat_jj/dbar_j` is bounded away from 0 in probability (see the remark after the proof: Chen–Lam's proof uses this
implicitly);
**(A2) [added 2026-09-25, C8]** the strengths keep the same ordering in time (`alpha_1(u) > ... > alpha_r(u)` for all `u`, no crossing), so that column `j` of the whole-sample `Qhat`
(ordered by its own eigenvalues, i.e. by *time-averaged* strength) is matched to the factor `j` ordered by *local* strength at `u0`. When `alpha_r(u0) < alpha_1(u0)`, (V4-loc) already
forces this at `u0` (a permuted frame violates it); the first draft left it implicit and listed crossing only as open (§9 item 4).

*Status of the hypotheses [added 2026-09-25, C5].* (V3-loc): the whole-sample V3 gives only `||E_W'E_W/n|| = O_p(T/n + d/n)` (because `E_W'E_W ⪯ E'E`), weaker than `O_p(1 + d/n)` by the factor `T/n`
on the "1" term; (V3-loc) holds for iid noise by random-matrix theory but is an *assumption* here, not a consequence of V3. (V4-loc): asks a *whole-sample* `Qhat` to have error `O_p(d^{alpha_r(u0)-alpha_1(u0)})`
in the *local* exponents; Chen–Lam's V4 is stated in the global exponents and is itself a high-level assumption (they remark that further technical conditions may be needed for it); **that a whole-sample
`Qhat` satisfies (V4-loc) when strengths drift is not shown anywhere in this note.** (R) is derived nowhere (Chen–Lam's proof also uses it without stating it). (V2-loc) and (V5-loc) are localisations of Chen–Lam's V2 and V5 (with `n` in place of `T`; (V2-loc) also asks `rho_j` bounded away from 0, which their V2 does not state).

## 4. Results and proofs

**Proposition 1 (Bias Lemma; exact, deterministic, no condition of the type `h^beta log d -> 0`).**
If `|alpha_j(u)-alpha_j(u0)| <= L|u-u0|^beta` on `[u0-h,u0+h]` and `c_lo <= C_j <= c_hi`, then
`|log(dbar_j)/theta - alpha_j(u0)| <= L h^beta + kappa/theta`, `kappa = max(|log c_lo|,|log c_hi|)`.
*Proof.* For `t in W`, `d_j(t/T) <= c_hi d^{alpha_j(u0)+L h^beta}` and `>= c_lo d^{alpha_j(u0)-L h^beta}`; average, take logs,
divide by `theta`. ∎
*Sharpness (checked in `analysis2`, item L2, and `exp6`).* For the symmetric cusp `alpha = a0 + L|u-u0|^beta`, `C≡1`:
`B/(L h^beta) -> 1` as `theta L h^beta -> infinity` (0.994 at `x = 1000` for `beta = 0.5`), and for small `x` the bias is
first-order and non-zero, `≈ L h^beta/(beta+1)`. So the first-order `h^beta` rate is attained, not an artefact of the proof.

**Proposition 2 (exact bias law; two regimes; regime domination).**
(a) Linear ramp `alpha(u) = a0 + s(u-u0)`, `C≡1`, symmetric window, continuum limit: `dbar = d^{a0} sinh(x)/x`,
`x = theta s h`, hence `B(h,d) = (1/theta) log(sinh x / x)`. Expansion `log(sinh x/x) = x^2/6 - x^4/180 + ...` gives
`B = theta s^2 h^2/6 · (1 + O(x^2))`; and `log(sinh x/x) = x - log(2x) + log(1-e^{-2x})` gives
`B = s h - log(2 theta s h)/theta + O(e^{-2x}/theta)` for `x >> 1`. **Consequences:** the "second-order (symmetric-kernel)
improvement" holds only for `h <~ 1/(s log d)`; at *fixed* `h`, `B -> s h` as `d -> infinity` (first order). The `log d` does
**not** cancel against the estimator's `1/log d` (this was the first-draft error, §5).
(b) Step `alpha_lo -> alpha_hi` at `u0`, window symmetric about the jump, additive idiosyncratic variance `sigma^2` in the
projected coordinate: population value of the estimator `= log((d^{alpha_lo}+d^{alpha_hi})/2 + sigma^2)/theta
= alpha_hi - (log 2)/theta + log(1 + d^{alpha_lo-alpha_hi} + 2 sigma^2 d^{-alpha_hi})/theta`, independent of `h`. ("Regime
domination": the stronger side wins as `d` grows; at `d = 3000`, `0.55/0.85`, `sigma = 2`: `0.7753`.) ∎ (calculus)
(c) Deterministic idiosyncratic-noise bias: `E[y_j^2] = d_j + sigma^2` adds `log(1+sigma^2/dbar_j)/theta` to `alphahat_j`.
(Part of Chen–Lam's `O(1/log d)`; but it is *large* at moderate `d` — §6.)

**Theorem L1 (local rate; CONDITIONAL, proof sketch by adaptation of Chen–Lam's Thm 1) — [DOWNGRADED 2026-09-25, C5: the first draft said "proved by adaptation"].** Under (A1), (W), (A2), (V2-loc)–(V5-loc), (R) — of which (V3-loc), (V4-loc) and (R) are new high-level hypotheses, not derived from Chen–Lam's global assumptions (§3, status paragraph) — for each `j`
`|alphahat_j(u0;h) - alpha_j(u0)| = O_p(1/log d)`, the constant depending on `K, L, kappa` and the `O_p` constants.
*Corollary (admissible windows; role of smoothness; conditional on L1's hypotheses).* (W) requires `h <= (log(K c_lo/c_hi)/(L theta))^{1/beta}`; (V5-loc) requires
`n ≍ 2hT >= c d^gamma`. Both can hold iff `T >~ d^gamma (log d)^{1/beta}` (`beta ∈ (0,1]`) — Chen–Lam's own `T >~ d^gamma`, inflated by a
**polylog whose exponent is `1/beta`**. Under (W) the smoothing bias `L h^beta` is automatically `O(1/log d)`, so it
never exceeds the native rate: there is *no* bandwidth–variance trade-off to tune in the classical sense (the
"variance" term of this estimator is `d`-driven and `h`-free once `n >~ d^gamma`), and rougher paths cost a polylog in `T`,
not a slower rate. **[CORRECTED 2026-09-25, C7]** *Smoother* paths do not lower the exponent below 1: for a non-constant linear path Prop. 2a gives `theta B = log(sinh x/x)` with `x = theta s h`, which is `O(1)` iff `h ≍ 1/(theta s)`; `beta > 1` in (A1) can hold pointwise only at stationary points of `alpha_j`. The threshold is sufficient for L1's hypotheses, never shown necessary.
*Proof (sketch; algebra re-derived by the author and by a second referee, given the hypotheses).* Put `G = (1/n) sum_W Lambda_t f_t f_t' Lambda_t`, `Psi = (1/n) sum_W Lambda_t f_t eps_t'`, `Xi = E_W'E_W/n`,
`M = Q'Qhat`. Then `Shat = Q̂'Sigmahat Q̂ = M'GM + M'Psi Q̂ + Q̂'Psi'M + Q̂'Xi Q̂`. (1) `G_jj = dbar_j rho_j`, `||G|| <= C_1 dbar_1 ||F_W'F_W/n||` with `C_1` depending only on `r, K, c_hi/c_lo`
(uses (W) and `(1/n) sum ||f_t||^2 <= r ||F_W'F_W/n||`; **[CORRECTED 2026-09-25, C5]** the first draft wrote the constant as `r K`, omitting the factors from comparing `d_j(t)` with `dbar_j` and `dbar_j` with `dbar_1`; immaterial for `O_p`). (2) `M - I = Q'(Qhat - Q)`, so `||M-I|| = O_p(d^{alpha_r-alpha_1})` and `|(M'GM)_jj - G_jj| = O_p(d^{alpha_r}) = O_p(dbar_j)`
(since `alpha_j >= alpha_r`). (3) with `Ftilde_t = Lambda_t f_t` one has `Psi = Ftilde_W' E_W / n`, so `||Psi|| <= ||G||^{1/2} ||Xi||^{1/2} = O_p(d^{alpha_1/2}(1+d/n)^{1/2})`, so
the cross terms are `O_p(dbar_j)` iff `d^{(alpha_1-2alpha_r)/2}(1+d^{1/2}n^{-1/2}) = O(1)` — exactly (V5-loc). (4) `||Xi|| = O_p(1+d/n)`,
relative size `d^{-alpha_r}+d^{1-alpha_r}/n = O(1)` by (V5-loc). Hence `Shat_jj = dbar_j R` with `R = O_p(1)`; by (R),
`log R = O_p(1)`. So `alphahat_j = log(dbar_j)/theta + O_p(1/theta)`; apply Prop. 1 and, under (W), `L h^beta <= const/theta`. ∎
*Remark (an implicit step in the source, flagged not accused).* Chen–Lam conclude `R_s = O_p(1)` and pass to `|alphahat_j - alphatilde_j| = O_p(1/log d)`
(their (5.20)–(5.24) and last line of the proof of Thm 1). Passing from `R_s = O_p(1)` to `log R_s = O_p(1)` also needs `R_s`
bounded away from zero; their text leaves this implicit. It is immediate under their (V5′)/Thm-2 regime and I state it explicitly
as (R). Nothing here depends on it being false in theirs. **[Confirmed 2026-09-25 (second pass) by re-reading their proof of Thm 1: they go from `R_s = O_P(1)` to the rate with no lower bound on `R_s`.]**
*Remark (what (V4-loc) is used for; [added 2026-09-25, C5]; my algebra, not referee-checked).* Step (2) uses (V4-loc) only through `M = Q'Qhat`. For the *upper* bound `R = O_p(1)` it is enough that `|M_ij| = O_p((dbar_j/dbar_i)^{1/2})`
for every `i` stronger than `j`, because `G ⪰ 0` gives `(M'GM)_jj = ||G^{1/2} M e_j||^2 <= (Σ_i |M_ij| G_ii^{1/2})^2`; that is *half* the exponent of (V4-loc) in the extreme pair. So (V4-loc) is sufficient but stronger than the proof needs
(the lower bound is (R), assumed). That a whole-sample `Qhat` satisfies either form when strengths drift is **not shown**; one small numerical probe found no violation (C5, Part E of `results/p24_tables.md`).

**Proposition 3 (the `1/log d` floor over the unknown-scale class; uniform in time; scope RESTATED 2026-09-25, C6).** Fix `kappa_0 > 0`. Let the class 𝒞 be
`{(alpha_j(·), C_j(·))_{j<=r}: alpha_j Hölder-(beta,L) with beta <= 1, alpha_j in (0,1], alpha_r <= ... <= alpha_1, C_j in [e^{-kappa_0}, 1]}`. The law of the data depends on `(alpha, C)` only through `d_j(u) = C_j(u) d^{alpha_j(u)}`.
Two pairs of members of 𝒞 with the same `d_j(u)` (hence the identical law of the data) whose `alpha_j` differ by `kappa_0/theta` at every `u`:
**(U) up-shift:** `(alpha, C≡1)` and `(alpha + kappa_0/theta, C≡e^{-kappa_0})` (all `alpha_j` shifted by the same amount, so gaps and `alpha_r >= alpha_1/2` are preserved); both lie in 𝒞 iff
`sup_u alpha_1(u) <= 1 - kappa_0/theta` — **for all `u`**, not only at `u0` as the first draft wrote. **(D) mirror, down-shift [added 2026-09-25]:** `(alpha, C≡e^{-kappa_0})` and `(alpha - kappa_0/theta, C≡1)`; both lie in 𝒞 iff the shifted paths stay positive (and keep `alpha_r >= alpha_1/2` if that is imposed);
this covers `alpha_1 ≡ 1`. For every `d`, `T`, either pair shows that every estimator has `sup`-error `>= kappa_0/(2 theta)` over the pair at every `u0`, whatever `T`, `h` or `beta`; hence a **class-minimax** lower bound `kappa_0/(2 theta)`. ∎
(Identity of `d_j` checked numerically, Part A: max relative difference 4.1e-16.)
*Scope, stated plainly.* (1) This is a statement about the *class* (a sup over members), **not** about every member: at the corner member `(alpha_1 ≡ 1, C_1 ≡ 1)` — the design of every §6 simulation — neither pair exists inside 𝒞 (up-shift needs `alpha > 1`, down-shift needs `C > 1`), and there the constraints `alpha <= 1`, `C <= 1` pin `alpha_1` down at the population level; no pointwise floor is claimed there. (2) None of the simulations tests the floor.
*Honest status:* this is the same argument Chen–Lam give for their global rate ("`alphatilde`, not `alpha`, is identified"; I re-read their remark),
made uniform in `u0` and applied to a class. Its use here is negative-space: localisation and smoothness cannot beat it. *Corollary:* over 𝒞
the minimax rate is `≍ 1/log d` **conditional on Theorem L1's hypotheses** (upper half: L1, itself conditional, C5; lower half: Prop. 3, unconditional). **Not claimed:** any lower bound
for the *sampling* component, and no statement about *contrasts* `alpha(u1)-alpha(u2)`: if `C_j(·)` is constant in `u` the
non-identified shift is common to all `u`, so contrasts are plausibly identified far more finely than levels (conjecture C2, §9;
consistent with exp5's deterministic agreement, untested as a theorem).

## 5. Self-correction log (first-draft errors, caught by the verification rounds; recorded, not silently fixed)

1. **"Bias is `O(h^beta)` provided `theta h^beta -> 0` (a Taylor-validity condition)."** The condition was an artefact of expanding `d^{alpha(u)}`
   around `d^{alpha(u0)}`. The sandwich argument (Prop. 1) needs no such condition. The quantity `theta L h^beta = O(1)` re-appears, correctly, only as the
   *technical* hypothesis (W) of the stochastic proof.
2. **"Symmetric window + smooth path gives bias `O(h^2)` with the `log d` cancelling."** Wrong. The cumulant expansion gives `theta s^2 h^2/6`, i.e. the
   `log d` multiplies through (`(theta^2/2) Var(Z)` divided by `theta`). Exp 2's slope-2 check (a bandwidth sweep at fixed `d`) *cannot* discriminate the two
   (constant prefactor); plugging concrete numbers into both did (the two formulas differ by exactly the factor `log d ≈ 8` at `d = 3000`, i.e. `0.0061` vs `0.00076` at `h = 0.45`, against an observed excess of ≈`0.006`), and `exp5` (sweep `d` at fixed `h`) refutes the wrong version:
   observed `0.0172 -> 0.0250` rising with `log d`, first-principles `0.0180 -> 0.0251`, wrong claim `0.0040 -> 0.0031`.
3. **"The quadratic law is the general smooth-path bias."** Wrong beyond `x = theta s h <~ 1` (Prop. 2a): fixed-`h`, large-`d` limit is first order `s h`.
4. **Over-reading Exp 2.** Three claims retracted after `analysis1`: (a) "the error curve shows the `d^gamma/T_eff ≈ 1` threshold" — it does not: at
   small `h` the error is explained (to a median factor 1.27, max 1.76 at `h in [0.005, 0.02]`) by plain `sqrt(2/T_eff)/log d` sampling error with no threshold structure;
   (b) "best-`h` error matches the matched-global benchmark, so localization is free" — true but weak: `0.0033` of the `≈0.0045` floor is a *deterministic* idiosyncratic-noise
   bias common to both, so the comparison only shows no localisation cost above `≈0.0005`; (c) "slope 2.08 after subtracting a floor" — a crude estimator of a quantity Prop. 2a gives exactly
   (analytic slope 1.9966).
Smaller items: the first real-data loader (`min_rows >= 1500` then a global inner join) silently admitted symbols with 1500+ rows from non-overlapping histories and left 227 days —
replaced by a start-date/still-listed filter (169 symbols, 1369 days) **[CORRECTED 2026-09-25: this replacement was itself insufficient — it kept the inner join of dates, which is not calendar-continuous when some symbols have trading-history holes; the resulting 311-day/18-day/8-day "daily" returns invalidated the real-data reading (Corrections C1)]**; Exp 1's first configuration was so easy that no structure showed, and after hardening it the plateau/upturn
at large `d` (below) is what is reported, not a "`1/log d` replication".

## 6. Numerical validation (all figures from `results/*.json`)

DGP throughout: `r = 2`, `alpha_1 = 1`, factor 2 with the stated path, `Q` a fixed random orthonormal frame, `f_t ~ iid N(0,I)`, `eps ~ iid N(0, sigma_e^2 I_d)`, `Qhat` by truncated SVD of the full panel.
**[Added 2026-09-25, C6]** The design `alpha_1 = 1`, `C ≡ 1` is Prop. 3's *corner member*, for which no pointwise floor is claimed; none of the simulations below tests the floor or Theorem L1's hypotheses (they test the bias laws and rate *ranges*).

**Exp 1 (constant `alpha_2 = 0.55`, `T = 1500`, `sigma_e = 2`, 8 seeds; the global Chen–Lam estimator).** Errors ≤ 0.042 throughout, no blow-up.
`err·log d` is ≈ flat (0.157–0.165) for `d in 500–5000` and rises (0.179, 0.230) at `d = 10000, 20000`, where `d^gamma/T` (`gamma = 0.9`) is 2.65 and 4.95 — qualitatively what V4/V5 predict for
`Qhat`-driven error. But the analytic deterministic noise bias (`0.037` at `d = 200`, `0.004` at `5000`) shows the flat stretch is a **mix**, not a clean `1/log d` law: this experiment is a sanity check, not a rate test (with `C = 1`
the `log C/log d` part of Chen–Lam's floor is absent by construction).

**Exp 2 (ramp 0.55→0.70, `d = 3000`, `T = 20000`, `u0 = 0.5`, 8 seeds), against `analysis1`'s first-principles prediction** (window mean of `d^alpha + sigma^2`, sampling sd `sqrt(2/T_eff)/log d`):
observed median |error| tracks the prediction (corr 0.74; median ratio 1.27). Best `h = 0.08` (`0.0045`); smoothing part of the bias at `h = 0.45`: `0.0060` (analytic), of a total prediction `0.0092` vs observed `0.0101`; the
remaining `≈0.0033` is the deterministic idiosyncratic-noise part. Analytic smoothing-bias log-log slope in `h`: **1.9966**. (Full table: `results/p24_tables.md`.)

**Exp 3 (step 0.55→0.85 at `u = 0.5`, `d = 3000`, 8 seeds).** Away from the jump (`u0 = 0.25`) observed medians `0.5553–0.5597` vs first-principles `0.5560`. At the jump, **observed `0.7724–0.7781` for `h` from `0.002` to `0.3`, first-principles `0.7753`**
(Prop. 2b: bias does not vanish as `h -> 0`; the estimate sits well above the naive midpoint `0.70` because `d^{0.85}` dominates `d^{0.55}`; at finite `d = 3000` the domination is partial, and the formula gives exactly that partial value).

**Exp 5 (round 2; fixed `h = 0.45`, ramp 0.50→0.80, `sigma_e = 0.5`, `T = 6000`, float32, Philox RNG, fresh seeds, 10 seeds).**

| d | log d | observed mean signed err (se) | first-principles | original WRONG claim |
|---|---|---|---|---|
| 300 | 5.704 | 0.01721 (0.00113) | 0.01797 | 0.00401 |
| 900 | 6.802 | 0.02114 (0.00080) | 0.02050 | 0.00342 |
| 2700 | 7.901 | 0.02292 (0.00121) | 0.02330 | 0.00319 |
| 5400 | 8.594 | 0.02497 (0.00071) | 0.02511 | 0.00313 |

Every observed value is within ≈1 se of the first-principles prediction (which is computed from the simulated path, not fitted); slope of observed error on `log d` is `0.00257` vs the closed form's `0.00277`. The `x = theta s h` range `0.77–1.16` is the *transitional* regime, so quadratic-formula predictions (`0.0173–0.0261`) are also close; the decisive contrast is with the wrong claim.

**Exp 6 (round 3, bonus; `d = 1000`, `T = 6000`, `sigma_e = 0.5`, 10 seeds).** Ramp, symmetric interior window (`h = 0.10`): `0.0008 ± 0.0023` vs `0.0014`; **same ramp, asymmetric boundary window** (`u0 = 0.05`, window `[0, 0.15]`): `0.0100 ± 0.0018` vs `0.0091` — a first-order bias ≈7× larger at the same `h`, as Prop. 1/2 predict.
Cusp path (`beta = 1/2`) at `u0 = 0.5`, `h = 0.02, 0.05, 0.10, 0.20`: `0.0315, 0.0551, 0.0767, 0.1087` vs first-principles `0.0345, 0.0544, 0.0773, 0.1103`; log-log slope in `h` **0.535** (first-principles 0.505), not 2.

**Analysis 2 (deterministic, fresh code).** 4000 random Hölder-envelope paths: 0 violations of the sandwich (but note the random paths average out and sit far from the bound — max slack `-0.0057` — so this is weak evidence; the cusp/tightness test above is the strong one).
Closed form vs brute-force window sums: max relative error `5.0e-6` (discretisation), including `d` up to `1e150`, where `B = 0.1219` approaches `s h = 0.135` as Prop. 2a says.

## 7. Applied bridge (real data; descriptive only) — **[REWRITTEN 2026-09-25; the 2026-09-24 reading is retracted, see Corrections C1]**

*Feasibility, checked honestly:* `D:/xauusd_system/data` holds two `.npz` training buffers only (no cross-section); the CFTC COT material found is a single gold series (`xauusd_system/research/cnn_lstm_attention/cot_gold_*`); `market-dynamics-research/data` has two smaller crypto sets (`realpair_spot`, 58 hourly series; `pinnedpair`, 67 files) and no equity or FX-universe panel (directory listing plus a name search; not an exhaustive filesystem search). The one real large-`N` panel is
`D:/market-dynamics-research/data/crypto_xsec_vision/spot_1d`, with **663** Binance USDT spot pairs (daily bars, 2017–2026). Filter: listed by 2022-01-01 and still listed at the panel end → 169 symbols.

**Panel construction (corrected).** The 2026-09-24 draft then took an *inner join of dates* (`d = 169`, `T = 1369`), which is **not calendar-continuous**: five symbols have holes in their daily history (missing calendar days: FTTUSDT 310, CVCUSDT 153, LUNAUSDT 17, STRAXUSDT 7, QUICKUSDT 3), the 1370 retained rows span 1703 calendar days, and three returns span 18, 311 and 8 days. Two corrected panels are used, each **fully re-estimated** (standardisation, whole-sample SVD, windows):
**V1** = the same 169 symbols with the 3 gap-spanning returns dropped (`T = 1366`); **V2** = the 164 symbols with complete history (the five above dropped), `T = 1703` consecutive daily returns 2022-01-02..2026-08-31, gap-free by construction (asserted in the code).
Common to both: each column standardised over the whole sample, top `r = 4` directions from the whole-sample SVD (fixed `Qhat`), windows = the returns falling in a **182-calendar-day window** (centre ± 91 days; *not* "half-width 182 days" as the earlier draft said, Corrections C2), centres every 30 days; V1 skips a window with fewer than 146 returns (14 of 51 windows, all near the 311-day hole; the threshold was fixed before looking at results).
Global (whole-sample) `alphahat`, top 4: V1 `[0.878, 0.258, 0.153, 0.126]`, V2 `[0.876, 0.271, 0.142, 0.120]` (the retracted panel: `[0.869, 0.425, 0.251, 0.145]`; `log d = 5.10` for V2). Local `alphahat`, descending, V2, every 3rd window (all windows, V1 and the by-direction values: `results/p24_exp4b_gap_artefact_diagnostic.json`; table text in `results/p24_tables.md`); the last column is the largest share that a *single day* contributes to any of the four directions' window sum of squares:

| window centre | T_eff | `alphahat` (top 4, descending) | largest single-day share |
|---|---|---|---|
| 2022-04-03 | 182 | 1.015, 0.466, 0.211, 0.176 | 0.23 |
| 2022-07-02 | 182 | 0.995, 0.505, 0.194, 0.176 | 0.19 |
| 2022-09-30 | 182 | 0.887, 0.405, 0.103, 0.060 | 0.18 |
| 2022-12-29 | 182 | 0.897, 0.282, 0.095, 0.060 | 0.17 |
| 2023-03-29 | 182 | 0.831, 0.207, 0.016, −0.001 | 0.18 |
| 2023-06-27 | 182 | 0.727, 0.212, −0.003, −0.033 | 0.18 |
| 2023-09-25 | 182 | 0.710, 0.080, 0.049, 0.028 | 0.13 |
| 2023-12-24 | 182 | 0.799, 0.143, 0.099, 0.058 | 0.11 |
| 2024-03-23 | 182 | 0.868, 0.179, 0.150, 0.059 | 0.13 |
| 2024-06-21 | 182 | 0.871, 0.105, 0.061, 0.060 | 0.14 |
| 2024-09-19 | 182 | 0.897, 0.365, 0.262, 0.206 | 0.62 |
| 2024-12-18 | 182 | 0.940, 0.376, 0.300, 0.231 | 0.59 |
| 2025-03-18 | 182 | 0.913, 0.178, 0.117, 0.106 | 0.20 |
| 2025-06-16 | 182 | 0.844, 0.240, 0.057, 0.023 | 0.12 |
| 2025-09-14 | 182 | 0.894, 0.221, 0.133, 0.035 | 0.28 |
| 2025-12-13 | 182 | 0.896, 0.149, 0.148, 0.077 | 0.28 |
| 2026-03-13 | 182 | 0.780, 0.111, 0.078, 0.071 | 0.23 |

**What the corrected runs show, and no more.** Across all windows the window-rank-2 strength is `0.056–0.513` (V2) and `0.071–0.461` (V1): there is **no plateau near `0.8`** and no window in which the second factor is comparable to the first (rank-1 minus rank-2: min `0.470`, median `0.620`, max `0.767` in V2; `0.509 / 0.638 / 0.769` in V1). Descriptively, V2's rank-2 value is `≈0.47–0.51` in the windows centred April–early August 2022, `≈0.28–0.42` from late August 2022 to January 2023, `≈0.06–0.22` from February to November 2023, and `≈0.10–0.26` in most 2024–2026 windows, with a bump to `0.36–0.38` in the six windows centred 2024-09-19..2025-02-16 (and `0.23–0.26` around July–August 2024). **Two reasons this is not a regime finding:** (1) the rank-1 value moves with it (range `0.674–1.015`, Pearson correlation of rank-1 and rank-2 across V2's windows `0.794`; `0.809` in V1), so much of the variation looks like a common *level* component, which the global standardisation would produce if market-wide volatility changes (the rank-1 values slightly above 1 in early 2022 are at least consistent with this: a window's variance along a fixed direction can exceed the whole-sample average) — *conjectured, not tested*; (2) the bump and several other windows are single-day driven (below). So I make **no** claim about time variation of the second factor's strength in this panel; the descriptive contrast with the retracted reading is only that the plateau is gone.

**Hygiene added 2026-09-25 (second pass; fresh loader in `p24_r2_check_deterministic_and_hygiene.py`, Parts C–D of `results/p24_tables.md`; C10).** V2 = 164 columns × 1704 price rows, every calendar day 2022-01-01..2026-08-31 present. In the 169 selected files: 0 duplicated `open_time_ms` rows; in V2: 0 zero-volume cells, 0 cells with `trades <= 1`, 0 non-positive prices, 0 missing volume/trade cells. Exactly-zero returns are 0.98% of all V2 cells; 9 columns (PAXG, BAR, CITY, RARE, RAD, GTC, FLOW, XVS, PSG) have 2.1–3.3% zero-return days and 60 columns have more than 1%; on **every** exact-zero-return day in V2, `trades >= 208` and volume `>= 103.5`, so these are tick-rounding / pegged-price days with real activity, not weekend or holiday filler (the project's filler rule is tick volume `<= 1` or a zero return on a flat bar with no activity). Partial years: 2026 is a partial year (windows centred 2026-01-12..2026-05-12, five of them, all with window-rank-2 `0.10–0.12` in both V1 and V2); the reported rank-2 ranges (`0.056–0.513` V2, `0.071–0.461` V1) are attained in earlier windows and do not depend on 2026. Single-observation dominance: windows in which one day supplies more than 30% of some direction's window sum of squares: V2 8 of 51, **V1 11 of 37 used windows (new here)**; maximum share 0.62 in both. An independent re-implementation of the V1/V2 window statistics (same agent, same files) reproduces the stored alphas to `1.7e-15` (V2) and exactly (V1) and every caveat number below (spread, Pearson correlations, largest-norm days, 20.7% / 6.5% shares).

**Retracted 2026-09-24 reading, kept for the record (do not cite).** "The second factor's estimated strength is ≈0.8 (comparable to the first) across the 2022-mid–2023 stress period and falls to ≈0.05–0.30 from 2024 — the qualitative pattern that motivated this problem", on the gap-contaminated panel: global `[0.869, 0.425, 0.251, 0.145]`; windows (row-based, 182 rows) 2022-04-04 `0.984, 0.503, 0.230, 0.147`; 2022-08-19 `0.994, 0.801, 0.536, 0.258`; 2023-10-23 `0.862, 0.796, 0.215, 0.123`; 2024-02-20 `0.850, 0.119, 0.034, 0.000`; 2024-10-24 `0.890, 0.304, 0.185, 0.019`; 2025-06-21 `0.817, 0.149, 0.050, −0.049`; 2026-02-16 `0.744, 0.061, 0.053, −0.071`. Its `≈0.8` plateau is the 311-day row (Corrections C1).

**What this does *not* show:** (a) no ground truth, so nothing tests the rate; (b) `log d = 5.10`, so `1/log d ≈ 0.2` — *levels* are only identified to that scale (Prop. 3); the corrected rank-2 range (`≈0.06–0.51`) is only about 2–2.5 times that scale, and *contrasts* are the more trustworthy object (conjecture C2) [the 2026-09-24 draft said "the swings are several times larger"; that referred to the artefact and is withdrawn]; (c) returns are heavy-tailed and dependent, (V2/V3) fail; (d) a fixed `Qhat` is a strong assumption for crypto (the second direction is a *fixed* direction, not a period-specific second eigenvector); (e) `alphahat ≈ 0` means "indistinguishable from idiosyncratic scale" (standardised returns), and small negative values are estimation noise around that floor; (f) the economic identity of the factor was not examined; (g) a 6-month window contains a *discrete* market-regime change more often than a smooth drift — Exp 3's step-function behaviour (log-mean-exp domination by the stronger side) applies. **Added 2026-09-25:** (h) *data integrity*: a panel built by inner-joining dates is not calendar-continuous when any symbol has a trading-history hole, and every return computed across a hole is a multi-day return; this is what produced the retracted reading, and the fix used here (V1 drops those returns, V2 drops the symbols) is not the only possible one; V2 also removes FTT, LUNA and other symbols whose collapse/halts are themselves part of the 2022 events, so V2's universe is conditioned on complete history (a survivorship-type restriction that the "still listed at the panel end" filter already imposed); (i) *robustness of the fixed `Qhat`*: the whole-sample SVD is not robust to a single observation, and the retracted second direction *was* one observation (87.4% of its whole-sample sum of squares); the corrected panels are much less extreme (largest row squared norm over the median row: `139` in the retracted panel, `65` in V2, `63` in V1) but not free of it; (j) *single-day dominance remains* in the gap-free panels: in V2 the largest single-day share of some direction's window sum of squares exceeds `0.30` in 8 of 51 windows (up to `0.62`), and the single largest day for the third direction is 2024-12-03 (`20.7%` of that direction's whole-sample sum of squares) while the second direction's is 2022-05-11 (`6.5%`); the largest row squared norms in V2 are on 2022-05-11, 2025-10-10, 2022-11-09, 2022-05-09, 2024-12-09 and 2022-11-10, all with a strongly negative (or, for 2022-11-10, positive) mean standardised return; I did not verify these dates against any external event record, and no economic interpretation is offered; (k) window-rank ordering sorts the four fixed-direction values, so "rank-2" is not one fixed direction across windows (the by-direction values are in the JSON). Illustration only; nothing here motivates or supports Theorem L1.

## 8. Adversarial verification log

1. **Round 1 — re-derivation from scratch in fresh notation + independent deterministic code (`analysis2`).** Re-derived the bias by tracking `theta` through the cumulant expansion instead of the first-draft shortcut → found error 2 (§5). Replaced the Taylor argument by the sandwich (error 1 gone), derived the closed form and both regimes (error 3), and found the Chen–Lam implicit step (R). Deterministic checks: sandwich (0 violations, weak), cusp tightness `0.994`, closed form vs brute force `5e-6`.
2. **Round 2 — fresh code, RNG family (Philox vs the default in Exps 1–3), seeds, precision (float32) and DGP parameters (`exp5`).** Designed to *refute* the corrected `log d` dependence (and thereby to confirm or refute the first-draft claim): the wrong claim predicts a flat/declining `0.003–0.004`, the corrected one `0.018–0.025`; the data gave `0.017–0.025`. Survived.
3. **Round 3 (bonus) — asymmetric window and a non-differentiable path (`exp6`);** first-order behaviour and slope `≈0.5` observed as Prop. 1 says. Survived. `analysis1` re-predicted Exps 2–3 from first principles without any simulation: exact at the jump (`0.7753`), close (factor ≈1.3) elsewhere → errors 4(a–c).
4. **What round-3 style checks did *not* refute but could not reach:** the stochastic part of Theorem L1 is a proof adaptation (a conditional proof sketch, C5); the numerics test bias laws and rate *ranges*, not the `O_p` constants or the (V3)–(V5) conditions themselves (the fixed-`Q` numerics suggest the local `d^gamma/T_eff` condition is *not* binding; see §9, item 2).
5. **Independence caveat.** The three "rounds" were run by the same agent; only the RNG family, seeds, code path and precision differ. Round 1's fresh-notation derivation and `analysis2` are the closest to an independent proof check. A human/second-model referee has not seen Theorem L1's adaptation. **[AMENDED 2026-09-25]** An independent referee has since reviewed this note; the only *material* finding relayed to me concerned §7 (the data-gap artefact, Corrections C1). I have no record that the referee re-derived the adaptation behind Theorem L1, so **L1's status is unchanged** (still "proved by adaptation, not independently referee-checked"); a referee's review that found an error elsewhere is not evidence about L1 either way. **[WITHDRAWN AND SUPERSEDED 2026-09-25, second referee pass, C5.]** Two statements in that amendment were wrong or unsupported: "the only material finding relayed to me concerned §7" (the second referee states that L1-related findings — V3-loc/V4-loc new, `beta <= 1`, `alpha_1 = 1` — had been passed to *it* and that the note never applied them; whether they came from the first referee's report, and whether the earlier fixer was told of them, I cannot check: I have only the second referee's summary) and "L1's status is unchanged". L1 is now a conditional theorem with a proof sketch; the second referee re-derived its algebra (correct given the hypotheses) and did not verify the hypotheses.
6. Citation check: §0 box. 7. `exp1–4` result files re-validated after the crash **[CORRECTED 2026-09-25: that re-validation only confirmed that the stored JSON matched the console output recorded before the crash, i.e. file integrity; it could not detect that Experiment 4's panel was not calendar-continuous. Experiment 4's content is retracted, Corrections C1; exp1–3 are simulations and unaffected]**. 8. `exp5`'s first draft (d up to 13500, `T = 20000`, float64 ≈ 2.2 GB) was never run to completion (the crash), and could not be afforded on a shared machine; the reported `exp5` is the lighter float32 rewrite (≤ 130 MB), with a steeper ramp and smaller `sigma_e` chosen *before* looking at results so the smoothing bias exceeds noise.
9. **Round 4 (added 2026-09-25) — independent referee, then my own re-check of its finding.** *What it found:* the real-data reading in §7 is a single-observation artefact of a 311-day hole in the inner-joined panel — the one place where none of rounds 1–3 looked, since they were aimed at the theory and the simulations (the note's own §7 already said the section was descriptive only, but it still reported the pattern as "the qualitative pattern that motivated this problem"). *Outcome:* finding confirmed; claim retracted; two small differences from the referee's numbers, one extra affected direction (the 18-day row / third direction), one extra mislabel (window width) and three extra caveats found and recorded in Corrections C1–C3; corrected runs (`p24_exp4b_gap_artefact_diagnostic.py`, whose V0 branch reproduces the retracted output to `1.3e-11` before changing anything); status of Theorem L1 and of §4–§6 unchanged **[SUPERSEDED 2026-09-25 by round 5: L1's status was downgraded and §3–§4 were amended, see C5–C8]**. *Independence caveat for the correction itself:* the re-check and the corrected runs were done by the same agent that wrote the note (fresh code, no shared code path with `p24_common.py`/Experiment 4, but not a second referee); the corrected §7 makes no substantive claim beyond the numbers in the JSON, plus statements explicitly labelled conjectured/untested.
10. **Round 5 (added 2026-09-25) — second independent referee, then my own re-check of each finding.** *What it found:* one material finding (Theorem L1 was still labelled "proved by adaptation" although (V3-loc), (V4-loc) and (R) are new high-level hypotheses and a whole-sample `Qhat` at the local exponents is not shown), four minor (Prop. 3's scope: the `alpha_1 = 1` design and a class check at `u0` only; the `beta <= 1` scope of the polylog; the "L1" label collision and the implicit ordering/no-crossing assumption; the retracted Experiment-4 framing left in the script docstring and JSON). *Outcome:* all five accepted as stated (C5–C9); one addition of mine (the mirror pair in Prop. 3, C6) and one remark (V4-loc is stronger than the proof needs, C5), both not referee-checked; hygiene and the referee's un-checked §7 numbers recomputed (C10); a one-family numerical probe of (V4-loc) found no violation (evidence about one family only). *Independence caveat:* every check in this round was run by the same agent that wrote the note; the round-5 edits themselves have not been re-refereed. Full list in "Second referee pass" (Corrections section).

## 9. Honest residue and open questions

1. **Sampling component / matching lower bound.** Prop. 3 gives the `1/log d` floor for levels. There is no lower bound for how small a window can be used, nor a minimax statement over smoothness classes that involves the sampling error (which the numerics suggest is `≈ sqrt(2/T_eff)/log d`, elementary).
2. **The local rate condition `d^gamma/T_eff = O(1)` is probably an artefact of the adapted proof, not a necessity.** With a *global* `Qhat` (fixed `Q`), Exp 2 shows no threshold structure even at `d^gamma/T_eff ≈ 10`; the relevant `Qhat`-accuracy condition is the *global* V5 (Exp 1's large-`d` upturn is consistent with that). A proof using the finer bound `||Qhat - Q|| · ||E_W'E_W/n||` in place of the worst-case operator norm should give a weaker condition — **conjectured, not proved.**
3. **Drifting `Q(u)`** (loading support/direction changes, not just strength) — a local `Qhat` is then needed and the local V5 probably *does* bind. Not attempted.
4. **Crossing strength paths** (`alpha_j(u) = alpha_k(u)` at some `u`) — the fixed-`Q` labelling and the uniform-gap assumptions break there. Not attempted; economically the interesting case (a weak factor overtaking).
5. **The faster known-constant regime** (Chen–Lam Thm 2, rate `o(1/log d)` when `C = 1`): localisation would then have to keep the bias `L h^beta` below that faster rate — a genuinely different admissible window. Not attempted.
6. **Contrasts vs levels (conjecture C2).** If `C_j(·)` is constant in time, contrasts `alpha_j(u1) - alpha_j(u2)` escape Prop. 3. Plausible, untested.
7. **Bandwidth choice / adaptivity, inference (confidence bands), and the latent-factor analogue of Massacci's stability test** (null `alpha_j(u) ≡ const`). Natural next problems.
8. **Sensitivity to the estimator family.** Everything is about a *log-eigenvalue-over-log-d* estimator. A multi-`d` (nested sub-panel slope) estimator in the BKP spirit would not suffer Prop. 3's shift and is a different problem.
9. **[Added 2026-09-25, C5] The hypotheses of Theorem L1 themselves.** Whether a whole-sample `Qhat` satisfies (V4-loc) — or the weaker half-exponent condition `|M_ij| = O_p((dbar_j/dbar_i)^{1/2})` that the upper bound actually uses — when strengths drift, from *global* assumptions on the noise, the factors and the paths; whether (V3-loc) holds beyond iid noise; and whether (R) can be derived rather than assumed. Until then L1 is a conditional theorem with a proof sketch. A heuristic first-order perturbation argument (my own, unchecked by anyone; only for `alpha_1` constant in time) suggests the strong→weak misalignment is `|M_1j| ≈ (dbar_j^{glob}/(d T))^{1/2}`, where `dbar_j^{glob}` is the whole-sample time average, which would meet the half-exponent condition once `T >~ d^{alpha_j^* - alpha_j(u0)}` (`alpha_j^*` = the strongest stretch of path `j`), a requirement that L1's own `T >= n >~ d^gamma` would imply; **conjecture only: not proved, and tested numerically only in the one family of C5 / Part E.**
10. **[Added 2026-09-25, C6] Pointwise floor at the corner member `alpha_1 ≡ 1, C ≡ 1`.** Prop. 3 is class-minimax; at that member no partner exists inside the class. Whether a floor (or a superefficient estimator) exists there is open and is exactly the design of the §6 simulations.

## 10. What is proved vs conjectured vs open

| claim | status |
|---|---|
| Gap: no estimation theory for continuously drifting latent-factor strength | **Search-bounded survey finding**, not a theorem (§1) |
| Prop. 1 (Bias Lemma) and its sharpness | **Proved** (elementary), numerically checked (analysis2, exp6) |
| Prop. 2 (ramp closed form; two regimes; fixed-`h` large-`d` limit; step-function domination) | **Proved** (calculus), checked against simulation (exp2, 3, 5) and brute force |
| Theorem L1 (`O_p(1/log d)` at every interior `u0`) | **[DOWNGRADED 2026-09-25, C5] Conditional theorem; proof sketch by adaptation** of Chen–Lam Thm 1's proof. The algebra (steps 1–4) was re-derived by the author and by a second referee and is correct *given* the hypotheses (A1, W, A2, V2–V5-loc, R). **The new hypotheses (V3-loc), (V4-loc) and (R) are not derived**; in particular a whole-sample `Qhat` attaining the error at the *local* exponents when strengths drift is **not shown** (open, §9 item 9). No counterexample known; one small numerical probe found none |
| Corollary: window non-empty iff `T >~ d^gamma (log d)^{1/beta}`, `beta ∈ (0,1]` | Follows from L1's hypotheses, so **conditional on them**; **sufficient, not shown necessary**; smoother than Lipschitz does not lower the exponent below 1 (C7) |
| Prop. 3 (`1/log d` floor over the class; uniform in `u0`, `T`, `h`, `beta`) | **Proved as a class-minimax lower bound** (scope restated 2026-09-25, C6: pairs (U) with `sup_u alpha_1 <= 1 - kappa_0/theta` and (D) mirror; identical `d_j` checked numerically); same argument as Chen–Lam's remark, extended. **Not shown at the corner member `alpha_1 ≡ 1, C ≡ 1`** (the §6 simulation design; no partner in the class; §9 item 10) |
| Minimax rate `≍ 1/log d` over the unknown-scale class | Lower half: **proved** (Prop. 3, class-minimax). Upper half: **conditional on L1's hypotheses**, so the two-sided statement is conditional as a whole |
| A whole-sample `Qhat` satisfies (V4-loc) (or its half-exponent weakening, C5 remark) when strengths drift | **Open.** The half-exponent remark is my algebra, not referee-checked; the numerical probe (one family, d = 300) found no violation of what the proof needs |
| Local rate condition is unnecessary in the fixed-`Q` design | **Conjecture**, numerically suggestive |
| Contrasts identified beyond `1/log d` under constant `C` | **Conjecture** |
| Drifting `Q(u)`; crossing paths; known-`C` faster rates; inference | **Open / not attempted** |
| Crypto-panel time variation | **[CORRECTED 2026-09-25]** The 2026-09-24 reading (2nd factor `≈0.8` in mid-2022–late-2023) is **RETRACTED — a data-gap artefact** (Corrections C1). On gap-free panels: no plateau near `0.8`, window-rank-2 `≈0.06–0.51`, partly common level movement and single-day-driven windows; **no claim of time variation is made**; descriptive only, not a test of anything |

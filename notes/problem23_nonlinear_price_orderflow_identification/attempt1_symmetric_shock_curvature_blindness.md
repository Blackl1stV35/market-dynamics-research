# Problem 23 — Nonlinear simultaneous price/order-flow identification: does
# covariance-based heteroskedasticity identification see the SHAPE of price
# impact, or only its local slope? A formal order-h^3 blindness result for the
# leading-order regime-covariance moments (curvature drops out of the h^2 and h^3
# covariance coefficients when all joint third moments of the shocks vanish),
# plus a coefficient-level recovery result under skewed shocks. CORRECTED
# 2026-09-25 after an independent referee round: curvature is NOT invisible "at
# any finite number of regimes" -- it enters the regime means at order h^2 and
# the regime covariances at order h^4. Self-verified, then independently
# refereed twice (referee 1: MATERIAL_ISSUES; referee 2: MINOR_ISSUES, added
# 2026-09-25 [REFEREE-2 2026-09-25]); every correction is logged in §7. The
# referee-2 edits themselves have not been re-refereed.

*Branch `attempts/problem23-nonlinear-price-orderflow-identification` (from
`survey/area11-financial-ml-theory`). Written 2026-09-24, attacking that
survey's ranked candidate 7 (Causal-ML §1): "Identification theory for the
nonlinear, simultaneous price↔order-flow system consistent with the
square-root impact law." The survey scoped this as `needs_scoping` — "general
nonlinear-simultaneous-system identification is a deep, open-ended econometric
theory question with no small first case obviously carved out yet." This note
carves out that first case. (The survey quotation was re-checked on 2026-09-25
against `papers/market_dynamics_survey_area11.md` line 58 at commit 9df8346:
accurate.)*

**Reading guide after the 2026-09-25 corrections.** Text in `[CORRECTED
2026-09-25 ...]` brackets marks a statement that was changed or added after the
referee round; the original wording of each changed statement is quoted in §7.
Statements not so marked are unchanged from 2026-09-24. **[REFEREE-2 2026-09-25]**
Text in `[REFEREE-2 2026-09-25 ...]` brackets was added or changed after the *second*
independent referee pass (verdict `MINOR_ISSUES`, no material findings); those edits are
listed in the "Second referee pass" subsection below and logged, with the original wording,
in §7 (R2-1 to R2-7). No theorem statement and no previously reported number was altered by
that pass; a qualification that narrows the reach of an existing sentence is added in a
bracket next to it (the sentence itself is left in place) and says that it narrows it.

## Independent referee round (2026-09-25)

**Status.** An independent referee reviewed this branch and returned
`MATERIAL_ISSUES` (3 material findings, 4 minor). I re-checked every finding
myself before accepting or disputing it, with fresh code (new notation, a different
series construction, a different 2-D Newton solver, different seeds, plus
deterministic Gauss-Hermite quadrature; scripts `p23_exp4` to `p23_exp7`, outputs in
`results/`). Verification wording for this whole note **as of the first fix round** was: *self-verified
(the author's own symbolic re-derivation and Monte Carlo of 2026-09-24, which were
not independent), then independently refereed once (2026-09-25), then the referee's
findings re-checked once more by a second pass. Nothing here has been refereed twice.*
**[REFEREE-2 2026-09-25: superseded; the last sentence is no longer true.]** The wording
that is now true is: **self-verified (the author's own symbolic re-derivation and Monte
Carlo of 2026-09-24, not independent); refereed twice by two different independent
referees on 2026-09-25 (referee 1 on the original note, `MATERIAL_ISSUES`; referee 2 on
the corrected note at commit `edcb427`, `MINOR_ISSUES`, no material findings), with the
author's own fresh-code re-check of referee 1's findings (§4.4, not independent) in
between; the second referee's own gaps are listed in the `not_checked` list below. The
edits made after referee 2 (everything tagged `[REFEREE-2 2026-09-25]`, the new scripts
`p23_exp8` and `p23_exp9`, and one regenerated string in
`results/p23_exp1_symbolic_check.json`) have not been re-refereed.**

**What survives, what does not.**

- *Survives (formal asymptotics, verified by sympy and by Monte Carlo):* at orders
  `h²` and `h³` the regime-covariance coefficients do not depend on the curvature
  `(p,q)` whenever all joint third moments of `(η_r,η_f)` vanish (e.g. independent,
  each symmetric).
- *Retracted:* "provably invisible to any finite number of regimes" and
  "structurally incapable ... of ever confirming or refuting linear vs square-root".
- *New, from the referee round:* curvature enters (i) the regime **means** at order
  `h²` (two regimes with distinct variances identify `(p,q)` given `(b,c)`, if shocks
  are mean-zero in every regime — Proposition D); (ii) the regime **covariances** at
  order `h⁴`, where for the exactly quadratic system it cannot be absorbed by
  re-parametrising the linear model once `S ≥ 3` regimes are used, but *can* be
  absorbed at `S = 3, 4` if the cubic Taylor coefficients are treated as free nuisance
  parameters (Proposition E, computed not proved). **[REFEREE-2 2026-09-25: item
  (i) is extremely sensitive to a *differential* drift of the regime shock means
  (Proposition D, referee-2 paragraph: a differential drift of 0.34% of a shock's standard
  deviation already moves `q̂` by about 10% at `h = 0.03`); in item (ii), "cannot be
  absorbed" holds generically over regime designs and at the designs tested, not for every
  design (Proposition E, referee-2 paragraph). Both qualifications narrow this bullet.]**

| # | Referee finding (severity) | What I independently recomputed | Verdict on the finding | How the note now treats it |
|---|---|---|---|---|
| F1 | "Provably invisible to any finite number of regimes" / "structurally incapable" overstates Theorem B, which only shows the `h³` coefficient vanishes; curvature enters at `h⁴` for `S ≥ 3` (material) | Own series solver (order-by-order, fresh notation) to `h⁴` with cubic/quartic Taylor coefficients as free symbols; Gaussian `h⁴` coefficients in closed form (`Cov` gap `-11.6685`, `Var x` `1.3753`, `Var y` `0.7550` at the note's system); Jacobian absorption test for `S = 2..5`, 300 random regime sets each; fresh Monte Carlo of the gap (12M draws per `h`) | **Confirmed, with two qualifications.** `S=2`: absorbed (relative residual ~1e-15). Exactly quadratic system: `S=3` residual 2.1% (my hand-picked regimes; median 8.4% over random regime sets, range 0.03%-41%), `S=4` 11% (median 15.8%), `S=5` 15% (median 17%) — the referee's 6.9% and 12.6% lie inside these ranges. **Qualification 1:** with cubic Taylor coefficients free, `S=3` and `S=4` absorb the `h⁴` signature completely (residual ~1e-14); only `S=5` leaves a residual (median 1.3%, max 12%). **Qualification 2:** the referee equates this with the rank-1 restriction of Kolesár-Plagborg-Møller §4.3; I read that section — it is the *analogue* (their restriction assumes only one heteroskedastic shock, assumption (19)), and for this note's two-shock model the relevant object is the over-identifying restriction of the `3S`-equation, `2+2S`-unknown system (the same counting Takahashi states) | Headline claim retracted and Theorem B narrowed to order `h³` (§3, §7 C1). `h⁴` result added as **Proposition E, computed and not proved**. "Any finite `S`" is now labelled *unsettled in both directions* (the general-jet case at higher orders was not analysed) |
| F2 | Curvature is visible in the first moments at order `h²`, earlier than the covariance term (material) | Symbolic `E[x]`, `E[y]` at `h²` (series minus my hand formula = `0`, minus the referee's formula = `0`; `h³` mean = 0 under Gaussian shocks); determinant of the 2-regime mean-difference system; **end-to-end** single-scale pipeline (estimate `(b,c)` from regime covariances by Rigobon least squares, then `(p,q)` from mean differences) by deterministic Gauss-Hermite quadrature and by Monte Carlo | **Confirmed.** Quadrature at `h=0.03`, regimes `(1.0,1.3)` and `(2.2,0.6)`: `(p̂,q̂) = (-1.805, 0.896)` against true `(-1.8, 0.9)`; relative error `≈ -3.0 h²` for `p` and `-5.2 h²` for `q`, i.e. **`O(h²)`**, not the `O(h)` the referee attributes to their run. 6 independent Monte Carlo replications (4M draws per regime each): `(-1.776±0.024, 0.891±0.013)`. I could **not reproduce** the referee's `(-1.64, 0.88)` at `h=0.03` (their regimes and sample size are not given); I attribute nothing to it | Proposition D added; the "covariance-only" scope is now stated in the title, verdict rows, Theorem B and the economic reading (§3, §7 C2). Caveat kept explicit: needs mean-zero shocks in every regime and regime-invariant structural functions, a much stronger assumption than covariance-only methods make; no real-data test |
| F3 | Corollary C needs the `h²` and `h³` coefficients separately, which the Monte Carlo gets by varying `h` and an econometrician cannot; at `S=2` the single-scale system is under-determined (material) | Equation/unknown count and numerical Jacobian rank of the single-scale model `Σ₁ + C₃` with known third moments (50 random draws each); fresh Monte Carlo of the single-scale Rigobon `(b,c)` under skewed vs Gaussian shocks | **Confirmed.** Equations vs unknowns vs Jacobian rank: `S=2` 6 / 8 / 6; `S=3` 9 / 10 / 9; `S=4` 12 / 12 / 12; `S=5` 15 / 14 / 14 (a local, numerical count on the *truncated* model, not a proof). **Additional finding of mine:** at a single scale the "leading-order" `(b,c)` is itself biased at `O(h)` under skewed shocks: `b̂ = 0.293 / 0.231 / 0.136` at `h = 0.015 / 0.03 / 0.05` against true `0.35` (`-16% / -34% / -61%`), versus `-0.8% / -2.7% / -7.6%` (`O(h²)`) under Gaussian shocks | Corollary C restated as coefficient-level identification only, with the single-scale caveats (§3, §7 C3). Round 3 (§4.3) is now described as extrapolating in `h`, which real data cannot do |
| F4 | Theorem B assumes independent shocks, not merely the uncorrelated shocks of Rigobon/Takahashi; "symmetric" is broader than the proof supports (minor) | Symbolic `h³` coefficients with **general joint third moments**; Monte Carlo counterexample with uncorrelated, marginally symmetric, dependent shocks; reading of Takahashi's model section | **Confirmed.** The `Cov(x,y)` `h³` coefficient contains `E[η_r²η_f]` and `E[η_rη_f²]` terms (coefficients in §3). Counterexample (`u = √(3τ_r²)·t`, `v = √(12τ_f²)(abs(t)−½)`, `t ~ U(−1,1)`: uncorrelated, both marginals symmetric, not independent): predicted `h³` gap coefficient `0.6485`; Monte Carlo `gap/h³ = 0.458 / 0.560 / 0.604` at `h = 0.02 / 0.01 / 0.005`, extrapolating linearly in `h` to `0.648-0.662`; the original formula predicts `0`. Takahashi's text says only that the flow innovation is "assumed uncorrelated" with the return innovation | Theorem B's hypothesis restated (all joint third moments vanish; independence plus symmetry suffices, uncorrelated plus marginally symmetric does not) (§3, §7 C4). Round 1 (§4.1) is now flagged as unable to test this caveat, because its expectation routine factorises `E[η_r^a η_f^b]` by construction |
| F5 | Lemma 1 and the "proved" perturbation theorems are formal; they do not cover the quadratic system that is simulated (minor) | Re-read Lemma 1's proof (correct as a Banach argument for globally Lipschitz maps); counted real roots of the quartic fixed-point equation at zero shocks and over 60,000 Gaussian draws per setting | **Confirmed.** At zero shocks the quadratic system has **two** real fixed points (`x = 0` and `x = 0.7823`), so global uniqueness fails outright. Draws with no real root: `0 / 0.29% / 9.1% / 19.9%` at shock scale `0.05 / 0.1 / 0.2 / 0.3` (`τ_r²=1`), `0 / 1.5% / 14.7% / 25.6%` for `τ_r²=2.5` | Lemma 1 kept but relabelled "correct, restricted to globally Lipschitz maps; does not cover the simulated system"; Theorems A-B and Corollary C relabelled **formal asymptotic expansions, verified numerically** (no remainder or uniform-integrability control supplied) (§3, §7 C5) |
| F6 | The gap is narrower than the abstract suggests: KPM give a nonparametric model, a proposition that the identified set is large, and note the testable rank-1 restriction (minor) | Downloaded and read arXiv:2411.10415 §4.1-4.3 myself (Propositions 4 and 5, the text after them, and the closing sentence of §4.3); re-read Takahashi's model, ITH-method and Table 3 passages and the relevant Naviglio-Lillo passages; re-checked all four arXiv author lists through the arXiv API and Rigobon (2003) through Crossref | **Confirmed.** KPM Proposition 4 says the identified set contains a structural function symmetric in `x`; §4.3 states the linear model's testable rank-1 restriction and says the authors are "not aware of any thorough analysis of the power properties of these tests against nonlinear alternatives" — which is exactly the kind of statement Proposition E is a small, specific instance of | Anchor 4 in §1 rewritten; the "real gap" claim is narrowed to "no closed-form account for the bivariate contemporaneous system found", not "no related result" (§1, §7 C6) |
| F7 | The "three independent rounds" are self-generated; Rounds 1-2 mostly confirm algebra the note derived itself; Check C's `h⁴` term "not derived in closed form" although the referee has `-11.67`; Check B only 7-11% accurate (minor) | Derived the `h⁴` Gaussian coefficient in closed form (`-11.6685`), fresh Monte Carlo with standard errors | **Confirmed.** My `-11.6685` equals the referee's `-11.67`. Fresh Monte Carlo `gap/h⁴ = -12.05±0.03 / -11.82±0.07 / -11.71±0.08 / -11.72±0.18 / -11.94±0.36` at `h = 0.05 / 0.03 / 0.02 / 0.012 / 0.006`; after an `O(h²)` correction of about `-150 h²` fitted to the `h=0.05` point the other four agree within 0.7 standard errors. The note's own drift from `-11.97` to `-10.90` is consistent with sampling noise that scales like `1/h` and is common to all `h` (one shared seed), not with a different coefficient | "Verified independently, twice/three times" replaced by the wording above; residue item 6 updated with the closed form; Check C's interpretation corrected (§4.2, §5, §7 C7, C12) |

**Additional errors I found myself while re-verifying (not in the referee's list; all corrected and logged in §7):**

- **A1 (retraction).** The note said no signed volume, no LOB depth and no order-flow
  data exist in the environment. That is false as stated: `D:\market-dynamics-research\data\crypto_bookdepth\`
  holds continuous 1-minute USDT-perp klines with a `taker_buy` column (a signed-volume
  proxy), ~30-second depth snapshots, and per-second best-quote series with an `ofi`
  column for two single days (§0, §5 item 4, §7 C10).
- **A2.** Takahashi's heteroskedastic regimes are three nested five-minute
  subintervals inside each 15-minute window (`S = 3`, over-identified); the note called
  them "macro-news-vs-quiet intervals" (§1, §7 C8).
- **A3.** A phrase in quotation marks attributed to Naviglio-Lillo ("structural
  discovery, not causal inference") is not a verbatim quotation (§1, §7 C9).
- **A4.** The parenthetical calling symmetric/Gaussian shocks "the standard assumption
  in essentially all applied heteroskedasticity-based identification work, including
  anchor papers 1-2" is not supported by what I could read (§3, §7 C4).
- **A5.** "Every number quoted below is emitted into results/*.json ... none is
  hand-transcribed" is false for several figures quoted from earlier, unsaved runs
  (88%, 11%, ~52%) (§4.2, §4.3, §7 C11).

**Referee's `not_checked` list.** The referee output delivered to this correction
round contained a verdict, a summary and seven findings but **no `not_checked`
field**. I therefore cannot reproduce the referee's own list and do not invent one.
What follows is my own account of what has **not** been independently refereed, derived
from the evidence the referee cites for its findings.

*Not covered by the referee's cited evidence:* the referee's cited evidence includes no
re-run of Check B (Gamma-skewed `h³` fit) or of Round 3's `(p̂,q̂)` numbers, and I did not
re-run them either;
`p23_exp1_symbolic_check.py` was read but not audited line by line (I only found the
factorisation issue in F4); `p23_common.py`'s Newton solver was not audited, though my
own 2-D solver gives a Gaussian `h⁴` gap consistent with the note's Check C; the content of
the Rigobon (2003) theorem was not read by me and the referee cites no reading of it (I
checked only the bibliographic record through Crossref and Takahashi's restatement of the
order and rank conditions); the narrative of the self-caught errors in §4.2-4.3 (Picard
overflow, 88%, ~52%) rests on unsaved runs; §5 items 1 and 2 are unchecked scoping
remarks.

*Remaining unrefereed because the branch is large relative to the referee's report:*
the general-jet case at orders above `h⁴` (nuisance-parameter growth against equation
growth), the skewed-shock `h⁴` structure, Proposition D for non-Gaussian and
dependent shocks, any behaviour outside the local expansion around one reference point,
and any real-data application (none was run; see A1).

*Where I could not reproduce the referee:* the referee's mean-recovery result
`(-1.64, 0.88)` at `h = 0.03` (F2); their hand-picked regime sets for the Jacobian
residuals `0.069` and `0.126` (F1) are undisclosed, so I could only check that those
values fall inside the ranges I obtain over random regime sets.

### Second referee pass (2026-09-25) [REFEREE-2 2026-09-25]

**Status.** A second independent referee reviewed the *corrected* note (branch
`attempts/problem23-nonlinear-price-orderflow-identification`, tip `edcb427`) and returned
`MINOR_ISSUES`: no material finding, five minor findings (R2-1 to R2-5 below; R2-6 and R2-7
are wording and citation-status entries of mine). The referee read the branch with `git show`
only and changed nothing. Every number I now write into the note was recomputed by me
(`p23_exp8_referee2_recompute.py`, `p23_exp9_crypto_data_hygiene_check.py`, outputs in
`results/`) before being written; the referee's figures are quoted only for comparison, and
where mine differ the difference is stated.

**What the second referee reproduced** (its `checked_and_survived` list; these are the
referee's statements, which I did not re-verify a second time beyond §4.4): Proposition D
(means at `h²`, the determinant `−ΔV_xΔV_y/γ`, end-to-end `(p̂,q̂) = (−1.805, 0.896)` at
`h = 0.03`, relative errors `−3.05h²` and `−5.2h²`, the other Rigobon root being `(1/c, 1/b)`);
Proposition E's closed forms (`−11.6685`, `+1.37534`, `+0.75502`; cubic coefficients linear,
quartic ones absent) and the absorption table; the equation/unknown/rank counts; the
uncorrelated-dependent counterexample (`E[u²v] = 0.98742`, predicted `h³` gap `0.6485`,
deterministic quadrature `gap/h³ = 0.4596, 0.5594, 0.6052, 0.6272, 0.6380` at `h = 0.02` down
to `0.00125`, converging to about `0.649`); the single-scale Gamma bias of `b̂` (referee,
Laguerre quadrature: `0.2939 / 0.2300 / 0.1390` at `h = 0.015 / 0.03 / 0.05`, against the
note's Monte Carlo `0.2933 / 0.2307 / 0.1360`); Lemma 1's scope (two real fixed points;
no-real-root fractions `0 / 0.35% / 9.1% / 19.7%` against the note's `0 / 0.29% / 9.1% /
19.9%`; I did not re-run `exp7` or the Gamma Monte Carlo to adjudicate these small
differences); the `≈52h²` relative size of the `h⁴` signature; and that the retracted phrases survive only in quoted
retraction text. Its data inventory confirmed the note's file-level statements for BTC/ETH
`perp_1m`, `bookdepth` and `bookticker` (row counts, spacing, `taker_buy ≤ volume`).

| # | Referee-2 finding (all `minor`) | What I recomputed | How the note now treats it |
|---|---|---|---|
| R2-1 | Proposition D's mean-zero caveat is only qualitative; in practice "identified" is very fragile to small regime drift | Deterministic quadrature, same pipeline as §4.4(b), with a shock-mean shift in one regime (`p23_exp8` part A). A *differential* drift `m_f` of `η_f` enters as `q̂ − q ≈ m_f/(h·ΔV_y)` (`ΔV_y = +0.9732`), a differential drift `m_r` of `η_r` as `p̂ − p ≈ m_r/(h·ΔV_x)` (`ΔV_x = −0.5695`); at `h = 0.03`, `m_f = 0.01 / 0.05 / 0.2` gives `q̂ = 1.235 / 2.587 / 7.604` (zero drift `0.896`); a drift common to both regimes cancels. The referee's `2.59` at `0.05` is reproduced; its `7.69` (and `p̂ = −1.72`) at `0.2` is not: I get `7.604` (and `−1.702`) | **Confirmed and quantified**; added to Proposition D's status paragraph and cross-referenced from residue 7. No theorem or earlier number changed |
| R2-2 | Proposition E's "cannot be absorbed once `S ≥ 3`" and "`S = 2` always absorbs" are generic, design-dependent statements; which ones are rank statements is not said | Re-read my own stored `exp4` JSON (ranks, residual quantiles over 300 random regime sets; not re-run): see the referee-2 paragraph in Proposition E. The referee's own 200-set ranges (e.g. `S = 3` minimum `8e−5`) were **not** recomputed by me | **Confirmed.** Qualification and rank-versus-design distinction added under Proposition E and next to the two summary sentences; it **narrows** their reach ("generically, at the designs tested", not "for every design") |
| R2-3 | Corollary C's counts are local and, at `S = 4`, poorly conditioned; the counts treat third moments as free constants although Gamma shocks tie them to the variances | `p23_exp8` part B: ranks and singular-value ratios of the Jacobian of `Σ₁ + h·C₃`, free and Gamma-tied third moments, `h = 0.03` and `h = 1`, hand-picked and 50 random designs per `S` (numbers in Corollary C's referee-2 paragraph). Ranks `6 / 9 / 12 / 14` in every one of the 50 random designs of all four variants, so the counts stand and tying the moments does not change them | **Confirmed with a correction to the referee's reading:** the ill-conditioning is not special to `S = 4` (`S = 5` is about as bad); the ratio depends on scaling and design. The referee's single-draw ratios lie inside my ranges. Caveat added to Corollary C (iii) |
| R2-4 | Stale wording outside the correction log: (i) §4.2 Check C "earliest ... next order down"; (ii) §4.3 "Theorem B's `O(h⁴)` blindness signature"; (iii) "blindness" / "observationally equivalent" / "IS identified" / "independently" in file, keys and script text | Grep of the note and the scripts | **Confirmed.** (i) and (ii): brackets added at the two places; (iii): see R2-4 in §7 for the full list; the emitted string in `p23_exp1` was reworded and its JSON regenerated (a diff shows that string is the only change), the other legacy names are kept and documented |
| R2-5 | Data statement broadly right but incomplete or slightly wrong in four places | `p23_exp9`, read-only (numbers in the §0 row and residue 4): zero-volume filler bars, `bookdepth` column ranges, `crypto_lowcap` symbols, ETH `ofi` length | **All four confirmed.** §0 "Real order-flow data" row and residue 4 carry the corrected statement; the ETH `perp_1m` file has now been checked |

**Referee 2's `not_checked` list (verbatim from its report).**

- "Citation bylines were NOT re-verified in this pass. The arXiv export API returned an empty
  or error body (126 bytes) from this machine, so I could not re-confirm author lists
  (2508.06788, 2609.06085, 2411.10415, 2608.03486) and did not attempt Crossref for Rigobon
  (2003). I also did not read any closest-prior-paper theorem statements myself, including
  KPM Propositions 4/5 and Takahashi's S=3 design; those descriptions rest on the first fix
  round."
- "I did not re-run the Gaussian h^4 gap or the mean pipeline by large Monte Carlo
  (deterministic quadrature only), and did not re-run Check B or Round 3 (skewed h^3 fit and
  its recovery (-1.175, 0.572))."
- "General-jet behaviour at orders above h^4, non-Gaussian h^4 coefficients, Proposition D
  under skewed or dependent shocks, the size or power of an actual over-identification test,
  and anything global or on real data."
- "I did not audit p23_common.py's Newton solver or exp1's expectation routine line by line,
  and did not determine the semantics of bookdepth bid1/ask1/bid2/ask2 or bookticker ofi (no
  producing script found)."
- "I did not check the ETH bookticker files beyond header and range statistics, nor the
  correctness of the raw taker_buy definition (aggressor-buy volume). I checked filler and
  duplicate rows only for BTC and ETH perp_1m, not for lowcap or bookdepth, and did not check
  partial-year or single-observation dominance because no real-data result exists to be
  dominated."

*What I did about that list, and what stays open.* (1) Citations, my own re-check in this
round (R2-7): Crossref reachable, Rigobon (2003) matches; the arXiv export API answered
HTTP 429 and then not at all, so the four arXiv bylines were re-checked against the
`citation_author` metadata of arXiv's own abstract pages instead (they match, §1), which is
**not** the API check the project rule names; I did not re-read any theorem statement, so
KPM Propositions 4 and 5 and Takahashi's `S = 3` design still rest on my reading in the first
fix round, and no referee has re-read them. (2) The remaining items are unchanged: not
re-run (Check B, Round 3, large Monte Carlo of the `h⁴` gap), not analysed (general jets above
`h⁴`, non-Gaussian `h⁴`, Proposition D beyond independent Gaussian shocks, the size and power
of an over-identification test, anything global or on real data), not audited line by line
(`p23_common.py` solver, `p23_exp1` expectation routine). (3) Data: the referee's filler and
duplicate check covered BTC/ETH `perp_1m` only; mine (`p23_exp9`) also covers `bookdepth`
(duplicates, cadence, missing days) and `crypto_lowcap` (duplicates, zero-volume rows); the
semantics of `bid1/ask1/bid2/ask2` and `ofi`, the definition of `taker_buy`, partial-year
and single-observation dominance remain unchecked because no real-data result exists.

**Where my numbers differ from the referee's, or the referee's wording is loose.**
(a) Drift at `m_f = 0.2`, `h = 0.03`: referee `q̂ = 7.69`, `p̂ = −1.72`; mine `7.604`, `−1.702`
(about 1%). Running the referee's own script from its scratch directory reproduces its numbers
(`q̂ = 2.593` and `7.688` at `0.05` and `0.2`), so the difference is between the two codes, not
a transcription slip. The referee's script prints Newton residuals of order `10⁹` to `10¹⁰` at some
quadrature nodes at `h = 0.03`, whereas mine excludes non-converged or off-branch nodes
(dropped weight at most `3.7e−12`); I did not establish which treatment causes the 1% and
did not use the referee's number. (b) The referee labels the shifts "units of sd"; its
script adds them to the shocks in shock units, and regime 2's `η_f` has sd `0.775`, so its
`0.05` and `0.2` are `6.5%` and `26%` of that sd. All drift values quoted in this note are in
shock units unless a percentage of the sd is stated. (c) The referee's singular-value ratios come from one random
regime set per `S` (its script draws once, seed 5). (d) The referee's random-design ranges for
Proposition E are its own draws; the note's stored 300-set draw already shows the same design
dependence.

## 0. Verdict, stated first [CORRECTED 2026-09-25]

| question | answer |
|---|---|
| Is there a real, currently-open gap here, or has a recent paper already closed it? | **A real gap, narrower than first stated [CORRECTED 2026-09-25].** Four anchor papers (author lists re-confirmed on 2026-09-25 against arXiv's own API, Rigobon (2003) against Crossref; §1) **[REFEREE-2 2026-09-25: the API check was done once, in the first fix round; in the second round the API was unreachable and only arXiv abstract-page metadata and Crossref were re-checked (§1, R2-7)]** sit on opposite sides of an unaddressed hole: Rigobon (2003) and its direct 2025 application to price/order-flow (Takahashi) identify a *linear* simultaneous system via heteroskedasticity across regimes; a 2026 deep-learning price/trade paper (Naviglio & Lillo) models price impact as genuinely *nonlinear* but *assumes away* simultaneity (a triangular timing assumption, admitted by the authors to be an assumption, not identified); a 2024 general paper (Kolesár & Plagborg-Møller) shows for general dynamic causal effects that heteroskedasticity-based identification is "highly sensitive to departures from linearity", proves a nonparametric identified-set result (Proposition 4), and notes the linear model's testable rank-1 restriction — but states no closed-form account for the bivariate contemporaneous price/order-flow system and says they know of no thorough power analysis of that test against nonlinear alternatives. I found no paper that states the specific claims below; that is a statement about my search, not a proof of novelty. |
| The precise claim attempted [CORRECTED 2026-09-25] | For the nonlinear simultaneous system `r = φ(f) + shock`, `f = ψ(r) + shock` with regime-dependent shock *variances* (Rigobon/Takahashi's identifying variation), local slopes `b=φ'`, `c=ψ'` are identified from the leading-order regime covariances in the small-shock limit (an extension of Rigobon 2003) — but the local **curvature** `(φ'', ψ'')`, exactly the concavity that defines the square-root law, **drops out of the `h²` and `h³` coefficients of the regime covariances** whenever all joint third moments of the shocks vanish (e.g. independent, each symmetric). **This is a statement about those coefficients only.** It is *not* proved that curvature is unidentifiable: it enters the regime means at order `h²` (Proposition D) and, for the exactly quadratic system, the regime covariances at order `h⁴` (Proposition E). With skewed shocks curvature is identified at the level of expansion coefficients (Corollary C, restated), which needs the `h²` and `h³` coefficients separately and so is not an identification result for a single-scale dataset. |
| Proved? [CORRECTED 2026-09-25] | **Formally derived, not rigorously proved.** Lemma 1 is a correct Banach argument but for globally Lipschitz maps only; Theorem A, Theorem B and Corollary C are formal asymptotic expansions (matched powers of `h`), verified by two symbolic derivations by different methods (round 1, and the fresh-code check of §4.4) and by Monte Carlo, with no remainder or uniform-integrability control (§3). Propositions D and E are formal (D) and computed (E). |
| Verification status [CORRECTED 2026-09-25] | **Self-verified, then independently refereed once (`MATERIAL_ISSUES`), then re-checked by a second pass with fresh code.** The three rounds of 2026-09-24 were the author's own: (1) a sympy re-derivation of the closed-form coefficients (exact match — but its expectation routine assumes independence by construction, §4.1); (2) Monte Carlo of the exact non-perturbative system by Newton's method — leading term to 0.65%; the curved-minus-linear gap under symmetric shocks scales as `h⁴` with a coefficient the note could only bracket (`-10.9` to `-12.1`) and which is now derived in closed form (`-11.6685`) (§4.2); (3) a bonus recovery demonstration under skewed shocks, right sign and order of magnitude, about 35% error, obtained by extrapolating in `h` (§4.3). Fresh-code re-checks of 2026-09-25 are in §4.4. **[REFEREE-2 2026-09-25: the status wording of this row is superseded. It is now: self-verified; refereed twice (referee 1, `MATERIAL_ISSUES`, on the original note; referee 2, `MINOR_ISSUES`, on the corrected note at `edcb427`); the edits made after referee 2 have not been re-refereed. See "Second referee pass" above.]** |
| Was anything caught and fixed during self-review? | **Yes, twice, both in the numerical work (narrative from unsaved runs; see §4.2-4.3 and C11).** First: naive Picard iteration overflowed for large-`h`, heavy-tailed draws — replaced with Newton's method from the linear-order guess (`p23_common.py`). Second: a first attempt at extracting the `h²`/`h³` coefficients by fitting the raw covariance across `h²..h⁵` gave an 88% error on the curvature term, fixed by normalising to `Cov(h)/h²`. The referee round then caught **analytical** overstatements as well (§7); the earlier sentence "the analytical claims were never wrong" is withdrawn — the algebra was right, several of the claims built on it were not. |
| Real order-flow data available in this environment? [CORRECTED 2026-09-25 — the original answer "No" was FALSE] | **Yes, in limited form; no applied test was attempted.** `D:\market-dynamics-research\data\crypto_bookdepth\` (untracked in git, present since 2026-09-07, i.e. before this note was written) holds, for BTCUSDT and ETHUSDT: (a) `*_perp_1m.npz`, 1-minute USDT-perp klines 2023-01-01 to 2026-08-31 with `volume` and a `taker_buy` column (always `<= volume`; presumably aggressive-buy volume, not verified, in which case signed volume `2·taker_buy − volume` is available at 1-minute resolution; 1,928,160 rows, minute spacing exactly 60,000 ms throughout — no calendar gaps in the BTC file; the ETH file was not checked); (b) `*_bookdepth.npz`, six columns named `bid1, ask1, bid2, ask2, bid1_qty, ask1_qty` at a median cadence of 30 s, 3,768,503 rows for BTC over 1,336 days with 3 flagged missing days (I did not establish what these columns exactly represent; no producing script or README was found); (c) `*_bookticker_2023-06-15.npz` and `*_2023-12-01.npz`, per-second series including an `ofi` column for two single days (23.6M quote events on the BTC 2023-06-15 day; construction of `ofi` not checked). Also `crypto_lowcap\*_1m.npz` with `taker_buy`. I did **not** find tick-level signed trades, but I only opened array headers and a few summary statistics, not every file. The original reason for not attempting a real-data test ("no data") is therefore wrong; the test remains unattempted, and whether 1-minute signed-volume imbalance and returns satisfy this note's assumptions (mean-zero regime shocks, regime-invariant structural coefficients, simultaneity at that resolution) is untested. Any such test needs the hygiene checks this project requires (calendar continuity, filler or duplicate rows, partial years, single-observation dominance) — only the calendar-continuity check on the BTC 1-minute file was done here. **[REFEREE-2 2026-09-25 (R2-5; recomputed read-only in `p23_exp9`, no data written). (1)** "Continuous ... no calendar gaps" is true of the *timestamps* only; the bars are gap-filled. BTC `perp_1m` has 244 rows with `volume = 0` (245 with trade count `≤ 1`) — by year 2023 / 2024 / 2025 / 2026: 118 / 89 / 37 / 0 (count `≤ 1`: 118 / 89 / 38 / 0) — and ETH has 149 (22 / 89 / 38 / 0). Every one of those 244 and 149 rows is a flat bar with an exactly-zero close-to-close return, i.e. filler under this project's definition; they sit on 6 UTC days per file (BTC: 2023-11-10 with 99 rows, 2024-10-28 with 89, 2023-09-12 with 19, 2025-08-29 with 18, 2025-01-29 with 17), 0.013% of BTC rows. The one extra BTC row with count `≤ 1` has `volume > 0` (a flat bar with a single trade). The ETH `perp_1m` file, said above not to have been checked, has now been: 1,928,160 rows, 60,000 ms spacing throughout, no duplicates, `taker_buy ≤ volume`, no negative volume or `taker_buy`, no NaN in either. **(2)** `bid1/ask1/bid2/ask2` in `bookdepth` are not prices: medians `5.6e7` to `2.8e8`, minima `9` to `5.8e4`, maxima `4.5e8` to `1.2e9` over the two files. The ratio of the median `bid1` to the median `bid1_qty` is about 59,000 (BTC) and 2,260 (ETH), the order of those coins' prices, which is consistent with USD depth notional against a coin size; the columns were not matched to prices row by row, so their semantics remain unestablished. `bookdepth` itself: BTC 3,768,503 rows, 1,336 days, missing calendar days recomputed from the timestamps 2023-02-08, 2023-02-09 and 2024-04-18 (3 days, the same number as the file's `missing_days` array flags; that array is a pickled object array which I did not unpickle, so only the count was compared); ETH 3,771,384 rows, 1,337 days, missing 2023-02-08 and 2023-02-09; median cadence 30 s, no duplicate timestamps. **(3)** `crypto_lowcap` holds seven symbols in total (1000PEPE, ARB, BTC, ETH, LINK, NEAR, XMR), i.e. five beyond BTC and ETH, not "seven more"; each has 1,051,200 rows (2024-08-01 to 2026-07-31, about two years) and only the arrays `open_ms`, `close`, `volume`, `taker_buy`; zero-volume rows: 126 to 128 for six symbols and 412 for XMR. **(4)** In the ETH 2023-06-15 `bookticker` file the `ofi` series has 86,387 seconds against 86,388 in the quote series (one quote second has no `ofi` entry); the other three `bookticker` files have equal lengths. Still unchecked: partial-year and single-observation dominance (no real-data result exists to be dominated), the definition of `taker_buy`, the semantics of `ofi`.]** |

Code: `research/problem23_nonlinear_price_orderflow_identification/` (`p23_common.py`,
`p23_exp1_symbolic_check.py`, `p23_exp2_montecarlo_verification.py`,
`p23_exp3_curvature_recovery_two_regimes.py`, and the 2026-09-25 re-check scripts
`p23_exp4_referee_recheck_symbolic.py`, `p23_exp5_referee_recheck_montecarlo.py`,
`p23_exp6_mean_channel_population.py`, `p23_exp7_lemma1_scope_check.py`; **[REFEREE-2 2026-09-25]** and, added in the second
referee round, `p23_exp8_referee2_recompute.py` and `p23_exp9_crypto_data_hygiene_check.py`,
whose numbers are quoted in the Second referee pass, Proposition D, Corollary C, the §0 data
row and residue 4). Numbers in §4.1-4.3
are emitted into `results/*.json` by exp1-exp3, **except** the figures flagged in §4.2-4.3
and C11 that come from earlier unsaved runs; numbers in §4.4 come from the exp4-exp7 JSON.

---

## 1. The survey: four anchor papers, citations independently confirmed

Per this project's citation-integrity rule, every arXiv author list below was checked
directly against `export.arxiv.org/api/query` (not the abstract page, not memory),
on 2026-09-24. **[CORRECTED 2026-09-25: the four arXiv author lists and Virolainen's
were re-checked through the same API on 2026-09-25 and match; Rigobon (2003) was
re-checked through Crossref (DOI 10.1162/003465303772815727: sole author Roberto
Rigobon, *Review of Economics and Statistics* 85(4), 777-792, November 2003). I read
the model and design sections of Takahashi and the relevant passages of
Naviglio-Lillo, KPM §4 and Virolainen in the downloaded PDFs, and corrected the
statements below where the text differs. I did not read Rigobon (2003) itself; his
order and rank conditions are cited here only through Takahashi's restatement
(`S >= 2` states, `3S` equations, `2 + 2S` unknowns, rank condition
`σ²_{r,s}σ²_{f,s'} − σ²_{r,s'}σ²_{f,s} ≠ 0`).]**

**[REFEREE-2 2026-09-25 (R2-7).** The second referee could not repeat the citation checks
(its arXiv API call returned an empty body) and read no theorem statement. My own re-check in
this round: Crossref answered (HTTP 200) and again gives Rigobon (2003) as sole author
Roberto Rigobon, *Review of Economics and Statistics* 85(4), 777-792, issued 2003-11. The
arXiv export API answered HTTP 429 and then not at all, so the API check the project rule
names could **not** be repeated; instead I read the `citation_author` metadata of arXiv's own
abstract pages: 2508.06788 Takahashi, Makoto (2025/08/09); 2609.06085 Naviglio, Manuel and
Lillo, Fabrizio (2026/09/05); 2411.10415 Kolesár, Michal and Plagborg-Møller, Mikkel
(2024/11/15); 2608.03486 Virolainen, Savi (2026/08/04). All four match the lists above. That
is arXiv's own record but not the API query. No theorem statement of the closest prior papers
was re-read in this round: the descriptions of KPM Propositions 4 and 5, of Takahashi's
`S = 3` design and of Virolainen's abstract rest on the first fix round's reading, which no
referee has independently re-read.]**

1. **Rigobon, R. (2003), "Identification Through Heteroskedasticity," *Review of
   Economics and Statistics* 85(4):777-792.** The classical result: in a bivariate
   linear simultaneous system with regime-dependent shock variances (≥2 regimes with
   a non-proportional variance ratio), the structural coefficient matrix is exactly
   identified from the regime covariance matrices alone — no instrument needed. Not
   on arXiv (predates/outside arXiv's economics coverage norms at the time); cross-checked
   instead against two independent bibliographic listings (RePEc/EconPapers:
   `tpr:restat:v:85:y:2003:i:4:p:777-792`; a second independent citation-count listing),
   both agreeing on sole authorship and the exact journal/volume/pages. This is the
   engine both papers below build on.

2. **Takahashi, M., "Returns and Order Flow Imbalances: Intraday Dynamics and
   Macroeconomic News Effects," arXiv:2508.06788** (first posted 2025-08-09; the API
   returns version 4). Author confirmed via arXiv API (`Makoto Takahashi`, Hosei
   University; the affiliation was not re-checked). Applies exactly Rigobon's linear
   heteroskedasticity-identification machinery ("SVAR-ITH") to S&P 500 E-mini
   futures returns vs. order-flow imbalance at 1-second frequency. **[CORRECTED
   2026-09-25: the original text said the ≥2 heteroskedasticity regimes were
   "macro-news-vs-quiet intervals". That is wrong. In the paper the states are three
   nested five-minute subintervals inside each 15-minute window, with `(b_r, b_f)`
   held constant within the window and the innovation volatilities varying across the
   three states, so the system is over-identified (`S = 3`: 9 equations, 8 unknowns);
   news versus non-news enters only as a separate comparison of the estimates across
   intervals. The model has the flow innovation with mean zero and its own variance and
   "assumed uncorrelated" with the return innovation — uncorrelated, not independent,
   and nothing about symmetry or Gaussianity. I found one sentence saying the system is
   over-identified and no reported over-identification test in the extracted text.
   Also corrected: the paper is a 2025 posting, not 2026.]** The paper
   never models or discusses nonlinearity of the impact relationship; its own
   stated future work is "multivariate settings that distinguish order types" and
   "cross-market interactions" — not nonlinearity.

3. **Naviglio, M. & Lillo, F., "Explainable Deep Learning for Price-Trade
   Dynamics: From Black-Box Forecasts to Effective Parametric Models,"
   arXiv:2609.06085.** Authors confirmed via arXiv API (`Manuel Naviglio`,
   `Fabrizio Lillo`). Models price impact as genuinely nonlinear/concave
   ("price impact is nonlinear and often concave in traded volume") using neural
   networks, and frames the goal as using "neural networks as tools for structural
   discovery rather than only for prediction", cautioning that the resulting
   contributions "should be understood as model-based explanations rather than causal
   effects." **[CORRECTED 2026-09-25: the original text put "structural discovery,
   not causal inference" in quotation marks; that is not a verbatim quotation. The
   two quoted phrases above are verbatim from the paper's abstract and §5.]**
   Crucially, the return equation is specified to **exclude** the
   contemporaneous signed volume as a direct regressor, and order flow is
   modelled as driven only by *lagged* returns/volumes — i.e. a **triangular
   (recursive)** structure is *assumed*: "in trade time, the innovation in order
   flow is contemporaneously prior to the quote revision." The authors' own
   language treats this as an assumption, not an identified fact, and they
   acknowledge their results are "model-based explanations rather than causal
   effects." **This is exactly where the genuine simultaneity — order flow
   itself responding contemporaneously to the price/return realization, the
   half of the Kyle/Glosten-Milgrom structural picture this project's own
   candidate-7 brief asks about — is defined away rather than identified.**

4. **Kolesár, M. & Plagborg-Møller, M., "Dynamic Causal Effects in a Nonlinear
   World: the Good, the Bad, and the Ugly," arXiv:2411.10415.** Authors confirmed
   via arXiv API (`Michal Kolesár`, `Mikkel Plagborg-Møller`). A general (not
   microstructure-specific) result about dynamic causal effects: "identification
   approaches that exploit heteroskedasticity or non-Gaussianity of latent shocks
   are highly sensitive to departures from linearity," in contrast to VARs/local
   projections onto *observed* shocks or proxies, which "identify weighted
   averages of causal effects regardless of the extent of nonlinearities." This
   is the closest existing statement to this note's own finding — but it is
   pitched at the level of general dynamic (lag-indexed) causal effects, gives no
   explicit closed-form account of *what specifically* survives or is lost, and
   never specializes to the exact bivariate contemporaneous price/order-flow
   system Rigobon-style identification is actually used for in finance.
   **[CORRECTED 2026-09-25 (referee finding F6; I read §4.1-4.3 of the paper myself):
   the description above understates what the paper contains. §4.2 gives a
   nonparametric model (`X = σ(D)R`, `R` symmetric, `(D,X)` independent of the
   nuisance shocks) and **Proposition 4**: the identified set always contains a
   structural function symmetric in `x`, so the sign of mean effects cannot be
   determined without strong functional-form restrictions. **Proposition 5** shows
   the linear IV estimator can return a nonzero effect when the true effect is zero
   (a weight function that can integrate to zero, for example when the policy
   variable's structural function is even and the conditional shock density is
   symmetric). §4.3 then states that the linear model implies a
   testable rank-1 restriction on differences of regime covariance matrices
   (Rigobon-Sack 2004, Wright 2012) and says the authors are "not aware of any
   thorough analysis of the power properties of these tests against nonlinear
   alternatives." That restriction is derived there for the case in which only the
   shock of interest changes variance (their assumption (19)); this note's system lets
   both shocks change variance, where the corresponding restriction is the
   over-identification of the `3S`-equation, `2+2S`-unknown system. So this note's
   gap is narrower than "no related result": what I found no account of is the
   explicit order-by-order behaviour of the bivariate contemporaneous system, and
   Proposition E below is a small, specific answer to the power question KPM leave
   open, for one alternative (quadratic) and one design (Gaussian shocks).]**

**Also checked and ruled out as already closing the gap**: Virolainen, S., "A
fully nonlinear structural vector autoregressive model identified via
independent innovation analysis," arXiv:2608.03486 (author confirmed via arXiv
API: `Savi Virolainen`). This paper *does* identify a genuinely nonlinear,
non-additive contemporaneous structural mapping — but via **mutual independence**
of structural shocks (a strictly stronger requirement than Rigobon/Takahashi's
mere *uncorrelatedness*) combined with an assumed **exponential-family +
logistic** parametric form for how an observed exogenous variable shifts the
shocks' conditional distributions. It is a genuine, different route to nonlinear
identification (closer to non-Gaussian SVAR / ICA-style identification than to
heteroskedasticity-of-variance identification), is pitched at general
macro SVARs (empirical application: oil-price shocks and industrial production),
and does not address what a *purely second-moment, distribution-shape-free*
method (i.e., what applied microstructure researchers actually use, because they
do not want to assume a shock family) can or cannot recover. It does not close
this note's specific question; if anything, its need for a strong parametric
shock-family assumption to buy nonlinear identification is independent
corroboration that the "for free" object (Rigobon/Takahashi's assumption-light
covariance-only route) has real limits — which is exactly what this note goes on
to prove precisely. **[CORRECTED 2026-09-25: two qualifications. (i) The contrast
drawn above between Virolainen's independence and Rigobon/Takahashi's
uncorrelatedness cuts against this note too: Theorem B below also needs independence
(or vanishing mixed third moments), because that is what removes the cross terms
`E[η_r²η_f]`, `E[η_rη_f²]` (§3, F4). (ii) I checked Virolainen's abstract and
introduction for the description above (mutually independent shocks,
exponential-family structure, logistic natural-parameter specification, oil-price
and industrial-production application) and it holds; I did not read the theorems.]**

**Conclusion of the survey [CORRECTED 2026-09-25: read together with the KPM
correction above, "unaddressed" means "no closed-form account of the bivariate
contemporaneous system found in my search", not "no related result exists"]**: this
is a real gap, sitting precisely
in the seam between anchor 2 (linear, simultaneous, heteroskedasticity-identified)
and anchor 3 (nonlinear, but not simultaneous — sidesteps identification via a
timing assumption), with anchor 4 giving a general warning but no specific
account, and anchor 5 (Virolainen) needing a materially different and stronger
identifying assumption. The survey's own scoping concern — "no small first case
obviously carved out" — is addressed by the local/small-shock perturbative
construction below.

---

## 2. Precise setup

Fix a reference operating point `(f0, r0)` with `r0 = φ(f0)`, `f0 = ψ(r0)` (a
fixed point of the noiseless system — economically, a "typical" order-flow/price
level, deliberately **not** required to be `f0=0`, since the literal square-root
law `φ(f) = c·sign(f)·sqrt(|f|)` has infinite slope at exactly `f=0` and is only
`C^∞` away from it; working at a generic `f0 ≠ 0` sidesteps this honestly instead
of silently assuming differentiability where the motivating law itself doesn't
have it — flagged again as a scope boundary in §5).

Write deviations `x = f - f0`, `y = r - r0`, so the structural system becomes,
for regime `s = 1,...,S` and shock scale `h`:

```
y = φ̃(x) + h·η_{r,s}        (price/return equation)
x = ψ̃(y) + h·η_{f,s}        (order-flow equation)
```

with `φ̃(0) = ψ̃(0) = 0`, `φ̃(x) = b·x + p·x² + O(x³)`, `ψ̃(y) = c·y + q·y² + O(y³)`,
`b = φ'(f0)`, `p = φ''(f0)/2`, `c = ψ'(r0)`, `q = ψ''(r0)/2`; `η_{r,s} ⊥ η_{f,s}`
(structural shocks independent across the two equations — the standard
simultaneous-equations assumption), each mean-zero with regime-dependent variance
`(τ²_{r,s}, τ²_{f,s})` and third moment `(μ3_{r,s}, μ3_{f,s})` (zero for symmetric
shock families, e.g. Gaussian).

**What the econometrician is assumed to use** (matching exactly what
Rigobon/Takahashi's method uses, by design, to avoid needing to specify a full
shock-distribution family): only the regime-level covariance matrices
`Σ_s = Cov(x,y | regime s)`, `s=1,...,S` — second moments, nothing else.

**[CORRECTED 2026-09-25 (F2, F4).** Two scope statements the original text left
implicit. (i) The *moment conditions* used here (regime covariance matrices) match
Rigobon/Takahashi, but the *shock assumption* does not: this note assumes
`η_{r,s} ⊥ η_{f,s}` (independent), whereas Takahashi assumes only that the two
innovations are uncorrelated. Independence is used in Theorem B to kill the mixed
third moments; under mere uncorrelatedness Theorem B can fail (§3, §4.4). (ii)
"Covariance matrices only" discards the regime **means**; Proposition D below uses
them and finds curvature there at an earlier order. Everything called "invisible" in
this note is invisible to the covariance-only moment set and under the shock
assumptions stated with the result, not to the data.]**

---

## 3. Results

### Lemma 1 (well-posedness of the reduced form)

*If `φ̃, ψ̃` are globally Lipschitz with constants `L_φ, L_ψ` satisfying
`L_φ·L_ψ < 1`, then for every `(ε_r, ε_f) ∈ ℝ²` the system has a unique solution
`(x,y)`.*

**Proof.** Substituting, `x` solves `x = ψ̃(φ̃(x)+ε_r) + ε_f =: T(x)`. `T` is a
composition of Lipschitz maps, hence Lipschitz with constant `L_φ·L_ψ < 1`, i.e.
a contraction on the complete metric space `(ℝ, |·|)`. Banach's fixed-point
theorem gives existence and uniqueness of `x` (reached by iteration from any
`x0`), and `y = φ̃(x)+ε_r` is then determined. ∎

This is the direct nonlinear generalisation of the classical linear stability
condition `|b·c| < 1` used throughout the ITH literature (recovered exactly when
`φ̃,ψ̃` are linear). *Caveat, stated honestly*: this only covers globally-Lipschitz
`φ̃,ψ̃` — the literal square-root law is Hölder-1/2, not Lipschitz, right at the
origin (infinite slope), so Lemma 1's global form does not by itself certify
well-posedness through `f=0`; away from the origin (where §2's `f0` is chosen)
the law is smooth and locally Lipschitz, which is all the local theorems below
need.

**[CORRECTED 2026-09-25 (F5).** Lemma 1's proof is correct, but the hypothesis
(globally Lipschitz, `L_φ·L_ψ < 1`) is **not satisfied by the exactly quadratic system
that §4 simulates**, and the statement "which is all the local theorems below need" was
too quick. For `(b,c,p,q) = (0.35,-0.2,-1.8,0.9)` the fixed-point equation is a
quartic in `x`; at zero shocks it has two real roots, `x = 0` and `x = 0.7823`, so
global uniqueness fails outright, and over Gaussian draws the quartic has **no real
root** in `0 / 0.29% / 9.1% / 19.9%` of draws at shock scale `0.05 / 0.1 / 0.2 / 0.3`
(`τ²_r=1, τ²_f=1.3`; 60,000 draws each; `p23_exp7`). The moments in Theorems A-B are
therefore moments of the branch continuous with the origin, defined on the event
where it exists, and the term-by-term expectations of the power series need
remainder and uniform-integrability control that this note does not supply. **Labels
from here on:** Theorems A and B and Corollary C are *formal asymptotic expansions,
verified by symbolic re-derivation and Monte Carlo*, not rigorous theorems; the word
"proved" in the original verdict is withdrawn.]**

### Theorem A (local slopes are identified — extends Rigobon to the nonlinear case)

*As `h → 0`, `Σ_s(h) = h²·Σ_s^{(1)}(b,c) + O(h³)`, where `Σ_s^{(1)}(b,c)` is
**exactly** Rigobon's classical linear-ITH reduced-form covariance matrix
evaluated at `(b,c) = (φ'(f0), ψ'(r0))` and the regime's `(τ²_{r,s}, τ²_{f,s})`.
Consequently, given `S ≥ 2` regimes with a non-proportional variance ratio
(Rigobon's classical rank condition), `(b,c)` — the LOCAL slopes of the impact
and flow-response functions at the reference point — are identified from the
leading-order term of the observed regime covariances, regardless of the global
nonlinear shape of `φ, ψ` elsewhere.*

**Proof (perturbation/matched-asymptotics argument).** Expand `x = h·x1 + h²·x2 + ...`,
`y = h·y1 + h²·y2 + ...` and match powers of `h` in the two structural equations.
At order `h¹`: `y1 = b·x1 + η_r`, `x1 = c·y1 + η_f`, giving (with `γ := 1-bc`)

```
x1 = (c·η_r + η_f)/γ ,    y1 = (η_r + b·η_f)/γ
```

— the classical linear reduced form — so `Cov(x1,y1) = (c·τ²_r + b·τ²_f)/γ²`,
`Var(x1)=(c²τ²_r+τ²_f)/γ²`, `Var(y1)=(τ²_r+b²τ²_f)/γ²`, and `Σ_s(h) = h²·(\text{these})
+ O(h³)`. This is exactly Rigobon's formula, so his classical `S≥2`
rank-condition argument applies verbatim to the leading `h²` coefficient. ∎
(Re-derived from scratch via sympy in §4.1 and again, in new notation, in §4.4;
no `p,q` appear at this order — that is the content of Theorem B.)

**[CORRECTED 2026-09-25 (F3, F5).** This is coefficient-level identification from a
formal expansion. At a *single* shock scale the covariance-based `(b,c)` is not the
leading coefficient: under skewed shocks the `h³` term contaminates it at relative
order `h` (`b̂ = 0.293 / 0.231 / 0.136` against `0.35` at `h = 0.015 / 0.03 / 0.05` for
Gamma(k=2) shocks, two regimes, i.e. `-16% / -34% / -61%`), and under Gaussian shocks
at relative order `h²` (`-0.8% / -2.7% / -7.6%`); §4.4.]**

### Theorem B (order-h³ blindness: curvature drops out of the h² and h³ regime-covariance coefficients under third-moment-free shocks) [CORRECTED 2026-09-25; original title: "curvature is invisible under symmetric shocks — the impossibility half"]

*Continuing the expansion to order `h³`: for mean-zero, uncorrelated shocks with
second moments `(τ²_r, τ²_f)` and joint third moments `m30 = E[η_r³]`,
`m21 = E[η_r²η_f]`, `m12 = E[η_rη_f²]`, `m03 = E[η_f³]`, `Cov(x,y)` picks up a term
`h³·C3_s + O(h⁴)` with*

```
γ⁴·C3 = [2p·c³ + q·(1+bc)]·m30 + [p·(1+bc) + 2b³·q]·m03
      + [b c³ p + 2 b² c q + 4 b q + 5 c² p]·m21
      + [2 b c² p + b³ c q + 5 b² q + 4 c p]·m12
```

*(the `m21` and `m12` coefficients are new on 2026-09-25, from the general-moment
sympy derivation in `p23_exp4`; for independent shocks `m21 = m12 = 0` and this is
exactly the original formula `C3_s = ([2p·c³ + q·(1+bc)]·μ3_{r,s} + [p·(1+bc) + 2b³·q]·μ3_{f,s})/γ⁴`
with `m30 = μ3_r`, `m03 = μ3_f`. `Var(x)` and `Var(y)` have analogous `h³`
coefficients, in the exp4 JSON.) `C3` is LINEAR in `(p,q)` and in the four third
moments. Consequently: if all four joint third moments vanish in every regime
`s = 1,...,S` (sufficient: independent shocks each with zero third moment — e.g.
symmetric or Gaussian — or joint sign-symmetry of `(η_r,η_f)`), then the `h²` and `h³`
coefficients of every regime covariance matrix are independent of `(p,q)`: two
structural systems sharing `(b,c)` but with different curvature — e.g. one exactly
linear (`p=q=0`), the other strongly concave (`p<0`) — have regime covariance matrices
that agree through order `h³`, for every finite `S`. At those two orders no number of
additional regimes and no additional variance heterogeneity can change this, because
the coefficient functional is identically zero in `(p,q)`.*

***What this does and does not say [CORRECTED 2026-09-25].*** *It is a statement about
the `h²` and `h³` coefficients and nothing more. It is NOT a statement that the two
systems are observationally equivalent or that curvature is unidentifiable: the regime
means differ at order `h²` (Proposition D) and, for the exactly quadratic system, the
regime covariances differ at order `h⁴` (Proposition E). It also fails at order `h³` for
shocks that are merely uncorrelated and marginally symmetric (§4.4). The original
wording — "observationally equivalent to `O(h⁴)`", "the ENTIRE order at which
curvature could first have appeared", "No number of additional regimes (any finite
`S`) ... can break this" — was true only of the covariance coefficients at orders `h²`
and `h³`, and curvature can appear earlier than `h⁴` in the means.*

**Proof.** Continue the matched-asymptotics expansion of Theorem A to order
`h²` in `(x,y)`: `y2 = b·x2 + p·x1²`, `x2 = c·y2 + q·y1²`, giving `x2,y2` as
explicit **quadratic** functionals of `(η_r,η_f)`. The `h³` coefficient of
`Cov(x,y)` is `E[x1·y2] + E[x2·y1]` (means vanish at this order since
`E[x1]=E[y1]=0`). Because `x1,y1` are linear and `x2,y2` are quadratic in
`(η_r,η_f)`, this expectation is a sum of THIRD moments of `η_r,η_f`. **[CORRECTED
2026-09-25: the original text continued "because `η_r ⊥ η_f` and both are mean-zero,
every *mixed* third moment (`E[η_r^a η_f^b]`, `a,b≥1`) vanishes identically". With
independence and mean zero that is right (`E[η_r²η_f] = E[η_r²]E[η_f] = 0`). This is
the only place independence enters and it is genuinely needed: for uncorrelated,
marginally symmetric but dependent shocks `E[η_r²η_f]` need not vanish (example in
§4.4), and then the `m21`, `m12` terms above survive.]** What is left, for independent
shocks, are the two *pure* third moments `μ3_r = E[η_r³]`, `μ3_f = E[η_f³]` — the
whole mechanism, a standard "only non-Gaussian information survives at odd
perturbative order" fact (the same parity argument that makes 3-point correlation
functions vanish for Gaussian noise), applied here to a specific economically-loaded
object. Carrying out the algebra (by hand, by sympy in §4.1, and again with a
different series construction and general third moments in §4.4) gives the closed form
above, manifestly linear in `(p,q)`, hence identically zero in `(p,q)` when all four
third moments vanish. ∎ (formal, per the Lemma 1 correction)

**Economic reading [CORRECTED 2026-09-25].** The object the market-microstructure
literature cares about — concavity, the square-root shape of price impact, i.e.
`φ''≠0` — drops out of the `h²` and `h³` coefficients of the regime covariance
matrices whenever the shocks' third moments vanish. An estimator whose moment
conditions are the leading-order regime covariances only — the `3S` equations Takahashi
uses to estimate `(b_r,b_f)` and the variances — is therefore silent about curvature:
from those equations it estimates the local slope at the reference point and cannot
tell a linear from a square-root-shaped impact function. That much is derived here
(formally). **Retracted:** the original statement that Rigobon-style SVAR-ITH, as
applied by Takahashi, is "*structurally incapable*, on its own stated assumptions
(covariance-only moment conditions; nothing in that paper assumes or exploits shock
skewness), of ever confirming or refuting whether price impact is linear or
square-root-shaped — a genuine, previously unstated epistemic limit of a real,
currently-used empirical method." It does not follow, because (i) the regime means
move at order `h²` (Proposition D); (ii) for `S ≥ 3` the covariance system is
over-identified (`3S` equations, `2+2S` unknowns — Takahashi's own design has
`S = 3`) and, for the exactly quadratic system, violates its own over-identifying
restriction at order `h⁴` (Proposition E) **[REFEREE-2 2026-09-25: generically over
regime designs and at the designs tested, not for every design, and (i) is fragile to
differential regime drift of the shock means; both narrow this sentence — see the
referee-2 paragraphs under Propositions D and E]** — I found no reported over-identification
test in the extracted text of that paper; (iii) skewed shocks identify curvature at the
coefficient level (Corollary C). Whether any of these routes is practically usable
(signal size against sampling noise, the mean-zero-shock assumption, the local
small-shock regime) is untested, and no real-data test was run.

### Corollary C (coefficient-level: curvature is identified from skewed regimes if the h² and h³ coefficients are observed separately) [CORRECTED 2026-09-25; original title: "curvature IS identified from skewed regimes — the matching positive half"]

*If at least two regimes `s` have skewed shocks (`μ3_{r,s}, μ3_{f,s}` not both
zero; independent shocks, so `m21 = m12 = 0`) such that their coefficient vectors*

```
v_s = ( 2c³·μ3_{r,s} + (1+bc)·μ3_{f,s} ,  (1+bc)·μ3_{r,s} + 2b³·μ3_{f,s} )
```

*are linearly independent across two such regimes, and if the `h²` and `h³`
coefficients of the regime covariances are available **separately** (so that `b,c` and
the variances are pinned down by the `h²` coefficient, Theorem A) and the regime
third moments are known, then `(p,q)` is the unique solution of the 2×2 linear system
`C3_s = v_s · (p,q)ᵀ`, `s=1,2`.*

**Proof.** Immediate from Theorem B's closed form: `C3_s` is linear in `(p,q)`
with coefficient vector `v_s`; two such equations with linearly independent
`v_s` have a unique solution by elementary linear algebra. ∎ This is the direct
third-moment analogue of Rigobon's own classical rank condition (which requires
two regimes with non-proportional *second*-moment ratios to identify `(b,c)`) —
here, two regimes with non-proportional *skewness-weighted* combinations
identify `(p,q)`. Demonstrated numerically (with an honestly-reported precision
limitation) in §4.3.

***What it does not give [CORRECTED 2026-09-25; F3].*** *The original text said
`(p,q)` is identified "given `b,c` already pinned down by Theorem A". That is
identification of expansion coefficients, not identification from a single-scale
dataset. (i) An econometrician observes each regime's covariance matrix at one shock
scale, i.e. `h²Σ₁ + h³C₃ + O(h⁴)` summed, not the two coefficients; the Monte Carlo of
§4.3 separates them by fitting over a grid of eight values of `h`, which real data
cannot supply. (ii) At one scale the `h³` term contaminates `(b,c)` at relative order
`h` under skewed shocks (§4.4: `-16%`, `-34%`, `-61%` at `h = 0.015, 0.03, 0.05`).
(iii) Counting on the truncated single-scale model `Σ₁ + C₃` with known third moments
(unknowns: `b, c, p, q` and two variances per regime; three covariance equations per
regime): `S=2` has 6 equations for 8 unknowns (Jacobian rank 6); `S=3` has 9 for 10
(rank 9); `S=4` has 12 for 12 (rank 12, locally just determined); `S=5` has 15 for 14
(rank 14). So the stated rank condition on `v_s` is not sufficient at a single scale;
roughly `S ≥ 4` regimes with known third moments would be needed for the truncated
model — a heuristic, local, numerical count that ignores the `O(h⁴)` terms of the exact
covariance. (iv) The third moments are assumed known (residue 3).*

**[REFEREE-2 2026-09-25 (R2-3), recomputed in `p23_exp8` part B.** The counts stand but are
local, and the truncated model is poorly conditioned. Jacobian of `Σ₁ + h·C₃` (independent
shocks) with respect to `(b,c,p,q)` and the `2S` variances, equations and parameters
unscaled: rank `6 / 9 / 12 / 14` for `S = 2 / 3 / 4 / 5` in every one of 50 random regime sets,
for `h = 0.03` and `h = 1`, with the third moments either free known numbers or tied to the
variances as for the note's standardised Gamma(k=2) shocks (`μ3 = √2·τ³`: the referee is right
that they are tied there, and tying them leaves the ranks unchanged). Ratio of the smallest
retained to the largest singular value at `h = 0.03`, for `S = 2 / 3 / 4 / 5`: hand-picked
regimes of Proposition E, free third moments `0.159 / 0.0094 / 0.0063 / 0.0061`, tied
`0.178 / 0.0034 / 4.2e−4 / 4.0e−4`; medians over 50 random regime sets, free
`0.063 / 0.0078 / 0.0030 / 0.0039`, tied `0.066 / 0.0024 / 4.0e−4 / 5.0e−4` (smallest value
seen at `S = 4`: `4.1e−5` free, `6.1e−6` tied). So `S = 4` ("locally just determined": 12
equations, 12 unknowns) and `S = 5` are both ill-conditioned; the referee's `3.3e−4` for
`S = 4` comes from a single random draw and lies inside these ranges, and the conditioning is
not special to `S = 4`. The ratios depend on the scaling of equations and parameters and on
the design, so they are descriptive, not a threshold. The "roughly `S ≥ 4`" sentence in (iii)
is therefore a local rank count only: it makes no global-uniqueness claim (not analysed) and
no statement about which parameters are weakly determined (I did not decompose the small
singular directions).]**

### Proposition D (regime means identify curvature at order h² — added 2026-09-25 after referee finding F2)

*Assume `φ̃, ψ̃` do not vary across regimes (this includes the reference point), and
that in every regime the shocks have mean zero. Write `V_{x,s} = (c²τ²_{r,s}+τ²_{f,s})/γ²`
and `V_{y,s} = (τ²_{r,s}+b²τ²_{f,s})/γ²` for the leading-order variances of Theorem A
(so `h²V_{x,s} ≈ Var(x | s)`). Then, formally,*

```
E[x | s] = h² · (c·p·V_{x,s} + q·V_{y,s}) / γ + O(h³)
E[y | s] = h² · (p·V_{x,s} + b·q·V_{y,s}) / γ + O(h³)
```

*(sympy series: `E[x]`, `E[y]` at `h²` as stated; the `h³` mean is `0` for Gaussian shocks,
so the error is `O(h⁴)` there. The mean formulas need only mean-zero shocks; the
uncorrelatedness used in Rigobon's step for `(b,c)` is separate.) Differencing two
regimes removes the unknown reference point, and the map from `(p,q)` to the two mean
differences is `[[cΔV_x, ΔV_y],[ΔV_x, bΔV_y]]/γ` with determinant `−ΔV_xΔV_y/γ`. So, given
`(b,c)` from Theorem A, `(p,q)` are identified from two regimes whenever both leading-order
variances change across them — no skewness and no variation of `h` needed.*

**Status and limits.** Formal derivation, checked symbolically and numerically (§4.4):
end to end at a single scale (`(b,c)` from the regime covariances, then `(p,q)` from
the mean differences), the deterministic quadrature value at `h = 0.03` is
`(p̂,q̂) = (−1.805, 0.896)` for true `(−1.8, 0.9)`, with relative error `≈ −3.0h²` and
`−5.2h²` (`O(h²)`). The **assumptions are much stronger than the covariance-only
method's**: shocks mean-zero in every regime (no regime-dependent drift — in
microstructure data, regimes such as announcement windows plausibly do have directional
drift, which would contaminate the means and which the covariance method tolerates),
regime-invariant structural functions, and a small-shock regime in which the local
quadratic jet is adequate. Proposition D has not been tested on real data.

**[REFEREE-2 2026-09-25 (R2-1), recomputed in `p23_exp8` part A.** The mean-zero requirement
is stated above only qualitatively; quantitatively the pipeline is extremely sensitive to it.
A drift of the shock mean enters `(E x, E y)` at order `h`, curvature enters at order `h²`, so
a drift is amplified by `1/h` relative to the curvature signal. To first order in `m/h`, for a
*differential* drift (regime 2 minus regime 1) `m_f` of `η_f` and `m_r` of `η_r` (in shock
units, i.e. the mean shift added to `η`; the mean shift in the data itself is `h·m`):

```
q̂ − q ≈ m_f / (h·ΔV_y),        p̂ − p ≈ m_r / (h·ΔV_x)
```

(Derivation: the drift adds `h·m·(c,1)/γ` (for `η_r`) or `h·m·(1,b)/γ` (for `η_f`) to
`(E x, E y)`, and the inverse of the mean-difference map `[[cΔV_x, ΔV_y],[ΔV_x, bΔV_y]]/γ`
sends `(c,1)` to `(1/ΔV_x, 0)` and `(1,b)` to `(0, 1/ΔV_y)`; for the note's two regimes
`ΔV_x = −0.5695`, `ΔV_y = +0.9732`.) A drift common to both regimes cancels in the difference.
Quadrature values at `h = 0.03` (zero drift: `(p̂,q̂) = (−1.805, 0.896)`): an `η_f` drift in
regime 2 of `0.01 / 0.05 / 0.2` gives `q̂ = 1.235 / 2.587 / 7.604` (first-order prediction
`1.243 / 2.613 / 7.75`), with `p̂` moving little (`−1.806 / −1.805 / −1.702`; the first-order
formula says `0`, the `0.2` gap is second order); an `η_r` drift of `0.05 / 0.2` gives
`p̂ = −4.758 / −13.525` (prediction `−4.727 / −13.507`); an `η_f` drift of `0.05` in *both*
regimes leaves `(−1.805, 0.896)` unchanged, in regime 1 only it gives `q̂ = −0.796`; at
`h = 0.01` an `η_f` drift of `0.05` gives `q̂ = 6.03`. In relative terms a differential `η_f`
drift of `0.0026` in shock units, which is `0.34%` of regime 2's `η_f` standard deviation
(`0.775`), already moves `q̂` by about `10%` at `h = 0.03` (numerically `q̂ = 0.985` against
`0.896`), and the tolerable drift shrinks in proportion to `h`. By contrast the covariance-based
`(b̂,ĉ)` barely move (`b̂` goes from `0.3405` to `0.3428` at the largest drift): regimes that
plausibly carry directional drift in real data, such as announcement windows, contaminate the
mean channel far more than the covariance-only method. So "identified" here means identified
under exactly mean-zero shocks; the proposition, which is conditional, is unchanged. This
analysis is first-order, for independent Gaussian shocks at one reference point; I did not
test other shock families or a drift that also changes the variances.]**

### Proposition E (order-h⁴ covariance signature — computed, NOT proved; added 2026-09-25 after referee finding F1)

*For independent Gaussian shocks and the exactly quadratic system (`r3 = t3 = 0`), the
`h⁴` coefficients of `(Var x, Cov(x,y), Var y)` are quadratic forms in `(p,q)` (closed
forms in `results/p23_exp4_referee_recheck_symbolic.json`; at `(b,c)=(0.35,−0.2)`,
`(τ²_r,τ²_f)=(1,1.3)`, `(p,q)=(−1.8,0.9)` the curved-minus-linear gaps are
`Cov: −11.6685`, `Var x: +1.3753`, `Var y: +0.7550`). Cubic Taylor coefficients
`(r3,t3)` enter the `h⁴` coefficient linearly; quartic ones do not enter at `h⁴`. Asking
whether the `S`-regime `h⁴` signature can be reproduced by re-parametrising the
**linear** model (`b`, `c` and every regime variance — `3S` equations, `2+2S`
unknowns) gives, in relative least-squares residual (hand-picked regime sets
`(τ²_r,τ²_f)` = `(1,1.3),(2.2,0.6),(0.5,2.0),(1.7,1.7),(0.8,0.9)` taken in that order,
and 300 random regime sets per `S` drawn from `U(0.4,3)`):*

| `S` | equations / unknowns (linear model) | residual, hand-picked regimes | residual, random regimes: median (min – max) | residual with cubic `(r3,t3)` free: hand-picked / random median (max) |
|---|---|---|---|---|
| 2 | 6 / 6 | 8e−16 | 9e−16 (2e−16 – 1e−13) | 2e−15 / 1e−15 (6e−14) |
| 3 | 9 / 8 | 2.1% | 8.4% (0.03% – 41%) | 6e−15 / 2e−15 (5e−14) |
| 4 | 12 / 10 | 11% | 15.8% (0.4% – 43%) | 1e−14 / 3e−15 (2e−13) |
| 5 | 15 / 12 | 15% | 17% (2.5% – 46%) | 1.2% / 1.3% (12%) |

*Reading (a computed result, not a theorem): with two regimes the linear model always
absorbs the `h⁴` curvature signature — two regimes cannot see curvature at `h⁴` either.
With `S ≥ 3` regimes, for the **exactly quadratic** system, it cannot be absorbed, so an
over-identification test has non-zero power at order `h⁴` against this alternative; the
signal is about `50h²` of the covariance (about `13%` of the leading term at `h = 0.05`,
consistent with Check C below). But if the cubic Taylor coefficients are treated as free
nuisance parameters, `S = 3` and `S = 4` absorb it completely (dimension count: 9 ≤ 10 and
12 ≤ 12), and only `S = 5` leaves a small residual (median 1.3%). Whether higher-order
Taylor coefficients absorb the signal at higher orders or for larger `S`, and the
power of an actual statistical test, were not analysed. So "curvature is invisible at any
finite `S`" is neither proved nor disproved for general smooth `φ,ψ`; for the exactly
quadratic system it is false for `S ≥ 3`.* The residuals are relative to the leading
term (each equation scaled by the regime's mean variance) and depend on the regime
set (see the ranges), which is why the referee's 6.9% (`S=3`) and 12.6% (`S=4`) and my
2.1% and 11% are all consistent.

**[REFEREE-2 2026-09-25 (R2-2).** Two qualifications to the Reading above. Both narrow it,
neither changes the table; I re-read my stored `p23_exp4` JSON and re-ran nothing.
(1) *"Cannot be absorbed" is generic, not universal.* The residual column is the fraction of
the `h⁴` signature that no re-parametrisation of the linear model can absorb at a given regime
design. Over the 300 random regime sets of the table it ranges from `0.027%` to `41%` at
`S = 3` (median `8.4%`), from `0.38%` to `43%` at `S = 4` and from `2.5%` to `46%` at `S = 5`.
At the low end an over-identification test against this alternative has almost no power, so
"for the exactly quadratic system it cannot be absorbed once `S ≥ 3`" should read "it is
generically not absorbed, and is not absorbed at the designs tested, but for some regime
designs nearly all of it is". The same narrowing applies to the corresponding sentence in the
first-round summary bullet at the top of this note and to item (ii) of the economic reading in
§3. (The referee's own 200-set draws, for example minima of `8e−5` at `S = 3` and `3e−3` at
`S = 4`, were not recomputed by me; they are consistent in kind with the stored draw.)
(2) *Which parts are rank statements.* The absorption test projects the `h⁴` coefficient
vector on the column span of the Jacobian of the leading (`h²`) linear model, so it is
linearised in `h²` and is not an exact test of the `h`-dependent covariance. At the hand-picked
design: at `S = 2` the Jacobian is `6 × 6` of rank 6 (full row rank), so absorption at `S = 2`
is a first-order *rank fact*, Rigobon's rank condition — it holds for any `(p,q)` and any
signature and fails only at degenerate designs (for example proportional variance ratios; I
did not map the whole singular set); the random-design residuals at `S = 2` are at most about
`1e−13`. For the exactly quadratic system at `S = 3, 4, 5` the Jacobian has rank `8, 10, 12`
against `9, 12, 15` equations, i.e. 1, 2 and 3 testable restrictions, and whether the signature
lies in the column span is the design-dependent residual above, not a rank fact. With the cubic
coefficients free, `S = 3` (9 equations, 10 columns, rank 9) and `S = 4` (12 equations, 12
columns, rank 12) have full row rank, so absorption there is a rank statement that holds for
any `(p,q)` at these designs (random-design residuals at most `5e−14` and `2.5e−13`); `S = 5`
(15 equations, 14 columns, rank 14) keeps one testable restriction and a design-dependent
residual (median `1.3%`, maximum `12%`).]**

---

## 4. Verification: three self-run rounds (2026-09-24) and fresh-code re-checks (2026-09-25) [CORRECTED 2026-09-25; original title: "Adversarial verification (three independent rounds; two required, one bonus)"]

The three rounds below were run by the author of the note and were not independent
of it; they are kept as written except where marked. The independent referee round
and my fresh-code re-checks are §4.4.

### 4.1 Round 1 — symbolic (sympy) re-derivation [CORRECTED 2026-09-25; original title: "independent symbolic (sympy) re-derivation"]

`research/.../p23_exp1_symbolic_check.py` re-derives `x1,y1,x2,y2` from scratch
using sympy's own linear solver (`linsolve`) applied to the order-matching
equations — **not** a numeric evaluation of the hand-derived closed forms — then
computes the required third-moment expectations via an explicit moment table
(`E[η^0]=1, E[η^1]=0, E[η^2]=τ², E[η^3]=μ3`, independence across `η_r,η_f`), and
finally checks `sympy.simplify(derived − claimed) == 0` **exactly** (symbolic
zero, not "numerically small"). Result (`results/p23_exp1_symbolic_check.json`):

- `Var(x1), Var(y1), Cov(x1,y1)` match Rigobon's classical formula exactly.
- The `h³` coefficient of `Cov(x,y)`: symbolic difference from the claimed
  closed form simplifies to **`0`**.
- The `h³` coefficient of `Var(x)`: symbolic difference simplifies to **`0`**.
- Setting `μ3_r = μ3_f = 0` in the from-scratch-derived (not the claimed)
  formula: both the `Cov(x,y)` and `Var(x)` cubic coefficients simplify to
  **`0`** identically, for symbolic (unconstrained) `p,q` — i.e. sympy
  independently confirms the curvature-blindness mechanism, not just the
  formula's algebra.

**`ALL SYMBOLIC CHECKS PASSED`** (script's own exit code / printed verdict).

**[CORRECTED 2026-09-25 (F4, F7).** This round verifies the algebra of the `h³`
coefficients *given independent shocks*, and nothing broader. Its `expectation()`
routine factorises every moment as `E[η_r^a]·E[η_f^b]` and its table stops at third
order, so independence is built into the check by construction and the round cannot
detect that mixed third moments matter for merely uncorrelated shocks (§3, §4.4). The
sentence "sympy independently confirms the curvature-blindness mechanism" should read
"sympy confirms the algebra of the mechanism under independence". The round also does
not touch the broader claims (any finite `S`, means, single-scale identification).]**

### 4.2 Round 2 — Monte Carlo of the EXACT nonlinear system

`research/.../p23_exp2_montecarlo_verification.py` never evaluates the
perturbative `x1,y1,x2,y2` expressions. It solves the **exact** system
`y=φ̃(x)+h·η_r`, `x=ψ̃(y)+h·η_f` (with `φ̃,ψ̃` exactly quadratic:
`b=0.35,p=-1.8` and `c=-0.20,q=0.9` for the "curved" system, `p=q=0` for the
"linear" comparison system) by Newton's method on the resulting quartic
fixed-point equation, for `n=3,000,000` Monte Carlo draws per `(h,\text{regime})`
combination, across a grid `h ∈ {0.05,...,0.006}`.

**Self-caught and fixed error #1**: a first attempt used plain (undamped)
Picard fixed-point iteration, which overflowed/diverged for a non-negligible
fraction of large-`h`, heavy-tailed (skewed-shock) draws — a quadratic map is
not a global contraction even when the true root is locally stable. Replaced
with Newton's method started from the Rigobon-order linear solution (already
correct to `O(h)`, so Newton's quadratic local convergence is robust); residual
non-convergence is now `≤0.02%` of draws at the largest `h` tested and `0%` by
`h=0.022`, explicitly tracked and excluded (`excluded_fraction` field in the
results JSON, never silently dropped).

**Self-caught and fixed error #2**: the first coefficient-extraction attempt
directly least-squares-fit the raw `Cov(x,y)` values across `h²,h³,h⁴,h⁵` —
this gave the leading (Rigobon) coefficient to within 11% but the curvature
coefficient to within only **88%** (badly wrong), traced to the huge dynamic
range of `h^k` terms over the grid making the fit ill-conditioned. Fixed by
normalising first (`g(h) := Cov(x,y)/h²`, then fitting `g(h)` as a low-order
polynomial *in* `h` — a Richardson-extrapolation-style transform) — after the
fix, the leading coefficient matches to **0.65%** and the curvature coefficient
is bracketed by a cubic-vs-quadratic-in-`h` fit cross-check (`-1.447` and
`-1.730`) around the theoretical value `-1.619`, sitting *between* the two
independent extrapolation orders — the classic signature of genuine convergence
rather than a real discrepancy.

**[CORRECTED 2026-09-25 (C11, C12).** The narrative of the two self-caught errors
comes from earlier runs whose outputs were not saved: the Picard overflow, the
"11%" and the "88%" figures cannot be reproduced from `results/`; only the final
Newton solver and the normalised fit are backed by the stored JSON. The exclusion
statement is more precisely: in the stored skewed-shock run the non-converged
fractions are `1.8e-4, 2.1e-5, 1.7e-6` at `h = 0.05, 0.04, 0.032` and `0` for every
grid point from `h = 0.025` down (the original "0% by `h=0.022`" is true but there is
no grid point between `0.025` and `0.02`); the Gaussian runs of Check C excluded no
draws. Excluded draws are tail draws, so a small selection effect at `h = 0.05` was not
quantified.]**

**Check A (leading term)**: fitted `A = 0.2213` vs. Rigobon-predicted `0.2227`
— **0.65% relative error**.

**Check B (curvature term, skewed shocks)**: fitted `B = -1.447` (cubic-in-`h`
fit) vs. `-1.730` (quadratic-in-`h` cross-check) vs. theoretical `-1.619` —
bracketed, ~11% and ~7% off the two extrapolation orders respectively; both
land within a ~20% band of the prediction, honestly reported as "confirmed but
not to high numerical precision" rather than rounded up to an exact match.

**Check C (symmetric shocks; the original text called it "the central impossibility
claim — the strongest and most important numerical result", see the correction below)**: paired (common-random-number) comparison
of the curved (`p=-1.8,q=0.9`) vs. linear (`p=q=0`) systems under **Gaussian**
(symmetric) shocks, at the same 8 values of `h` from `0.05` down to `0.006`.
`(Cov_curved − Cov_linear)/h⁴` is **`-11.97, -11.78, -11.67, -11.58, -11.51,
-11.41, -11.23, -10.90`** across the grid — i.e. essentially constant (within
~9% across a factor-of-8 range in `h`) — exactly the signature of a genuine
`O(h⁴)` scaling law, confirming that under symmetric shocks the difference
between two curvature values is invisible at the `O(h³)` order the theorem
identifies as the earliest curvature could appear, and only shows up at the
next order down. By contrast, `(Cov_curved−Cov_linear)/h³` visibly trends
(`-0.60` at `h=0.05` down to `-0.065` at `h=0.006`, an order-of-magnitude
drift) — i.e. it is manifestly **not** the right scaling, ruling out the
naive alternative "curvature actually does show up at `O(h³)` even under
symmetric shocks, my formula is just wrong about the coefficient" — the data
itself distinguishes the two hypotheses and picks the one this note claims.

**[CORRECTED 2026-09-25 (F1, F7, C12).** (a) The `h⁴` coefficient is now derived in
closed form for Gaussian shocks, `-11.6685` for this system (Proposition E; the
referee independently obtained `-11.67`), so residue item 6's "was not derived in
closed form" is withdrawn. (b) The note read the drift of `diff/h⁴` from `-11.97` to
`-10.90` as "within ~9%" of a constant. The fresh Monte Carlo of §4.4 shows the
coefficient is `-11.6685 + O(h²)` and that the sampling error of this paired
estimator grows like `1/h` (about `±0.36` at `h = 0.006` with 12M draws, so about
`±0.7` at this check's 3M draws). All eight `h` values here used one seed, i.e. the
same shock draws, so the errors are common to all `h` and change smoothly with `h`;
that is a sufficient explanation for the smooth drift. It is consistent with, not
proof of, that explanation; I did not rerun this check's exact seed. (c) The
"invisible at the `O(h³)` order" sentence is right about the `h³` coefficient (zero) and
says nothing about `h⁴`, where the gap is not small: about `13%` of the leading term at
`h = 0.05`. (d) "Central impossibility claim" is withdrawn as a description of this
check; it confirms the order-`h³` blindness statement of the corrected Theorem B. (e) **[REFEREE-2
2026-09-25 (R2-4)]** Block (c) narrows but does not withdraw two phrases of the Check C text
above, so I withdraw them here: `h³` "the earliest curvature could appear" and the gap
"only shows up at the next order down". Curvature enters the regime **means** already at
order `h²` (Proposition D); the phrases are true only of the regime covariances, and there
only under the shock assumptions of Theorem B.]**

### 4.3 Round 3 (bonus, not required) — positive-identification numerical demo, reported with honest imprecision

`research/.../p23_exp3_curvature_recovery_two_regimes.py` solves Corollary C's
2×2 linear system using two skewed regimes' Monte-Carlo-estimated `B_s`
coefficients (same extraction method as §4.2). Recovered `(p̂,q̂) = (-1.175,
0.572)` against true `(p,q)=(-1.8,0.9)` — **correct sign and correct order of
magnitude, but only ~35% quantitative precision** at this compute budget
(`n=3×10⁶` per point, condition number of the 2×2 system ≈3.0).

**Honestly recorded, not hidden**: a second attempt with a more-contrasted,
better-conditioned regime pair and 2× the Monte Carlo draws gave a *worse*
result (~52% error), which on inspection is a genuine **bias**, not noise —
larger regime shock variances push the effective local shock scale `h·√τ`
higher at the *same* `h`-grid, feeding more `O(h⁴)+` contamination into the
per-regime cubic-in-`h` extrapolation (a bias more draws cannot fix, since more
draws only reduce variance). The milder regime pair (kept as the reported
result) is honestly the better-behaved of the two attempts, not a
cherry-pick to hit a target number — both attempts and the diagnosis are left
in the code and in this note.

**[CORRECTED 2026-09-25 (F3, F7, C11).** (a) The `~52%` figure and the "second
attempt" are recorded only in a code comment in `p23_exp3`; no output was saved and I
did not reproduce it, so it is unverified. Likewise "both attempts ... are left in the
code" holds only for the comment, not for the second attempt's code or results. (b) The
recovery works by fitting `Cov(x,y)/h²` as a cubic in `h` over eight values of `h` for
each regime — variation of the shock scale that real data does not provide (Corollary C
correction) — so the `35%` error is an error of coefficient extraction, not of
identification from a single-scale dataset. (c) Under skewed shocks at a single scale the
covariance-based `(b,c)` is itself biased at `O(h)` (§4.4), which this round did not
test because it takes `b,c` from theory.]**

**This round is presented as a genuine but partial confirmation**: it
demonstrates the *qualitative* content of Corollary C (a real, solvable linear
system recovers curvature with correct sign/magnitude from skewed-regime
covariances) without claiming the tight quantitative precision that rounds 1-2
achieved for the sharper, more central claims (Theorem A's leading term,
Theorem B's `O(h⁴)` blindness signature). Tightening it further (finer `h`-grids
scaled to each regime's own variance, larger `N`, or a variance-reduction
scheme) is flagged as a natural but unattempted extension in §5, not forced to
a clean number here.

**[REFEREE-2 2026-09-25 (R2-4).** "Theorem B's `O(h⁴)` blindness signature" above is stale
wording. Theorem B is now an order-`h³` statement (curvature drops out of the `h²` and `h³`
regime-covariance coefficients under third-moment-free shocks). The `O(h⁴)` covariance gap
that Check C measures belongs to Proposition E, where curvature is visible, not blind; the
phrase should read "the order-`h³` drop-out of Theorem B (Check C)". The original words are
left in place above and quoted in §7, R2-4.]**

### 4.4 Fresh-code re-checks of the referee's findings (2026-09-25)

Scripts `p23_exp4_referee_recheck_symbolic.py`, `p23_exp5_referee_recheck_montecarlo.py`,
`p23_exp6_mean_channel_population.py`, `p23_exp7_lemma1_scope_check.py`; outputs in
`results/` under the same names. Written from scratch in new notation (`e` for `h`,
`u,v` for `η_r,η_f`); the series is built order by order with truncated-series
arithmetic (round 1 used `linsolve`); the solver is my own 2-D Newton iteration (the
note's reduces to a 1-D quartic); seed streams are `SeedSequence(20260925)` and
`(20260926)` (the note used seeds 1, 2, 7); population moments come from
deterministic 2-D Gauss-Hermite quadrature (90 nodes per axis; dropped weight at most
`1e-5` at `h=0.06`, `2.2e-7` at `0.05`, `1.3e-9` at `0.04`, smaller below). A first,
fully symbolic order-4 script exhausted RAM and was killed; nothing was taken from it,
and it was replaced by two cheaper stages (`b,c` symbolic to `e³`; `b,c` exact
rationals to `e⁴`).

**Symbolic checks (exp4).** The series solves both structural equations through `e³`
(symbolic `b,c`) and `e⁴` (rational `b,c`) — residuals exactly zero. `E[x]`, `E[y]` at
`e²` equal `(c·p·V_x + q·V_y)/γ` and `(p·V_x + b·q·V_y)/γ` (difference `0`; also `0`
against the referee's formula); the `e³` mean is `0` for Gaussian shocks. The `e³`
coefficient of `Cov(x,y)` with general joint third moments equals the note's formula
when `m21 = m12 = 0` (difference `0`) and contains the extra `m21`, `m12` terms of
Theorem B otherwise. The Gaussian `e⁴` coefficients are quadratic forms in `(p,q)` plus
terms linear in `(r3,t3)`; `r4, t4` drop out; setting `p=q=r3=t3=0` gives `0`. The
absorption and rank tables are in Proposition E and Corollary C.

**(a) The Gaussian `h⁴` gap (Check C redone; exp5 part 1).** Common random numbers,
12M draws per `h` in 24 batches of 500,000, a fresh seed per `h`, standard error from
the batch spread; 1 of 12M draws non-converged at `h=0.05`, none elsewhere. Closed
form from exp4: `-11.6685`.

| `h` | 0.05 | 0.03 | 0.02 | 0.012 | 0.006 |
|---|---|---|---|---|---|
| `Cov` gap `/h⁴` (Monte Carlo ± s.e.) | `-12.045 ± 0.033` | `-11.823 ± 0.066` | `-11.705 ± 0.081` | `-11.724 ± 0.177` | `-11.936 ± 0.360` |
| `-11.6685 − 150h²` (`150` fitted to the `h=0.05` point) | `-12.044` | `-11.804` | `-11.729` | `-11.690` | `-11.674` |

The four points not used for the fit lie within `0.3, 0.3, 0.2, 0.7` standard errors of
the last row. `Var x` and `Var y` gaps show the same pattern against their closed forms
`1.375` and `0.755`.

**(b) Regime-mean channel, end to end (Proposition D; exp6 quadrature, exp5/exp6 Monte
Carlo).** Regimes `(τ²_r,τ²_f) = (1,1.3)` and `(2.2,0.6)`, true `(b,c,p,q) =
(0.35,−0.2,−1.8,0.9)`. Pipeline: `(b,c)` by exactly identified Rigobon least squares on the two
regime covariance matrices (exp5 recorded a unique root with `|bc|<1` in every case; exp6 did not record it), then `(p,q)` from the
regime difference of the sample means. Deterministic population values:

| `h` | 0.06 | 0.05 | 0.03 | 0.02 | 0.01 | 0.005 |
|---|---|---|---|---|---|---|
| `b̂` | 0.312 | 0.324 | 0.340 | 0.346 | 0.349 | 0.350 |
| `p̂` | −1.8226 | −1.8143 | −1.8050 | −1.8022 | −1.8006 | −1.8001 |
| `q̂` | 0.8879 | 0.8905 | 0.8960 | 0.8982 | 0.8995 | 0.8999 |

The relative errors of `p̂` and `q̂` are `≈ −3.0h²` and `−5.2h²` for `h ≤ 0.02`, i.e.
`O(h²)`. Monte Carlo, one run (exp5; 8M draws per regime, `h = 0.03`): `(b̂,ĉ,p̂,q̂) =
(0.3411, −0.1989, −1.802, 0.863)` with batch standard errors `(0.0004, 0.0003, 0.036,
0.014)`; the `q̂` is 2.4 standard errors below its population value, and the regime-1 mean of `y`
in that run sits 2.7 standard errors above its exact value. Six further independent
replications (exp6; 4M draws per regime each; different seeds): mean `(0.3406, −0.1986,
−1.776±0.024, 0.891±0.013)`, consistent with the population values (1.2 and 0.4 standard
errors); per-replication standard deviation `0.058` for `p̂` and `0.032` for `q̂`. I read the
first run's `q̂` as sampling noise, but ran only these two seed sets. The referee's `(−1.64,
0.88)` at `h = 0.03` was not reproduced.

**(c) Single-scale Rigobon `(b,c)` under skewed and Gaussian shocks (exp5 part 3).** Same
two regimes, 4M draws per regime, the same least-squares step:

| shock family | `h = 0.015` | `h = 0.03` | `h = 0.05` |
|---|---|---|---|
| Gaussian `b̂` (true `0.35`) | 0.3471 | 0.3407 | 0.3235 |
| Gaussian `ĉ` (true `−0.2`) | −0.1994 | −0.1988 | −0.1975 |
| Gamma(k=2), standardised `b̂` | 0.2933 | 0.2307 | 0.1360 |
| Gamma(k=2), standardised `ĉ` | −0.1647 | −0.1286 | −0.0752 |

The bias is `O(h²)` under Gaussian shocks and `O(h)` under skewed shocks (relative
bias in `b̂`: `−16%, −34%, −61%`). Consistent with this, the note's own single-regime skewed run has
`Cov(x,y)` at `h = 0.05` equal to only `0.42` of its leading term `A·h²` (`0.56, 0.67, 0.76,
0.82, 0.87, 0.92, 0.95` at the next seven values of `h`; computed from
`results/p23_exp2_montecarlo_verification.json`).

**(d) Uncorrelated, marginally symmetric, dependent shocks (exp5 part 4).**
`u = √(3τ²_r)·t`, `v = √(12τ²_f)·(|t| − ½)`, `t ~ U(−1,1)`, `(τ²_r,τ²_f) = (1,1.3)`: `Var u = τ²_r`,
`Var v = τ²_f`, `Cov(u,v) = 0`, both marginals symmetric, not independent; `E[u²v] = τ²_r·√(12τ²_f)/4 =
0.9874` and all other third moments are `0` (realised values at most `1.5e-3` in absolute
value, `E[uv] ≈ 2e-4`). Common random numbers, 8M draws per `h`:

| `h` | 0.02 | 0.01 | 0.005 |
|---|---|---|---|
| `Cov` gap `/h³` (± s.e.) | `0.4582 ± 0.0012` | `0.5599 ± 0.0014` | `0.6040 ± 0.0012` |

The general `h³` formula with the realised `E[u²v]` predicts `0.6485` as `h → 0`; linear
extrapolation in `h` of the last two points gives `0.648`, of the first two `0.662`. The
original formula (no `m21` term) predicts `0`.

**What these re-checks do not establish.** The general-jet case at orders above `h⁴`;
the `h⁴` coefficient for non-Gaussian shocks; the power or size of an actual
over-identification test; Proposition D for non-Gaussian, dependent or regime-drifting
shocks; the single-scale behaviour of Corollary C beyond the equation count and the
`(b,c)` bias above; anything global (away from one reference point); anything on real
data.

---

## 5. Residue — honestly still open / not attempted

1. **Local, not global, identification.** Theorem B/Corollary C characterize
   only the local 2-jet `(φ'(f0),φ''(f0))` of the impact function at ONE
   reference operating point `f0`. Whether combining many such local
   expansions at *different* reference flow levels (e.g. varying `f0` across
   quiet/active sub-regimes) lets an econometrician trace out enough of the
   *global* shape to test the exact square-root exponent (`1/2`) against, say,
   a different power law, is a natural and plausible-sounding extension **not
   attempted or proved here** — it would need a separate argument for how
   local curvature estimates at different `f0` combine/extrapolate, which this
   note does not supply.
2. **The kink at `f=0`.** The literal square-root law is not differentiable at
   zero order flow; this note's local theorems apply away from that point by
   construction (§2), and identification of the kink itself (its existence,
   its exact location, whether `f0=0` is special) is untouched.
3. **Where the third moments `μ3_{r,s}` come from in practice.** Corollary C's
   recovery formula treats the regime shock skewnesses as known; in an actual
   application these would themselves need to be estimated from data (e.g.
   from reduced-form residuals) or identified by a genuine skewness/
   non-Gaussianity-based argument analogous to Rigobon's own variance-based
   one — not derived or checked here, flagged as a real practical gap between
   the theorem and a deployable estimator. **[CORRECTED 2026-09-25: the same
   applies to the mixed third moments `m21`, `m12`, which Theorem B sets to zero
   through independence, and, for Proposition D, to the assumption that shocks have
   mean zero in every regime.]**
4. **Real-data test: not attempted, and the original stated reason was wrong
   [CORRECTED 2026-09-25 — see §0 and §7 C10].** The original item said that no signed
   trade/volume or LOB depth existed anywhere in the environment and that this
   note's verification was therefore "entirely synthetic". The verification is still
   entirely synthetic, but not because the data is absent:
   `D:\market-dynamics-research\data\crypto_bookdepth\` (untracked in git, files dated
   2026-09-07) holds BTCUSDT and ETHUSDT 1-minute perp klines with a `taker_buy`
   column (2023-01-01 to 2026-08-31, continuous in the BTC file), ~30-second depth
   snapshots, and per-second best-quote series for two single days; `crypto_lowcap\`
   has 1-minute `taker_buy` for seven more symbols. No test of Proposition D,
   Corollary C or Proposition E on them was attempted. A test would need:
   (a) regimes with distinct variances, with mean-zero shocks and regime-invariant
   structural coefficients defended at 1-minute resolution; (b) this project's
   real-data hygiene checks — calendar continuity (done only for the BTC 1-minute
   file), filler or duplicate rows, partial years driving a headline,
   single-observation dominance; (c) evidence that 1-minute crypto returns sit in the
   small-shock regime in which a local quadratic jet is adequate. Whether real regime
   skewness or regime-mean shifts are large relative to sampling noise remains an open
   empirical question. **[REFEREE-2 2026-09-25 (R2-5): two statements in this item are
   corrected by the read-only inventory `p23_exp9` (details in the §0 "Real order-flow data"
   row). "Continuous in the BTC file" holds for the timestamps only: the bars are
   gap-filled, with 244 zero-volume filler bars in the BTC file (149 in ETH), 118 / 89 / 37
   of the BTC ones in 2023 / 2024 / 2025 and none in 2026, so any 1-minute test must exclude
   or handle them. "`taker_buy` for seven more symbols" is wrong: `crypto_lowcap` has seven
   symbols in total, five beyond BTC and ETH, about two years each. The calendar-continuity
   and duplicate checks are now done for the BTC and ETH 1-minute files, `bookdepth` and
   `crypto_lowcap`, and the filler count for `perp_1m` and `crypto_lowcap`; partial-year and
   single-observation dominance remain undone because no real-data result exists.]**
5. **Round 3's quantitative precision** (§4.3) was not tightened to the level
   of rounds 1-2; a real practitioner wanting to actually estimate curvature
   this way would need considerably more careful numerics (regime-adapted
   `h`-grids, variance reduction, larger `N`) than attempted here. **[CORRECTED
   2026-09-25: and would still need the scale variation that real data does not
   supply (Corollary C correction).]**
6. **Higher-order structure of the expansion [CORRECTED 2026-09-25; original text:
   "what determines the `O(h⁴)` term that Check C's numerics clearly detect
   (~`-11` to `-12`) was not derived in closed form ... A full account would
   presumably involve fourth moments/kurtosis of the shocks"].** For independent
   Gaussian shocks and the quadratic system the `h⁴` coefficient is now derived in
   closed form (Proposition E; `-11.6685` for `Cov` at the note's system) — a quadratic
   form in `(p,q)` obtained from products of second-order terms and Gaussian fourth
   moments, not a separate kurtosis effect. Still not derived: the `h⁴` coefficient for
   non-Gaussian shocks, the general-jet case at orders above `h⁴`, whether `S ≥ 5`
   regimes (or more) keep the curvature signature un-absorbable at higher orders, and
   the size and power of an actual over-identification test.
7. **Added 2026-09-25: the estimation-noise side of Proposition D.** The deterministic
   error of the mean-channel pipeline is `O(h²)`, but its sampling error is not small:
   at `h = 0.03` with 4M draws per regime the per-replication standard deviation is
   `0.058` for `p̂` and `0.032` for `q̂` (§4.4). Nothing here says how many real
   observations, or what regime design, would make Proposition D usable. **[REFEREE-2
   2026-09-25 (R2-1): and the identification side is fragile to differential regime drift
   of the shock means, by a factor of about `1/h` relative to the curvature signal
   (Proposition D, referee-2 paragraph).]**

## 6. Files

- `research/problem23_nonlinear_price_orderflow_identification/p23_common.py` —
  fixed-point solver (Newton's method) + closed-form perturbative predictions.
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp1_symbolic_check.py` —
  verification round 1 (sympy, from-scratch re-derivation).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp2_montecarlo_verification.py` —
  verification round 2 (Monte Carlo of the exact nonlinear system; Checks A/B/C).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp3_curvature_recovery_two_regimes.py` —
  bonus round 3 (positive-identification numerical demo).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp4_referee_recheck_symbolic.py` —
  **added 2026-09-25**: fresh symbolic re-derivation (`e²` means, general third moments,
  `e⁴` Gaussian coefficients, absorption and rank tests).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp5_referee_recheck_montecarlo.py` —
  **added 2026-09-25**: fresh Monte Carlo (Gaussian `h⁴` gap, mean channel, single-scale
  `(b,c)` bias, uncorrelated-dependent shocks).
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp6_mean_channel_population.py` —
  **added 2026-09-25**: deterministic quadrature version of the mean-channel pipeline, plus six
  independent Monte Carlo replications.
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp7_lemma1_scope_check.py` —
  **added 2026-09-25**: real-root counts of the quadratic fixed-point equation.
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp8_referee2_recompute.py` —
  **added 2026-09-25 [REFEREE-2 2026-09-25]**: recomputation for the second referee's
  findings R2-1 (drift sensitivity of Proposition D, deterministic quadrature) and R2-3
  (rank and conditioning of the single-scale counting model); output
  `results/p23_exp8_referee2_recompute.json`.
- `research/problem23_nonlinear_price_orderflow_identification/p23_exp9_crypto_data_hygiene_check.py` —
  **added 2026-09-25 [REFEREE-2 2026-09-25]**: read-only inventory and hygiene check of the
  crypto `perp_1m`, `bookdepth`, `bookticker` and `crypto_lowcap` files (R2-5); reads
  `D:\market-dynamics-research\data`, writes only `results/p23_exp9_crypto_data_hygiene_check.json`.
  No returns or order-flow analysis. Loads numeric arrays only, never unpickles.
- `research/problem23_nonlinear_price_orderflow_identification/results/*.json` —
  raw output of all scripts. **[CORRECTED 2026-09-25: the original sentence "every number
  quoted above is read from these files, not hand-transcribed" is withdrawn for §4.2-4.3:
  the `88%`, `11%` and `~52%` figures and the Picard-overflow narrative come from
  earlier runs that were not saved. Numbers in §3 (Propositions D, E, Corollary C
  caveats) and §4.4 are read from the exp4-exp7 JSON files and were rounded by hand
  when transcribed into tables. Comment blocks labelled "CORRECTION 2026-09-25" were
  added to `p23_exp1`, `p23_exp2` and `p23_exp3`; their outputs were not regenerated.]**
  **[REFEREE-2 2026-09-25:** the numbers added in this round come from the `exp8` and `exp9`
  JSON and were rounded by hand when transcribed; a stored `exp4` JSON was re-read, not
  re-run. Comment blocks labelled "REFEREE-2 2026-09-25" were added to `p23_exp1`, `p23_exp2`
  and `p23_exp3`; `results/p23_exp1_symbolic_check.json` was regenerated (a diff shows the
  reworded `note` string is the only difference); the `exp2` and `exp3` scripts and outputs
  were not re-run.]**

---

## 7. Corrections log (2026-09-25)

Every statement changed after the referee round, with its original wording. "Status" is
one of RETRACTED (claim withdrawn), NARROWED (claim kept with a smaller scope),
DOWNGRADED (label weakened), ADDED (new material), RELABELLED (wording of provenance or
method). Items C1-C7 answer referee findings F1-F7; C8-C13 are errors I found myself.

**C1 (F1) — "any finite number of regimes", "ever", "observationally equivalent". RETRACTED / NARROWED.**
*Original:* title, "a local impossibility theorem (curvature is invisible under
symmetric shocks, at any finite number of regimes) plus its matching positive/recovery
half, proved and numerically verified twice"; verdict row 2, curvature "is **provably
invisible** to any finite number of such regimes whenever the regime shocks are
symmetric"; Theorem B, "observationally equivalent to `O(h⁴)` ... No number of
additional regimes (any finite `S`) and no amount of additional variance heterogeneity
across them can break this"; economic reading, "*structurally incapable* ... of ever
confirming or refuting whether price impact is linear or square-root-shaped — a
genuine, previously unstated epistemic limit of a real, currently-used empirical
method". *Now:* Theorem B is an order-`h³` statement about the covariance coefficients;
the four phrases above are withdrawn; Proposition E (computed, not proved) reports the
`h⁴` signature and its dependence on `S` and on the cubic Taylor coefficients.
*Why:* the referee's `h⁴` calculation, reproduced in exp4 (`Cov` gap `-11.6685`;
residuals of 2.1% / 11% / 15% at `S = 3 / 4 / 5` for the exactly quadratic system,
`~1e-15` at `S = 2`; with cubic coefficients free, `~1e-14` at `S = 3, 4`).

**C2 (F2) — means ignored. ADDED / NARROWED.** *Original:* the covariance-only
restriction appeared in §2 but the verdict rows and economic reading spoke of Rigobon/
Takahashi being unable to distinguish linear from square-root impact without that
qualifier. *Now:* Proposition D (regime means at order `h²`); the qualifier is stated
wherever "invisible" or "incapable" was used. *Why:* symbolic `E[x]`, `E[y]` at `h²`
and the end-to-end pipeline of §4.4(b).

**C3 (F3) — Corollary C. DOWNGRADED.** *Original:* "`(p,q)` is identified (given `b,c`
already pinned down by Theorem A) as the unique solution of the resulting 2×2 linear
system"; verdict row 1 title "the matching positive/recovery half". *Now:* identification of
expansion coefficients only, with the four caveats in the "What it does not give"
paragraph (single-scale observation, `O(h)` bias in `(b,c)` under skewed shocks, equation
counts 6/8, 9/10, 12/12, 15/14, known third moments). *Why:* §4.4(c), exp4 rank counts.

**C4 (F4, A4) — shock assumptions. NARROWED / RETRACTED.** *Original:* §2, "structural
shocks independent across the two equations — the standard simultaneous-equations
assumption" with "matching exactly what Rigobon/Takahashi's method uses"; Theorem B,
"Gaussian or any symmetric family, the standard assumption in essentially all applied
heteroskedasticity-identification work, including anchor papers 1-2 above";
proof, "because `η_r ⊥ η_f` and both are mean-zero, every *mixed* third moment ... vanishes
identically". *Now:* the hypothesis is "all four joint third moments vanish"; independence
plus zero third moments suffices, uncorrelated plus marginally symmetric does not (§4.4(d));
the claim that symmetry is the standard assumption of anchors 1-2 is **retracted**
(Takahashi assumes only uncorrelated innovations; I did not read Rigobon (2003)); the
moment conditions, not the shock assumptions, match Rigobon/Takahashi. Round 1's
expectation routine factorises by construction and cannot test this (§4.1).

**C5 (F5) — "Proved". DOWNGRADED.** *Original:* verdict, "Proved? **Yes**, both halves:
Lemma 1 ..., Theorem A ..., Theorem B ..., Corollary C"; Lemma 1, "which is all the
local theorems below need". *Now:* "formally derived, not rigorously proved"; Lemma 1 is correct
for globally Lipschitz maps but does not cover the quadratic system (two real fixed points
at zero shocks; no real root in 0-25.6% of draws depending on scale, §3, `p23_exp7`);
Theorems A, B and Corollary C are formal asymptotic expansions verified numerically.

**C6 (F6) — the "real gap". NARROWED.** *Original:* "**Real gap, not closed.** ... [KPM] does
not specialize this ... or say exactly *what* is and isn't recoverable. No paper found states or
proves the specific claim below." *Now:* KPM Propositions 4 and 5 and the rank-1
testability statement are described; the gap is "no closed-form account of the bivariate
contemporaneous system found in my search". The referee's identification of Proposition E's test
with KPM's rank-1 restriction is qualified: theirs assumes only one heteroskedastic shock.

**C7 (F7) — verification wording and the `h⁴` term. RELABELLED.** *Original:* "Verified
adversarially, independently, twice? **Yes**, three rounds total ... each designed to try to
break the claim, not confirm it: (1) an independent from-scratch symbolic ... re-derivation";
"The analytical claims (Theorem A/B/Corollary C) were never wrong"; §4 title "three independent
rounds"; residue 6, the `h⁴` term "was not derived in closed form". *Now:* "self-verified, then
independently refereed once (2026-09-25), then re-checked by a second pass"; the sentence "never
wrong" is withdrawn (the algebra was right; the claims built on it were not); the `h⁴`
coefficient is derived (`-11.6685`).

**C8 — Takahashi's regimes and year. CORRECTED.** *Original:* the regimes were
"macro-news-vs-quiet intervals" and the paper is the "direct 2026 application" (§0 row 1,
§1 anchor 2). *Now:* three nested five-minute subintervals within each 15-minute window
(`S = 3`, over-identified); news is a separate comparison; the arXiv posting is 2025-08-09
(the API returns version 4). *Why:* the paper's model section (ITH method) and the passage describing its Table 3 estimates.

**C9 — a non-verbatim quotation. CORRECTED.** *Original:* Naviglio-Lillo "explicitly frames the
goal as 'structural discovery, not causal inference.'" *Now:* the two verbatim phrases
("tools for structural discovery rather than only for prediction"; "model-based explanations
rather than causal effects").

**C10 — the data-availability claim. RETRACTED.** *Original:* §0, "**No.** Checked
`D:\xauusd_system\data` and `D:\market-dynamics-research\data`: only OHLC/close-price bars ...,
crypto 1-minute bars, funding rates, and bid/ask minute bars — no signed trade/volume, no LOB
depth, no tick-level order-flow anywhere in this environment"; residue 4, "so this note's
verification is entirely synthetic". *Now:* the claim is false as stated (§0 row and §5 item 4
give what exists: 1-minute `taker_buy` volume, ~30-second depth snapshots, two days of
per-second best-quote series); the verification is still entirely synthetic because no
real-data test was run, not because the data is absent. *Not done:* any analysis of that data;
column semantics were not established; only calendar continuity of the BTC 1-minute file was
checked.

**C11 — "none is hand-transcribed". RETRACTED for §4.2-4.3.** *Original:* "Every number
quoted below is emitted into `results/*.json` by those scripts; none is hand-transcribed"
(repeated in §6). *Now:* the `11%`, `88%` and `~52%` figures and the Picard-overflow narrative
come from earlier runs whose outputs were not saved and are not reproducible from `results/`.

**C12 — Check C's reading and the exclusion statement. CORRECTED.** *Original:* the ratio
"`-11.97 ... -10.90`" is "essentially constant (within ~9% ...) — exactly the signature of a
genuine `O(h⁴)` scaling law" and the check is "the central impossibility claim"; exclusions
"`0%` by `h=0.022`". *Now:* the drift is consistent with sampling noise common to all `h`;
the check confirms the order-`h³` blindness statement only; exclusion counts stated per grid
point (§4.2).

**C13 — code comments and a stray citation. RELABELLED.** Comment blocks marked
"CORRECTION 2026-09-25" were added to `p23_exp1` (the expectation routine factorises by
construction), `p23_exp2` (the docstring said the curved and linear covariances are "equal
to within Monte Carlo noise at every h in the grid ... up to the O(h^4) term the theorem does
not control (checked to be small)"; the `O(h⁴)` gap is about 13% of the leading term at
`h=0.05`) and `p23_exp3` (the docstring says the round completes the "what suffices" half and
takes `b,c` from "Rigobon 1993"). The original verdict row also cited "Rigobon 1993/2003";
this note's bibliography contains only Rigobon (2003), verified through Crossref, and I could
not verify a 1993 reference, so it is removed. No script output changed; `results/p23_exp1..3`
were not regenerated. **[REFEREE-2 2026-09-25: that sentence describes the first fix round;
`results/p23_exp1_symbolic_check.json` was regenerated in the second round (R2-4).]**

### Round-2 corrections (2026-09-25) [REFEREE-2 2026-09-25]

Same status vocabulary as above. Items R2-1 to R2-5 answer the second referee's five minor
findings; R2-6 and R2-7 are entries of mine about wording and citation status. **No theorem
statement (Lemma 1, Theorems A and B, Corollary C, Propositions D and E) and no previously
reported number was altered in this round.** Every change is an added or qualified passage,
tagged `[REFEREE-2 2026-09-25]`; where a qualification narrows what an existing sentence
claims, the existing sentence is left in place and the entry says that it is narrowed.

**R2-1 (referee-2 finding 1) — regime-mean drift. ADDED (quantified).** *Original
(Proposition D, status and limits):* "shocks mean-zero in every regime (no regime-dependent
drift — in microstructure data, regimes such as announcement windows plausibly do have
directional drift, which would contaminate the means and which the covariance method
tolerates)". *Now:* the contamination is quantified: for a differential drift,
`q̂ − q ≈ m_f/(h·ΔV_y)` and `p̂ − p ≈ m_r/(h·ΔV_x)`; at `h = 0.03` a differential `η_f`
drift of `0.34%` of that shock's standard deviation moves `q̂` by about `10%`; a common drift
cancels. *Why:* referee-2 finding 1, recomputed by me in `p23_exp8` part A (quadrature); my
`q̂ = 7.604` at drift `0.2` differs by about 1% from the referee's `7.69`, unresolved.

**R2-2 (finding 2) — "cannot be absorbed once `S ≥ 3`". NARROWED (adjacent qualification).**
*Original:* first-round summary bullet, "for the exactly quadratic system it cannot be absorbed
by re-parametrising the linear model once `S ≥ 3` regimes are used"; Proposition E reading,
"with two regimes the linear model always absorbs the `h⁴` curvature signature" and "With
`S ≥ 3` regimes, for the **exactly quadratic** system, it cannot be absorbed, so an
over-identification test has non-zero power at order `h⁴` against this alternative"; §3
economic reading (ii), "for the exactly quadratic system, violates its own over-identifying
restriction at order `h⁴`". *Now:* these sentences stay in place; the referee-2 paragraphs
say they hold generically over regime designs and at the designs tested (residual over
random designs ranging from `0.027%` to `46%` for `S = 3` to `5`), that `S = 2` absorption and
the cubic-free absorption at `S = 3, 4` are rank statements while the exactly quadratic
`S ≥ 3` non-absorption is design-dependent, and that the test is linearised in `h²`. *Why:*
referee-2 finding 2; ranks and quantiles re-read from the stored `p23_exp4` JSON.

**R2-3 (finding 3) — Corollary C counts. QUALIFIED.** *Original (caveat iii):* "`S=4` has 12
for 12 (rank 12, locally just determined) ... roughly `S ≥ 4` regimes with known third moments
would be needed for the truncated model — a heuristic, local, numerical count". *Now:* the
counts are confirmed (ranks `6 / 9 / 12 / 14` in 50 random designs of each of four variants,
including third moments tied to the variances as for Gamma shocks); the conditioning is poor
at `S = 4` and `S = 5` alike (median ratios between `8e−3` and `4e−4` for `S = 3` to `5` at
`h = 0.03`); no global uniqueness claim. *Why:* referee-2 finding 3, recomputed in `p23_exp8` part B; the referee's
reading that `S = 4` is special is not supported by my 50 draws.

**R2-4 (finding 4) — stale wording. WITHDRAWN / RELABELLED.** *Original:* (i) §4.2 Check C,
"invisible at the `O(h³)` order the theorem identifies as the earliest curvature could
appear, and only shows up at the next order down"; (ii) §4.3, "Theorem B's `O(h⁴)` blindness
signature"; (iii) legacy names and strings: the note's file name
`attempt1_symmetric_shock_curvature_blindness.md` (kept, so that references to it stay
valid), the `p23_exp2` results key `check_C_symmetric_blindness`, the `p23_exp1` key
`symmetric_shock_blindness_check`, the docstring words "INDEPENDENT", "BLINDNESS",
"observationally equivalent", "IS identified", "the impossibility half" in `p23_exp1`-`exp3`,
and the string emitted by `p23_exp1`, "this is the curvature-blindness claim, checked
independently here". *Now:* (i) the two phrases are withdrawn in block (e) of §4.2; (ii) a
bracket after the §4.3 paragraph says the `h⁴` gap is Proposition E, not Theorem B; (iii) the
emitted `p23_exp1` string is reworded in code and in the regenerated JSON (a diff shows it is
the only change), comment blocks were added to the three scripts, and the remaining legacy
keys and names are kept unchanged on purpose and listed here. `p23_exp2` and `p23_exp3` were
not re-run. *Why:* referee-2 finding 4, confirmed by grep.

**R2-5 (finding 5) — data statement. CORRECTED.** *Original (§0 row):* "1,928,160 rows,
minute spacing exactly 60,000 ms throughout — no calendar gaps in the BTC file; the ETH file
was not checked"; "`crypto_lowcap\*_1m.npz` with `taker_buy`"; *(residue 4):* "continuous in
the BTC file", "has 1-minute `taker_buy` for seven more symbols", "calendar continuity (done
only for the BTC 1-minute file)". *Now:* the timestamps are continuous, the bars are
gap-filled (244 BTC and 149 ETH zero-volume filler bars); the ETH file is checked;
`bid1/ask1/bid2/ask2` are not prices (semantics still unestablished); `crypto_lowcap` has
seven symbols in total, five beyond BTC/ETH; the ETH 2023-06-15 `ofi` series is one second
shorter than its quote series. *Why:* referee-2 finding 5, recomputed read-only in `p23_exp9`;
the referee's counts were reproduced exactly (244 / 245 / 118-89-37-0; ETH 149 / 22-89-38-0;
86,387 vs 86,388).

**R2-6 — verification wording. RELABELLED.** *Original (status paragraph and C7):*
"self-verified ..., then independently refereed once (2026-09-25), then the referee's findings
re-checked once more by a second pass. Nothing here has been refereed twice."; C7, "*Now:*
'self-verified, then independently refereed once (2026-09-25), then re-checked by a second
pass'". *Now:* self-verified; refereed twice (referee 1 `MATERIAL_ISSUES` on the original note,
referee 2 `MINOR_ISSUES` on the corrected note at `edcb427`); the "second pass" of the
original wording was the author's own fresh-code re-check (§4.4), not a referee; the edits of
this round have not been re-refereed. The header, the reading guide, the status paragraph and
the §0 verification row carry the new wording.

**R2-7 — citation re-check status. ADDED.** Crossref (Rigobon 2003) and arXiv abstract-page
metadata (four bylines) re-checked and matching; the arXiv export API was unreachable (HTTP
429, then no response), so the API check named by the project rule was **not** repeated; no
theorem statement of the closest prior papers was re-read in this round, and no referee has
re-read them (§1, R2-7 bracket, and the referee-2 `not_checked` list).

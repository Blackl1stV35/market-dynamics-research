# Roadmap — attempting to close the surveyed open problems

Authorized 2026-08-01 (overnight, unsupervised): attempt genuine progress on each of the 6
problems identified in `papers/*_survey.md`, in priority order, with the same discipline used
throughout: real attempt → independent adversarial verification → honest CONFIRMED /
PARTIAL / STILL-OPEN labeling. "Still open, here is exactly the obstruction" is a valid,
expected, reportable outcome for the harder problems below — not a failure to hide.

| # | Problem | Depth | Status |
|---|---|---|---|
| 1 | Horizon-structure theorem (momentum/reversal crossover horizons from order-flow memory γ and impact-decay β) | under-explored, most tractable | attempt 1 adversarially verified 2026-08-02: **PARTIAL** — Lemma 1, no-go theorem, fast-layer band structure/h₁\*, Routh–Hurwitz stability, Prop 5 inequality, and R1 masking counterexample all CONFIRMED by independent re-derivation + independent frequency-domain numerics; DOWNGRADED: "dimensional analysis alone" framing of the no-go (needs P1 — amplitude ratio S_ξ/t₀²c_γ does furnish a timescale), novelty of h₃\*≈√(τ_fτ_v) (recasts the known extended-Chiarella cycle frequency 1/ω_n), Prop 5 illustrative threshold number (0.27 belongs to τ_G=15, not the quoted 50/125 ⟹ 0.31), Prop 4's "S non-constant ⟹ A≢0" step asserted not proven (true, closable via C(ℓ)=2C(2ℓ)); JSON grid-edge artifact found (T3b second flip @17803 is spurious, indep. quadrature: no flip to 4·10⁴); 4-band visibility in A demonstrated in one tuned config only; localization lemma (R1) genuinely open — nothing REFUTED. Details in verification report of this date |
| 2 | Hawkes exponent gap in rough volatility (scaling limits for α∈(0,1/2], outside the proven (1/2,1) window) | crisp extension | attempt 1 adversarially verified 2026-08-02: **CONFIRMED (incl. the premise-correction), two evidence-level downgrades** — headline: the attempt's correction of this survey's own P2 premise is RIGHT. JR2016 (arXiv 1504.03100) read verbatim: Assumption 1 states α∈(0,1); Prop 3.2 + Thm 3.1 (tightness, Z=B_X, Eq. (8), Hölder (1∧2α)−ε) carry NO α>1/2 restriction; Thm 3.2 alone says "assume α>1/2" (differentiability of X, rough-CIR spot Y, Hölder α−1/2−ε), and its proof's fractional-calculus window ν∈(1/2,α) is verbatim in §4.4 — the attempt's anatomy (§3) is exact. Survey §2.1 was doubly wrong: it attached (1/2,1) to the core scaling-limit theorem AND said "rescaled intensity converges in law" (JR2016 explicitly disclaims intensity convergence; footnote 4 + discussion bullet). JR2020 = Jusselin–Rosenbaum 1805.07134 Thm 3.1 verified verbatim: full convergence in law, ALL α∈(0,1), X Hölder 1∧(2α−ε), C¹ iff α>1/2, "hyper-rough Heston" naming and "spot variance is not well-defined" quote exact; Thm 3.2 = Volterra–Riccati characteristic functional as cited — the survey had 1805.07134 in its own reference list and missed this. HXZ 2312.08784 α∈(1/2,1) standing restriction confirmed in their (2.3). Prop 1 (spot degeneracy, Var ≥ cT^{1−2α} & C→0 in prob at rate T^{−α(1−2α)/(1+α)}) CONFIRMED by independent re-derivation (isometry, Lemma-4.3 mean bound, ψ_T≥a_Tφ, age-split with V=T^{(1−2α)/(1+α)}); not self-contradictory (sparse-spike two-point profile consistent); A1′/A3 honestly flagged; footnote-4-to-theorem claim justified ((ii)+integrated convergence rules out any Skorokhod limit). Props 2–3 (variogram h^{2α+1}, two-point γ(u)~c_α u^{2α−1} incl. exact B(α,1−2α) constant) CONFIRMED by re-derivation. §6 (α=1/2 log-correlated, mod A3) CONFIRMED at stated second-moment scope, GMC link honestly conjectural. §7 empirical reconciliation CONFIRMED and is genuine: committed p2_sim_results.json reproduces bit-for-bit from the committed script (3.1–11.6M events/run as claimed); fresh seeds give chord Ĥ 0.0515–0.0523 (α=0.3) / 0.1036–0.1041 (α=0.45) vs exact-model 0.0514/0.1098; two independent computations (cluster sim vs ML spectral quadrature, spectral rep hand-checked against ML series) agree 0.4–2.2% on m₂; α=0.7 control recovers true H≈0.2. DOWNGRADED (2): (a) §0's "Ĥ≈0.10–0.11 essentially Gatheral's value" leans on the linear-RV chord; the actual GJR log-RV pipeline on the same paths reads 0.06–0.08 (α=0.45) — the note's own caveat (a) admits this, headline slightly oversold; note's α=0.45 GJR row cites stale numbers (0.079/0.065/... vs JSON 0.077/0.062/...). (b) §8's "clearly inconsistent with α+1/2=0.8": sup-slope pre-asymptotic bias measured on the controls is 0.15–0.27 (α=0.7 restricted-range reads 0.85 vs known 1.0; α=0.45 reads 0.65 vs burst 0.9), so a true 0.8 exponent under α=0.45-calibrated multiplicative bias would read ≈0.58 = exactly the observed 0.577; sup-slopes are consistent-with-2α but cannot exclude α+1/2 (Conjecture 1 correctly stays a conjecture; sup-vs-variogram gap 2x the control's generic gap is suggestive only). Minor: spot-scan numerics partly confounded by window-Poisson floor (1/mean-counts also grows ≍T^{0.4}) — theorem unaffected (analytic). Nothing REFUTED. §9's open list stands as the honest residue |
| 3 | Stochastic Brock-Hommes ergodicity / Kesten-type tail-index theorem | under-explored | attempt 1 adversarially verified 2026-08-02: **PARTIAL (core theorems CONFIRMED)** — Model D faithfully formalizes noisy BH98 (lag/fitness bookkeeping re-derived; structural inequality (5) re-derived; g<R² ⟺ ρ<R internally consistent); Theorem A (geometric ergodicity g<R², all β>0, via exp(−βcx²) chartist-fitness collapse) CONFIRMED by independent re-derivation of the Collapse Lemma case tree + Foster–Lyapunov drift + T2 skeleton transfer; Theorem B (transience for g>R², EVERY β>0, β=0⁺ discontinuity) CONFIRMED — genuine transience via escape-probability + MT recurrence/transience dichotomy, not mere drift failure; no hidden β_c (ignition level ~β^{−1/2}, reproduced numerically with fresh seeds); Corollary C (NO stationary power-law tails anywhere in the canonical model) CONFIRMED within its disclosed scope (g=R² boundary open, light-tailed (A1) noise, w=0, two types) — contradicts only a simulation-based folk claim; published fat-tail HAMs (Lux–Marchesi herding, Gaunersdorfer–Hommes penalized/risk-adjusted fitness) use different mechanisms, correctly distinguished; Model N Freezing Lemma + Theorem D CONFIRMED (m-step factorization has no conditioning leak); Theorem E DOWNGRADED: gap wider than "one lemma L2" — also needs positivity of Goldie's implicit-renewal constant for the true chain (c>0 unflagged) besides the acknowledged a-priori π-moment bounds and excursion-entry boundary terms, so PARTIAL stands; GH "risk-adjusted fitness" precedent for ordinal fitness mildly overstated (GH is a subtractive penalty, still quadratic — precedent is for modifying fitness, not for boundedness); two side remarks silently assume R<2 (theorems unaffected); citations verified (de Saporta SPA 2005 & Roitershtein AAP 2007 exactly as characterized; Kesten–Goldie G1–G4 and Meyn–Tweedie T1/T2/T3 statements accurate; T2 algebra checked); no prior stochastic-BH ergodicity theorem found on independent re-search; numerics independently reproduced (numpy/Gauss–Hermite quadrature: κ(4)=4.7970 exact, κ(10) within 0.2%; fresh-seed sims: Hill 4.4–4.6 vs κ=4.797, freezing 412/412, Model D light tails + cone escape at β=0.1 vs collapse at β=0 all reproduce). Nothing REFUTED. Remaining: L2 + c>0 (Thm E), D′ bookkeeping, g=R² boundary, §8 sketches |
| 4 | Kyle-Back global equilibrium uniqueness beyond small time horizons | concrete, recently cracked at the edges | attempt 1 adversarially verified 2026-08-02: **PARTIAL** — citation audit PASS: arXiv:2506.12281 (Bixing Qiao & Jianfeng Zhang, June 2025) real and exactly as attributed (Assumption 3.1 verbatim; Thm 4.1 asserts ∃δ only, no formula; Example 4.6 = f(θ)=1−√(1−θ²), H(z)=√(1+z²)−1 verbatim; Remark 2.3/2.5 bridge-inadmissibility as quoted; minor slip: the FBSDE is their eq. (3.10), not "(3.13)"). CONFIRMED: OP-A/OP-B scope correction (Assumption 3.1 excludes f≡0: H=m\|z\| non-differentiable at 0 — real, though QZ's Remark 2.5 already discloses the admissibility exclusion; the correction is of the surveys' framing); quantitative Thm 4.1′ (all constants K_b, A, B, P, P′ and leading-order δ\* independently re-derived — correct; erratum: example's δ\* from their own Ψ is ≈0.0052, not 0.0036); Lemma 6.1 one-sided resonance (elementary, checked); §7 numerics independently reproduced with different grid (M=161/321), integrator (Heun vs Euler) and root-solver (bisection vs Newton): τ\*=3.0902 to 5 digits, gain values match to 4 digits, belief-monotonicity + exact no-bluffing + post-crossing regularity + τ^0.7 growth all reproduce; "gain>1 yet regular" is consistent (ψ monotone ⟹ 1+g conditioning). DOWNGRADED: sign-rigidity Theorem 8.1 — conclusion correct for its stated frozen-deterministic loop (L) (Girsanov+QV step under-justified as written: true-Q-martingale property needs more than hΔZ¹∈L²(ℙ); repairable via standard Pardoux–Peng uniqueness for the linear BSDE dψ=−(ᾱ/h)(hΔZ¹)dt+(hΔZ¹)dB), but (L) is only the **antisymmetric sector** (ΔZ²=−ΔZ¹) of the frozen linearization — the coupled symmetric sector (s=ΔZ¹+ΔZ², σY=ΔY¹+ΔY²) is untreated, so "linear resonance cannot produce multiplicity in this model class" is not fully established even at frozen coefficients, and perverse-sign Remark 8.2.3 ("no L² multiplicity even when h touches 0") is a sketch, not PROVEN. Gap accounting: G1/G2 real, correctly diagnosed; add unlisted G0 = symmetric-sector completion, so "exactly two lemmas from a conditional theorem" is slightly optimistic. Nothing REFUTED. Problem remains OPEN (as the attempt itself states). **Attempt 2 (2026-08-02, pre-verification,** `notes/problem4_kyle_back_uniqueness/attempt2_symmetric_sector.md`**):** G0 closed — full frozen linearization written out (sectors couple off-diagonally in (d,s) = (ΔZ¹∓ΔZ²); no sector-wise argument possible); Theorem A proves joint all-horizon rigidity of BOTH sectors under no-bluffing signs (forward-variable elimination ⟹ pure 2-d linear BSDE with deterministic weight h=1+βΓ≥1; Pardoux–Peng-type energy proof — subsumes & repairs Thm 8.1's Girsanov gap, no Girsanov left); Theorem B proves sharpness: explicit ∞-dimensional L² multiplicity whenever Leb{h=0}>0 (constructible within structural magnitude ranges once ᾱ<0 is allowed; resonance horizon T ≳ 1/(ΘL₁)) — REFUTES attempt 1's Remark 8.2.3; frozen dichotomy complete up to a borderline sliver (h→0 with ᾱ/h ∉ L²). Frozen linear theory now complete + sharp; G1/G2 remain open (G1 now provably needs the sign hypothesis; G2 elevated: it is the exact fence between rigidity and resonance). Numerics: `research/problem4_kyle_back/frozen_full_system_check.py` (closed-form multiplicity verified pathwise at 2 step sizes × 2 seeds × 2 families incl. σY≢0; h≥1 sign lemma, 200 draws). **Attempt 2 adversarially verified 2026-08-02: Theorem A CONFIRMED; Theorem B CONFIRMED at its stated frozen-linear scope (not a real-equilibrium multiplicity).** Full frozen system independently re-derived from attempt 1 §3 (X̄=0, Δσ¹=¼βd, the −½θ̄βs forward term all check; 5 scalar unknowns: states e,δY,σY + integrands d,s). Coupling claim REAL, not a variable-choice artifact: diagonalizing the anti-diagonal backward drift ᾱσ_x just returns to (ΔY¹,ΔY²), where both equations still couple through the single forward scalar e (whose dB-integrand ∝ d and dt-drift ∝ s are two independent combinations of ΔZ¹,ΔZ²) — no linear change of variables decouples for ᾱ≠0, β≠0; and s≡0 forces ∫₀ᵀᾱd dt = const a.s. via (B+), the exact constraint round 1's loop (L) never saw. Theorem A's reduction verified algebraically (variation of constants + stochastic Fubini, bounded deterministic kernel + H² integrand; R = ∫a·s dt − ∫h·d dB re-derived; no circularity — the reduction is one-directional full⟹reduced, which is all uniqueness needs); the Pardoux–Peng-type energy proof is complete with hypotheses genuinely verified (a, ᾱ/h bounded since h≥1; true martingales via BDG + S²×H²; backward Grönwall valid with λ∈L¹); subsumption of Thm 8.1 correct in substance — same hypotheses, Girsanov gap eliminated — though "corollary by forgetting (B+)" is loose ((L)-solutions don't embed in full-system solutions; the 1-d specialization of the same proof re-proves 8.1 directly). Theorem B plug-back done BY HAND: all three equations satisfied exactly; the martingale-matching condition is precisely h·d̄=0; δY(T)=0 via the s=0 Fubini identity; Family A shortcut c(T−t∨t₁)e_t verified analytically; threshold c≤Θ ⟺ T≥t₁+1/Θ checks; Remark 8.2.3's refutation is genuine (its error: h′=β(κΓ−ᾱ) DOES vanish identically on tuned plateaus ᾱ=κΓ, so {h=0} need not be null). Numerics NOT circular: script Euler-integrates the ORIGINAL equations against the closed form (machine residual = the discrete resonance identity, honestly flagged; Fubini/terminal/Γ quantities converge at O(dt)); re-run reproduces; verifier added an independent third family (non-constant β on the plateau, ᾱ=−κ/β−β′/β²): passes at 3 step sizes × fresh seeds, σY(0)=−1/3 exact — checklist item 6's "+β′/β²" is a sign slip (no theorem depends on it). Minor flag: Family B's |ᾱ|≈2.04, θ̄=2 exceed the reference example's Θ=L₁=1 (fits "structural ranges" only for larger-Θ models; Family A is within them). CRITICAL SCOPE VERDICT: Theorem B does NOT threaten genuine Kyle–Back uniqueness — ᾱ<0 on positive measure requires at least one of the two solutions to bluff (if both satisfy no-bluffing, every difference-quotient interval lies in z≥0 where convex H with ∂zH(0)=0 has mean slope ≥0 ⟹ h≥1 ⟹ Theorem A rigidity), PLUS the infinitely-tuned resonance βΓ≡−1 on positive measure, PLUS the frozen-deterministic idealization; no bluffing branch is known and the structural sign origin argues against one — the note's own §4.3/§6.3 say exactly this and do not oversell. Net after verification: G0 closed, frozen linear theory complete + sharp; **OP-A still OPEN** — correct headline is "all-horizon rigidity proven conditionally on the equilibrium sign structure (numerically confirmed, propagation unproven = G2), and provably sharp without it"; precise residue: G1 (adapted coefficients — now provably must use the sign hypothesis), G2 (no-bluffing propagation — now the exact rigidity/resonance fence), the §4.4 borderline sliver (Leb{h=0}=0 but ᾱ/h∉L²), the asymmetric freeze point, and all of OP-B. Nothing in attempt 2 REFUTED |
| 5 | General N-player adversarial execution equilibrium (existence fails without regularization per a 2025 result) | genuinely deep | attempt 1 adversarially verified 2026-08-02: **CONFIRMED at stated scope** — citation audit: all 3 cited papers real and content-checked (CN arXiv:2501.09638 = Math. Finance 2026, doi 10.1111/mafi.70037; Thm 4.5 four-case table + magic constants, Lemma 4.4 ODE system, Cor 4.8 closed forms f/g, Appendix E Lemma E.1/E.3/Prop E.4 all verbatim as cited; 2503.08833 de-randomization + convex-cost uniqueness and 2512.11765 quadratic-boundary-cost high-frequency limit both match). Rigidity Theorem R CONFIRMED (N≥3, deterministic class; every proof step independently re-derived; no convex counterexample possible — a subdifferential containing the full linear selection forces the quadratic by integration; "for all x" hypothesis load-bearing and correctly stated; gaps G1/G2 honestly flagged). Flow-pinning CONFIRMED (P1–P4 re-derived; uses only subdifferential monotonicity + interior normalization ∂c_t(0)={0}, no hidden quadratic structure; the normalization is a real class boundary, honestly flagged, §7 = its complement). Failure taxonomy CONFIRMED (Mode I rate (λ/16β)S²·Δt⁻¹ re-derived analytically and dimensionally sound; Mode II spectra reproduce CN's four cases exactly; "codim-one per coefficient" accurate — jointly codim-two in (ϑ₀,ϑ_T)). Numerics non-tautological (C1 solves an independently derived linear system, C5 discriminates magic vs off-magic), re-run pass at ~1e-16; committed script hard-codes N=3 — the note's claimed N=5 run is not in the repo but was independently reproduced by the verifier on two fresh parameter sets (pass; commit an N=5 run). Novelty confirmed: CN's own uniqueness is quadratic-family-only ("convex" never applied to block costs in their paper), no follow-up covers the convex class. Minor: §7.1's "first open-set existence" should say open-set-of-*frictions* (costs = CN-quadratic on a band, steeper outside, trivially give open sets of *inventories*). Nothing REFUTED. OP3 proper (closed-loop, concave impact, asym. info) untouched |
| 6 | Pathwise uniqueness for Volterra square-root SDEs (rough-vol foundations) | genuinely deep | attempt 1 adversarially verified 2026-08-02 (`notes/problem6_volterra_pathwise/attempt1.md`): **PARTIAL / STILL-OPEN** as the attempt itself states — P1 not resolved. Citation audit: all 5 load-bearing papers real and accurately used (BJ arXiv 2606.07482 Thm 3 atom bound matches verbatim incl. constants; FGW 2606.07290 two-sided bounds/exact β=0 formula/regular-case Feller/positive-Lebesgue-occupation all confirmed; PS 2212.08029, AJLP 1708.08796 Lem 3.1 & Thm 6.1, MMP 2014 3/4−ε all check out); two minor citation errors — BJ's title mis-paraphrased (actual: "Moments in Rough Bergomi and Boundary Attainment in Rough Heston", all versions), and the claim that BJ's *introduction* asserts uniqueness-before-zero in passing is FALSE (BJ only poses pathwise uniqueness as open in its conclusion — this *strengthens* Thm A's novelty). Theorem A CONFIRMED (proof independently checked; local-property/début/singular-Grönwall steps all sound). Theorem B + Cor B′ CONFIRMED (IBP representation re-derived, analyticity + resurrection argument valid; fat-Cantor zero-set structure stands). §3 PS-anatomy CONFIRMED against LaTeX source (Lemma lem:Lem14 states literally α/(2ξ−1)<ζ<((1/2−α)/(1−ξ))∧1 with the same ξ(1−α)>1/2 algebra; T_{ζ,K}, I_4/lem:13, m^(n)=a_{n−1}^{−1/η}, η=ζ/α, a_n=e^{−n(n+1)/2} all literal matches; the ξ=1/2 ⟹ infinite-demand observation is correct). DOWNGRADED: §5.1 Cherny–Kurtz dichotomy — the marginal-to-joint uniqueness upgrade needed for the Cherny direction is unproven for SVEs and is obstructed by exactly the positive-measure zero set (√V=0 there ⟹ W not recoverable from V), so "P1 ⟺ W-measurability" and the 55/45 split are conjectural-modulo-transfer, not established (attempt did flag this; "low-risk" was an overstatement). Nothing REFUTED. |

Problem 1 has a real external check available: the xauusd_system trading-project research
(separate repo, `d:\xauusd_system\research\`) independently measured empirical
signal-decay crossover horizons — XAUUSD ~40 bars, USDJPY ~10 bars, GBPJPY not
significant at any tested horizon. A correct horizon-structure theorem should be
consistent with these numbers when fed that market's own order-flow/impact parameters.
This is a validation target, not the research goal itself — the two repos stay logically
separate.

## Applications

Spin-offs that ask whether a closed/confirmed problem buys anything operational. Same
process: cheap scoping gate first, adversarial verification of the scoping result, and a
negative answer is a reportable outcome. Applications live on their own branches and are
**not** allowed to feed back into `notes/`/`papers/` claims without their own verification.

| app | question | status |
|---|---|---|
| `applications/vol_forecasting` (branch `applications/volatility-forecasting-rough-vol`) | does the P2-corrected hyper-rough machinery, aggregated at the daily/multi-day scale where P2 says the integrated object is the only honest observable, forecast near-term realized variance beyond GARCH(1,1)/EWMA — and beyond the standards that actually matter (HAR, RFSV, a nonparametric-ACF BLUP)? | stage-1 scoping **NO-GO**, adversarially verified 2026-08-04: **CONFIRMED headline, narrative DOWNGRADED in 3 places, no implementable edge.** See `applications/vol_forecasting/scoping.md` |

**Verification of the vol-forecasting stage-1 NO-GO (2026-08-04).**

*Design.* Honours P2's constraints literally and correctly: only integrated (daily) RV is
used, because P2 Prop. 1 says no spot variance exists for α ≤ 1/2 — which is also, on the
theory's own terms, why the short-intraday-window local-Hurst route was always dead; and the
forecaster is built from γ(u) = ∫f^{α,λ}(v)f^{α,λ}(v+u)dv rather than from an H, because
P2 §5 shows H = α−1/2 is a two-point-function exponent, not a Hölder exponent. Implementation
re-derived and checked: spectral form S(ω)=|λ/(λ+(iω)^α)|², one-day Fejér factor
2(1−cos ω)/ω², alias-fold-then-rFFT (a correct discrete aliasing of the daily-sampled
increment spectrum), and the lognormal level→log ACF map ρ_log = log(1+ρ_lev(e^{σ²}−1))/σ²
are all correct as coded.

*Out-of-sample discipline: CLEAN.* Expanding window, every model re-estimated every 126 days
on data strictly up to the forecast origin, targets strictly in the future, in-block staleness
conservative (never anti-conservative). Bias corrections are the loss-optimal in-space shifts
computed **in-sample only** (QLIKE: b = log mean(y/e^f); log-MSE: mean(log y − f)) and applied
identically to every model. No look-ahead found anywhere: HAR's rolling(5)/(22), the EWMA and
GARCH recursions and the 100-lag design matrix are all strictly backward-looking; the HAR
direct-h-step fit rows terminate at train_end−1. Independent leakage probe on the saved OOS
series: for every model corr(f_t, y_{t+1}) < corr(f_t, y_t) with monotone decay into
corr(f_t, y_{t+2}) — the signature of causal forecasts, not leaking ones. All reported numbers
(12×8 QLIKE and log-MSE cells, every DM statistic, all 12 encompassing t-stats, forecast
correlations, fitted parameters, GJR Ĥ) reproduce **exactly** from the committed artifacts.

*The negative result is real and robust.* The theory forecast is best in **0 of 12**
symbol×horizon cells under QLIKE; added jointly to {HAR, RFSV, AR-BLUP} it has **0 of 12**
significant positive coefficients, with the 12 HAC t-statistics centred at −0.67 (largest
positive +1.21) at n up to 2529 — a null that more data sharpens rather than moves. The
encompassing test is demonstrably powered: the nonparametric-ACF control does add to HAR at
t = +19.7/+9.1/+5.8 on BTC. The α ≤ 0.45 (actually-hyper-rough) variant has 3 significant
coefficients, **all negative**. The `ar_yw` empirical-ACF BLUP is the right load-bearing
control and its inclusion is what makes the result interpretable.

*DOWNGRADED (1) — the one "technically yes" is mostly an unfair baseline.* `ewma_path`
returns σ²_t (F_{t−1}-measurable) and is consumed at origin t without the one-step update, so
the EWMA baseline never sees RV_t while HAR, RFSV, the BLUPs and GARCH all see time-t
information. (GARCH is correctly stepped forward via `gnext`; only EWMA is misaligned.)
Re-running EWMA with the correct information set: the claimed margin **+4.4% to +28.2% QLIKE
collapses to −3.7% to +9.3%**, significant wins 4 → 2, better-in 11/12 → 10/12. Direction of
the error flatters the theory model, so the NO-GO is strengthened, not threatened.

*DOWNGRADED (2) — §5's stated mechanism is not established, and the specific claim is wrong.*
"Deep hyper-rough and ordinary rough produce the same forecast / α has no forecasting
footprint" rests only on forecast **correlations** (0.89–0.99), which cannot see amplitude;
`diagnose.py`'s own output records sd_ratio(α=0.15 / α=0.70) = **0.42–0.90**, i.e. same shape,
very different scale. A proper loss-based test (full expanding-window OOS at fixed
α ∈ {0.15,…,0.90}, each with its own refit λ and nugget) gives a QLIKE spread across α of
**1.8%–71%** (XAUUSD h=5: 0.1424 at α=0.70 vs 0.2437 at α=0.15); DM α=0.15 vs α=0.70 is
significant in 5/12 cells; the deep-hyper-rough forecast adds significantly to the
ordinary-rough one in 4/12 (t up to +5.6). So α **is** identified out of sample. The correct
negative statement is not "α is invisible at daily aggregation" but "**the loss-optimal α is
0.30–0.70 in 11 of 12 cells and α = 0.15 is the single worst choice in 6 of 12 — daily RV
actively disfavours the deep hyper-rough band**". The appeal to P2 Prop. 1(iii) ("the whitening theorem is a no-forecasting
theorem") is a plausible reading, not something this evidence derives; it should not be
promoted to `notes/` on the strength of these numbers.

*DOWNGRADED (3) — the one claimed positive side-result compares the wrong columns.*
`gjr_hurst` implements the log-RV q-moment estimator at q = 2; the like-for-like entry in
P2 §7 is the **GJR log-RV** column (Ĥ = 0.011 at α=0.30, 0.027 at α=0.45, 0.088 at the
α=0.70 *non*-hyper-rough control), not the linear-RV chord column (0.051/0.110) that
scoping.md compares against. Measured Ĥ therefore sits **at or above the ordinary-rough
control**, 3–13× the hyper-rough prediction; and real Ĥ is flat-to-increasing in q
(XAUUSD 0.140/0.141/0.144/0.147; BTC 0.076/0.079/0.084/0.087) whereas P2's hyper-rough
simulations show the strongly decreasing ζ_q/q (0.036→0.006 at α=0.3) that §7 calls the
burst/multifractal signature. With P2 §7 caveat (b) (proxy noise biases Ĥ toward ~0.1) this
is at best neutral; read straight it agrees with DOWNGRADE (2) and with the free-α ACF fits
(α̂ = 0.49–0.95) that daily RV prefers ordinary-rough. **Not free corroboration of P2 §7.**

*Data-quality flag.* Only 2 of the 4 series are calendar-contiguous. XAUUSD (98.7% of
index-adjacent rows are one business day apart) and BTC (essentially 100%) are clean; USDJPY
(83.3%, max gap 24d) and GBPJPY (81.5%, max gap 39d) are not, and neither contains a single
contiguous business-day run of ≥60 days — the source M1 exports hold 1251/1214 weekday
sessions where XAUUSD holds 1689, and the ≥100-move filter removes ~13% more. Every
lag-indexed object (100-lag BLUP, HAR rolling(5)/(22), the empirical ACF, the GJR Ĥ) treats
index lag as calendar lag, so those two series carry a systematic time-axis distortion; the
GBPJPY Ĥ = 0.211 that tops the claimed range is on the worst-affected one. The verdict is
unaffected — the null holds cleanly on the two contiguous series alone (encompassing t =
0.13/0.37/−1.54 on XAUUSD, 1.21/−1.41/−0.53 on BTC) — but "four independent series" should
read "two clean, two damaged". (Also minor: "log-MSE ranks the same models the same way" is
inaccurate — under log-MSE the α≤0.45 variant is best in 3 of 12 cells vs 1 under QLIKE;
immaterial, since its encompassing coefficients there are insignificant or negative.)

*Stage-2 decision: reasonable, and better supported than the report argues.* Zero best-cells,
zero positive incremental information against the standard toolkit with t-statistics centred
on zero at large n, and — from the verification's own α-scan — a hyper-rough band that the
data actively disfavours. Building a pre-registered stage-2 pipeline on this would have been
unjustified. The two data traps recorded in scoping.md §2 (MT5 1440-bar padding manufacturing
~340 phantom Sunday sessions per symbol; the 2017-04-15 Coinbase low = 0.06 tick inflating
BTC mean daily vol to 11.7%) are real and worth keeping.

**No implementable edge exists in this application.** Nothing here was carried to a trading
rule, correctly — and there is no forecasting improvement to monetise if it had been. If the
branch is written up at all, the finding is the *disconnect* (microstructural α and the daily
RV forecasting problem are causally decoupled at the observation scale, with HAR/RFSV already
spanning what survives), stated as an empirical result rather than as a corollary of P2
Prop. 1(iii) — and per scoping.md §7 that belongs in `notes/`, not in `applications/`.

## Process per problem

1. Attempt (Fable-5 agent): real construction/proof attempt, full literature grounding,
   explicit statement of what's proven vs assumed vs still missing.
2. Adversarial verification (separate Fable-5 agent, doesn't see the attempt's own framing
   uncritically): try to break every step, check against known counterexamples/impossibility
   results, check the result isn't just a relabeled known theorem.
3. Iterate if the verification finds a fixable gap; finalize (CONFIRMED / PARTIAL /
   STILL-OPEN-with-documented-obstruction) if not.
4. Commit to `notes/` (working) or `papers/` (finalized), update this file's status column.

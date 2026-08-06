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

## Process per problem

1. Attempt (Fable-5 agent): real construction/proof attempt, full literature grounding,
   explicit statement of what's proven vs assumed vs still missing.
2. Adversarial verification (separate Fable-5 agent, doesn't see the attempt's own framing
   uncritically): try to break every step, check against known counterexamples/impossibility
   results, check the result isn't just a relabeled known theorem.
3. Iterate if the verification finds a fixable gap; finalize (CONFIRMED / PARTIAL /
   STILL-OPEN-with-documented-obstruction) if not.
4. Commit to `notes/` (working) or `papers/` (finalized), update this file's status column.

## Survey area #6 — statistical arbitrage theory (added 2026-08-06, branch `problem7-statarb`)

`papers/statistical_arbitrage_survey.md`. New ground relative to the five earlier survey areas:
cointegration/OU optimal control, convergence-trading risk (Liu–Longstaff, Kondor), formal
no-statistical-arbitrage theory (Bondarenko → Rein–Rüschendorf–Schmidt; large-market asymptotic
arbitrage), plus a fourth sub-area found while reading — relative arbitrage in stochastic portfolio
theory (Fernholz–Karatzas–Ruf, Larsson–Ruf).

Four new open problems proposed and ranked; **top recommendation OP1** (break-even data-span theorem
for OU statistical arbitrage).

### OP1 attempt 1 — 2026-08-06, `notes/problem7_statistical_arbitrage/attempt1.md`

**(a),(b),(c) SOLVED with explicit matching constants; (d) REFUTED as posed and restated
(PARTIAL).** Not yet adversarially verified.

- **Lemma 1 (PROVEN, 3 independent numerical routes).** For `dY=−Ydt+√2dB` and *any* `α>β`, the
  full-cycle time is `E[T](α,β) = √(2π)(G(α)−G(β))`, `G(a)=∫₀^a e^{u²/2}du`. The two one-sided
  passage integrals telescope. This is the closed form of Bertram's series (his Thm 1 as restated
  verbatim in Holý–Černý), proved from the scale/speed measure rather than pattern-matched; it is
  what makes an *asymmetric* (mis-centred) plug-in policy tractable. Checks: vs Bertram's series
  ≤7.8e-16; vs independent two-sided quadrature ≤6.0e-13; vs direct MC of the traded OU, `O(√dt)`.
- **Theorem 1 (`s`-sufficiency).** The plug-in policy — and hence the realised rate — depends on
  `(κ̂,μ̂,σ̂)` only through `(ŝ,μ̂)` with `ŝ=σ̂/√(2κ̂)` the *stationary standard deviation*.
  Invariant under `(κ̂,σ̂)→(λ²κ̂,λσ̂)`. Verified as an identity to 6.7e-16. Not in the literature:
  Holý–Černý write both ingredients in their eqs (8)–(9) and then study `τ` and `σ²`
  mis-specification as two separate experiments.
- **Theorem 2 (isotropy).** `∇²_{(α,β)}Φ` at the optimum `= −(QΠ*/2)·I₂` **exactly**, with
  `Q(c)=a*/D*=2a*/(2a*−c)`; equivalently `Φ_AA=Φ_mm=−QΠ*`, `Φ_Am=0`. Proved by hand and
  symbolically in sympy (residual exactly the zero matrix once `G(a)=√(π/2)erfi(a/√2)` is
  identified), numerically ≤9.3e-8. Also re-proves analytically that the optimum over all `(α,β)`
  is symmetric (Holý–Černý infer this from contour plots).
- **Theorem 3 = OP1(a).** `R = Π̃*(c̃)[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)` with
  `𝒜 = Q(c)[¼Ψ′(c)²φ_s(κΔ) + φ_μ(κΔ)]`, `Ψ′(c)=a*−c/(a*(2a*−c))`, `φ_s(x)=x coth x`,
  `φ_μ(x)=(x/2)coth(x/2)`. Two structural corrections to what the survey expected:
  **(i) the `O(1/T)` upward bias of `κ̂` contributes NOTHING at order `1/T`** — the plug-in
  trader sits at the peak of the profit-vs-threshold curve, so the envelope theorem annihilates
  every first-order term, bias included. The entire shortfall is curvature × variance.
  **(ii) Corollary 5: `sup_c Ψ′(c) = 0.941569` (at `c=3.0385`), so the `ŝ` channel is ≤18.1% of
  `𝒜` at EVERY cost level** — the binding constraint is the long-run **mean** `μ̂`, not the
  reversion speed. `Var(μ̂)/s² = 4·Var(ln ŝ)` exactly, and the `ŝ` sensitivity is damped by `Ψ′²`.
  MC: 120 000 reps × 30 cells, `𝒜_emp/𝒜 → 0.976–0.994` at `κT=400`, residual halving with `T`
  (confirming `O(T⁻²)`); Richardson `2𝒜_emp(2T)−𝒜_emp(T)` = 1.3363/1.3080/1.3281/1.3146 vs
  `𝒜=1.3191` (all within 1.7σ).
  Supporting **Lemma 2** (exact, verified): `Var(log ŝ)=Δcoth(κΔ)/(2T)`,
  `Var(μ̂)/s²=Δcoth(κΔ/2)/T`; the sample sd is first-order efficient for `s` at every `Δ`.
- **Theorem 4 (self-protection).** `2A−c = 2ρD(a*(ĉ)) > 0` almost surely, so the realised rate is
  strictly positive for **every** training span, however short — the plug-in band never closes
  inside the round-trip cost. Hence the `h=0` break-even span is 0. Verified over 3.6M draws
  (float64 underflows in the far tail were each re-checked in 60-digit arithmetic: positive, down
  to `log₁₀Φ ≈ −3.9e5`). **Corollary 6 sharpens the survey's central methodological finding**:
  neither costs alone nor costs + plug-in estimation error on a correctly specified single OU
  spread can kill the edge, so "the edge died" must be (i) mis-specification (dominated by
  hedge-ratio error), (ii) selection over a pool containing non-mean-reverting candidates,
  (iii) finite trading horizon, or (iv) a hurdle rate.
- **OP1(b).** `κT*(δ) = 𝒜(c)/δ`; `𝒜(c)=1+(4/9)(3c/2)^{2/3}+…` (small `c`), `=c²/4+2+O(c⁻²)`
  (large `c`) — confirming the survey's `κT*≍c²` conjecture and fixing the constant. In calendar
  time for large `c`, `T*(δ)=(1/δ)[2/κ + c̃²/(2σ²)]`, the cost term being **`κ`-free**. Exact
  (non-asymptotic) break-even tabulated: `𝒜/δ` is conservative, exact to 3% at `δ=2%`, 13–20%
  high at `δ=10%`. **Practical punchline, and a second correction to the survey**: at realistic
  costs `𝒜≈1`, so `κT*≈1/δ` — a 5-day-half-life spread at 20bp needs ≈82 trading days for a 10%
  shortfall, not the 5.7 years the survey's §1.1.5 `±10%`-on-`κ` argument suggests (≈18× less).
- **OP1(c).** Local-asymptotic-minimax lower bound with the **same constant** `𝒜(c)`, via
  LAN + van Trees on the 2-d functional `(s·a*(c̃/s), μ)` with `I(s)=2κT/s²`, `I(μ)=κT/(2s²)`,
  cross term 0. So the plug-in MLE Bertram policy is first-order minimax optimal: no Bayesian,
  robust or shrinkage rule improves the leading term (and dim 2 < 3 rules out Stein). Scope: frozen
  policies, threshold class, first order only.
- **OP1(d) — REFUTED as posed.** Theorem 4 makes it impossible: in a pure-OU pool every selected
  spread has an a.s. positive rate, so no selection rule can produce a negative expectation. The
  phenomenon needs a **null** (non-mean-reverting) component. **Lemma 9 (null lemma, exact)**: for
  a martingale spread `E[PnL] = −(c̃/2)E[units traded] < 0` (verified: the gross term measures
  `0.009±0.018`, `0.024±0.036`, `−0.011±0.018`). Null bleed scales as
  `c̃^{2/3}σ^{1/3}τ^{1/2}T^{−1/3}` — the same cube-root cost law, by a different route. Null
  tail: `Tκ̂ ⇒` a Dickey–Fuller functional, `T`-invariant (medians 4.379/4.357/4.341 at
  `T=50/100/200`), exponential right tail rate **λ ≈ 0.239** measured (heuristic `1/4` from the
  `∫W²` small-ball rate `e^{−1/8ε}`). A Gaussian-max race against the signal side would give
  `ln N_cross ≈ 0.61·κT`, but that heuristic **fails at moderate `κT`** (the near-unit-root OU MLE
  is strongly right-skewed: measured `max Tκ̂` over 10³ signals at `κT=10` is 46.4, vs 24.5
  predicted) so it is only a lower bracket. **The simulated basket PnL is monotone INCREASING in
  `N` over five to six decades** for any distinguishable signal — direct simulation
  (`κT=20`: 1.30 → 17.87 as `N`: 30 → 10⁴) and an order-statistics resampling design up to
  `N = 10⁹` (`κT=10`: −0.22 → 4.94 as `N`: 10 → 10⁶, null fraction falling 1.00 → 0.66) — because
  the per-null bleed (~0.3) is 30–100× smaller than the per-signal gain (~15–22). **`N*` was never
  reached numerically.** Honest headline, opposite to the folklore the survey tried to formalise:
  **at fixed span, enlarging the search universe helps until `N` is exponentially large in `κT`**;
  what kills a pairs programme is `π₀→1` (no real cointegration in the universe) and `κT ≲ 5`
  (spreads indistinguishable from random walks — the null's own median `Tκ̂` is 4.36). The
  pure-null pool does show a genuine but *weak, logarithmic* winner's curse:
  `E[PnL]` = −0.099 (N=10) → −0.406 (N=10⁶), about −0.06 per decade.
- **Citation audit.** Holý–Černý arXiv:2102.04160 fetched and read in full: the survey's
  characterisation is CONFIRMED verbatim (Assumption 4 title and text; §5.2 is three figures of
  deterministic comparative statics at six hand-picked wrong parameter values; no estimator, no
  distribution, no rate, no break-even, no Hessian, no `s`-sufficiency). **New citation found
  during the attempt: Amaral, arXiv:2608.00885 (1 Aug 2026)**, "Optimal Trading of Microstructure
  Mean Reversion", independently obtains `R* = α s√(2/π)e^{−θ*²/2s²}` with `θ*(θ*−φ)=s²` — which
  translates to `a(a−c/2)=1`, exactly the **large-cost asymptotic** of the exact Bertram condition
  `c=2a−2D(a)` (agree to 1.5e-3 relative at `c=10`, 89% apart at `c=0.1`). Relevant to the
  survey's unresolved priority question for closed form (C); contains no estimation error, so OP1
  is untouched by it. Yu (2012) not fetched and **not load-bearing** (Thm 3 kills the bias term);
  the known-`µ` continuous-record bias `2/T` was re-derived here analytically and `≈4.2/T`
  measured for unknown `µ`.
- **Also found (Remark 4.1):** Theorem 4 is load-bearing on the trader knowing their own cost
  `c̃` exactly. Planning with `c̃_b < c̃_true` makes `2A − c_true` negative whenever
  `c̃_true > 2H`, so **under-estimating one's own cost is the one failure mode that can flip the
  sign** rather than merely shrink the edge — qualitatively unlike mis-estimating `(κ,μ,σ)`.
- **Open after this attempt**: `λ` analytically (demeaned DF small-ball); the extreme-value law of
  the near-unit-root OU MLE (the missing ingredient for a sharp `N*`); uniformity of the
  remainder as `c↓0` (the survey's own warning, and it was right); rolling re-estimation (should
  beat the minimax constant of the frozen class); finite trading horizon start-up correction;
  **hedge-ratio (`η`) error — now the sharpest open item in the programme**, since §6 leaves only
  four surviving explanations for observed edge decay and this is the biggest one; ergodic
  optimality of threshold policies (assumed in (c)); non-Gaussian spreads.

Two findings from the survey worth carrying forward independently of OP1:

- **Citation correction.** The commissioning brief attributed "no-statistical-arbitrage limit
  theorems" to Jarrow–Kchia–Protter; that 2011 SIAM J. Fin. Math. paper is *"How to Detect an Asset
  Bubble"* and has nothing to do with statistical arbitrage. Correct lineage is in §0 of the survey.
  Also corrected: Bondarenko's characterisation of no-statistical-arbitrage is an equivalence only in
  *complete* markets (Rein–Rüschendorf–Schmidt 2021 give an incomplete-market counterexample), and
  the widely-quoted "fourth axiom" of HJTW is actually the *modified* axiom of Jarrow–Teo–Tse–
  Warachka (2012).
- **Structural finding (VERIFIED-HERE, `research/problem7_statarb/`).** For an *exactly known* OU
  spread, no finite transaction cost eliminates the edge: `Π*(c) = √(2/π)·exp(−a*(c)²/2) > 0` for
  every `c`, with `a*(c)` the unique root of `c = 2a − 2√2·F(a/√2)` (F = Dawson). The frictionless
  rate is `σ√(κ/π)`; the leading cost penalty is `∝ c^{2/3}`; the large-cost decay is `≍ e^{−c²/8}`.
  Hence "the edge did not survive costs" is *never* a pure cost statement in a correctly specified
  model — it is a statement about estimation error, selection, or horizon. That directly reframes the
  xauusd_system Phase 1/2 conclusion. Priority for these closed forms is explicitly **not** claimed
  (Bertram 2010 is paywalled; see the survey's priority caveat).

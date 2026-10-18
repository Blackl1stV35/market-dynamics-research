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
| 7 | Break-even data-span theorem for OU statistical arbitrage (survey area #6, OP1(a)–(d)) | high tractability — every oracle-side ingredient is closed-form | attempt 1 adversarially verified 2026-08-06: **(a),(b) CONFIRMED; (c) CONFIRMED-as-sketch; (d)-as-posed REFUTATION CONFIRMED, (d′) PARTIAL as claimed; nothing REFUTED — but one real citation-audit failure (DOWNGRADED novelty/priority) and several cosmetic errors.** Every proof step re-derived by hand and every number rebuilt with fresh code that imports nothing from `op1_*.py` (erfi instead of dawsn, mpmath/brentq instead of the grid interpolant, different seeds): `research/problem7_statarb/verify_attempt1_part{A,B,C}.py`. **Lemma 1 CONFIRMED** — the ODE route (`u''−yu'=−1`, minimal solution `u'(y)=e^{y²/2}∫_y^∞e^{−v²/2}`) and the Borodin–Salminen speed convention `m=2dx/(σ²s')` both check out, the telescoping `∫_u^∞+∫_{−u}^∞=√(2π)` is exact, and the series↔closed-form identity re-derived by hand (`Γ(k−½)=(2k−2)!√π/4^{k−1}(k−1)!` collapses Bertram's coefficient to `√(2π)/(2^j j!(2j+1))`). Numerically: vs Bertram's series in 60-digit mpmath ≤**8.9e-16** on 7 asymmetric pairs; vs a genuinely analytics-free ODE/BVP integration ≤**2.6e-10**; vs an independent double quadrature ≤8.9e-16; vs direct MC of the traded OU, raw ratios 1.032–1.075 shrinking in `dt` and **0.99–1.01** once the BGK shift is applied to the *simulated* barriers (the equivalent, opposite-sign form of the attempt's own correction — which is stated and used correctly there). **Theorem 2 CONFIRMED** — Hessian re-derived by hand (the `d=nG'(α)` cancellation kills the `−2G'/d²+2nG'²/d³` pair; `(A,m)` picks up the factor 2 from `JᵀJ=2I₂`), re-verified symbolically by an independent sympy route (erfi from the start, no `collapse` substitution): residual **exactly** the zero matrix and both first derivatives exactly 0; numerically ≤**5e-9** (Richardson-extrapolated differences) at `c∈[0.01,20]`, `Φ_Am=0` to machine zero. The two facts the proof leans on were also checked: `sup_{A,m}Φ = Π*(c)` attained only at `(a*,0)` (grid excess ≤ −2e-8) and **no second stationary point** of `Φ` on a 900×900 `(α,β)` grid. **Lemma 2 CONFIRMED** — re-derived (`Var ρ̂=(1−ρ²)/n`, `Var v̂²=2v⁴/n`, delta method ⟹ `Var(ln ŝ²)=(2/n)(1+ρ²)/(1−ρ²)=2coth(κΔ)/n`; long-run-variance for the sample mean) and independently simulated at 60 000 reps: `Var(ln ŝ)` 0.006623/0.005065/0.001272/0.001242/**0.002719** vs predicted 0.006565/0.005104/0.001276/0.001252/**0.002705**, `Var(μ̂)/s²` 0.021330/0.019952/0.005030/0.004981/**0.010127** vs 0.021640/0.020104/0.005026/0.005002/**0.010207** (0.1–1.5%; the bold cell `T=200,Δ=0.5` is one the attempt never ran); MLE≡sample-moment equivalence and `bias(κ̂)T≈4.1–4.7` both reproduced. **Theorem 3 = OP1(a) CONFIRMED** — envelope step correct (`∂_uF=Φ_AΨ′=0`, `∂_mF=Φ_m=0` by evenness of `G(m+A)−G(m−A)`), so the `κ̂` bias really is annihilated at `O(1/T)`; the remainder's one dangerous term re-derived independently by Wick (`Cov(∫Z²,(∫Z)²)=2∫(∫γ)²≈8Ts⁴/κ²` ⟹ `E[um²]≈4/(κ²T²)`, `O(T⁻²)` not `O(T^{−3/2})` — correct); (H2) genuinely holds for the estimators used. Independent MC (60 000 reps/cell, fresh code, different seed): `𝒜_emp/𝒜` = 0.986/0.992/0.991/0.980/0.985/0.984 at `κT=400` across the six `(c,Δ)` cells, and **Richardson `2𝒜_emp(2T)−𝒜_emp(T)` lands within ±1.5σ of `𝒜` in all twelve pairs** (c=0.3: 1.3220/1.2971 vs 1.3191; c=1: 1.9095/1.9012 vs 1.8983; c=3: 4.2194/4.3081 vs 4.2639; the `Δ=1` cells reproduce the `φ_s/φ_μ` factors: 1.4356/1.4423 vs 1.4369, 2.0791/2.0642 vs 2.0928, 4.7030/4.8024 vs 4.7540). `R/Π̃*` matches the attempt's committed table to 5 decimals. **Corollary 5 CONFIRMED** — `sup_c Ψ′=0.941569` at `c=3.038547`, `max_c 𝒜/Q = 1.221638` over `c∈[1e−8,1e6]` ⟹ ŝ-channel ≤ **18.14%**, 6.09% at `c=0.3`, 21.20% at `κΔ=1` — every quoted digit. **Theorem 4 CONFIRMED** — identity verified to 1.7e-9 over 400 log-spaced `ρ∈[1e−4,1e4]` and over 240 000 fresh draws at `κT=2,5,20` (min `2A−c`=7.9e-3 at `c=3,κT=2`; zero violations, and with erfi arithmetic no float64 underflow at all); Remark 4.1 reproduced (`c̃_b=½c̃_true`, `ŝ=0.2` ⟹ margin −0.23 < 0, sign flip). **(b) CONFIRMED** — both asymptotic regimes re-derived by hand (`Q=1+a²/3+…`, `¼Ψ′²=a²/9+…` ⟹ `𝒜=1+(4/9)a*²`; `a*=c/2+2/c+…` ⟹ `𝒜=a*²−a*^{−2}=c²/4+2+O(c⁻²)`) and numerically (`𝒜(1e−4)=1.0012557` vs `1.0012552`; `𝒜(200)=10002.000000` vs 10002); the exact Gauss–Hermite break-even table reproduced to 3 digits in all six quoted cells; the `X4` calibrations reproduced (76/82/92/329/18 days); the large-cost calendar form `T*=(1/δ)[2/κ+c̃²/2σ²]` accurate to 0.1% at `c≈7–8` and 8% at `c≈1.6`, consistent with its stated `c≳5` scope. **(c) CONFIRMED as a sketch** — all the information arithmetic checks (`I(κ)=T/2κ`, `I(μ)=κT/2s²`, `I(s)=I(κ)(dκ/ds)²=2κT/s²`, cross term 0, and `(QΠ̃*/2s²)[Ψ′²s²/2κT+2s²/κT]=Π̃*𝒜/κT`), and Lemma 2's variances are exactly the Cramér–Rao bounds so attainment is real; but Hájek–Le Cam/van Trees are invoked rather than written out, and it inherits the two assumptions the attempt flags (frozen policies; ergodic optimality of thresholds). Unstated bonus: the same argument at spacing `Δ` gives the constant `𝒜(c,κΔ)`, which the plug-in also attains, so the result is not really continuous-record-only. **(d) refutation CONFIRMED and airtight** under the criterion OP1(d) actually poses (`R_i>0` a.s. + training-measurable selection + `Φ≤Π*` ⟹ positive expectation); scope note: it does **not** refute a finite-trading-horizon version, which the attempt itself lists as open (§10.4). **(d′) PARTIAL, as claimed, and every measurement reproduced**: null lemma `E[gross]` = +0.013±0.022 / −0.003±0.044 / −0.008±0.022 (0.6σ/0.1σ/0.4σ) with `E[net]≈−(c̃/2)E[units]`, 200 000 reps each; null tail medians 4.384/4.371/4.351 at `T=50/100/200` (attempt 4.379/4.357/4.341) and `λ̂` = 0.235/0.242/0.242 (mean-excess), 0.220/0.243/0.242 (survival fit); selection monotone increasing with fresh code (`κT=10`: 0.395→2.721, null fraction 0.956→0.816 as `N`:30→10⁴; `κT=20`: 0.482→16.264, 0.949→0.236) — no `N*` in range. The one step I actively tried to break — the claim that the null's trade count is *of order* `σ₀√τ/H` rather than its square (a quadratic-variation count gives the square) — **survives**: the right mechanism is Brownian local time at a *fixed* band, `D_{[−H,H]}(τ)≈L⁰_τ/2H`, and the measured log-log slope over a 16× range of `H` is **1.0099**. So `B ≍ c̃^{2/3}σ₀^{1/3}τ^{1/2}T^{−1/3}` stands. **DOWNGRADED — citation audit failure on Amaral arXiv:2608.00885.** The attempt read only the abstract and concluded Amaral's `θ*(θ*−φ)=s_G²` is "exactly the large-cost asymptotic … the correspondence is genuine and asymptotic only". Full PDF fetched and read here: Amaral says so *himself* in his introduction ("The band equation is the large-threshold asymptote of an exact first-order condition in the Dawson function, solved in Appendix B, at whose root the rate formula is exact"), and his **Appendix B has the exact result** — Prop. B.1 `E_{−θ}[T_{+θ}] = (√(2π)/α)∫₀^u e^{x²/2}dx = (π/α)erfi(u/√2)`, derived from scale/speed by *exactly* the `N(x)+N(−x)=1` telescoping Lemma 1 uses, and Prop. B.2's unique root of `u−γ=√2 D(u/√2)` (`γ=φ/s_G`), which is **verbatim** the survey's closed form (B) `c=2a−2D(a)`, with `R̃(θ_D)=αs_G√(2/π)e^{−u_D²/2}` **exact at that root** = verbatim closed form (C). Consequences: the `X3` cross-check ("89% apart at `c=0.1`") measures a formula Amaral explicitly labels an asymptote and explicitly discards below `γ≈0.28`; and the priority question the survey left open for (A),(B),(C) is now **settled against this repo** — all three are independently in Amaral, 1 Aug 2026. Also weakens Theorem 1's "not stated in the literature": Amaral's parametrisation by the single ratio `γ=φ/s_G` makes the *policy* half of `s`-sufficiency (`θ*=s_G u*(φ/s_G)=q(s)`) manifest; the estimation-theoretic Corollary 1.1 is still new. **No theorem depends on any of this** — Lemma 1's *asymmetric* case is still beyond Amaral's symmetric Prop. B.1, and Amaral contains no estimation error whatsoever, so OP1 itself is untouched — but the write-up must be corrected. **DOWNGRADED — mis-citation in Theorem 2's parenthetical.** Holý–Černý state `b*=−a*` for the *unconstrained* problem (4) as known ("The optimal solution (a\*, b\*) is known to satisfy the property b\* = −a\*", §3); the contour-plot sentence the attempt quotes belongs to the *risk-constrained* problem (6) ("suggests that **even in case (6)**, the symmetry condition is satisfied", §4.3) — the ellipsis hides "even in case (6)". Theorem 2's analytic symmetry proof is clean but is not filling the gap described. Everything else in the citation audit **CONFIRMED verbatim** from the fetched Holý–Černý PDF: Assumption 4's title *and* text, Bertram Thm 1's `Γ(k−½)` series, eqs (8)–(9), §5.3's `η` passage, "The optimal solution (a\*, b\*) is not known explicitly … and thus it is obtained numerically", and that §5 contains no estimator, distribution, variance, bias or rate. (Nuance for the survey, not the attempt: H–Č's abstract and Algorithm 1 call (4) "the convex optimization problem", so the survey's "strict monotonicity also gives uniqueness … which the sources above obtain only numerically" is slightly overstated.) **Technical/cosmetic:** (i) hypothesis (H1)'s literal moments (`E[u²]`, `E[u⁴]`) are stronger than needed and delicate — `ŝ²=v̂²/(1−ρ̂²)` has a right tail generated by `ρ̂→1` so the raw moments need not exist; the proof only ever uses truncated moments on `E_ε` plus `|F|≤Π*` off it, so it goes through, but (H1) should be restated with truncation (empirically invisible: 0 draws with `ρ̂≥1` in 400 000 at `T=25/50/100`, Hill tail indices 22/32/46). (ii) `op1_check_curvature.py` printed two wrong asymptotic labels (`1+(3c/2)^{2/3}/3` for `1+(4/9)a*²`, and `1+c²/4` for `2+c²/4`) — corrected in this pass, no stored number changes; `attempt1.md` and `op1_tables.py` were already right. (iii) `op1_check_lemma1.py`'s docstring calls the MC "Euler–Maruyama"; it is the exact Gaussian transition. (iv) §6 lists five surviving explanations, §10.5 and the original ROADMAP entry say four. (v) "over 3.6M replications … `2A−c>0` in every draw" — the T3 grid records only `frac(R≤0)` (1 draw in 120 000 in one cell), `min(2A−c)` only in T4b; the identity is analytic and was verified directly here, so the claim is true but is not what the committed script checked. (vi) framing: the punchline `κT*≈1/δ` ("82 trading days") is about the *expected long-run rate*, not about the variance of realised PnL over a finite horizon or the probability of a losing period — the attempt flags the finite-horizon gap in §10.4 but the punchline does not carry the caveat. (vii) the "envelope theorem annihilates the bias" headline is correct but the mechanism is the standard plug-in-at-an-optimum/Danskin phenomenon; the new content is the exact constant `𝒜(c)`, not the vanishing. **Reproducibility:** `op1_check_curvature.py` re-run regenerates its committed JSON bit-for-bit; every table quoted in `attempt1.md` is present and consistent in the committed JSONs. **Net:** the repo now holds a genuine, independently verified theorem (Lemma 1 + Thms 2–4 + Cor. 5,7 ⟹ `R = Π̃*[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)` with `𝒜` elementary and explicit), new relative to everything reachable (Holý–Černý and Amaral both have zero estimation theory; six fresh literature searches found no plug-in analysis of a Bertram policy), and directly testable in an applied setting. Open exactly as the attempt says: `λ` analytically, the near-unit-root extreme-value law, uniformity as `c↓0`, rolling re-estimation, finite trading horizon, **hedge-ratio (`η`) error**, ergodic optimality of thresholds <br><br>**ATTEMPT 2 (hedge-ratio error), 2026-08-07/09/10, branch `problem7-statarb-hedgeratio`, note `notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md`.** Closes attempt 1's open item 5 (**hedge-ratio (`η`) error**), the item attempt 1 itself called the sharpest open question in the programme. **Headline:** Engle–Granger hedge-ratio error enters at **two** orders at once. Super-consistency (`|β̂−β₀| = O_p(1/T)`) is *exactly* cancelled by the `I(1)` regressor's `O_p(σ_B√T)` displacement at the moment trading starts, so there is a **static channel at the same `1/T` order** as OP1's own, constant `ℬ = Q(c)[2φ_μ(1−χ²) + (2+g₁)χ²]`, which is `1.64–2×` the *entire* attempt-1 shortfall at every cost level and up to `11×` for correlated legs; and a **new `κτ/Θ²` dynamic channel** with no attempt-1 analogue, constant `𝒞 = QΓ₂/2`, that depends on the *trading* horizon. Everything collapses back into attempt 1's own shape, `R = Π̃*[1 − 𝒜_eff/(κT)]` with `𝒜_eff = 𝒜 + ℬ + 𝒞·(τ/T)` — one curvature number `Q(c)` times four additive variance channels, the hedge-ratio part carried by universal Brownian constants `g₁ = 10.7583`, `g₃ = 197.129`, `g₂ = 2` exactly, with the **exact identity `g₄/4 + g₅ = g₂ + g₁`** (Theorem 4, explicit antiderivative + independent `sympy simplify → 0`) collapsing the whole static penalty onto `g₁`. Consequences: the location channel's share rises from attempt 1's `≥81.9%` to `≥93.1%` (the `κ`-vs-`μ` inversion is *reinforced*, not overturned); attempt 1 cut the survey's data requirement `18×` and hedge-ratio error puts `8.3×` of it back; **self-protection survives in sign but not in rate** — cumulative PnL `→ +∞` a.s. for *every* training draw, but the rate decays like `τ^{−1/2}` and interim drawdown is a.s. unbounded, which reconciles attempt 1's Theorem 4 with Holý–Černý's "unbounded losses" warning as statements about *different* quantities. **Status:** proven — Props 1,2,3,5, Thm 4, Cor 4.1, Prop 6 at `χ=0`, Thm 9(a),(c) and 9(b)-as-scaling. Numerically supported but NOT proven — the adiabatic hypothesis (H3) and hence Thm 7/Cor 8/9, the leading-coefficient claims for `ℬ,𝒞`, and the corrected 9(b) prefactor. Not derived — the `Δ`-dependence of the `χ²` channel, a minimax lower bound, Conj 11 (FM-OLS/DOLS should kill the whole `χ²` part). **2026-08-10 pick-up session** (after a crash left two MC experiments unrun): ran them, added a 7th route to `g₁…g₅` using neither the KL eigenvalues nor any Monte Carlo, added the first numerical test of Theorem 9 — and found **three errors, one of them a refutation**: (i) §8's display of `ℬ` dropped a `2χ²` (10–14% understated; scripts were unaffected, they build `ℬ` from `Γ₀+2Γ₁`), (ii) Conj 11's dynamic-reduction factor at `χ=0.8` was `2×` the static factor by slip (`24.6×` → `9.14×`), (iii) **Theorem 9(b)'s prefactor `N(τ) ≍ |e|σ_B√τ/Ĥ` is REFUTED** — the `|e|`-dependence is *inverted*, because the traversals are supplied by the OU's own oscillation while the wander parks the spread near the band, giving `E[N] ≈ ρ*w_eff√(2τ/π)/(|e|σ_B)` with `w_eff` recovered as `1.602`/`1.672` from two independent arms. The `√τ` scaling, and 9(a)/(c), stand. <br><br>**ADVERSARIAL VERIFICATION of attempt 2, 2026-08-10 — CONFIRMED, with one DOWNGRADE (Theorem 7 at `χ ≠ 0`) and four cosmetic corrections.** Independent rebuild `research/problem7_statarb/p7_hr_adversarial_verify.py` (+ `_results.json`), which imports **nothing** from `op1_core.py` or any `p7_hr_*.py`: `G` from `erfi` not `dawsn`, a fresh `a*(c)` solver (margin fixed point + asymptotic `D`-series above `c = 4`, stable to `c = 10⁶` where the erfi form overflows), a fresh Simpson-quadrature path MC, a fresh OU+I(1)+OLS training MC with new seeds whose exact-transition covariance is cross-checked against a brute-force fine grid, and fresh trading MCs. **Every proof step re-derived by hand.** **Props 1–3, Theorem 4, Cor 4.1, Props 5–6, Theorem 7 at `χ=0`, Cors 8–9, Theorem 9 — all CONFIRMED.** Prop 1's Itô argument checks line by line (the `+χσσ_B T` covariation really does convert `(Λ⁺−2)/2` into `Λ⁺/2`), and — a cross-check the note does not make — the limit law is *exactly* the classical Phillips form `T(β̂−β)⇒(∫B̃_v dB_u+Δ_vu)/∫B̃_v²` with the one-sided long-run covariance `Δ_vu = ∫₀^∞ E[σ_BẆ^B_0 Z_h]dh = χσσ_B/κ`, so the `+χ` is the textbook endogeneity term, not a free parameter. Prop 2's two exact cancellations re-derived (`E[V(1)ζ|W^c] = J^{-1/2}∫₀¹W̃ dr = 0`). Prop 3's KL derivation re-derived (`K·1=0` forces Neumann at *both* ends ⟹ cosines, `λ_k=(kπ)^{-2}`; `Σλ=1/6`, `Σp²=1/3`, `Σpq=−1/6`), `g₂=2` from `S₁u=−2(log L)′`. **The one link in the chain to Prop 3 that had only Monte-Carlo support — the three Isserlis reductions, which the note checked “to 3–4 digits” by bivariate-normal MC — is now PROVED symbolically** for a *general* centred bivariate normal (sympy MGF; residuals against the note's `A=B=S₁, C=S₂` forms are exactly `0`), so `Var P = Var Q` becomes a consequence rather than an input. Theorem 4 re-derived by hand in full (the `p=tanh(u/2)` reduction, the three-bracket split, `f = −u²/4 − 1 + 2tanh(u/2)/u`, both boundary limits) and re-verified at 50 dps on a different quadrature partition: pointwise `|Ψ−(Lf)′| ≤ 2.9e−50`, `∫₀^∞Ψ = 1.2e−56`, `g₄/4+g₅−g₂−g₁ = 0` exactly. All five constants (plus `g₆` and `E[1/J²]`) reproduced to `2e−17` relative by that quadrature and to `0.3–1.8σ` by a fresh 300 000-path Simpson MC with Richardson in `1/n_steps`. **C1–C6 reproduced from scratch** (`Θ=1600`, new seed): `E[𝐄] = 2.682±0.030` vs `χg₁/2 = 2.690` (so the pre-crash `χ/2 = 0.25` is refuted by ~80σ), `Γ₂ = 20.41±0.36` vs `20.39`, `Γ₀ = 3.823±0.083` vs `3.846`, `Γ₁ = 0.4196±0.0162` vs `0.4218`, **the tripling `ΘE[m̂²]/2 = 2.928±0.045` vs `3.000` at `χ=0` and `5.681±0.101` vs `5.690` at `χ=0.5`**, and Prop 5's deficit `1.988±0.023` vs `2.000` and `3.032±0.033` vs `3.028`; the `Θ=400` cells sit 2–4% low exactly as the attempt reports. Cor 8's bracket re-scanned over 12 decades of `c`: `ℬ/𝒜 ∈ [1.6371, 2]`, minimum at `c = 3.041`, `sup_c Ψ′ = 0.941569` at `c = 3.0385`. Every derived number reproduced: `ℬ/𝒜 = 1.878/4.404/8.344/10.997` at `χ=0/0.5/0.8/0.95`, crossovers `τ/T = 0.3718/0.4600/0.5018`, the `12.3%/23.8%/64.0%` split, `𝒜_eff/𝒜 → 8.379`, the whole §9 calibration table (76/226/630, 82/242/671, 92/267/736, 329/973/2706, 18/53/145 days), Conjecture 11's four reduction pairs, and `E[𝐄⁴]/E[𝐄²]² = 4.826`. Both isolated channels re-run on independent draws and both ratios converge to 1 (static `1.0010`/`0.9984` at `Θ=25600`; dynamic `1.0033`/`0.9961` at `λ=1e−5`). Every table in §11.3/§11.5/§11.6/§11.7 matches its committed JSON exactly. **Theorem 9(b)'s corrected prefactor CONFIRMED and strengthened.** The note had two wander levels; a fresh trading MC at **four** (`d = 0, 0.05, 0.10, 0.20`) gives `N/√τ · d = 0.626/0.666/0.686` (spread **1.095×** over a 4× range of `|e|`) against the refuted law's `N/√τ / d = 255.6/66.0/17.2` (spread **14.8×**): the `1/|e|` law is right and the published `|e|` law is wrong by more than an order of magnitude. Implied `w_eff = 1.58/1.68/1.73`, consistent with the note's `1.602`/`1.672` but **drifting ~9% across the range**, so the occupation-time law is a ~10% law, not an exact one. **DOWNGRADE — Theorem 7 / (H3) at `χ ≠ 0` omits a first-order-in-`e` channel.** (H3) is *exactly* right about the decomposition (`X̂ = X − eP^B` is the same OU `(κ,σ,s)` plus a wander, identically — worth stating, because the natural objection, that the traded process has local volatility `σ_eff²=σ²−2eχσσ_B+e²σ_B²` and therefore loses an extra `Qχ²g₁/(2Θ)`, is *wrong* as stated), but the band-crossing rate of *OU + correlated wander* is not that of *OU + independent wander*, and the difference is **linear in `e` and proportional to `χ`** — a channel that cannot appear in Theorem 7, which depends on `e²` only. Measured directly by a common-random-number sign test at `χ=0.5`: the realised rate with `v=+0.10s` exceeds that with `v=−0.10s` by `1.14%/3.73%/5.96%` of the oracle rate at `κτ=16/64/256` (`z = +6.8/+37.7/+121.5`), and by `7.29%/11.61%/10.69%` at `|v|=0.20s` (`z` up to **+230**). The effect collapses onto the single variable `ψ = e²σ_B²τ/s² = d²κτ` (the two `|v|` arms agree to 1–2% at matched `ψ`), vanishes identically at `χ=0` (both because the wander is then independent of the OU driver and because `E[e]=0`), and asymptotes to the local-volatility value `2Qχ|v|/σ`. Since `E[e]` has the sign of `χ`, the trader lands on the **unfavourable** side: **Theorem 7 under-states the `χ²` static penalty**, by `≈ Qχ²g₁f(2Γ₂λ)/(2Θ)` with `f` rising from ~0 to 1. At the note's own cells that is `~1e−4` against a `~2e−2` shortfall at `Θ=400` (invisible, and consistent with §11.6's `+0.80σ`) but a few tenths of a percent at `Θ=100` — so **§11.6's attribution of the residual `10–14%` (H3) gap at `χ=0.5, Θ=100` *solely* to the start-up transient is incomplete**: a second mechanism is now demonstrated at 230σ, it is exactly zero at `χ=0` (where the measured gap is indeed only `0–3%`, which a start-up transient would not explain), and it is not in the theory at all. It does *not* touch any `χ=0` result, `ℬ` and `𝒞` remain the correct leading coefficients of the channels they do describe, and this is a new open item rather than a refutation — but the note's “the leading-order formula is conservative” should be read as established at `χ=0` only. **Self-protection: no counterexample, and a sharper statement.** The margin `2ŝa*(c̃/ŝ)−c̃ = 2ŝD(a*(c̃/ŝ))` is positive over 12 decades of `ŝ` (min `9.4e−12` at `ŝ=1e−6`, zero violations) and — new — **vanishes quadratically, `≈ 4ŝ²/c̃`, matched to 4 digits**, which is the quantitative content of attempt 1's “toothless in the far tail”. The only way found to break Theorem 9(a) is the note's own excluded §12.8 cost channel: if a wrong `β̂` makes the realised round trip cost `c̃(1+δ_c)` while the trader plans on `c̃`, the margin becomes `2ŝD(a*(c̃/ŝ)) − c̃δ_c`, **negative for `ŝ < c̃√δ_c/2`** — a real mechanism (9(a) is not robust to an arbitrarily small cost perturbation) but a 33–82 sd event at `Θ=100`, so practically irrelevant. **Cosmetic corrections.** (i) §3's `m̂ := m₀ − ν₀ = (μ̂−μ)/s`: the second equality is false — `(μ̂−μ)/s = m₀ − eP̄^B/s`, and the object that equals `m₀−ν₀` is `(μ̂ + eP^B_0 − μ)/s`, the centre offset at `t=0`; every script uses `m0 - nu0`, so no number moves. (ii) §12.8's excluded cost coefficient `−E[|𝐄|]σ/(2D*κσ_BT|β₀|)` is missing a factor `c = c̃/s` (the relative rate change for a relative cost perturbation `δ_c` is `−cδ_c/(2D*)`). (iii) §13's artefact line calls Theorem 9(c) “the `√τ` drawdown growth”; the measured log-log slopes are `+0.276`/`+0.371` (and `+0.344` here at `d=0.20`) — a power law well below `1/2`. 9(c) *as stated* (a.s. unbounded) is untouched, but `√τ` is not the measured exponent. (iv) §11.1's “seven mutually independent routes” over-counts: routes 2 and 3 are the same integrand under two quadratures and the Isserlis row is an ingredient, not a route; there are ~4 genuinely independent routes plus the binomial series for `g₁`. This pass adds a fifth and, more usefully, closes the Isserlis step exactly. Also §11.2's “the deficit falls by 5.0× and 8.7×” reads as if it were the residual-variance deficit of the row above it; it is `Γ₂`'s. **Remainder order.** Theorem 7 says “h.o.t.” where attempt 1 could say `O(T⁻²)`; that is correct and necessary — Prop 1 carries an `O_p(Θ^{−1/2})` *relative* remainder, so the expansion is `1/Θ + O(Θ^{−3/2})`, which is exactly the 2–5% seen at `Θ=400` throughout, and the note should say so. **Citation audit.** No load-bearing citation is wrong and the classical inputs check out (Prop 1 reproduces the Phillips endogeneity term exactly). But §14's “no literature search was repeated” leaves two live related-work items, found by six searches here: **(a) Clegg & Krauss (2018), *Quantitative Finance* 18(1), “Pairs trading with partial cointegration”** — a spread that is *a mean-reverting component plus a random walk* is precisely `X̂ = X − eP^B`, with an MLE, an LR test and an R package (`partialCI`); attempt 2's Theorem 9 is in effect the trading theory of a partially cointegrated spread whose random-walk share is *induced by estimation error* rather than intrinsic, and their “proportion of variance attributable to mean reversion” is the natural estimator of the note's `e²σ_B²τ/s²`. **(b) the NYCU / *Computational Economics* line** (Comp. Econ. 64(5) 2717–2745, 2024; RQFA 2024; Comp. Econ. 2025) on VECM pairs trading, which corrects thresholds using an *asymptotic mean* instead of the training-window sample mean — mechanically the same “endpoint contamination” phenomenon as `ν₀`, but deterministic, with no variance, no rate in `T` and no hedge-ratio channel. Neither contains an estimation-error expansion of the profit rate, so **the novelty claim survives**, but both belong in §14. **Net:** attempt 2 is sound. Everything at `χ=0` is confirmed at every level (hand proof, symbolic algebra, high-precision quadrature, three independent Monte Carlos); the `χ≠0` rate theorem is confirmed as to its constants but is now known to be *missing a term*, in the unfavourable direction — the single most important thing this pass adds. |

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

### OP1 attempt 1 — adversarial verification, 2026-08-06

Full outcome is in the problem-7 row of the table above. Scripts:
`research/problem7_statarb/verify_attempt1_partA.py` (closed forms, symbolic isotropy, exact
break-even, Theorem 4 identity), `..._partB.py` (Monte Carlo: estimator variances, the `1/T`
expansion, self-protection, direct simulation of the traded OU, the null lemma / `λ` / bleed
scaling, selection monotonicity), `..._partC.py` (counterexample hunting: `sup Φ ≤ Π*`, second
stationary points, the `𝒜/Q ≤ 1.2216` bound, the (H1) moment stress test) — none of them import
anything from `op1_*.py`.

**Headline: nothing REFUTED; (a) and (b) CONFIRMED, (c) CONFIRMED as a sketch, the (d) refutation
CONFIRMED and airtight at the criterion OP1(d) poses, (d′) PARTIAL exactly as claimed.** The
Richardson-extrapolated shortfall constant matches `𝒜(c,κΔ)` within ±1.5σ in all twelve
independent `(c,Δ,T)` pairs.

**The one substantive correction — priority, and a citation-audit miss.** The attempt's §11
characterises Amaral (arXiv:2608.00885, 1 Aug 2026) from its abstract alone. Its **Appendix B**
(fetched and read in full during this pass) contains, exactly:

- **Prop. B.1** — `E_{−θ}[T_{+θ}] = (√(2π)/α)∫₀^u e^{x²/2}dx = (π/α)·erfi(u/√2)`, derived from the
  scale and speed densities by *precisely* the `N(x)+N(−x)=1` telescoping that Lemma 1 uses
  (symmetric case only);
- **Prop. B.2** — the unique root of `u − γ = √2 D(u/√2)`, `γ = φ/s_G`, `D` = Dawson, which is
  **verbatim the survey's closed form (B)** `c = 2a − 2D(a)`; and `R̃(θ_D) = α s_G √(2/π) e^{−u_D²/2}`
  **exact at that root** = **verbatim closed form (C)**.

Amaral labels his main-text `θ*(θ*−φ)=s_G²` as the large-threshold asymptote of B.2 himself. So the
survey's §1.1.1 priority question is now settled: **(A), (B) and (C) are all in the literature,
independently, as of 1 August 2026, and priority should not be claimed for any of them.** The
survey's §1.1.1 priority caveat and the attempt's §11 should be updated accordingly. *Nothing in
OP1 changes*: Lemma 1's asymmetric case remains outside Amaral's symmetric Prop. B.1, and Amaral
contains no estimator, no distribution, no rate and no break-even — the estimation-error layer OP1
attacks is untouched by him, and by everything else reachable in six fresh literature searches.

**Verified net position.** The repo does now hold a genuine, adversarially verified theorem:
`R = Π̃*(c̃)·[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)`, `𝒜 = Q(c)[¼Ψ′(c)²φ_s(κΔ) + φ_μ(κΔ)]`, all pieces
elementary, with a matching first-order minimax constant, the bias-free-at-first-order structure,
and the `≥81.9%`-is-the-mean-channel corollary. It is falsifiable in an applied setting: it predicts
a specific, measurable relation between training span and realised out-of-sample rate, and its
practical corollary (`κT* ≈ 1/δ`, so ~80 trading days for a 5-day-half-life spread at 20 bp) is
directly checkable. Two caveats to carry into any such test: the result is about the **expected
long-run rate**, not about the variance of realised PnL over a finite trading horizon (§10.4 open),
and Theorem 4's self-protection covers mis-*estimating* a correctly specified OU, not the spread
failing to be OU — so **hedge-ratio (`η`) error remains the sharpest open item in the programme**.
*(Superseded on the last point by the real-data test below: `η`-error is no longer the whole of the
open item, because the specification failed on instruments that have no hedge ratio at all.)*

### OP1 — pre-registered REAL-DATA test of the theorem, 2026-08-06, branch `applications/problem7-statarb-test`

Pre-registration `applications/problem7_statarb_test_preregistration.md` (frozen at `5ef1c7c`,
before any profitability number existed); results `applications/problem7_statarb_test_results.md`;
scripts `research/problem7_statarb/p7_realtest_*.py`; raw output
`applications/problem7_statarb/results/`.

**Verdict: REFUTING — of the OU model's applicability to these instruments, not of the theorem**
(the pre-registration's own wording; §11 fixes that reading in advance). Triggered on the first
REFUTING branch: pooled `ρ̄(T) ≤ 0` at 8 of 8 spans with the N1 90 % CI excluding positive values
at 8 of 8 (criterion ≥ 5 of 8), under both the frozen block-72 construction and the deviation-D1
halves construction. The second branch (positive P2a slope) did **not** fire: the pooled slope is
`+0.035`, but the increment-permutation placebo p for a positive slope is 0.283.

**Instrument, chosen to remove the confound the theory does not cover.** `b = c2 − c1` for CL, HO,
RB, NG — contractual `(+1, −1)` weights on two contracts of one underlying, **no hedge ratio
estimated anywhere**, TAS-eligible on Globex so "execute at the official settlement" is a listed
order type. 564 pooled anchors on the held-out last 60 % of each series. `T ∈ {40…1000}`,
`τ = 504`, 999 N2 permutations at four cost arms, 999 N3 OU paths.

**Prediction by prediction.** (i) FAILS — pooled `ρ̄` is −0.0054 to −0.0066 sd/day at every span,
i.e. −0.16 to −0.19 × the oracle rate; 3 of 4 instruments lose at every span. (ii) FAILS
directionally — pooled slope positive, negative only for CL — but is not significant against the
placebo, and the placebo itself produces a *negative* slope 66.5 % of the time (Lemma 9: a longer
window inflates `ŝ`, widens the band, cuts the cost bleed), so "more data helped" is not evidence
of a `1/T` law. (iii) VACUOUS, not failed: `â = −β̂/P̂` is a break-even span only when the fitted
asymptote `P̂ > 0`, and `P̂` is negative for HO/RB/NG; the N1 interval on the pooled ratio is
[−9.3, +2.4] and the `κ_eff`-bandwidth arm moves the point estimate across 0.59–1.12. (iv) FAILS —
pooled `Δ_μ − Δ_s = −0.00087`; `Δ_μ` is itself *negative* for HO/RB/NG, i.e. estimating the
spread's mean from 100 days beats estimating it from 1000, the signature of a drifting level and
the empirical shadow of attempt1 §10.3 (rolling re-estimation).

**The attribution is clean, and that is what the design existed for.** The identical pipeline on
parametric-OU paths matched to the same four instruments (N3, 999 draws) is positive at every span
in **999/999** draws and reproduces the shape of the pre-registration's own synthetic V1 curve; it
stays positive in 1.000 of draws under four different reversion-speed matches. So `τ = 504`, the
forced terminal liquidation, the overlapping anchors, the handover accounting, the published costs
and the estimator are all exonerated by construction. Meanwhile **gross (pre-cost) PnL is negative
at every span for HO, RB and NG** — a zero-cost trader loses on three of four — which also
eliminates Remark 4.1 (under-estimating one's own cost), the only mechanism in the theory that can
flip the sign. Theorem 4's self-protection is present and verified (`2H > c̃` in all 384
cross-checked cells, `H/c̃ ∈ [2.7, 16.2]`); it simply does not help, because the losses are
directional. **Corollary 6's attribution logic is therefore CONFIRMED as an empirical instrument**:
costs and plug-in estimation error were both eliminated by measurement, leaving mis-specification.

**Two mechanism numbers.** (a) The real spread crosses its own Bertram band **4–16× less often**
than an OU with a matched reversion speed would (10–49 predicted reversals per 504-day window
versus 1.3–5.5 observed; ratio 0.06–0.27 under `κ_eff`, 0.06–0.16 under `κ_lag1`). The policy is
in the market 96–99 % of the time, so realised PnL is the level drift of an unfinished trade, not
an ergodic rate. (b) **On 50 % of CL's and 81 % of HO's 1000-day training windows the exact
Gaussian OU MLE returns `ρ̂ ≥ 1`** (median `ŝ_MLE/ŝ_sample` = 1 124 and 1 608, verified against
direct OLS to 1e-12). Lemma 2 says the sample sd and the MLE are interchangeable under a true OU;
that they differ by three orders of magnitude here is itself the finding — and it makes
`ŝ_MLE/ŝ_sample` a free, pre-trade specification test that would have condemned two of these four
instruments before any backtest.

**Robustness.** 14 of 16 arms keep the sign, including both horizons, both anchor steps, both eras,
2020-excluded (worse, not better), all three alternative cost levels, forced-liquidation rolls and
the log-ratio spread. The AR(1)-MLE arm flips the long-span sign, but only because the degenerate
`ρ̂ ≥ 1` fit widens the band to infinity and the policy stops trading (12 % of oracle, achieved by
not participating). The screening-era replication is pooled-positive but not significant (0/8
Holm) **except NG, which is positive at all 8 spans with 8/8 Holm rejections and a negative
slope** — one genuine partial corroboration, in one instrument, in the earlier era, recorded as
such.

**Consequence for the programme.** `SYNTHESIS.md` next-step 5 names hedge-ratio error as the
outstanding mis-specification. This test had **no hedge ratio anywhere** and the OU specification
failed anyway. **The open item is therefore strictly larger than `η`-error: the univariate spread
dynamics are themselves the problem**, and a theory of hedge-ratio error alone would not have saved
this trade. Concrete deliverables: a pre-trade band-crossing-rate diagnostic the theory does not
currently supply; the `ŝ_MLE/ŝ_sample` specification test; and the promotion of attempt1 §10.4
(finite trading horizon) from "acknowledged open" to first-order in practice — `κτ = 11–43`
e-foldings is *not* the same as enough band crossings, and the two come apart exactly when the
process is not a single OU. Scope: one asset class; the microstructure regime (Amaral's, where `κ`
is in minutes and the horizon in days) is where this test is worth repeating.

*(The two bolded claims in the paragraph above — "the open item is strictly larger than `η`-error"
and "the univariate spread dynamics are themselves the problem" — are **withdrawn** by the
adversarial verification below.)*

#### OP1 real-data test — adversarial verification, 2026-08-06 → **DOWNGRADED**

Independent rebuild: `research/problem7_statarb/p7_realtest_adversarial_verify.py`
(+ `applications/problem7_statarb/results/adversarial_verification.{json,log}`); write-up in §10 of
`applications/problem7_statarb_test_results.md`; every number in §10 asserted against the committed
JSON by `research/problem7_statarb/p7_realtest_adversarial_verify_doc.py` (passes). The reproduction half imports **nothing** from
`engine.py`/`p7_realtest_lib.py`: it re-reads the CSVs, re-types the §6 cost model and §3 screening
constants from the *pre-registration text*, gets `a*(c)` by direct quadrature of `∫₀^a e^{u²/2}du`
plus bisection (no `dawsn`, no `erfi`), and runs a plain-loop backtest — a third implementation
after `p7_realtest_crosscheck.py`'s.

**Everything reproduces.** The entire `ρ̂(T)` table to every printed digit; anchor counts
211/145/62/146; gross PnL / cost / trades-per-year / time-in-market; observed reversals
2.7/1.3/3.7/5.5 and the predicted 10.0/44.3, 11.4/17.7, 46.0/22.8, 36.5/49.3; `a*` =
0.436/0.537/0.366/0.267 and the whole §6 cost table; the Lemma-2 divergence table (median
`ŝ_MLE/ŝ_sample` 1 124 / 1 608, `frac(ρ̂≥1)` 0.502 / 0.814); N2 `frac(slope<0) = 0.6647`; N3
`frac(ρ̄>0) = 1.000` and `frac(slope<0) = 1.000`; pooled slope +0.03483 with p 0.283/0.718; P1–P4,
placebo size 0.049, N3 SSE-winner counts, the 16-arm robustness table; `p7_realtest_verify_doc.py`
passes. **The committed null draws are byte-reproducible from the frozen seed** (`max abs diff =
0.000e+00` on N2/N3 replications 0 and 5), so the JSON really is the output of the committed code.
**No look-ahead** (screening constants strictly prior; the `get_sample` centring is a genuine no-op —
the independent rebuild uses the uncentred raw series and gets identical numbers; the handover flag
is calendar-known). **Costs are conservative, not optimistic** (HO/RB charged the $0.001/gal EIA
publication grid, 10× the $0.0001/gal contract tick). **The null validation was genuine**: §8's
V0–V4 ran on synthetic ground truth before any PnL existed and V2 *rejected* an anti-conservative
interval (percentile block bootstrap, coverage 0.64–0.79 vs nominal 0.90) instead of shipping it.

**DOWNGRADE A — the traded series is not the modelled series, and it is a unit-root process. This
reverses the attribution.** §3 gated on an ADF test of the level `b = c2−c1`, but §5's primary rule
**zeroes `Δb` on handover days**, so PnL is generated by `g = b₀ + Σ Δb·1{not handover}`. On the
held-out sample `g` **fails to reject a unit root in all four instruments** (ADF p = 0.216 / 0.923 /
0.734 / 0.132 for CL/HO/RB/NG) while `b` rejects at 4.6e-12 / 2.3e-6 / 3.7e-8 / 9.1e-15. The level
barely moves over the hold-out (+0.39 / −0.02 / −0.24 / +0.03) while `g` drifts −14.40 / −1.40 /
−0.82 / −6.15 — the mirror image of the cumulative roll jump. Decomposing
`E[Δb_t|b_{t−1}] = α_c + β_c(b_{t−1}−μ)` by day type, `β_non-handover` = **−0.345 (t −33.5) CL,
−0.0192 (−6.2) NG, −0.0026 (−0.95) RB, +0.0053 (+1.30) HO** against `β_handover` = −0.526 / −0.476 /
−0.636 / −0.545. Splitting the day-weighted reversion as `(n_h β_h + n_nh β_nh)/n`, the share
carried by the roll is 0.071 (CL) / 0.553 (NG) / 0.925 (RB) / 1.237 (HO), so the fraction
**delivered to PnL** is +0.93 / +0.45 / +0.08 / **−0.24** — and that column orders the realised
result exactly: +0.0045 / −0.0027 / −0.0039 / −0.0231. Only CL, which keeps 93 % of its reversion in
tradeable increments, makes money. (Two readings of `β_handover ≈ −0.5` — genuine reversion at the
roll, or a pair-specific component re-drawn each month, which mechanically induces a negative
coefficient and would make the ADF rejection on `b` itself substantially a re-basing artifact. Both
give the same operative conclusion: that reversion is not available to a position holder, and the §3
gate did not distinguish them.) **N3 cannot exonerate the handover rule**: a pure OU puts ≈4.8 % of its
increment variance on handover days (measured 0.041–0.052) where the real spreads put 3.9 / 38.5 /
77.8 / 58.1 %, and in N3 those days carry *innovations* whereas in the data they carry the
*reversion* — N3 deletes ~5 % of its own signal where the live run deletes 124 % of HO's, 93 % of
RB's and 55 % of NG's (7 % of CL's). The
missing control, run here: a DGP that is exactly stationary, rejects a unit root at median ADF
`p = 1.4e-15`, matches HO's level sd to 20 %, and differs from a pure OU **only** in where the
reversion sits. It gives median `ρ̄` = −0.0124…−0.0145 with 4.5–8.5 % of draws positive, against the
pure-OU control's +0.0127…+0.0173 at 100 % positive and the observed −0.0199…−0.0231 — that one
feature moves the control across **77–79 %** of the distance to the data. Two further consequences:
(i) §5's claim that "every *completed* half-cycle is deterministically profitable for **any** price
path whatever" — the stated reason prediction (i) is non-vacuous — is **false** under the handover
rule, since a half-cycle earns `2H` minus whatever arrived on a deleted day; the deleted term per
504-day window (1.15–2.73 / 0.28–0.30 / 0.42–0.68 / 0.79–0.94) is larger in magnitude than the
entire result for every instrument. `2H > c̃` itself does hold in every cell of the full run (the
quoted `H/c̃ ∈ [2.7,16.2]` is the 384 cross-checked cells; full-run range 0.93–56.3, min
`2H/c̃ = 1.86`), but Theorem 4's *PnL* guarantee never applied to what was measured. (ii) §3's own
soundness argument for the PnL rule ("the handover is a Lévy-type innovation, **not** a drifting
mean") is falsified **on the screening sample it was allowed to use**: `β_handover` there is
−0.565 / −0.544 / −0.616 / −0.225 (t = −17.5 / −17.5 / −8.5 / −5.3) against `β_non-handover`
−0.042 / +0.010 / +0.006 / −0.054. §3 tested the *unconditional* mean of the jump; the moment that
matters is the conditional one.

**DOWNGRADE B — the REFUTING criterion fires on a batching truncation.** N1 is batch-means-`t` with
`block = min(72, n//2)`, `n_b = n // block`. CL has 211 anchors → block 72, `n_b = 2`, so **144 used
and 67 silently discarded** — and the discarded 67 are the most recent third (evaluation windows
starting 2016-10-05…2022-04-04) with mean `ρ̂` **+0.0174 (T=40) to +0.0220 (T=1000)**, against
−0.0072 / −0.0036 for the 144 kept. CL is a *losing* instrument over 2004–2016 and a strongly
winning one over 2016–2022, and the batching keeps the first and drops the second. The interval is
therefore centred on −0.0077, not on the `ρ̄ = −0.0058` the criterion is about. Recomputed with
batches that use **every** anchor, the 90 % upper limit is positive at all eight spans: the criterion
fires **0 of 8**, not 8 of 8 — identically under 2, 3, 4 and 5 equal batches per instrument. The
literal frozen `block = 72` truncates the same way (and additionally drops RB), so "the verdict is
the same under both constructions" is true but not reassuring. **Execution was faithful to the
literal frozen rule** (§8b does say "block = 72 anchors, `n_b = 2` per instrument", and
`211 // 72 = 2`); two things follow anyway. The results write-up describes the D1 construction as
"the construction §8b validated (**two non-overlapping halves**) applied to the sample that exists",
which is inaccurate for CL — two halves of 211 are 105 and 106, not two blocks of 72. And,
decisively, **the REFUTING label is an artifact of which anchors the frozen batching happens to
discard, not a property of the statistic it is meant to bound**: under any batching that uses all
the anchors neither REFUTING branch fires (N1 0/8; P2a `p = 0.283`) while CONFIRMING still fails on
all four of its criteria, i.e. **the verdict is AMBIGUOUS**, the outcome §7 designates for "anything
else". A
related flaw in the frozen document (not in its execution): §7 says "**primary significance null is
N2 for every test**; N1 … is secondary", then writes the REFUTING branch in terms of N1 — a
secondary interval decided the headline.

**DOWNGRADE C — one instrument, and not significantly worse than the placebo.** `ρ̂` is scaled by
the *screening-period* sd while the hold-out is 2.48× / 2.45× / 1.17× / 1.02× more volatile, so HO
supplies **91.4 %** of the pooled `ρ̄` (69.2 % under the hold-out-sd rescaling the write-up also
reports, −0.00286…−0.00340, reproduced exactly); the REFUTING branch carries no "≥3 of 4
instruments" requirement, unlike CONFIRMING. And the direction-of-interest p-value is not reported:
`p(placebo ≤ real)` is **0.159–0.234** pooled (CL 0.49–0.54, RB 0.19–0.38, NG 0.19–0.27; only HO
significant, at 0.018–0.031). Against the pre-registration's own **primary** null the pooled result
is indistinguishable from an increment-permuted series with no mean reversion at all, in *either*
direction.

**Minor.** (i) Undisclosed micro-deviation D7: §5 specifies the primary estimator's `κ̂` from the
lag-1 autocorrelation over **non-handover pairs only**; `engine.fit_window_moment` uses all pairs.
Immaterial (Theorem 1 — the policy never touches `κ̂`, and no reported statistic uses it), but it
belongs in the deviation list. (ii) One inert screening leak: `screen.py` computes
`mean_abs_dspread_handover`/`_other` over the whole series rather than the first 40 %, contrary to
§3's "no diagnostic below was computed on [the held-out 60 %]"; neither quantity appears in the §3
table, in any decision, or anywhere downstream, so nothing rests on it. Every other screening
statistic checked does slice to `[:sn]`, and the screening scripts are confirmed PnL-free as claimed
(they compute only the deterministic oracle-side `a*`, `𝒜`, `T*` from the published cost).

**What survives untouched.** The engineering (three independent implementations agreeing to 2e-14,
byte-reproducible nulls, no look-ahead, conservative published costs, a real pre-data null
validation that caught a real failure). **The §3(ii) methodological by-product** — on an
increment-permuted martingale placebo the fitted slope is negative in **66.5 %** of runs, so "more
data helped" is not evidence of a `1/T` estimation-error law — reproduced exactly and completely
untouched by the downgrades; it is the most transferable result in the document. The
`ŝ_MLE/ŝ_sample` specification test and the band-crossing-rate gate, both reproduced exactly, and
both of which would in fact have caught the failure in Downgrade A. And the economics for this
instrument class: net −$10 806 (HO), −$5 610 (RB), −$2 913 (NG), +$1 127 (CL) per contract per
504-day window at `T = 1000`, with three of four losing *before* costs.

**What does not survive.** (1) "The failure localises to the OU specification; the pipeline is
exonerated by construction" — the one pipeline element that mattered was never varied in the
control. (2) **"The open item is strictly larger than `η`-error."** It does not follow: the test
removed the hedge-ratio confound and then introduced a different, undeclared confound of the same
type — a wedge between the modelled series and the traded series. **Hedge-ratio (`η`) error remains
the sharpest open item in the programme; this test did not bear on it.** (3) "Corollary 6's
attribution logic is CONFIRMED as an empirical instrument" — the chain ran but landed on the wrong
term; the correct, weaker statement is that Corollary 6 is only as sharp as the *matching* of the
control.

**Net.** The theorem is untouched (it was never at issue). The *engineering and discipline* of the
applied test are confirmed and are better than the applied norm. The *scientific* claim is
downgraded: this was a NO-GO on NYMEX front calendar spreads, correctly showing that nobody should
trade them this way, but it was **not a test of OP1's applicability**, because the instrument's
measured mean reversion is a monthly re-basing that no position holder can capture and the
PnL-bearing series is a unit-root process in all four cases. What a genuine test still needs: gate
on the *tradeable* increment rather than the quoted level; gate on band crossings rather than
e-foldings; use a continuously quoted single series with no re-basing (Amaral's microstructure
regime, or a spot instrument); enough independent evaluation windows that the interval construction
does not decide the verdict; and a per-instrument requirement in the REFUTING branch symmetric with
CONFIRMING's.

---

### Hedge-ratio theorem — pre-registered REAL-DATA test on genuine estimated-`β` pairs, 2026-08-11, branch `applications/problem7-statarb-realpair`

Pre-registration `applications/problem7_statarb_realpair_preregistration.md` (frozen at `0afa5ba`,
before any held-out quantity existed); results `applications/problem7_statarb_realpair_results.md`;
scripts `research/problem7_statarb/p7_rp_*.py`; raw output
`applications/problem7_statarb_realpair/results/`.

**Why this round existed.** Both previous applied tests (NYMEX calendar spreads; crypto perp–spot
basis) deliberately used a **fixed, non-estimated** hedge ratio, precisely so hedge-ratio error
could not confound them — so the mechanism attempt 2 describes, which dominates OP1's own two
channels by 1.64–2× at every cost level, had **never been tested**. Instrument: Binance SPOT×SPOT
cross-coin pairs, log prices, `β` by Engle–Granger OLS. 57-symbol universe inherited verbatim from
the perp-basis round, all 1 596 pairs screened on the first 40 %, 146 admissible, panel of 6,
symbol-disjoint, stratified on `χ̂²` (range 0.253). Rate and path arms (predictions (v)–(vi))
declared NOT RUN in advance on screening evidence; **no PnL number exists in this round**.

**Verdict: NOT RUN**, on the frozen rule of §9.4, and on **two independent blocking clauses**.

* **G7** — anchor-local admissibility is **0.006–0.363**, below 50 % for **6 of 6** pairs, under
  *both* readings of the ambiguous `T_max` (730 d and 224 d). Binding sub-gate is G1: anchor-local
  Engle–Granger `p ≤ 0.05` holds at 0.6–55 % of anchors. The drift and cost sub-gates pass at
  79–100 % and 52–100 %.
* **V7** — N1's and N5's P1-slope bands are not disjoint for any pair, so P1 (the statistic built
  to separate estimation error from genuine `β₀` drift) is unidentified.

**Both failures are attributed rather than left bare, and the attributions are this round's real
content.**

1. **`κ` collapsed, market-wide** (`p7_rp_kappadecay.py`, added). Median `Θ@730d` over **all 1 596
   screened pairs** falls 14.36 → 2.52 between the two halves of the sample, and by the *same*
   factor for the 1 450 pairs the screen **rejected** (13.69 → 2.46) as for the 146 it admitted
   (28.58 → 2.99). Not a winner's curse: out of sample only **6.8–8.2 %** of pairs satisfy G5
   whether or not they passed the screen. The panel's AR(1)-MLE half-life goes 6–26 d → 80–205 d.
2. **V9 (added): validate the *gates* on ground truth, not just the statistics.** Running the
   identical G7 gate on **exact Model M** at each pair's own parameters gives a median pass rate of
   **0.901** at the pair's *screening* `κ` and **0.044** at its *held-out* `κ`, against the real
   data's 0.006–0.363 — **five of six real rates inside the held-out-`κ` null's own 5–95 % band**.
   **G7 detected a loss of Engle–Granger power at the realised `Θ`, not a broken cointegration.**
3. **`Z_β`, the statistic G6 is built on, is nearly blind to the alternative it screens for.**
   Sweeping the `β₀` random-walk volatility over **six orders of magnitude** moves the simulated
   `Z_β` only from 0.71 to 0.81; at the level where `β₀` wanders by **35 % of its own value** it is
   still inside its null. Mechanism: Prop 1's *predicted* dispersion (the denominator) is
   `ŝ_b√(2Γ₂)/(σ̂_B√κ̂_b n_b)`, and drift inflates `ŝ_b` and depresses `κ̂_b` almost as fast as it
   inflates the realised dispersion. Consequence for the theory's own diagnostics: **`Z_β ≈ 1` is
   equally consistent with no drift and with a 35 % random walk in `β₀`**, so the pre-registration's
   §11 disclosure ("the block dispersion of `β̂` is what Proposition 1 predicts") does not license
   the inference §5 violation 2 drew from it. G6 removed 400 of 1 596 pairs and, whatever it
   removed, did not remove drifting hedge ratios.

**Exploratory read-outs (no verdict, reported in full).** P4: pooled `D_trip > 0` at `p = 0.0021`
(`T = 112 d`, 6/6 pairs positive) and `0.0215` (224 d, 5/6) against an OP1-only model under which it
is identically zero; magnitude inside the matched-null band for 4/6; but **0/6 pairs individually
significant** after Holm, because V6's *measured* coverage leaves **two** independent batches per
pair (0.853–0.870 at `n_b=2`, 0.72–0.83 at every larger `n_b`) — reproducing the perp-basis round's
own `n_b = 2`. P2: `Ĝ₂^real/median_{N1}` = 0.67–5.02, inside N1's 5–95 % band for **5 of 6** — the
one CONFIRMING clause that reads clean, i.e. the *amount* of hedge-ratio error in real
estimated-`β` pairs is what Model M says it should be. P5: the induced random-walk share is
**14–77 %** against exactly zero under OP1, but a median **1.9×** more than Model M produces. P3:
unidentified — the panel's `χ̂²` range collapses 0.253 → **0.130** out of sample (below §9.1's own
≥ 0.15 requirement; `χ̂` is stable across the 146 admissible pairs at `corr = 0.83`, so this is a
panel-formation artifact of taking extreme-`EG t` pairs *within* `χ̂`-strata), and the *estimable*
`χ` effect measured directly as N1-vs-N2 is **2–6 %** where the closed form predicts **0.4–44 %**.
**Where Model M visibly breaks:** `D_trip = Θ̂mean(ν²)/2 + Θ̂mean(m̂_op1ν)`; the first term measures
1.03–4.88 against a closed-form `Γ₀` of 2.01–2.91 (right), the second measures **−3.6 to +3.3**
against a closed-form `χ²g₅ ∈ [0.004, 0.415]` — an order of magnitude too large and of either sign,
and it produces every negative `D_trip` in the panel.

**Arms.** DOLS (the Conjecture 11 arm) changes `mean(ê²)` by ≤ 1.5 % where the conjecture predicts
1.4–1.7× at these `χ` — but 4 leads/lags at `Δ = 1 h` spans 0.1 % of a `κ^{-1}`, so the arm should
be re-run with leads/lags scaled to `1/κ` before Conjecture 11 is called untested rather than
unsupported. Anchor step moves `D_trip` by < 4 %; `T_L` moves it by 2–5×; orientation flip gives
`D_trip > 0` at 6/6. Breadth (all 146 admissible pairs): anchor-local admissible fraction median
**0.094**, only **4 of 146** at or above 50 % — the panel is not unlucky.

**The prior rounds' defect classes, answered with numbers.** Test 1's traded-vs-modelled wedge:
absent, `corr(u, Δx) = 0.9981–0.9998` out of sample. Test 2's execution-lag class: absent,
`b_lag0/b_lag1 = 0.98–1.08` (test 2: 3.4–10.6). Test 2's cost-regime class: **absent and measured
absent** — `c = c̃/s` is 0.010–0.022 at freeze and never leaves 0.008–0.047 afterwards at either
cost tier, where `𝒜_eff` is flat to < 0.1 %; the spread scale `s` *rose* 1.1–3.9× out of sample, so
`c` fell. Test 2's panel-size class: absent (146 admissible, panel of 6). **The design closed every
hole the previous two rounds found, and the binding constraint moved again — to the one parameter
the design had gated on rather than defended.**

**One forced deviation (D1).** The frozen `T_L = 1 800 d` proxy window is arithmetically
incompatible with the frozen ≈170-anchor design on a 2 037-day sample (a full 1 800-day lookback
exists only for the last 30 anchors, which fails G8). `T_L` was capped at the available history,
`T_L,eff = min(1 800 d, e)`; every matched null carries the identical rule. Realised `T_L/T` is
{8.4, 4.2, 2.1, 1.3} against the nominal {16, 8, 4, 2.5}.

**Where this points.** The pre-registration wrote its own answer before seeing any of this: the
next instrument class must have a `β₀` **structurally pinned** (dual-listed shares, an ETF against a
sub-basket, two share classes of one issuer) yet still estimated. This round adds a checkable
pre-flight condition: **`Θ` over the anchor-local window must be large enough that exact Model M
passes the anchor-local gate at ≥ 50 %** — measurable in simulation alone, before freezing.

#### Hedge-ratio real-pair test — adversarial verification, 2026-08-11 → **CONFIRMED (verdict), with five write-up corrections and two design weaknesses**

Independent re-derivation with code that imports none of `p7_rp_*`: own Engle–Granger (own OLS,
own ADF regression, MacKinnon `N = 2` used only for the p-value *mapping*), own Model-M simulator,
own batching, own `t`-test, own `κ`-decay pass on a fresh random 400-pair subsample, own `Z_β`
sweep. All of it in `research/problem7_statarb/p7_rp_adversarial_verify.py` (checks A–F,
independently runnable).

**What reproduces exactly.** G7's admissible fractions (0.363 / 0.205 / 0.053 / 0.222 / 0.006 /
0.099 at `T_max = 730 d`) to three decimals; every exploratory statistic recomputed from the raw
per-anchor `.npz` — `D_trip` per pair at all four spans, pooled `t`/`p` (0.0021 at 112 d, 0.0215 at
224 d), the `Γ₀`/`2Γ₁` decomposition, `Ĝ₂` ratios, `R̂W`; V6's full coverage table
(0.853–0.870 at `n_b = 2`, the only passing level); `corr(u, Δx)` = 0.9981–0.9998; the breadth arm
(median admissible 0.094, 4 of 146 ≥ 50 %, `Θ@730d` 28.58 → 3.73, 20 of 146 ≥ 12 out of sample).
Data QC independently checked: 48 898 aligned bars, 7 gaps > 1 h in 5.6 years. **No PnL exists
anywhere in the round** (the only occurrences of the word are disclaimers).

**Pre-registration integrity: clean.** `git diff 0afa5ba HEAD` on the pre-registration file is
empty; every run script post-dates the freeze commit by 11–78 minutes; `screen.py`, `screen2.py`
and `form_panel2.py` slice to `[:ns]` everywhere it matters (checked line by line); the four
`synthetic_validation*.py` files load no price file at all; no NaN-driven exclusions; every anchor
enters every batching; both tails of every null are reported.

**The verdict survives, and the binding gate is not a specification artifact.** Sweeping the ADF
lag length of the anchor-local Engle–Granger over 0 / 6 / 24 / 48 moves the admissible fractions to
at most **0.427** (IOST/KSM at lag 0) and leaves **6 of 6 pairs below 50 % at every lag**. §9.4
fires under every reading of both ambiguous choices.

**The two headline attributions are confirmed, one of them more strongly than claimed.**

* *`κ` collapse.* An independent 400-pair random subsample with an independently written AR(1) fit
  gives `Θ@730d` 14.33 → 2.43 (reported 14.36 → 2.52), admitted 28.24 → 3.09, rejected
  13.86 → 2.33 — and the collapse survives a **completely different estimator** (ACF at `h = 168`:
  13.19 → 3.18), so it is not an artifact of the lag-1 AR(1). Not a winner's curse: confirmed.
* *`Z_β` blindness.* Confirmed and **understated**. Extending the sweep two decades past the
  document's grid, the simulated `Z_β` median moves 0.82 → 0.99 as `σ_β` goes 0 → 1e−2, i.e. at a
  `β₀` wander of **3.3 — five times `β₀` itself** — `Z_β` is still inside its own null. G6 has no
  power against `β₀` drift over eight orders of magnitude, not six.
  **A finding the round leaves on the table follows immediately:** the *real* held-out `Z_β` is
  **3.92** (IOST/KSM) and **2.24** (XLM/RSR) against a Model-M null whose median is 0.82 at zero
  drift and still only 0.99 at a `β₀` wander of 3.3. For 2 of 6 pairs the block-to-block dispersion
  of `β̂` is therefore outside what Model M produces **with or without** the drift alternative —
  so N5's failure to separate from N1 is not only an identification problem, it is a place where
  *neither* null reaches the data. That is evidence *against* Model M's account of `β̂`'s
  dispersion in these pairs, and it is recorded here for the first time.

**Five corrections to the write-up (none changes the verdict).**

1. **The nulls are calibrated at the FULL-sample parameters, not the held-out ones.**
   `p7_rp_nulls.py` sets `cal = {kappa_full, s_full, sigB_full, chi_full, driftB_full}`; §2 and the
   §6 attribution table both say "at the pair's **held-out** `κ`". `κ_full` is **1.4–3.9×**
   `κ_heldout` (e.g. AVAX/NEAR 7.28e−4 vs 1.86e−4). Re-running V9 at the true held-out calibration
   gives median G7 pass rates of **0.00–0.14** instead of the reported 0.012–0.196, so
   IOST/KSM (0.363), AAVE/COMP (0.205) and STORJ/BAT (0.222) sit **above** the correctly-labelled
   null's q95 and the sentence "five of six real pass rates lie inside the held-out-`κ` null's own
   5–95 % band" does not survive. The direction *preserves and strengthens* the conclusion — the
   real pairs are at least as certifiable as an exactly-cointegrated pair at their own realised
   `κ`, so G7 measured lost power rather than broken cointegration — but the sentence is wrong as
   written.
2. **The V9 null's `c` sub-gate is mis-matched by construction.** Model M is simulated with
   `β₀ = 0`, so the null's `c = 2·fee·(1+|β̂|)/s` is missing the `(1+|β̂|)` factor the real pairs
   carry (`|β̂| = 0.44–1.04`). Measured: the null's `c` sub-gate passes at **0.47–0.65**
   (AAVE/COMP) and **0.58–0.65** (STORJ/BAT) where the real data passes at 0.69 and 0.97. The
   null's ALL-gate rate is therefore depressed for 3 of 6 pairs by a mechanism unrelated to
   Engle–Granger power. Engle–Granger is the binding sub-gate in the null everywhere anyway
   (0.01–0.31), so the qualitative reading holds.
3. **§4(ii)'s first reason for P3 being unidentified is not supported.** "The panel's `χ̂²` range
   collapses 0.253 → 0.130 out of sample, below §9.1's own ≥ 0.15 requirement" is an artifact of
   measuring the held-out `χ̂` at the **full-sample re-fitted `β`**. At the **frozen screening `β`**
   — the `β` a trader holds, and the convention the 146-pair stability check itself uses — the
   panel's held-out `χ̂` is −0.095 / −0.107 / −0.254 / −0.315 / −0.542 / −0.327,
   `corr(χ̂_screen, χ̂_heldout) = 0.852`, and the held-out `χ̂²` range is **0.284 — above the
   ≥ 0.15 requirement**. The two halves of the document's own argument use two different `β`
   conventions. P3 remains unidentified on its *second* reason (the 4–5× compression of the
   response relative to the closed-form regressor), which is unaffected.
   *(The unsourced 146-pair figures are correct: `corr = 0.833`, Spearman on `χ̂²` = 0.710,
   24/146 sign flips — reproduced exactly, though no committed script computes them.)*
4. **The cross term is graded against the wrong yardstick.** "−3.6 to +3.3 against a closed-form
   `χ²g₅ ∈ [0.004, 0.415]` — an order of magnitude too big" compares an estimate to a limit
   constant the document elsewhere forbids comparing to. The matched null's own 5–95 % band on the
   same statistic is **[−1.5, +2.0]**. On that yardstick the real cross term is outside for **3 of
   6** pairs (IOST/KSM +3.35, AAVE/COMP −2.69, XLM/RSR −3.65) and inside for 3. "Model M does not
   describe the covariance between the trader's mean error and the hedge-ratio wander" holds for
   half the panel, not all of it.
5. **Minor numeric inconsistency.** The §6 attribution table gives the closed-form `χ` effect as
   "8–33 %" where §4(ii) gives "0.4–44 %". The latter is right (`χ̂²·(g₃/4 − g₁)/g₁` at the
   full-sample `χ̂`).

**Two design weaknesses the round does not flag as such.**

* **P4's null is close to a design tautology.** `D_trip = Θ̂·mean(ν²)/2 + Θ̂·mean(m̂_op1 ν)`, and
  the first term is non-negative **anchor by anchor**. Measured, it supplies **99.5 %** of the
  pooled 224 d value (2.500 of 2.513) and 80.5 % at 112 d. So "pooled `D_trip > 0` at
  `p = 0.0021`" tests a quantity the construction makes positive whenever `β̂_T ≠ β̂_L` — which is
  every finite sample — and only a strongly negative cross term could overturn it. The document
  notes the term is "mechanically ≥ 0" and still calls the sign test "the decisive contrast"; the
  informative content is the magnitude, not the sign. Both surviving CONFIRMING-style clauses are
  also graded inside very wide bands: P2's spans a factor of **5.9–7.7** (XLM/RSR is inside by
  0.1 %: 2.660 against a q95 of 2.663) and P4's a factor of **17–180**. They exclude gross
  mis-scaling and little else.
* **The "matched" null is not matched on the parameter that scales both headline statistics.**
  The real median anchor-local `κ̂` at `T = 224 d` lies **outside N1's 5–95 % band, high, for 3 of
  6 pairs** (IOST/KSM 4.48e−3 against a band ending at 2.78e−3; STORJ/BAT and ADA/XTZ marginally
  out). `D_trip` and `Ĝ₂` are both linear in `Θ̂ = κ̂T`, so part of the real-vs-null excess is a
  `κ` mismatch rather than hedge-ratio physics. A crude `κ̂`-normalisation leaves P2 at 5/6 in band
  and moves STORJ/BAT's `D_trip` *into* band, so nothing flips — but the mismatch is real and
  undisclosed. Relatedly, **N4's fitted fast-component weight sits at the lower boundary of its own
  grid (`w = 0.05`, from `linspace(0.05, 0.95, 19)`) for 5 of 6 pairs**, so "the residual is
  90–95 % a single slow OU" and "N1 and N4 agree to within a few percent" are partly grid
  artifacts, and N4 fails to reproduce the real anchor-local `κ̂` either. §9.5's mandatory
  conclusion — "nothing in §4 is attributable to the OU specification" — is therefore **not
  established**.

**One undisclosed structural overlap (backward-looking, so not look-ahead).** For the longer spans
the *training* windows reach back into the screening subsample that selected the pairs: **9.4 % of
anchors at `T = 112 d`, 18.7 % at 224 d, 37.4 % at 448 d, 61.4 % at 730 d.** The pre-registration
discloses this only for `β̂_L`. Restricting to anchors whose training window lies entirely after the
split moves the headline pooled `p` from 0.0021 → **0.0082** (112 d) and 0.0215 → **0.0540**
(224 d, 5/6 → 4/6 pairs positive). No future data is used anywhere; but "held out" is a weaker
description at the long spans than the document implies.

**Two pre-registration-compliance gaps.** (i) **Arm 4** (`κ̂` from the ACF ladder at
`h ∈ {24, 168, 720}` instead of the AR(1) MLE) is the only one of the thirteen arms with **no
disposition at all** — neither run nor excused — and it is the arm that would have tested the
sensitivity of `D_trip` and `Ĝ₂` to exactly the estimator that honest-limitation 3 says is 2–7×
upward-biased. (ii) `results/cost_model.json` was produced at 19:52, **33 minutes after** the
pre-registration freeze commit (19:20) and after the first held-out numbers existed (19:39), while
the pre-registration's own header states it was written after "a measured per-leg cost model".
Immaterial — `c̃` enters no primary statistic and the rate arm is NOT RUN — but undisclosed.

**One reproducibility defect.** The per-pair null seeds are `SEED + abs(hash(key)) % 100000` with
`key` a Python `str`, and CPython randomises string hashing per process: three fresh interpreters
give 20 201, 1 515, 99 320 for `"IOST/KSM"`. **The reported nulls cannot be regenerated**, contrary
to the pre-registration's §11 reproducibility clause. Immaterial at 2 000 draws for N1/N2
quantiles; material for V9's 100-replication medians and N5/N5r's 400-replication bands.

**Net.** **CONFIRMED.** The NOT-RUN verdict is right, reproduces independently, and is robust to
every specification choice tested. The round's two contributions — the market-wide `κ` collapse and
the demonstration that a design's *gates* need ground-truth validation just as its statistics do —
both survive verification, and the `Z_β` finding is stronger than reported. The exploratory section
is more fragile than it reads: its one clean clause (P2) sits in a factor-7.7 band against a null
mis-calibrated in `κ` for half the panel, its headline significance test is near-tautological by
construction, and its two-timescale control is a grid-boundary artifact. **The hedge-ratio
mechanism still has not been tested, and this verification does not move it closer.**

**What a fourth round must add**, on top of the round's own prescription (a structurally pinned but
still estimated `β₀`, and `Θ` large enough that exact Model M passes the anchor-local gate at
≥ 50 % in simulation before freezing):

* calibrate every null at the **held-out** parameters and *verify* that the null reproduces the
  real **anchor-local** `κ̂` distribution, not merely the full-sample `κ̂`;
* give the null a non-zero `β₀` so that gates involving `β̂` (here, `c`) are matched;
* replace the `D_trip > 0` sign test with a statistic that is **not** non-negative by construction
  — the cross term `Θ̂·mean(m̂_op1 ν) → χ²g₅` is the natural candidate: it is signed, it is
  `χ`-specific, and it is the one the panel already fails;
* require an evaluation window whose *training* side is disjoint from the selection sample at
  every span in the grid;
* fix the seeding (`hash()` on a `str` is not reproducible) and give the two-timescale control a
  grid whose optimum is interior.

---

### Problem 7 — consolidated state of the **applied** programme after three rounds (2026-08-11)

The theory side is settled and is not at issue below: attempt 1 (OP1, the directly-observed OU
spread) and attempt 2 (the hedge-ratio extension) are both proven and both adversarially verified,
attempt 2 with one DOWNGRADE (the `χ ≠ 0` rate theorem omits a channel linear in `β̂`'s error).
What follows is only the record of trying to **see either mechanism in data**.

| | test 1 — NYMEX front calendar spreads | test 2 — crypto perp–spot basis | test 3 — Binance spot×spot cross-coin pairs |
|---|---|---|---|
| date / branch | 2026-08-06, `applications/problem7-statarb-test` | 2026-08-06, `applications/problem7-statarb-perpbasis` | 2026-08-11, `applications/problem7-statarb-realpair` |
| hedge ratio | contractual `(+1, −1)` | same asset, weight 1 | **estimated, Engle–Granger OLS** |
| theorem addressed | OP1 only | OP1 only | **the hedge-ratio theorem** (first attempt ever) |
| stated verdict | REFUTING → **DOWNGRADED** to a NO-GO on the instrument | **NOT RUN** (narrowly; DOWNGRADED) | **NOT RUN** |
| verified verdict | DOWNGRADED | DOWNGRADED | **CONFIRMED** (this pass) |
| what actually failed | the **traded** series ≠ the **modelled** series: the PnL rule deleted the monthly roll increment, which carried 55–124 % of the measured reversion, so the PnL-bearing stream had a unit root | the **traded regime** ≠ the **screened regime**: `c = c̃/s` moved 1.32 → 4.86 between calibration and evaluation, and only 1 of 57 instruments passed the screen | the **reversion speed** collapsed market-wide: median `Θ@730d` over all 1 596 screened pairs fell 14.36 → 2.52 between sample halves, so the anchor-local cointegration gate lost its power |
| PnL computed | yes (and negative before costs in 3 of 4) | partially | **none at all** — the rate and path arms were declared NOT RUN *in advance*, on screening evidence (0.6–2.3 band reversals per window against the 8 required) |
| the transferable by-product | on an increment-permuted martingale placebo the fitted `1/T` slope is negative in 66.5 % of runs, so "more data helped" is not evidence of an estimation-error law | below ≈ 2 band reversals per window the pipeline returns a *negative* realised rate on data that is exactly an OU obeying the theorem — a floor discoverable in simulation | **validate the gates on ground truth, not only the statistics**: the same G7 gate passes at 0.90 on exact Model M at the screening `κ` and ≤ 0.14 at the realised one, and `Z_β` — the theory-calibrated `β`-stability screen — is blind to a `β₀` random walk five times `β₀`'s own size |

**Three rounds, three different obstructions, and they are strictly nested in sophistication.**
Test 1 failed at the *instrument* (the object traded was not the object modelled). Test 2 failed at
the *regime* (the object traded was modelled, but in a different cost world than it was screened
in). Test 3 closed both of those holes — measured absent, with numbers: `corr(u, Δx) ≥ 0.9981`,
`c` never leaving 0.008–0.047 where `𝒜_eff` is flat to < 0.1 %, execution-lag loss 0–8 %, 146
admissible pairs instead of 1 — and failed at the *parameter it had gated on rather than defended*.
Each round's post-mortem correctly named the next round's binding constraint and each round then
found it had moved again.

**What is now known about the instrument classes, independent of any theorem.** Cross-coin spot
pairs are on every fidelity axis the best instrument this programme has used, and they are still
not a usable test bed: out of sample **92–93 % of 1 596 pairs fail `Θ@730d ≥ 12`** whether or not
they passed a screen designed to select for it, and anchor-local Engle–Granger certifies
cointegration at ≤ 44 % of anchors under the most favourable ADF specification tested. Calendar
spreads carry their reversion inside an event no position holder can hold through. The perp–spot
basis is a 5–20 bp object whose cost ratio is order 1.

**Status of the two theorems as *evidence*, stated plainly.**

* **OP1** — proven, verified; **never confirmed or refuted on data.** Test 1 could not bear on it
  (unit-root traded series); test 2 could not run.
* **The hedge-ratio theorem** — proven, verified (with the `χ ≠ 0` DOWNGRADE); **never tested on
  data at all.** Test 3 is the only round that even *could* have tested it, and its primary did not
  run. Its exploratory numbers are not evidence for the mechanism: the headline significance test
  (`D_trip > 0`) is non-negative by construction and 99.5 % of its pooled value comes from that
  non-negative term; the one clean clause (P2, the level of `Γ₂`) is graded inside a factor-7.7
  band against a null mis-calibrated in `κ` for half the panel. The two exploratory numbers that
  are *not* construction-guaranteed both point the other way: the induced random-walk share is
  14–77 % against a theorem prediction of "a few percent", and the cross term `→ χ²g₅ ≥ 0` measures
  −3.6 to +3.3 and lies outside the matched null for 3 of 6 pairs.
* **Live edge** — **none is supported, and none was claimed.** No PnL number exists in round 3, and
  rounds 1–2's were negative or unusable. Nothing in this programme currently supports an
  implementable statistical-arbitrage strategy.

**What a genuine POC would still require** (union of the three post-mortems, in dependency order):

1. an instrument whose `β₀` is **structurally pinned but still estimated** — dual-listed shares,
   two share classes of one issuer, an ETF against a sub-basket — so that `β₀` drift is bounded by
   construction rather than by a screen that has been measured to have no power;
2. `Θ` over a **trader-realistic anchor-local lookback** large enough that exact Model M passes
   that lookback's own cointegration gate at ≥ 50 % — a pre-flight check runnable in simulation
   before freezing, and the single cheapest thing this programme has learned;
3. ≥ 8 completed band reversals per evaluation window (below ≈ 2 the pipeline is known to return a
   negative rate on data that obeys the theorem exactly), with ≥ 12 non-overlapping windows;
4. a traded increment that *is* the modelled increment (`corr ≥ 0.97`), verified out of sample;
5. `c = c̃/s` measured on the **held-out** sample, at a cost tier that needs no fill assumption;
6. nulls calibrated at held-out parameters and **verified to reproduce the real anchor-local
   `κ̂`**, with a non-zero `β₀` so that `β̂`-dependent gates are matched;
7. a primary statistic that is **not** non-negative by construction — the cross channel `χ²g₅` is
   the natural candidate;
8. and only then a PnL arm, which is where the theorems' actual claims (`ℬ/𝒜 ∈ [1.64, 2]`,
   Corollary 8, Corollary 9's `√τ` law, Theorem 9) live.
# Survey area #7 / problem 8 — synthetic market simulation, distribution transport, quantum Boltzmann machines

## Design pass (2026-08-06) — `notes/problem8_synthetic_market_transport/design.md`

Branch `problem8-synthetic-market-transport`. Downstream of
`papers/synthetic_market_transport_survey.md` (`49e074e`). **DESIGN ONLY — nothing trained, no
market data touched for any predictive quantity, document not yet frozen** (freezing happens after
the §7.2 gate stage). Arithmetic: `research/problem8_synthetic_transport/p8_design_arithmetic.py`.

**Verdict on the commissioning hypothesis' three claims.** *"Lead indicator"* — ill-posed
(Proposition 1), restated as a **comparative** predictive-content test against a matched-capacity
direct forecaster on an identical `F_t`. *"Transporting probability distribution"* — kept; the novel
part, and it survived a second independent search. *"Hybrid quantum-classical RBM"* — **rejected as
the vehicle**, but replaced with **Arm Q0**, a ~3 GPU-hour local experiment testing the *premise* of
quantum-assisted Boltzmann training (that the negative phase is the bottleneck) on the user's own
data, with a pre-registered trigger that could revive the quantum route.

**Five verifications that changed the survey's own design:**

1. **The survey's primary statistical test is invalid.** It proposed Giacomini–White (2006), cited
   but unread. Zhu & Timmermann (arXiv:2006.03238) prove the GW null requires the conditional loss
   differential to be an MDS, which holds iff *"the outcome is a simple average of the two
   forecasts"* — false in general, and it *"can fail even in the absence of parameter estimation
   for many types of stochastic processes in common use."* Replaced by a forecast-encompassing
   conditional-moment test against a surrogate-calibrated null.
2. **The transport signal was not estimable as specified.** Proposition 2 (proven here, two lines):
   the empirical path measure is `AW`-inconsistent — its conditional laws are Diracs, so
   `AW_p(μ̂_n, μ)` is bounded away from 0 uniformly in `n`. Fixed by adopting the **smoothed**
   adapted Wasserstein distance, which Larsson, Park & Wiesel (arXiv:2503.10827) show attains
   `E[AW_p^{(σ)}(μ̂_n,μ)] ≲ n^{−1/2}`, dimension-free, versus `n^{−1/d}` unsmoothed. **This is the
   design's main technical enabler**; without it the magnitude signal does not converge at all.
3. **The survey's "AW is mandatory" rule is right about the generator and vacuous for the signal.**
   On a finite-dimensional readout the filtration is trivial and `AW = W`, so the
   Backhoff–Beiglböck discontinuity has nothing to bite on. The adapted machinery is load-bearing
   for *generator training* (Acciaio–Eckstein–Hou) and for the path-level magnitude signal only.
4. **Two quantum leads closed.** arXiv:2606.27561's headline is **~44 %**, not the ~89 % the survey
   recorded second-hand; its classical baseline's tuning is undisclosed; and it is not a Boltzmann
   machine. Layden et al. (*Nature* 619, 2023) read: a real but *empirical* iteration-count gain on
   Ising Boltzmann sampling, needing ≥94 gate-model qubits for the published finance RBM. The
   rejection stands. Also corrected: the survey's "82 ms/gradient" for the exact RBM negative phase
   at `n_h = 30` is **flop-bound only** — the enumeration is bandwidth-bound, honest figure ~6 s.
5. **A missed precedent, incorporated.** The **variance risk premium** (Bollerslev–Tauchen–Zhou,
   *RFS* 2009) is the same shape of object as the proposed signal and does predict — but its
   implied law comes from *option prices*, i.e. information outside `F_t`. It legitimises the
   functional form and simultaneously predicts a much weaker effect here, now a pre-registered
   "too-good-to-be-true" audit trigger at `|ρ̂| > 0.15`.

**Compute verdict, revised.** The survey said 342 GPU-h / 14 days and "rent a 4090". Re-derived:
the effective sample is **17,520 independent 60-min blocks** per training fold, not 6 M windows, so
the model must be ~7× smaller (165 k params, not 1.25 M) — making the primary instrument
**~42 GPU-h ≈ 1.8 days locally**. 4 GB VRAM was never the constraint (peak 0.33–1.32 GB across the
whole capacity ladder; a 2 GB card would do). Cloud is still right for the *frozen* protocol —
3 instruments × surrogate null × over-capacity robustness arm reaches ~497 GPU-h ≈ 21 days locally
— at **one RunPod RTX 4090 24 GB, 60–120 GPU-h, ≈ $25–85**; A100/H100 would be wasted money. The
gate stage, capacity ladder and Arm Q0 run locally, because they are the iterative parts.

**Instrument changed to BTCUSDT perpetual 1m** (primary; ETHUSDT + EURUSD replication, XAUUSD
optional). Reasons: 24/7 so there are no session gaps to delete (problem 7's downgrade came from
exactly such a modelled-vs-traded wedge); free and re-downloadable; native taker-buy order-flow
proxy already in the repo's extraction format (`data/crypto_lowcap/*.npz`); and — substantively —
it is the one instrument where the economically viable effect size is ~2.4× the statistically
detectable one at maker fees, rather than ~12× for XAUUSD/EURUSD.

**Power.** 6 folds × 9 months = 39,420 OOS events, `n_eff` 23,652 after a 0.6 serial haircut,
detectable `ρ = 0.0217` at `α = 0.0125`; `ρ_floor` pre-registered at **0.025**, above every arm's
threshold. Scientific and economic verdicts are pre-committed as **separate**; "A = yes, B = no" is
declared in advance to be a valid, complete result, per the "no partial complete" instruction.

**Native code, justified by arithmetic rather than taste.** Exactly two kernels are to be written
from scratch — a smoothed nested/bicausal OT solver (92 s of arithmetic but ~10⁸ inner iterations,
i.e. *overhead*-bound, which is the only honest reason to compile) and an exact RBM negative-phase
enumerator (bandwidth-bound). Everything else is a library call, including the SB drift estimator,
for which Mazhar & Pham (arXiv:2605.05432) already prove a minimax-rate-optimal adaptive
Nadaraya–Watson plug-in — reuse, do not rebuild.

**Next step (as written at design time).** Run the §7.2 synthetic-ground-truth gates (V0–V4)
locally. **Gate V2 is a stop condition**: three of the rate claims the design leans on were
verified only at abstract level, so V2 measures the estimator's realised resolution at the design's
actual `(N, K, ε, σ, m)` against analytically known Gaussian ground truth, and a failure there
voids the study *before* it starts.

## Gate stage (2026-08-06 → 08-11) — `notes/problem8_synthetic_market_transport/gate_stage_results.md`

**Status: gate stage COMPLETE AS AN INVESTIGATION, not frozen, and it stops here. Verdict after
FOUR dev-scale runs and six adversarial passes: NO-GO on the frozen protocol; DIR **INCONCLUSIVE**
by the design's own rule, with the substantive finding a *measured direct null*; MAG's one positive
result is a property of the generator and not of the transport signal.** Two of design §7.6's own
INCONCLUSIVE triggers are live — §7.6(i) (V2 resolution: **four of five** binding V2 flags fail,
and `V2b_selection_stable` has now gone false too) and §7.6(iv) (fidelity (b), **fourth**
consecutive run). **No OOS number has been computed and none may be until the gates clear**, which
is exactly the property §7.6 was written to have. Total GPU spend to date: **~40 minutes.**

**The two things that are now decided.**

1. **Design §7.4(d4) — the CRPS skill criterion — passes on both binding references** (§L/§M/§P).
   The generator carries real conditional information beyond the flow's reference measure *and*
   beyond the free pooled marginal shape: **+0.852 %, CI [+0.253, +1.420], `p_le_zero` = 0.0015**,
   DM t = 2.79, at run 4 with the §M.2 `R5` fix live. It is the **first positive result in
   problem 8**, and with `R5` corrected the channel split is finally determined: **conditional
   scale +0.723 % and conditional shape +0.703 %, both significant, at roughly equal size**, with
   the location channel significantly *negative* (−0.577 %, CI [−1.032, −0.173]). §M.2's
   train→eval level-drift objection is bounded and answered: the level-optimised `R3` lower bound
   still gives **+0.753 %, CI [+0.164, +1.306]** at `λ = 0.92`. **Standing sensitivity (§L.1.5,
   restored in §Q.4.2): under the plug-in ensemble CRPS the primary would be +0.459 %, CI
   [−0.142, +1.022], p = 0.068 — i.e. it would not pass.** The fair estimator is correct and was
   pre-registered, so the pass stands, but 46 % of the headline is the finite-ensemble correction.
   **None of this touches the transport signal**: `skill_d4` is a property of the generator.
2. **The DIRECTION hypothesis has, for the first time, a direct measurement** (§P, verified in
   §Q) — see "Where problem 8 actually stands" below.

The section-by-section history in the gate-stage document is
**§S** (smoke test) → **§1–4** (G1/G2/positive control/V2) → **§D** (first dev-scale run) →
**§E** (adversarial verification of §D) → **§F** (fixes) → **§G** (adversarial review of the
fixes) → **§H** (fixes to the fixes) → **§I** (second dev-scale run) → **§J** (adversarial
verification of §I) → **§K** (§7.4(d4) built, V2b selection rewritten, common random numbers) →
**§L** (third dev-scale run) → **§M** (adversarial verification of §L) → **§N** (the A6 control-set
and DIR/MAG scope decisions) → **§O** (`dev_signals.npz` completed, the four free measurements
built, two V2b/design fixes) → **§P** (fourth dev-scale run — the first DIRECT DIR measurements)
→ **§Q** (adversarial verification of §P). Every stage found something the previous one had wrong;
none of the findings was cosmetic.

### Arm Q0 (the quantum-premise test) — RUN, route stays closed

`results/q0_ladder.json`: Bernoulli RBM, `n_v = 64`, 3 seeds, 5,000 steps, held-out NLL with the
negative phase computed **exactly** by the hand-written enumerator versus CD-1 and CD-25.

| `n_h` | exact | CD-25 | CD-1 | seed sd |
|---|---|---|---|---|
| 16 | **36.372** | 36.845 | 37.760 | 0.09–0.79 |
| 20 | **36.380** | 36.804 | 37.151 | 0.07–0.21 |

Read against §3.6's pre-registered two-branch readout the answer is *between* the branches and
closer to closure. Exact beats CD-25 by ~0.47 nats, more than the seed-to-seed spread, so the
negative phase is not entirely free — but the **ladder is flat** (`n_h = 20` is no better than
16), so the revival trigger, which requires the best `n_h` to sit at the *top* of the ladder,
does not fire: the useful model is nowhere near the enumeration limit and a better sampler has
almost nothing to buy. **The quantum-RBM route stays closed, now on the user's own data rather
than by citation.** Caveat: `n_h ∈ {16, 20}` only; §3.6 also specifies 25 plus a confirmatory 30.

### G1 / G2 / §7.3 positive control — PASS

G2 declared two deviations rather than repairing them: usable history is 79.0 months, not 82.8
(Binance Vision has no USDT-M 1-minute file before 2020-01), leaving **1.04 months of slack in
the six-fold geometry, not 4.8**; and the §6.3 economic table re-measured on the development
region is slightly *better* than planned (60-min σ 86.9 bp vs 70; maker break-even ρ **0.0414**
vs 0.051, i.e. 1.91× the detectable ρ rather than 2.4×). The positive control is decisive:
HAR-RV beats the unconditional floor at OOS R² = 0.342, DM t = +17.03, while the DIR leg's AR(1)
gives −0.0027 — the pipeline sees known volatility persistence and correctly sees no linear
return predictability.

### Gate V2 — three errors found before any verdict, and the file is still not clean

The inherited analytic AW target was the wrong formula (`AW₂²(BM(s₁),BM(s₂)) = (s₁−s₂)²·T(T+1)/2`
= 292.8 at the design's shape, not 9.6); the conditioning-grid size had never been fixed and the
inherited default of 8 bins carries a **−40 % bias**; and design §7.2's "convergence in `N`" was
the wrong test, because `ν_t` is *data*, not a sample — measured as the Monte-Carlo error of the
estimand alone the rate is **γ = 0.456**, consistent with the `n^{−1/2}` claim that could only be
verified at abstract level. Two residues remain open and are recorded below (V2b selection
instability; the four `false` verdict flags the pipeline consumes without checking).

### First dev-scale run (§D, 2026-08-09, RunPod RTX 4090) — a substantive negative

40 epochs, `mid` rung (168 k params), 51,813 anchors, N = 256, 3,000 evaluation events,
**7.4 minutes wall clock, no errors** — against §6.2's standing check of "examine the
implementation if one training run exceeds 0.5 h", 3.1 minutes per run passes comfortably. Three
local crashes on the 7.3 GB laptop were hardware, not code. **The cloud route is validated; the
local-hardware blocker is gone.** §E's independent verification reproduced every number and
downgraded the interpretation:

- **The primary signal was near-degenerate.** `corr(s_dir, z_t) = −0.985`: **97 % of `s_dir`'s
  variance was minus the trailing block return's z-score**, an input arm D also receives. Cause:
  the barycentric map's slope `a = sd(μ̂)/sd(ν) ≈ 0.22`, i.e. the generator was **~4× under-dispersed**.
- **§7.6(iv) fired.** The fidelity gate reported `pass: true` while its `pass` field was literally
  `pass_kurt and pass_memorisation` — design §7.4's criterion (b) was computed, printed and never
  tested. The two ACFs it printed came from two different estimators (within-path 60-sample
  demeaned for the simulator, full-series for the market), so the alarming 0.134-vs-0.442 headline
  was an artefact; but **implementing (b) as written failed at 0 of 10 lags**, by 4–26 sd.
- **§7.6(i) was not cleared either — V2c passed *because* of the defect.** `σ_noise` is a
  Monte-Carlo error that scales with the spread of `μ̂`, so a narrow `μ̂` shrinks noise and signal
  together. V2's own Gaussian toy, operating near the calibrated dispersion, had already failed
  the same criterion and that failure had been written off as a toy artefact.
- **Design §7.4 was structurally blind to the defect that mattered** — all three of its criteria
  are **scale-invariant**, so no calibration error can trip them.
- **A silent configuration fallback.** The run used `bins = 8, σ = 0.25`, the pair V2 explicitly
  rejected, because `_frozen()` read `gate_v2.json` inside a bare `except Exception:`. The same
  fallback would have applied to a 60–120 GPU-h frozen protocol.

### The fix stage (§F) and its review (§G/§H) — and what they got wrong about each other

**§F's root-cause fix is the best piece of work in the problem so far.** The under-dispersion was
traced not to epochs, capacity or target normalisation but to the flow's **reference measure**:
`N(0, I₆₀)` white noise against a target whose path covariance has eigen-sds spanning 0.57 → 44.9.
For Gaussian base and target the interpolant covariance commutes with `Σ`, so the flow
diagonalises and each eigendirection is a scalar ODE with exact gain `√λ`; discretising that
predicts **0.276** of target dispersion for white/Euler-8 against a measured 0.259. The decisive
evidence is a controlled experiment — **the same trained weights** sampled at 8/32/128 steps move
the ratio 0.457 → 0.578 → 0.619; under-training does not respond to step count. Fix: a driftless
Gaussian random-walk reference at the trailing scale `σ̂_t` (a white base in the per-minute
*increment* coordinate; `cumsum` is linear, causal and invertible so the causal-masking argument
is untouched), plus **Heun-8 (16 NFE)** selected by a measured criterion rather than by cost.
Amendments **A2/A3**.

§F also added a calibration gate (§7.4(d): coverage, dispersion ratio, ODE stability), wired
§7.4(b) into `pass` with the same windowed estimator on both legs, and made `frozen_cfg()` raise
rather than fall back (**A1**), stamping the resolved configuration + `gate_v2.json` SHA into
every output.

**§G then found that both new gates close on air** — §7.4(d) *passes* for a zero-velocity
generator whose output simply *is* the new reference measure (dispersion 1.078, cov90 0.896, ODE
drift 0), because the amended reference measure is already almost the target's unconditional law.
It also found two code blockers (V1/V4 validating a different statistic from the one §7.6 reads;
§7.4(b)'s strictness silently coupled to `n_paths`) and an **arithmetic error in a published
claim**: A5's "even a perfectly calibrated generator leaves `s_dir` ~92 % collinear with `z_t`,
and no amount of generator quality removes it" holds `a_t` constant at the **median** 0.855, when
the moment a calibrated `a_t` must match is **`rms(a_t) = 1.1365`** with `sd(a_t) = 0.5682`. The
`−(1−a_t)z_t` term is structural; **its dominance is not.** Amendment **A6** withdraws the
justification, keeps the action (control for `z_t`), and **re-opens the control set as a design
decision** — because the linear `z_t` control leaves the `a_t·z_t` interaction behind, and both
factors are `F_t`-measurable and fed to arm D. §H implemented §G's three cheap fixes and found a
fourth: the real ACF leg was shifted one minute against the block grid the simulated leg lives on.

### Second dev-scale run (§I, 2026-08-10, fresh RunPod pod) — `results/gate_dev.json` @ `0614fb2`

Same rung, epochs, anchors and evaluation window; **Brownian reference, Heun-8, N = 256**;
11.3 minutes, no errors. The fresh pod had no `results/gate_v2.json`, so `frozen_cfg()` correctly
refused to run and V2 was regenerated — **and the regenerated sweep selected `bins = 12, σ = 0.5`
where the original selected 16**. That affects `s_mag`/MAG only; `s_dir` is computed by the `m = 3`
Sinkhorn at `eps_dir = 0.05` and is untouched. Overall `pass = false`.

| block | run 1 | run 2 | verdict |
|---|---|---|---|
| `calibration.pass` | *(gate did not exist)* | dispersion **0.979**, cov90 0.895, cov50 0.546, ODE drift 4.1 % | **PASS** |
| `v2c_real_s_dir.pass` (orthogonalised, binding) | fail by 0.5 % | λ⊥ 0.8349, floor 0.02087 vs 0.0217 | **FAIL by 3.8 %** |
| `v2c_real_s_dir.pass_raw` | pass (+14.7 %) | λ 0.8570, 0.02143 vs 0.0217 | **FAIL by 1.3 %** |
| `v2c_real_s_shape.pass` | *(not computed)* | λ⊥ 0.9458, `N*` = 93 | **PASS** |
| `v2c_real_s_mag.pass` | pass, rejected estimator | λ⊥ 0.9865, `N*` = 22 | **PASS**, new estimator caveat |
| `fidelity.pass` | criterion (b) unwired | 1 of 10 lags inside CI, both legs agreeing | **FAIL** |
| `neff` triggers | pass | pass, all haircuts capped at 1.0 | **PASS** |
| dev P1, DIR:S_vs_D | t = −2.03 (uncontrolled, 97 % `z_t`) | t = −1.47 (controlled) | not significant |

**1. The §F dispersion fix is validated, not relocated.** `dispersion_ratio = 0.9788`
(`a_gen_rms` 1.03205 ÷ `a_real` 1.05437) against 0.26 before — a 40× reduction in the error.
Nothing but the reference measure and the integrator changed; the step-count signature collapsed
from 26 % across 8/32/128 to **4.1 %** across 1×/4×; `rms(a_t)` recomputed independently from the
reported mean and sd of `a_t` matches `a_gen_rms` to 7 s.f.; and `s_mag`'s excess over the
identical-law floor halved (18.8× → 8.7×). **This is a root-cause fix that predicted its own
result before the run.** What moved instead is smaller and different-signed: the PIT is
significantly non-uniform (χ² = 42.72 on 9 df, p ≈ 2.4e−6) with a **hump**, and `kurt_sim` 22.63
is now outside the realised bootstrap CI [7.73, 17.71] — the residual mis-calibration is now
**excess kurtosis**, i.e. tails too fat, where it used to be a law 4× too narrow. Nothing fires
(§7.4(a)'s criterion is the [0.5, 2] band, and 1.775 is inside it), but the kurtosis CI was cited
as corroborating evidence in run 1 when it passed and is set aside in run 2 now that it fails.

**2. V2c fails on both criteria, and the pass would be ≥89 % vacuous anyway.** λ⊥ = 0.8349 needs
0.868. `N_for_lambda_0868 = 342`. The exponent risk is genuinely small (342 at γ = 0.5, **351** at
§4.3's measured two-draw γ = 0.456, 367 at γ = 0.40, 439 at the K-contaminated 0.267 — so
`N = 512` clears under every exponent on the table). The untested assumption is that `σ_signal⊥`
is invariant in `N`: the two-draw estimator counts any `F_t`-dependent finite-`N` map bias as
signal, and empirically `σ_signal⊥` and `σ_noise` have moved almost in lockstep across every
change (×3.37 vs ×3.80 run 1 → run 2, which is why λ⊥ went *down*). Both prior projections of this
quantity missed by ~10× in opposite directions. **The right response is to measure it at
`N ∈ {256, 512, 1024}` — signal stage only, under a GPU-hour — not to act on 342.** And the
criterion is nearly hollow until the A6 decision lands: `σ_signal⊥ = 0.419` while `s_loc`, the
only component of `s_dir` that is not a function of the trailing state, has sd 0.1379, so **at
most 10.8 %** of what V2c measures resolution *of* can be transport-free content — and that is an
upper bound, since `s_loc` itself carries Monte-Carlo noise. Raising `N` is explicitly sanctioned
by A5 and is not threshold-shopping, but it answers a resolution question about a statistic whose
content is mostly `a_t·z_t`.

**3. §7.4(b) fails at 1 of 10 lags — and this is the most informative line in the run.** Against
the iid floor that a zero-velocity generator produces by construction, the simulator sits **+11.9
CI half-widths above the floor at lag 1** (+7.3 even under the maximum plausible within-event
correlation inflation), and reproduces the market's within-hour clustering excess at a ratio of
**0.45–0.74 across the ten lags, mean 0.598**, with the right decay shape. rms deviation fell
from ~11.6 half-widths to **3.68**, all one sign; both real legs (full-dev and eval-window) return
the identical inside/outside vector, so §H.2's disagreement-⇒-INCONCLUSIVE rule does not fire and
the gate fails on merits. The amplitude ratio is robust: 0.590 using the gated 4,054-window
simulated estimate against the full-dev real leg, 0.560 against the eval-window leg, 0.590/0.557
using all 393,216 simulated windows. **This is not the conditionally-uninformative null** — the
run-1 profile was 1.71× too much at lag 1 and at the floor from lag 3 (wrong shape, wrong sign of
error); this one is right-shaped and uniformly ~0.6× in amplitude, which is the signature of an
under-fit or over-smoothed conditional model rather than a dead one.

**The load-bearing qualification, which the design's own logic requires: §7.4(b) tests within-block
*volatility* memory, not dependence on `F_t`.** A generator that had learned a single
*unconditional* within-block ARCH shape and ignored its conditioning entirely would produce
exactly this ACF. So §H.4's blocking question — "does this generator carry any conditional
information at all, now that the reference measure hands it the marginal law for free" — is
**answered only for the strict zero-velocity null, and remains open for the null that actually
matters.** The criterion that would settle it is **§7.4(d4)** (CRPS/log-score skill against the
reference measure, bootstrap CI on the skill score excluding zero), specified in §G.3, asked for
in §G.8 item 5, **and still not implemented** — verified directly: `gate_dev.json` contains no
`crps` or skill field anywhere. `sd(a_t) = 0.355` is not a substitute, because the reference
measure is already scaled by `σ̂_t` and the zero-velocity null has a varying `a_t` all by itself.

**4. The dev P1 diagnostic is mostly a finding about arm D, and it stays uncitable.** §D.4's five
reasons and §E.1's sixth stand unchanged: selection-contaminated held-out tail, one contiguous
~4-month window, one regime draw, no surrogate null, and the design's own Holm level needs
|t| ≥ 2.4977, which nothing in the table reaches. The strongest statistic is not about S at all —
`z_t` alone against arm D's error gives **t = +2.155, ρ = +0.065**, i.e. **arm D's 60-minute
forecast error correlates positively with the last completed standardised block return.** §D.4
inferred that from a 97 %-collinear regressor at the degenerate generator; it is now measured
directly at a different generator with the confound removed. It matters because D is the baseline
in every primary comparison: a baseline that leaves momentum on the table makes §7.6 clause 3
(the L3 guard, `ΔR²_OOS > 0`) easier to clear for a reason that has nothing to do with transport.
**It is a hypothesis to test with the capacity ladder, not an established defect** — at t = 2.16
it is the best of six statistics on a selection-contaminated window, and §D.4's own reason 2 (the
serial rescale that turned run 1's t = −2.03 into −1.95) was not applied to it. The ablation
ordering S⁻ (|t| 1.65) > S (1.47) > S_shape (1.11) is monotone against the transport half, but
the differences are ~0.3–0.7 SE on a correlation scale and are best read as **uninformative**
rather than bearish. MAG rose 1.50 → 1.94 and is still not significant in the *easy* family.

**5. Newly surfaced.** (i) **The V2b selection rule is unstable across reseeds** — `argmax res_25pct`
over a 15-point sweep of a ratio of Monte-Carlo means; the top four configurations score 6.64 /
6.26 / 6.26 / 5.97, and the newly selected `(12, 0.5)` has relative bias **−0.238** at `s₂ = 1.4`
against **−0.027** at the previously frozen `(16, 0.5)` — ~9× worse on the very measure §4.2 used
to reject `bins = 8`. The same sweep now reports `res_10pct` = 1.42 at `(16, 0.5)` where §4.2
recorded 2.68. **A1 made configuration resolution a hard stop but did not make selection
reproducible**, and §I.4's claim that the MAG numbers are now on "a properly-configured `s_mag`"
is too strong: one mis-configuration was replaced by a milder one. (ii) `gate_v2.json`'s own
verdict block records four `false` flags (`V2a_joint_rate_pass`, `V2b_bias_pass`, `V2c_toy_pass`,
`V2_pass_pending_real_v2c`) that `frozen_cfg()` still does not check, and the "stale file"
explanation is gone now that the file is freshly regenerated. (iii) The regenerated Gaussian toy's
own V2c reads **λ = 0.585**, implying `N ≈ 1,506` on an analytically known configuration — a
second, independent caution against confidence in `N = 512`. (iv) `pass_ode` is 4.10 % against a
5 % band **with independent base draws** for the 1× and 4× legs, and its sign flipped relative to
§F.2's −3.3 % measurement, so an unknown part of it is Monte-Carlo noise; §G.7 item 5 (common
random numbers) is now load-bearing rather than a tidy-up. (v) `cov50 = 0.5457` passed by 0.004 on
a ±0.05 band — 0.44 binomial SE from failing. (vi) `dev_signals.npz` is **still uncommitted** for
the third time, and the A6 control-set decision needs precisely that file.

### Third dev-scale run (§L, 2026-08-11, third fresh pod) — `results/gate_dev.json` @ `097313b`, verified in §M

Same rung / epochs / anchors / window; §7.4(d4) live for the first time, the A8 V2b selection rule
active, common random numbers on §7.4(d3). **8.5 minutes**, no errors. Overall `pass = false`.
§M re-derived every number from the committed JSON alone
(`research/problem8_synthetic_transport/p8_verify_section_L.py`, re-runnable, CPU, ~30 s) and
**reproduced all of §L's arithmetic to 8 s.f.**, then downgraded one headline and upgraded one
hedge.

| block | run 2 | run 3 | verdict |
|---|---|---|---|
| `calibration.pass` | true | true (disp 0.976, cov90 0.896, cov50 0.546, **paired** ODE drift 2.85 %) | **PASS** |
| **`skill_d4.pass`** | *(criterion did not exist)* | **true** — primary +0.787 % (p 0.00275), vs the Gaussian reference +1.854 % (p 0.0) | **PASS** |
| `skill_d4.directional_component_significant` | — | **false** — location **−0.572 %**, CI [−1.052, −0.137], `p_le_zero` 0.990–0.995 at *every* block length | see below |
| `v2c_real_s_dir.pass` (⊥, binding) | false, λ⊥ 0.8349, `N*` 342 | **false**, λ⊥ **0.7997**, `N*` **442** | **FAIL, and further away** |
| `v2c_real_s_shape.pass` | true, `N*` 93 | true, λ⊥ 0.9279, `N*` 127 | **PASS** |
| `fidelity.pass` | false, 1/10 lags | **false, 1/10 lags**, legs agree, excess ratio 0.594 replicated | **FAIL** |
| dev P1, DIR:S_vs_D | t = −1.47 | t = **+0.16** | sign flipped on a retrained generator |

**1. §7.4(d4) is the headline, and the decomposition is what makes it readable.** Against `R3`
(`σ̂_t√60 · W`, the zero-velocity null handed the correct *pooled shape*) the model wins +0.787 %;
against `R1` (`N(0, σ̂_t√60)`, the flow's own reference measure) +1.854 %. **58 % of that second
figure is nothing but having the right unconditional fat tail** (`R3` beats `R1` by +1.075 %),
which is exactly the free lunch §K.1.1 built `R3` to charge for — so the primary is the number to
quote. The three reported channels compose multiplicatively into it: location **−0.572 %**, scale
**+0.995 %**, residual shape **+0.359 %**.

**2. The location result is read correctly, and it is a *fifth* outcome §K.1.4 never enumerated.**
`p8_skill.py` sets `directional_component_significant = (skill > 0 and ci.lo > 0)` and emits A7's
interpretation rule verbatim; a negative location is "not accompanied by a positive" one, so the
routing is compliant and the pipeline did **not** promote a MAG result into a DIR one — which is
what A7 exists to prevent. But §K.1.4's four pre-registered outcomes cover "location CI straddling
zero", not "location CI excluding zero **from below**", and its gloss for that branch
("remains open, untested") is the wrong description of a significantly negative estimate. The
`interpretation` string inherits the same wording and should be given its own branch.

**3. §M's downgrade: the scale-vs-shape attribution is NOT determined by this run.**
`R5 = m̂_t + ŝ_t · W` is described in A7/§K.1.1 as "R3 with the generator's own location **and
scale**", but `W` is *not* standardised (`atom_sd = 1.18638`), so `R5`'s law has width
`1.186 · ŝ_t` — **1.158× the generator's own calibrated conditional sd**, using only eval-window
quantities (`sd(W) × dispersion_ratio`). A seeded simulation puts the CRPS cost of that offset at
−0.573 % (Gaussian outcome) to +0.412 % (`t4.15` outcome) — **the same size as the entire
+0.359 % shape channel and up to 58 % of the +0.995 % scale channel, with a sign the JSON cannot
pin down.** So §L.1.3's *"conditional SCALE information is established, decisively"* is
**withdrawn**; §L.1.3's alternative diagnosis (train→eval *tail* drift, `atom_kurtosis` 43.71 vs
`kurt_real` 12.75) is also unevidenced, because those two kurtoses are computed on differently
standardised series (`Y/(σ̂√60)` on train vs pooled-sd-standardised raw block returns on eval).
**The primary binding comparison never touches `R5` and is unaffected.** Fix: score `R5` at
`ŝ_t/sd(W)`, and report the primary against a level-optimised `λ·σ̂_t√60·W` as a conservative
lower bound. Both are free, CPU-only.

**4. §M's upgrade: the location channel is 2.2–3.3 σ away from *pure noise*.** §L.1.4(b) computed
the pure-noise CRPS penalty of an independent shift of the observed size (`u = 0.1477`) as
+1.08/+1.21/+1.35 %; §M reproduces it by simulation (+1.094/+1.226/+1.367 %) and turns it into a
statistic the observed penalty of 0.572 % ± 0.241 % is **z = +2.17 to +3.30** away from. That
implies `β = 0.24–0.29` and a raw `ρ(m̂_t, Y) ≈ 0.035–0.048` — **1.4–1.9× `ρ_floor`, not below
it**. Read together with `DIR:Sminus_vs_D` (`ρ_raw = −0.055`, `ρ_partial = −0.046`), **the live
DIR failure mode is L3 redundancy — "simulating reproduces what forecasting already knows" — not
"there is no directional content"**, and one free regression on `dev_signals.npz` separates them.

**5. The location test cannot certify absence anyway.** SE 0.241 % ⟹ a 2-SE detectable location
skill of 0.482 % ⟹ **ρ ≈ 0.089–0.098**, against a `ρ_floor` of 0.025 (skill 3.1e−4, 0.13 SE).
Even at the full protocol's pooled `n_eff ≈ 24 k` the resolvable ρ is ≈ 0.058, **still 2.3× above
`ρ_floor`**. A7 was right to make this component non-binding.

**6. Fidelity: one branch is now CLOSED.** `fidelity.acf_ode_paired` — the same base draws
integrated at 8 and 32 steps — gives an excess-ratio 4×/1× of **1.008–1.062** where closing the
gap to the market needs **×1.68**. **Discretisation is dead as an explanation for the ~0.6
amplitude deficit.** That leaves under-fit (the capacity ladder is the lever) against structural
to marginal-velocity flow matching (a design change is the lever), and `skill_d4`'s decisive
conditional-scale-or-shape content shifts weight toward *structural*: a model under-fit enough to
lose 40 % of within-hour clustering is an odd model to deliver that. The remaining cheap
discriminator is §J.3.4 item 2 (ACF amplitude at 10/20/40 epochs, ~1 GPU-h).

**7. Why V2c⊥ moved *backwards* — checkable, and it checks out.** Not the V2b fix: `TR.s_dir` takes
only `(eps, iters, coord)`; `(bins, σ)` enter `aw2_smoothed`/`s_mag` alone, and `eps_dir = 0.05`
in both committed configs. Nor the CRN change: the §7.4(d3) legs draw from a separate generator
and bypass `gen` entirely, so `ga`/`gb` consume the identical RNG sequence. Nor the device RNG:
Philox reassignment across SM counts changes *which* value lands where, not the law, and `σ_noise`
is an average over 3,000 × 256 draws. By elimination it is **generator-training variance on a
third fresh pod**: `σ_noise` +11.7 % (≈ 9× its own sampling error) at `val_S` identical to 4 s.f.,
dispersion to 0.3 % and `sd(a_t)` to 1.3 %. Consequence: **`N*` is a random variable** — 340 vs
442 on two draws of the same procedure (+30 %) — so §I.2's *"N = 512 clears under every exponent"*
is **withdrawn** (γ = 0.267 → 709) and `N = 1024` is the margin-carrying choice. §M's sharpening:
this is not a coincidence but a **gate-coverage gap** — §7.4(d)'s whole calibration block is
computed on readout coordinate 0 only, while `s_dir`'s Sinkhorn cost uses all three coordinates,
so the gate is structurally blind to what moved. Any `N`-sweep must run **two generator seeds**
and report calibration **per readout coordinate**.

**8. The V2b fix worked as specified and exposed four deeper problems — blocking for MAG.** The
sweep now runs 4 seed blocks × 48 reps, `selection_stable = true`, and the pre-A8 rule is measured
to have **4 distinct winners on 4 seeds** — §J.1's anecdote is now a statistic and the old
procedure is demonstrably a coin toss. But the selected pair is **(16, σ = 0.0)**, and:
(i) the gate *selects* on the 4-seed × 48-rep bias (−0.0186 ± 0.0173) and *grades* on a 24-rep
single-seed one (−0.1182) — a ~3 σ disagreement, so A8 principle (ii) is not achieved in
implementation, and the JSON's pre-registered `consequence` string is now false;
(ii) `aw_run` grades against the **unsmoothed** analytic `AW₂²`, so σ > 0 is charged a bias that is
not an error — **`s^mag` as frozen is an unsmoothed nested-OT statistic with no convergence theory
behind it**, i.e. design §1.2's *"single most important technical change in this design pass"* has
been silently de-selected. This needs a dated amendment, not a patch;
(iii) `V2b_monotone_pass` now **fails** (0.9589 vs 0.99): the analytic target is symmetric in
`|s₂−1|`, yet the estimator resolves a 40 % narrowing at 63 above the identical-laws floor and a
40 % widening at 144 — a **2.29× asymmetry** that ranks a 40 % narrowing *below* a 25 % widening;
(iv) **new in §M** — the 5 % bias screen is applied to a statistic whose own seed-level sd is
3.5 %, so "13 of 15 cells removed" is itself a noisy selection (cells were dropped 0.6–0.9 SE
beyond tolerance) and A8's 1-SE tie rule is applied to the resolution statistic but not to the
bias screen.
§M also notes §L.5's *"a bias-constrained selection can only ever choose σ = 0"* over-states:
`(16, 0.25)` was admissible and was the runner-up; the mechanism is systematic disadvantage, not
prohibition.

**9. Smaller items.** The dev P1 `DIR:S_vs_D` statistic **flipped sign under a retrained generator
at fixed window and fixed regime** (t −1.47 → +0.16) — §7.6(v) covers fold-to-fold instability but
seed-to-seed instability at a fixed window is not in the decision rule at all, and every OOS fold
in the frozen protocol is a fresh training draw. `CONTROL_ONLY z_t vs D` strengthened again
(t +2.155 → **+2.431**, ρ 0.091) on an independent generator — arm D under-fitting its own input
remains the most likely way a DIR rejection could be manufactured without transport content, and
it still does not reach the design's |t| ≥ 2.4977. §7.4(d3) is resolved by the pairing (drift
+2.85 %, CI [2.67, 3.04]), so the converged dispersion ratio is **1.0035** — calibration is
essentially exact once discretisation is accounted for. `kurt_sim` 22.6 → 19.2; `nn_ratio`
1.0007. §M correction: §L.2.2's *"the MAG haircut is capped at 1.0 on the most persistent series
in the run"* is wrong about its target — the haircut is computed on the **moment** `(s_mag−mean)·e`
that P1 tests (design A5), whose measured ACF is `max|ρ| = 0.053`, not on `s_mag` itself.

### What the gate stage still does not have

V0 (recovery) and V1 (size/sharp control) unrun at scale; V4 (surrogate size) unrun; `gate_v3.json`
invalid because it used fallback serial geometry; **the capacity ladder never run** — `mid` was
*asserted*, while §3.3 says the rung "is validation-selected rather than asserted" and that `small`
is "a live candidate and not a formality". §7.4(d4) is now **built and measured** (§K/§L), which
closes the largest gap in the list. §7.6 requires **V0–V4 all passed** before any verdict, and
`gate_v2.json` currently fails **four of five** binding V2 flags (`V2a_joint_rate_pass` γ = 0.3229
against 0.40, `V2b_bias_pass`, `V2b_monotone_pass`, `V2c_toy_pass`; only
`V2b_resolves_25pct_at_2sd` passes) — plus `V2b_selection_stable`, which went **false** at run 4
when the sweep moved bin count as well as σ. `dev_signals.npz` was finally **committed at run 4**
(§O/§P) after eight sections of asking, and unlocked every direct measurement below. **None of
these gaps is now on the critical path, because the investigation stops before the protocol that
would need them** — they are recorded so that a future resumption knows exactly what it inherits.

### Scope decision (§N, 2026-08-11) — the A6 control set and the DIR/MAG priority, resolved

Two decisions had been deferred through six sections (§H.4, §I.7, §J.4, §L.7, §M.7), each of
which explicitly declined to make them unilaterally. Both are now resolved in
`gate_stage_results.md` §N, with full reasoning; summary here.

**A6 (the DIR control set): option (a) — extend to `[z_t, a_t, a_t·z_t]` — adopted as PRIMARY /
binding.** `s_shape` (option (b)) and the raw uncontrolled `s_dir` remain reported, never
binding; option (c) (declaring the interaction in scope) is rejected on the replicated evidence
that arm D under-fits `z_t` (`CONTROL_ONLY z_t vs D`, `t = 2.155 → 2.431` across two independent
generator draws, §I.4/§L.6). The choice completes an action design amendment A5 already
committed to — removing dispersion-modulated content from the DIR read-out — which the linear
`z_t`-only control did not achieve: `s_disp = −(1−a_t)z_t = −z_t + a_t·z_t` lies exactly in the
extended control set's span, so it is now removed in full. **The honest cost:** V2c resolution
gets strictly harder, not easier, and the amended statistic's resolution at a real (non-null)
generator has never been measured — that measurement is next-step item 1 below. `design.md`
§5.1 (P1/P2), §7.2 (V2) and §7.6 are amended to the new control set, with the pre-A6 statistics
retained inline as superseded, not deleted.

**DIR/MAG scope: DIR remains the pre-registered primary hypothesis. No pivot to MAG.** Both
families are blocked by the identical two live gates (§7.6(iv) fidelity, §7.6(i) V2 resolution)
on the identical generator, so this was never really a resource contest between two tracks —
`skill_d4`'s MAG-dimension pass is a generator-fidelity finding, not a validation of the
transport statistic `s^mag` (§L.2.2: "it says nothing about L2/L3 for `s^mag`"), so MAG is not
in fact further along toward answering its own commissioning question than DIR is toward
answering its. Reclassifying DIR as secondary now, after seeing which family happened to clear a
generator-level check first, would be the family-level version of the same threshold-shopping
this document has refused five times over at the statistic level. The DIR-specific evidence,
correctly read, is not bearish either: the location channel sits 2.2–3.3 σ from pure noise
(§M.3), implying raw `ρ(m̂_t, Y) ≈ 0.035–0.048` — **above** `ρ_floor` — with the live failure mode
diagnosed as L3 redundancy (duplicating what arm D already knows), not absence of content.
MAG-specific estimator repair (the V2b defects) is **deferred, not abandoned** — it does not gate
any DIR-track work and is only needed once a MAG-specific verdict is actually being finalised.
When the shared gates eventually clear, both families are tested together from one OOS pass, per
`design.md` §2.2's original two-target-family pre-registration — there is no reason to compute
only one once the generator and event stream exist for both.

### Fourth dev-scale run (§P, 2026-08-11) — the first DIRECT DIR measurements, verified in §Q

`results/gate_dev.json` + `results/dev_signals.npz` + `results/dir_clarify.json` @ `a99d238`. The
first run with (i) a genuinely complete `dev_signals.npz` (asked for in **eight** prior sections),
(ii) the two §O V2b fixes live, and (iii) §O's four measurement scripts executed against real data.
§Q re-derived every number from the committed artefacts with independently written code
(`p8_verify_section_Q.py`, read-only, ~30 s, 30 assertions, `ALL CHECKS PASS`) and **confirmed §P**,
with six localised corrections that change no conclusion.

**1. The headline inversion, and it is about arm D, not about direction.** `dir_clarify.json`
reports `ρ(m̂, Y) = +0.0038` [−0.048, +0.055] and `ρ(m̂, Y − f^D) = −0.0729` [−0.145, −0.0086] —
the second significantly negative. That second statistic is **not a partial correlation**; nothing
is residualised on `f^D`, whose coefficient is **forced to 1** (it is design §5.1's P1 moment). It
decomposes exactly (closes to 1.4e−17):

```
rho(m, Y-D) = rho(m,Y)*sd(Y)/sd(e)  -  rho(m,D)*sd(D)/sd(e)
  -0.072876 =      +0.003203        +        -0.076079            rho(m_hat, f^D) = +0.1424
```

**The agreement term is 96 % of the decomposition's total magnitude and the "truth" term is
+0.0032, of the opposite sign to the statistic.** And arm D's return head is broken: **OOS
R² = −0.4059** (MSE 1.41× the unconditional variance), `sd(f^D)/sd(Y) = 0.633`,
`ρ(f^D, Y) = −0.0032`, optimal shrinkage **−0.005**, `ρ(Y−f^D, f^D) = −0.537`. Enter `f^D` as a
free regressor and **every DIR statistic collapses**: `m̂` +0.0057 [−0.043, +0.053]; `s⁻` +0.0165;
`s_dir` −0.0120; `s_shape` −0.0170. §Q ruled out the four ways this could have been an artefact —
residualisation over-fitting (there is no residualisation and zero fitted degrees of freedom), a
sign error (the identity closes), a units mismatch (R² = −0.357 recomputed entirely in `σ̂_t`
units), and a lag/index bug (`ρ(f^D, z_t) = −0.092`, not ≈ 1) — plus a fifth §P did not test: the
forecast is **not** a constant bias × `σ̂_t` (`R²` of `f^D` on `[1, σ̂_t]` = **0.0008**).
The same network's log-RV head is fine (ρ +0.594, R² **+0.285**, shrinkage 0.695), so the diagnosis
is the conditional-mean head. **§Q's sharpest corroboration, which §P does not use:** arm S's *own*
location head, on the identical `F_t` with the identical backbone and budget, emits
`sd(m̂)/sd(Y) = 0.121` at forecast R² = **−0.014** (essentially the zero forecast) against arm D's
0.633 and −0.406 — a 5.25× amplitude difference. So this is **not** "the 60-minute return is
unforecastable so every arm looks bad"; the flow's reference measure anchors S's location and arm
D's free quantile head has no anchor. The remedy is therefore **shrinkage/early stopping/validation
selection for arm D — which the design never specifies anywhere** — as much as it is §3.3's rung.

**2. A specification defect in the design's primary test — amendment A10.** P1's null
`E[(Y − f^D)s] = 0` is the orthogonality condition of an **efficient** forecast; when `f^D` is
inefficient it is false *a priori* for every `F_t`-measurable `s` correlated with `f^D`. This is
the same *class* of defect §1.1 rejected Giacomini–White for. **A10** re-states P1 in Chong–Hendry
form with `f^D` entered freely and `δ̂` reported as a baseline-health diagnostic; the differenced
form is reported, never binding. **P2 (`ΔR²_OOS`) needs no amendment** — it already estimates every
coefficient freely and recursively — so the design has one sound and one unsound primary statistic,
and only the unsound one has ever been computed. Related: the four-times-replicated *"arm D
under-fits `z_t`"* finding decomposes as +0.0703 = +0.0210 (real momentum, `ρ(Y,z) = +0.0249`) +
**+0.0493 (arm D's own spurious −0.092 loading)** — **70 %** is a property of `f^D`. §N.1.2's
conclusion from it (reject A6 option (c)) survives; its stated mechanism was wrong.

**3. Measurement 3 — no tension with A6, and A6's stated cost was over-pessimistic.** `s_dir`'s
residual on the full A6 control set is 0.4725 against `sd(s_loc) = 0.1369` — **ratio 3.45**, where
§H.3.3's symbolic null predicted ≈ 1. No contradiction: that calculation ran on a zero-velocity
null with an **affine** map where `s_shape ≡ 0` by construction. Its actual claim — that
`s_disp = −z_t + a_t·z_t` lies **exactly** in the control set's span, which was §N.1.4's
load-bearing argument — is confirmed to **1.92 × 10⁻⁸**. What survives is `s_shape`, the entropic
map's non-affine remainder, which §I.5 recorded two runs earlier. (**§Q correction:** §P.2.1's
component table mixes sampling draws — `s_loc`/`s_disp` are written only under `if tag == "a"`, so
`s_loc + s_disp + s_shape ≠ s_dir` for the two-draw arrays §P decomposed, which is why its shares
sum to 1.028. Redone consistently on draw a, where the identity is exact: `s_shape` **0.899**,
`s_loc` 0.076, cross 0.025, sum **1.0000**. The conclusion is unchanged and cleaner.) §N.1.6's
missing number is now measured: the A6-controlled V2c gives λ = **0.8214**, `N*` = **377**, only
**+3 %** over the A5 estimand — not the order-of-magnitude blow-up §N.1.4's "most pessimistic
reading" allowed for. **A6 option (a) is confirmed, and its one un-measured input is favourable.**

**4. And the two measurements are consistent, not contradictory.** Existence/magnitude versus
usefulness. The proof is one line: residualise `s_dir` on the A6 controls and correlate it with `Y`
directly — **−0.0120, CI [−0.064, +0.045]**. The surviving transport-specific variation is real
(81 % signal, 19 % Monte-Carlo) and resolvable, and predicts nothing.

**5. What else run 4 settles.** The §O V2b fixes worked and the sweep selected **(bins 24,
σ = 0.25) — the first smoothed pair in the project's history**, restoring design §1.2's
Larsson–Park–Wiesel `n^{−1/2}` basis for `s^mag` that §L.5 found had been silently de-selected;
`v2c_real_s_mag` passes with the widest margin yet (λ⊥ 0.9775, `N*` 37). Fidelity fails identically
for the **fourth** consecutive run (1/10 lags, legs agreeing on the verdict, sim/real excess ratio
**0.60** against 0.598 and 0.594 on the two previous independent generators; 4× the ODE steps buys
~2.4 % of a needed ~66 %, so §L.4's closure of the discretisation branch replicates). MAG's one
significant statistic is **the same artefact as §P.1**: `MAG:S_vs_D` reached t = 2.81 — its first
crossing of the design's own operating level — but with `f^D_lrv` free it reverses to
ρ = **−0.0393**, because `f^D_lrv`'s optimal shrinkage is 0.695, not 1. `DIR:S_vs_D` flipped sign
for the fourth time across four training draws at fixed window and fixed regime (−2.03 → −1.47 →
+0.16 → −1.38): **the dev P1 table is noise and must never be cited.**

**6. §Q's two additions and one restored condition.** (i) **`ρ(s_mag, Y_logrv) = −0.190` is
solved**, not a pending work item: `ρ(s_mag, log σ̂) = −0.429` and `ρ(Y_logrv, log σ̂) = +0.572`, so
their product (−0.246) more than accounts for it, and the **partial given `log σ̂` is +0.075 — the
right sign**. `s^mag` is large when the conditional law is narrow against the pooled trailing law,
i.e. when current volatility is low, and low volatility predicts low future RV. A real limitation
of `s^mag` as an "unsigned regime gauge" (it also reads onto §L.5 item 3's 2.29× resolution
asymmetry), not a defect. (ii) **The linearity scope-limit is closed at this resolution**: Spearman,
Kendall and sign-agreement are null on all six DIR signals (largest |Spearman| 0.031, smallest
p 0.090, every sign-agreement within 0.008 of a coin flip). (iii) §L.1.5's **plug-in CRPS
sensitivity is restored as a standing condition** — §P.4.1 quoted `skill_d4` without it; under the
plug-in estimator the primary is +0.459 %, p = 0.068 and **would not pass**. One implementation gap
is also recorded: **§N.1.5's A6 control set is in `design.md` but not in `cmd_dev`**, which still
passes `controls=z_t` (`dev_p1_diagnostic` reports `n_controls = 1`).

### Where problem 8 actually stands, in one paragraph

**The DIRECTION hypothesis is not refuted, not supported, and — by the design's own rule — not
tested; but the scientific prior is now decisively bearish, and for the first time on *direct*
evidence about the signal rather than on accumulated nulls against a baseline.** Measured directly
and baseline-free for the first time: **`ρ(s_dir, Y_{t+h}) = +0.0017`, CI [−0.058, +0.059]**;
A6-controlled **−0.0120, CI [−0.063, +0.043]**. Every rung of the ablation ladder — `s_dir`, `s⁻`,
`s_static`, `s_shape`, `s_loc`, `m̂` — sits inside its own CI, on Pearson, Spearman and Kendall
alike. §M.3's indirect inference (`ρ ≈ 0.035–0.048`, once *"the single most DIR-relevant number
produced in three runs"* and a pillar of §N.2.2's decision not to abandon DIR) is **not
corroborated** — three independent direct estimators put it at 0.004–0.017 — though it is not
refuted either, since the CI does not exclude it. The one apparently significant DIR statistic is
an artefact of a baseline with OOS R² = −0.41 and is **not evidence in either sign**. The label
stays **INCONCLUSIVE** on the design's own terms and not out of caution: resolution is ±0.05 =
2.2× `ρ_floor`; §7.6(iv) fires a fourth time and §7.6(i) is not cleared; and the comparison arm the
hypothesis is *defined against* does not currently work — which also means §7.6 clause 3's
`ΔR²_OOS > 0` guard is **un-protective** right now, so buying the frozen protocol before this
measurement could have manufactured a REJECT from the baseline's condition alone. **Genuine
uncertainty now lives only in the band `ρ ∈ (0.018, 0.05]`, and only at full protocol scale, which
the gates forbid buying.** What *is* decided: the generator carries conditional information
(+0.852 %, p = 0.0015), in **both** the scale (+0.723 %) and shape (+0.703 %) channels and not in
the location (−0.577 %); `skill_d4` is a property of the **generator**, not of either transport
functional, so it does not touch L2/L3 for either family; the A6 control set is settled and its
resolution cost is now measured at +3 %; and **the transport statistic's incremental content has
never been tested in either family, and is unlikely on this evidence.**

### Next step — STOP, after three free documentation items. Nothing here needs a GPU.

§P.5.2, as amended by §Q.8. The three items are kept **not** because they might rescue anything but
because they change what §D–§N *mean* and are all free; a working baseline makes L3 strictly
**harder**, not easier.

| # | item | cost | why it is not optional |
|---|---|---|---|
| 1 | **Write amendment A10** — P1 in Chong–Hendry form, `f^D` entered freely, `δ̂` reported as a baseline-health diagnostic; the differenced (δ ≡ 1) form reported, never binding. P2 unchanged | none, documentation | The current P1's null is invalid whenever `f^D` is inefficient — the same *class* of defect §1.1 rejected Giacomini–White for. It is a specification change and must be dated **before** any OOS number exists |
| 1b | **Record the §Q.4.1 implementation gap**: §N.1.5's A6 control set is in `design.md` §5.1/§7.2/§7.6 but not in `cmd_dev`, which still passes `controls=z_t` (`n_controls = 1` in every committed run) | none | the binding statistic exists only in offline recomputation; any future run would silently report the A5 one |
| 2 | **Diagnose arm D's return head** (OOS R² = −0.41) and re-score every `S vs D` statistic in §D–§N against the corrected baseline. §3.3's `small` rung is *a* lever; §Q.1's finding — arm S's own location head is properly shrunk at the identical capacity — says the missing ingredient is **regularisation/early stopping/validation selection for arm D, which the design never specifies** | CPU + ~1 GPU-h | every `S vs D` number in this document was measured against a forecaster worse than a constant. It **cannot** rescue DIR (§Q.6 item 5 bounds it: even at an implausible repaired `ρ(f^D,Y) = 0.10` the partial is −0.030, inside the CI and the wrong sign) — but it is the only outstanding item that *invalidates* prior conclusions rather than extending them |
| 3 | ~~Resolve `ρ(s_mag, Y_logrv) = −0.190`~~ — **done, §Q.5.** It is `σ̂_t`-mediated (`ρ(s_mag, log σ̂) = −0.429`, `ρ(Y_logrv, log σ̂) = +0.572`) and the partial given `log σ̂` is **+0.075**, the right sign. Record it as a real limitation of `s^mag` as an unsigned regime gauge | none | — |
| 3b | **Carry `skill_d4`'s plug-in sensitivity** with every future quote of its headline (+0.459 %, CI [−0.142, +1.022], p = 0.068 — the primary would not pass under it) | none | restores §L.1.5's standing condition, which §P.4.1 dropped |
| 4 | **Then conclude**, on the record above | none | §7.6's INCONCLUSIVE branch is a **complete, reportable outcome** under the commissioning instruction's "no partial complete", precisely because it is evaluable before any OOS number exists — which is what four rounds have now done |

**Do NOT buy**, and the reasons are specific rather than budgetary: the capacity ladder in full;
V0/V1/V4; the V3 re-run; the `N ∈ {256, 512, 1024}` sweep; the 60–120 GPU-h frozen protocol. The
`N`-sweep in particular is the wrong purchase — it buys **path-count** resolution (it lowers the
Monte-Carlo attenuation λ = 0.821), and de-attenuating the measured A6-partial ρ = −0.0120 by that
factor gives −0.0146, well inside a ±0.05 CI. What binds is **event-count** resolution, which no
amount of sampling supplies. **The single decisive fact is baseline-free and needs no more compute:
the transport-specific component of the primary signal does not correlate with the outcome.**

**Standing prohibitions, all earned, none violated.** No tolerance band on §7.4(b) — it would be
written after seeing a 1/10, exactly the move §E.2/§F.3/§I.3/§J.4 pre-committed against. No
movement of `ρ_detectable` or `ρ_floor`. No promotion of `s_shape` to the DIR read-out because it
clears V2c⊥ — it cleared again at run 4 (λ⊥ 0.9382) and is again not promoted, per §N.1.3. No
quoting `skill_d4`'s scale-vs-shape attribution without the `R5` fix (discharged at run 4).
**`ρ(m̂, Y − f^D)` and every δ ≡ 1 P1 statistic against the current arm D may not be cited as
evidence about direction in either sign** (§P). **`skill_d4`'s primary skill may not be quoted
without its plug-in sensitivity** (§Q). **Do not rent the 4090.**

**The honest summary of the gate stage: it did its job, and the job included stopping.**
In ~40 GPU-minutes it falsified one of its own headline claims (A5's structural collinearity),
root-caused and fixed a 4× model defect with a prediction that landed to 2 %, discovered that two
of its own new gates pass for a generator that has learned nothing, built the one criterion that
can tell "real conditional information" from "reproduces the marginal law", found a specification
defect in its own primary statistical test, and found that the baseline arm every comparison was
measured against is worse than a constant — and then, when the direct measurement finally became
possible, **retired its own best pro-hypothesis evidence on it.** All before a single
out-of-sample number exists, which is the property §7.6 was written to have.

# Survey area #11 / problems 20-27 — financial ML theory: the ranked shortlist is exhausted (added 2026-09-25)

*Added 2026-09-25 on branch `docs/ledger-problems-20-27` (cut from `survey/area11-financial-ml-theory` @ `9df8346`). Append-only: nothing above this heading was edited. This is the roadmap view of the section "Problems 20-27 (FinML autonomous drive), consolidated 2026-09-25" in `SYNTHESIS.md`, which carries the per-problem headline results, verification status and data walls. Every statement here is taken from the committed notes on the named branches; nothing was re-run or re-checked for this update.*

**[CORRECTED 2026-09-25, later the same day; read this first.]** This section was written from the notes for problems 20-23 at their earlier branch tips (`bcf3b7b`, `12c2231`, `52eb108`, `49821cd`). Each of those four problems then received its **first independent referee round**; every referee reported MATERIAL_ISSUES, and labelled corrections were committed at `da9c819` (20), `6893dfc` (21), `b129399` (22) and `edcb427` (23). Problems 24-27 are unchanged. The rows for problems 20-23 in the table below, the correction notes on the survey, the open residues, the verification-debt paragraph, the housekeeping line and the scope statement are corrected **in place**: retracted or narrowed wording is struck through (~~like this~~) or tagged, followed by a `[CORRECTED 2026-09-25]` statement; the pre-referee text is also in git at `9753fb9`. The section "Referee sweep of problems 20-23 (2026-09-25)" at the end of this file summarises the sweep, and `SYNTHESIS.md` carries the per-problem account in full. **[CORRECTED 2026-09-25 (second pass)]** Later the same day problems 20-24 received a **second independent referee round** (20-23: MINOR_ISSUES; 24: MATERIAL_ISSUES, one material finding, namely that Theorem L1 was still called "proved by adaptation" and is now a conditional proof sketch), with second-round commits at `3710a95` (20), `eb0045d` (21), `6da9be0` (22), `934551b` (23) and `40b89b4` (24); the sentence above that problems 24-27 are unchanged is therefore true of 25-27 only. Statements below that the second pass superseded are struck through or tagged `[CORRECTED 2026-09-25 (second pass)]`; the section "Second referee pass on problems 20-24 (2026-09-25)" at the end of this file gives the account, and the text before this update is in git at `797b0b3`.

**"Exhausted" means one thing here.** Each of the 8 candidates on the area-11 survey's ranked shortlist (`papers/market_dynamics_survey_area11.md`, 2026-09-23) has now had an attempt on record. It does **not** mean any candidate is closed: the outcomes below range from an impossibility theorem to an undecided sandwich **[CORRECTED 2026-09-25]** (the impossibility theorems that stand are problem 20's Theorems A and B, which its referee found sound; problem 22's earlier "impossibility" is narrowed to non-identification of the raw decoder read-out, and problem 23's Theorem B is narrowed to a formal statement that is not rigorously proved; see the sweep section below), and the survey's ranks 4-8 were attempted in a different order from their ranking (problem numbers 23-27 map to ranks 7, 8, 6, 5, 4). ~~All eight branches are local-only in `D:\market-dynamics-research` (`git branch -r --contains` returns nothing for any of them as of 2026-09-25), unmerged, with no PR.~~ **[CORRECTED 2026-09-25]** This was true when written and is no longer: the eight branches were pushed on 2026-09-25 to the private origin at their earlier tips (20 at `bcf3b7b`, 21 at `12c2231`, 22 at `52eb108`, 23 at `49821cd`, 24-27 at their current tips `71891ad`, `b46d0c0`, `66728e3`, `c3f28d1`; the remote-tracking refs in the local clone show exactly those tips), ~~and the four referee-round commits (`da9c819`, `6893dfc`, `b129399`, `edcb427`) are local only until pushed.~~ **[CORRECTED 2026-09-25 (second pass)]** Superseded: the first-round and second-round commits are all pushed; the remote-tracking refs in the local clone now show the tips `3710a95` (20), `eb0045d` (21), `6da9be0` (22), `934551b` (23) and `40b89b4` (24), with 25-27 unchanged (`b46d0c0`, `66728e3`, `c3f28d1`); no fetch was run for this update. None of the eight tips is an ancestor of `origin/main`; whether a pull request exists was not checked.

| Survey rank | Candidate (survey's wording, shortened) | Survey label | Problem / branch @ final commit | Outcome in one line (detail and caveats in `SYNTHESIS.md`) | Independent review recorded |
|---|---|---|---|---|---|
| 1 | Wasserstein-DRO certified radius for heavy-tailed / unbounded references | `ready_now` | 20 / `attempts/problem20-heavy-tailed-dro-radius` @ `bcf3b7b` **[CORRECTED 2026-09-25]** (tip now ~~`da9c819`~~ **[CORRECTED 2026-09-25 (second pass)]** `3710a95`, the second-round commit, pushed to origin; `da9c819` was the first-round tip and `bcf3b7b` the tip first pushed) | Impossibility (Thms A-B) plus conditional certified constructions (Thms C-D), two sizing rules, a partial and explicitly non-certified dependent-data extension; coverage never established on real data **[CORRECTED 2026-09-25]** Thm D restated with a narrower class and a weaker guarantee (extra P(T < T_0) term, common alpha); the referee found Thms A-C and the algebra of D sound; the XAUUSD sizing numbers of attempts 3 and 4 were weekend-filler-contaminated and are replaced; DRO-Kelly's no-edge "cross-validation" is retracted (its certified zero is forced by the radius); the GARCH dependence claim now has an i.i.d. control, but the attribution of the thinning gain to dependence removal is withdrawn | ~~Yes, per attempt; found corrections every time; verifier reports not committed~~ **[CORRECTED 2026-09-25]** Same-thread adversarial verification per attempt (found corrections every time; verifier reports not committed), **and, on 2026-09-25, one independent referee round: MATERIAL_ISSUES (4 material, 5 minor); ~~corrected text not re-refereed;~~ the referee's report is not committed** **[CORRECTED 2026-09-25 (second pass)]** A second independent referee round (also 2026-09-25, on the corrected text at `da9c819`) returned MINOR_ISSUES (7 minor findings, no material finding), so problem 20 has been refereed twice; the round-2 edits are not re-refereed and neither referee's report is committed |
| 2 | Adversarial-adversary regret gap in action-dependent-feedback market making | `ready_now` | 21 / `attempts/problem21-adversarial-market-making-tp23` @ `12c2231` **[CORRECTED 2026-09-25]** (tip now ~~`6893dfc`~~ **[CORRECTED 2026-09-25 (second pass)]** `eb0045d`, the second-round commit, pushed to origin; `6893dfc` was the first-round tip and `12c2231` the tip first pushed) | ~~An elementary information lemma plus an empirical beat of ETP's rate on subclasses;~~ **[CORRECTED 2026-09-25]** (see the tag at the end of this cell) the lower bound for the full oblivious class is **not** proved; no regret bound for the new algorithm **[CORRECTED 2026-09-25]** The "lemma" is the source paper's own identity; the corollary was false and is withdrawn; the empirical comparison is a heuristic tested on two sequences (not a counterexample; the paper's OPSR baseline was not run); the lower-bound sketch is retracted as invalid; nothing is proved about the minimax rate **[CORRECTED 2026-09-25 (second pass)]** Both tested sequences are inside the paper's own O~(sqrt(T)) results (constant M_t: Assumption 4 / OPSR; the period-2 alternation `fast_osc`: Assumption 6 / LazyOPSR, Theorem 4), and neither baseline was run; the "3.3 to 5.1" ratio range is one noisy 12-seed set (five sets: per-set ratios 3.3 to 7.8, pooled central estimates 3.8 to 6.1, same direction in every set) | ~~**None** (no adversarial round recorded either)~~ **[CORRECTED 2026-09-25]** One independent referee round on 2026-09-25: **MATERIAL_ISSUES (8 findings, 3 marked material)**; all accepted after the correcting agent's own re-checks; ~~corrected text not re-refereed~~ **[CORRECTED 2026-09-25 (second pass)]** a second independent referee round (on the corrected text at `6893dfc`) returned MINOR_ISSUES (no material finding; 7 entries, 6 requested edits and 1 confirmation), so problem 21 has been refereed twice; the round-2 edits are not re-refereed. The note's title was replaced, but its file name still asserts the retracted framing and was deliberately not renamed (read it as historical) |
| 3 | Nonlinear / autoencoder analogue of the PCA sparse-weak-factor near-sparsity theorem | `ready_now` | 22 / `attempts/problem22-nonlinear-factor-sparsity` @ `52eb108` **[CORRECTED 2026-09-25]** (tip now ~~`b129399`~~ **[CORRECTED 2026-09-25 (second pass)]** `6da9be0`, the second-round commit, pushed to origin; `b129399` was the first-round tip and `52eb108` the tip first pushed) | ~~Exact gauge-symmetry impossibility for unconstrained autoencoders~~ **[CORRECTED 2026-09-25]** (narrowed; see the tag at the end of this cell) (one numerical configuration); its own whitening rescue retracted **[CORRECTED 2026-09-25]** Narrowed to non-identification of the RAW decoder read-out; **not** an impossibility for autoencoder estimators: a post-hoc SVD gauge fix recovers PCA's read-out exactly for a linear decoder at the global optimum (new Proposition 5, proved) and, in the tested runs, for the tanh-branch autoencoders **[CORRECTED 2026-09-25 (second pass)]** Scope of Proposition 5 (second referee round): exact only at the exact optimum and only for the row-centred read-out (transfer of Wei-Zhang's theorems to the centred read-out not proved), and fragile away from the optimum where PCA's own contamination is small (an adversarial family of non-optimal fits, not a trained autoencoder); prior art added in the second round (Plaut 2018, whose rule is the decoder SVD, not this product SVD); the PCA benchmark level is specific to the positive-loading design | ~~One, recorded scope is sourcing (found a byline error)~~ **[CORRECTED 2026-09-25]** One earlier adversarial pass (scope: sourcing; found a byline error) **plus one independent referee round on 2026-09-25: MATERIAL_ISSUES (1 material, 6 minor)**; ~~the correcting agent's re-checks and additions are not refereed~~ **[CORRECTED 2026-09-25 (second pass)]** a second independent referee round (on the corrected note at `b129399`) returned MINOR_ISSUES (5 minor findings); it re-derived Proposition 5 and Proposition 1' and recomputed Experiment 4, so, in the note's words, those additions were largely checked by the second referee (the items it did not check are listed in the note) and the earlier statement that they are unrefereed is obsolete; the round-2 edits are not re-refereed (refereed twice) |
| 4 | Joint tail-adaptive + regime-adaptive regret for heavy-tailed piecewise-stationary bandits | `needs_scoping`, grand-challenge-flavoured | 27 / `attempts/problem27-heavy-tailed-regime-adaptive-bandit-regret` @ `c3f28d1` | Two-sided bound with an explicit exponent gap (≤ 0.167); whether joint adaptation costs more than either alone is **undecided**; survey premise true in essence **as far as the note's arXiv keyword searches reach**, with five qualifications | Yes: MINOR_ISSUES, no material finding |
| 5 | RL regret / PAC theory for execution under transient (propagator) impact | `needs_scoping` | 26 / `attempts/problem26-rl-regret-transient-impact-execution` @ `66728e3` | Θ(log K) in a specified risk-neutral subclass; **survey premise false** (two prior regret results exist); cost-only claim retracted | Yes: MINOR_ISSUES, no material finding |
| 6 | CVaR-ERM generalisation beyond exponential mixing | `needs_scoping` | 25 / `attempts/problem25-cvar-erm-beyond-exponential-mixing` @ `b46d0c0` | Matching minimax effective-sample-size law over β-mixing classes (joint regime, K = 2 lower bound); polynomial mixing costs a power of n; upper bound numerically vacuous at realistic n | Yes: no error found, five minor findings |
| 7 | Identification of the nonlinear simultaneous price ↔ order-flow system (square-root law) | `needs_scoping` | 23 / `attempts/problem23-nonlinear-price-orderflow-identification` @ `49821cd` **[CORRECTED 2026-09-25]** (tip now ~~`edcb427`~~ **[CORRECTED 2026-09-25 (second pass)]** `934551b`, the second-round commit, pushed to origin; `edcb427` was the first-round tip and `49821cd` the tip first pushed) | Local (small-shock) ~~curvature-blindness theorem under symmetric shocks plus skewed-shock recovery~~ **[CORRECTED 2026-09-25]** (see the tag at the end of this cell); synthetic only, ~~signed order-flow data absent~~ **[CORRECTED 2026-09-25]** A formal (not rigorous) statement about the h^2 and h^3 covariance coefficients only, under vanishing joint third moments; curvature enters the regime means at O(h^2) and the covariances at O(h^4); skewed-shock recovery is coefficient-level only; synthetic only; **the "data absent" statement was false**: limited order-flow data exist under `data/crypto_bookdepth` (1-minute taker_buy volume, about 30-second depth snapshots, two days of per-second ofi), no real-data test was run and the column semantics are unestablished **[CORRECTED 2026-09-25 (second pass)]** Refined by the second referee round: the 1-minute perp bars are gap-filled, with zero-volume filler bars (244 in the BTC file, 149 in ETH, each a flat bar with zero return); the bid1 / ask1 / bid2 / ask2 depth columns are not prices and are, in the note's words, consistent with USD depth notional (semantics still unestablished); crypto_lowcap holds seven symbols, five beyond BTC and ETH; Proposition D is very fragile to differential drift of the regime shock means (a drift of 0.34% of a shock's standard deviation moves q-hat by about 10% at h = 0.03); Proposition E's non-absorption at S >= 3 is generic, not universal | ~~**None** (self scripts only)~~ **[CORRECTED 2026-09-25]** One independent referee round on 2026-09-25: **MATERIAL_ISSUES (3 material, 4 minor)**, then a second-pass re-check with fresh code by the correcting agent; ~~not refereed twice~~ **[CORRECTED 2026-09-25 (second pass)]** a second independent referee round (on the corrected note at `edcb427`, a different thing from the correcting agent's own re-check) returned MINOR_ISSUES (no material finding; 5 minor findings), so problem 23 has been refereed twice; the round-2 edits are not re-refereed |
| 8 | Weak-factor strength instability: estimation theory for time-varying α_k | `needs_scoping` | 24 / `attempts/problem24-timevarying-weak-factor-strength` @ `71891ad` **[CORRECTED 2026-09-25 (second pass)]** (tip now `40b89b4`, the second-round commit, pushed to origin; `71891ad` was the first-round tip and the tip first pushed) | 1/log d floor proved **[CORRECTED 2026-09-25 (second pass)]** (as a class-minimax floor, not claimed at the alpha_1 = 1, C = 1 design of the simulations); a local-window estimator attaining it ~~"proved by adaptation" (unrefereed)~~ **[CORRECTED 2026-09-25 (second pass)]** Theorem L1 is a **conditional theorem with a proof sketch** resting on new high-level localised hypotheses (V3-loc), (V4-loc), (R) that are not derived from Chen-Lam's global assumptions (a whole-sample estimate of the loading directions attaining the local-exponent rate is not shown); no counterexample is known; the window-size corollary and the upper half of the minimax statement inherit the conditionality; real-data reading **retracted** as a data-gap artefact | Yes: found the artefact; ~~L1 not refereed~~ **[CORRECTED 2026-09-25 (second pass)]** a second independent referee round returned MATERIAL_ISSUES (one material finding, four minor; no counterexample): L1's algebra (steps 1-4) was re-derived and is correct given the hypotheses, but the hypotheses are new and unverified; refereed twice; the round-2 edits are not re-refereed |

**Not on the shortlist and not attempted (9 of the survey's 17 candidates, each explicitly deprioritised in the survey for scoping or risk reasons, none excluded for duplication):** Causal-ML §3 (cyclic / simultaneous extremal-SCM tail-causal identification, flash-crash contagion); Causal-ML §2 (general SCM identifiability of the market causal graph) and §4 (DML specification-sensitivity for market-trough triggers); Robust-ML §3 (online / adaptive DRO calibration under regime-shift drift; the survey called it the natural follow-on once a static radius is certified, and problem 20's static result is an impossibility plus conditional constructions, which this update does not adjudicate against that condition); RL-theory §3 (hidden-mode MDP / regime-switching bandit regret); Regret §2 (weighted-ERM oracle inequalities under drift for dependent time series) and §3 (non-stationary linear bandits, dimension gap); Factor-models §3 (deep / kernel SDF consistency under weak, time-varying strength) and §4 (dynamic GDFM unification with weak factors).

**Scope-boundary questions.** The survey ended by asking four scope-boundary questions before any attempt. The notes read for this update show attempts on all eight candidates and describe themselves as pure-mathematics phases (problem 20's attempt-2 note cites a "standing full-autonomous-drive authorization on this thread"); none of the notes read records answers to the four questions, and this update does not supply them.

## Dated correction notes on the area-11 survey (2026-09-25)

The survey file was not edited (problem 26's note says the same of its own correction); the survey statements that later results contradict or qualify are recorded here instead.

- **Rank 5 / RL-theory §1, "a literature-wide, explicitly-named void" and "no RL algorithm has a proven regret/PAC/convergence guarantee once impact is genuinely non-Markovian": false.** Park-Van Roy (Oper. Res. 2015; log²T with known decay rates) and Neuman-Zhang (Ann. Appl. Probab. 2026; nonparametric propagator, O(N^{3/4})) exist; neither proves a lower bound (problem 26, correction C0). The referee confirmed this at abstract / Crossref level only.
- **Rank 4 / Regret §1, "one solves unknown-regime/known-tails, the other known-regime/unknown-tails, neither attempts the conjunction": true in essence, with five qualifications** (problem 27, correction C0; the note's summary table words the verdict as "true as far as my searches reach" and "real for bandits, with qualifications; not closed" — 15 arXiv-API keyword queries, 50 hits, so a journal-only prior result is not excluded): the first paper does not "solve" its half (known (ε, v), an epoch-length assumption, Δ_min); the second has no regime at all; its impossibility is without truncated non-positivity; the online-convex-optimisation analogue of the conjunction is solved (full-information gradient feedback); heavy-tailed non-stationary bandits with known variation budget exist for ε = 1.
- **Rank 1 / Robust-ML §2.** (i) Problem 20's attempt-1 note (§1) says that "the survey (and this note's own task brief)" framed the gap as "the hypothesis fails for heavy-tailed distributions", and that this understates it: Lemma 4.6 actually needs compact support with a density bounded away from zero, so light-tailed unbounded laws (Gaussian, Exponential) are excluded too, as the source paper's own Table 3 says. **Attribution, corrected after independent verification:** that quoted phrase is the note's paraphrase of the survey and task-brief framing, not a sentence of the survey file. The survey file (at `9df8346`) titles the candidate "heavy-tailed/unbounded references" and names the first move as "replace the compact-support density-lower-bound hypothesis", and the note's own verdict on the survey's characterisation of the gap is "confirmed against the primary text (§1), and sharpened". So this is a sharpening of the survey, not a contradiction of its text. (ii) The survey's expectation that this candidate carried the "lowest adversarial-correction risk of the top three" is **not borne out**: each of problem 20's four attempts and its applied bridge drew at least one correction or added caveat from independent verification. **[CORRECTED 2026-09-25]** Those rounds were same-thread verifiers, by the note's own wording, not independent referee rounds. ~~Problem 21 recorded fewer corrections but also no verification round, so no comparison of correction rates across the three is possible.~~ **[CORRECTED 2026-09-25]** Superseded: all three top-ranked candidates (ranks 1, 2 and 3 = problems 20, 21, 22) have now had a first referee round and each returned MATERIAL_ISSUES, with 9 findings (4 material, 5 minor) for problem 20, 8 (3 material, 5 minor) for problem 21 and 7 (1 material, 6 minor) for problem 22, so the survey's expectation that rank 1 carried the lowest correction risk is not borne out (counts of findings, not a severity-weighted measure). **[CORRECTED 2026-09-25 (second pass)]** Those are first-round counts and stand as such; the second rounds of the same three problems returned MINOR_ISSUES (7 minor findings for problem 20, 7 entries for problem 21, 5 minor findings for problem 22).
- **Rank 2 / RL-theory §2.** The survey's description (a T^{2/3} upper bound with no matching lower bound and no tightness discussion) was verified against the source. The note records that this gap is an absence in the paper, not an author-flagged open problem; the author-flagged item is the adaptive adversary, which no candidate attempted (problem 21, commit `12c2231`). **[CORRECTED 2026-09-25]** (problem 21 referee finding 8) The paper is not "silent" on the rate either: its section 5 lists "the bound scales roughly with T^{2/3}, which is worse than sqrt(T)" as one of two drawbacks of Theorem 5, without saying whether the gap can be closed; it makes no tightness claim and states no lower bound. The problem-21 tip is now ~~`6893dfc`~~ **[CORRECTED 2026-09-25 (second pass)]** `eb0045d`.

## Open residues — candidate next steps (unranked; this update selects none)

These are the notes' own "open / not attempted" lists, grouped by problem and in problem-number order, which implies no priority. Where a note itself flags an item as promising or natural, that is said in the note's name. None is started.

- **20.** A coverage certificate under serial dependence: Theorem D's DKW bulk term needs a mixing-rate correction, which the extremal index (a purely tail-level quantity) cannot supply (attempt 4 §1.3; problem 25's note §6.2 makes the same point from the mixing side). Attempt 4 flags Carrasco-Chen's geometric β-mixing for GARCH(1,1) as its most promising concrete starting point, needing the rate constant as a function of the GARCH parameters. Also open: a finite-sample confidence interval for the extremal-index estimate (none found); the Hawkes-type blind spot (clustering visible only far deeper than K1 reaches); a "declustered blocks + Poisson-thinning" alternative (identified, not built); why silent failure sets in near ν ≈ 1.0-1.05; asymmetric tails; α0 ≤ 1; multi-asset sizing; the source paper's second open problem (the calibration-to-test shift budget), untouched. **[CORRECTED 2026-09-25]** (i) "why silent failure sets in near nu about 1.0-1.05" is a statement conditional on a finite radius (counting a vacuous radius as covered, coverage there is 99.5% / 98.2% / 98.2% and the false-certificate rate 0.47% / 1.83% / 1.83% at nu = 1.05 / 1.02 / 1.01). (ii) Whether Carrasco-Chen's geometric beta-mixing conditions cover an infinite-variance GARCH(1,1) such as the one simulated (tail index about 1.19) is not checked by anyone. (iii) The Hawkes-type blind-spot claim was not re-run by the referee or the author. **[CORRECTED 2026-09-25 (second pass)]** Added from the second referee round: the applied bridge's Hill confidence intervals assume i.i.d. draws exactly Pareto beyond the threshold (never stated in its note; the effect on real series is unmeasured); the bridge's crisis-window sweep, BTC two-week perturbation and plateau-k selection remain unrefereed; the DRO-Kelly Sharpe-equivalents were re-based (see the scope statement and the section at the end of this file).
- **21.** ~~A matching Ω(T^{2/3}) lower bound for the full oblivious class (open: a testing bound under mixed censored / exact feedback, and the forcing argument under the perturbed law; the construction was never simulated); a proof that CR-ETP-safe is never worse than ETP (a time-varying F̂_t breaks ETP's telescoping step); a formal recurrence measure interpolating constant and ramp sequences (the note's "most natural next step"); the adaptive-adversary case (author-flagged in the source, untouched).~~ **[CORRECTED 2026-09-25]** Per the corrected note's own open list: a lower bound for oblivious M_t under the mixed feedback (not obtained, no partial result, and the only construction tried is invalid, so whether O~(T^{2/3}) is improvable there is fully open); any regret upper bound for CR-ETP or CR-ETP-safe (ETP's telescoping step is a be-the-leader induction for one fixed F-hat, and a time-varying, adaptively stopped F-hat requires redoing it); which oblivious sequences admit sub-T^{2/3} regret (no theorem and no defined recurrence statistic); the OPSR baseline on constant M_t; and the adaptive-adversary case (author-flagged in the source, untouched). **[CORRECTED 2026-09-25 (second pass)]** Also unrun: the LazyOPSR baseline on the period-2 alternation `fast_osc`, which is inside the paper's own Assumption 6.
- **22.** ~~Whether an explicit diagonalisation-forcing mechanism (a penalty on the off-diagonal entries of the loading Gram matrix, or PCA-initialised fine-tuning) restores near-sparsity preservation, and up to how much decoder nonlinearity; the a-fortiori claim for a genuinely nonlinear DGP (stated, not re-proved); the applied analogue (seed-dependence of loading read-outs in real conditional autoencoders).~~ **[CORRECTED 2026-09-25]** Per the corrected note: the diagonalisation-forcing question is **answered for a linear decoder at the global optimum by Proposition 5** (the normalisation can be applied ex post, not in training). Still open and not attempted: genuinely nonlinear decoders and DGPs (the "a fortiori" claim is withdrawn as unproved and untested); characteristic-dependent (Gu-Kelly-Xiu-type) loadings; in-training penalties; gauge-fixed read-outs when the autoencoder's subspace is only approximately PCA's; designs that satisfy Wei-Zhang's assumptions; and the applied analogue (instability of raw characteristic-loading read-outs in real conditional autoencoders). **[CORRECTED 2026-09-25 (second pass)]** Added from the second-round note: gauge-fixed read-outs from non-optimal autoencoders at scale (only an adversarial family was tried, and it shows fragility where PCA's own contamination is small); tied-eigenvalue designs; the decay rate of the support-overlap term in PCA's contamination; the novelty of the nonlinear or shared-network extension of Theorem 1 against the wider deep-learning symmetry literature (not surveyed).
- **23.** Local-to-global identification (whether local expansions at many reference flows test the exponent 1/2); the kink at zero order flow; where regime skewness comes from in practice and whether real skewness is large enough ~~(needs signed order-flow data that the environment does not hold)~~ **[CORRECTED 2026-09-25]** (needs data that exist only in limited form: `data/crypto_bookdepth` holds 1-minute taker_buy volume, about 30-second depth snapshots and two days of per-second ofi; column semantics unestablished, no test run); ~~the closed form of the O(h⁴) term;~~ **[CORRECTED 2026-09-25]** (derived for independent Gaussian shocks, still open for non-Gaussian shocks); tighter recovery numerics. **[CORRECTED 2026-09-25]** Added from the corrected note: the general-jet case at orders above h^4 and whether S >= 5 regimes keep the curvature signature un-absorbable; the size and power of an over-identification test; the estimation-noise side of Proposition D (how many real observations would make it usable); the third moments and the mean-zero-shock assumption, which would themselves have to be identified; and the real-data test itself, unattempted. **[CORRECTED 2026-09-25 (second pass)]** Added from the second-round note: how large a regime drift of the shock means Proposition D can tolerate in practice (it is very small at small h), and the size and power of an over-identification test at the low end of the residual range of Proposition E.
- **24.** A lower bound for the sampling component; drifting loading directions Q(u); crossing strength paths; the faster known-constant regime; bandwidth choice, adaptivity and inference; a latent-factor analogue of Massacci's stability test; conjectures C2 (contrasts identified more finely than levels) and the removal of the local rate condition; a multi-d sub-panel slope estimator (the note calls it a different problem). **[CORRECTED 2026-09-25 (second pass)]** Added from the second-round note: whether a whole-sample estimate of the loading directions satisfies (V4-loc), or the weaker half-exponent condition the upper bound uses, from global assumptions (this decides whether L1 is more than a conditional proof sketch), together with whether (V3-loc) holds beyond i.i.d. noise and whether (R) can be derived; and a pointwise floor, or a superefficient estimator, at the corner member alpha_1 = 1, C = 1 (Proposition 3 is class-minimax).
- **25.** The α-mixing upper bound; VC / pseudo-dimension classes; δ → 0 and unknown mixing coefficients; ε = 1; whether covariance long-memory processes are β-mixing at any rate; decision-level stability (the other half of the survey candidate); the φ-mixing conjecture; confirming the anchor's upper-bound proof defect (only plausible so far) and Yu (1994) Lemma 4.1's number and text.
- **26.** Unknown temporary coefficient g0; signals; risk aversion and time-inhomogeneity (SGD-R has linear regret when the optimum is not palindromic; a kernel-estimating learner is conjectured to fix it, one-seed numerics only); high-probability bounds; a continuous-time (Hilbert-space) limit of Theorem A; cost-only Ω(√K) with a noise floor (conjectured); the nonparametric minimax constant (between c_sharp and c_SGD); adaptive μ0.
- **27.** A scale-free change detector with a regret proof; a matching bound inside the ≤ 0.167 exponent gap (Conjecture 5, the additive rate, unproved); heterogeneous-scale hard families (the barrier certificate covers a common-p family only); an unknown-ε lower bound with switches; K > 2; dependent rewards; the truncated-non-positivity subclass; high-probability bounds.

**Verification debt (open items of a different kind).** ~~Problem 21 has no adversarial or independent round; problem 23's rounds are the author's own scripts;~~ **[CORRECTED 2026-09-25]** (both clauses superseded: problems 21 and 23 each had an independent referee round on 2026-09-25, MATERIAL_ISSUES); ~~problem 24's Theorem L1 is not independently refereed~~ **[CORRECTED 2026-09-25 (second pass)]** (superseded: L1's algebra was re-derived by the second referee; its new hypotheses are unverified and it is now a conditional proof sketch); problem 25's referee did not re-run check2-4 or adv1-2, did not reproduce the BTC half of the real-data check, and could not read Yu (1994) Lemma 4.1; problem 26's referee did not re-run exp3b or exp4-7 and checked the two closest prior papers at abstract level only; problem 27's referee did not re-run the Monte Carlo, pooling DP or LP, did not re-derive the Bubeck et al. lemma, and read the closest priors at abstract level only; ~~for problems 20 and 22 the verifiers' reports are not committed, only the correction callouts inside the notes.~~ **[CORRECTED 2026-09-25]** For problems 20, 21, 22 and 23 neither the earlier verifiers' reports nor the 2026-09-25 referees' reports are committed; only the correction callouts and the notes' accounts of the findings survive. The literature searches in 25, 26 and 27 were arXiv-API keyword searches; a journal-only prior result is not excluded.

**[CORRECTED 2026-09-25]** **Verification debt after the referee sweep.** ~~Every one of the eight problems has now had exactly one independent referee round, and no note records a second. The corrected texts of 20, 21, 22 and 23, and the corrected real-data section of 24 (re-checked by the agent that wrote it; Theorem L1 never refereed), have not been re-refereed; the corrections after the minor findings of 25, 26 and 27 were wording and scope edits, with no second round recorded.~~ **[CORRECTED 2026-09-25 (second pass)]** Problems 20, 21, 22, 23 and 24 have each now had **two** independent referee rounds (20-23: MATERIAL_ISSUES, then MINOR_ISSUES; 24: the round whose finding retracted the real-data reading, then MATERIAL_ISSUES on Theorem L1's status); problems 25, 26 and 27 have had one round each, and no note records a second for them. The second-round edits of 20-24 (each tagged in its note) have not been re-refereed; the corrections after the minor findings of 25, 26 and 27 were wording and scope edits. Problem 24's Theorem L1 is now a conditional proof sketch: its algebra was re-derived by the second referee, its hypotheses are unverified. What the four corrected notes themselves list as unchecked: **20**, the applied bridge beyond its filler passage, the Hawkes result, the 1.35x sample-splitting cost, the Ferro-Segers implementation against problem 11's, theorem statements of Esfahani-Kuhn, Gao-Kleywegt, Blanchet-Murthy, Yu and Carrasco-Chen, Doukhan (1994) and Villani's Remark 2.19; **21**, Appendix D's proof, CR-ETP-safe, the OPSR baseline, Kleinberg (2004), the published camera-ready; **22**, any third-party re-implementation of the tanh autoencoder, Gu-Kelly-Xiu's architecture and loss, the Shen-Xiu slide deck, Wei-Zhang's proofs, and all of the round's additions; **23**, Check B, round 3's numbers, `p23_exp1` and the Newton solver (not audited line by line), Rigobon's theorem statement, the skewed-shock h^4 structure, and any real-data application (the referee output delivered to problem 23's correction round had no not-checked list, so that list is the correcting agent's own). **[CORRECTED 2026-09-25 (second pass)]** The lists in this paragraph are the first-round lists. The second referees' lists are in `SYNTHESIS.md`; in particular, for 22 the second referee independently re-implemented a tanh-branch autoencoder (6 runs; the referee's report, not re-run by the correcting agent) and re-derived Proposition 5, Proposition 1' and Experiment 4, so "any third-party re-implementation of the tanh autoencoder" and "all of the round's additions" are superseded in part; for 23 the second referee could not repeat the arXiv-API citation check (API unreachable) and read no closest-prior-paper theorem statement.

**Ledger housekeeping still owed.** `ROADMAP.md` and `SYNTHESIS.md` have no entry for problems 9-19 (branches exist; not read for this update). ~~The eight branches above are unpushed and unmerged.~~ **[CORRECTED 2026-09-25]** The eight branches above were pushed on 2026-09-25 to the private origin at their earlier tips (see the correction under the table); ~~the four referee-round commits are local only until pushed~~ **[CORRECTED 2026-09-25 (second pass)]** the first-round and second-round commits are all pushed (tips on origin: `3710a95`, `eb0045d`, `6da9be0`, `934551b`, `40b89b4` for problems 20-24; 25-27 unchanged); none of the eight is merged into `origin/main`.

**Scope statement.** None of the results of problems 20-27 is a tradeable signal, and this section proposes no deployment, paper-trading or live step. The one edge-related number, problem 20's DRO-Kelly verdict of a certified bet of approximately zero on all 6 real series tested (certified worst-case log-growth at the optimum slightly negative, −1e-7 to −5e-7), ~~is described by the note as independently reconfirming this programme's standing "no demonstrated edge" finding by another route. **Read it more narrowly than that (wording corrected after independent verification):** it is a worst-case certification failure at the Theorem-D radius, computed on real series that violate Theorem D's i.i.d. assumption (the note says coverage is unverified on real, serially dependent data), and it is not a test of whether an edge exists.~~ **[CORRECTED 2026-09-25]** Superseded by problem 20's referee round: the note now **retracts** the claim that this result independently reconfirms the no-edge finding, and the narrower reading struck here is itself replaced. The certified zero is **forced by the size of the radius, whatever the data** (translating every sample point down by r is a feasible move of cost r, so the certified optimum is f = 0 whenever r >= log E[exp X]; on every positive-mean real series recomputed, r was 7x to 39x that quantity); a power test with a known genuine drift found no certified positive bet for hourly drifts up to 3e-4 ~~(annualised Sharpe about 12)~~ **[CORRECTED 2026-09-25 (second pass)]** (a calendar-hour, sqrt(8760), figure; about 9.9 on the real-hour basis, sqrt(5889); 3e-4 is the largest tested drift that stayed uncertified, not the threshold) and a certified bet only once the drift is at least about r ~~(1e-3, Sharpe about 40)~~ **[CORRECTED 2026-09-25 (second pass)]** (1e-3 is the first tested drift that was certified: a sqrt(8760) Sharpe of about 40, about 32.9 on the real-hour basis; the threshold lies between 3e-4 and 1e-3, near drift = r, and window by window the drift needed to certify is a Sharpe-equivalent of about 20 to 29 on the real-hour basis, 24 to 36 on the 8760 basis; the conclusion is unchanged). The DRO-Kelly outcome is therefore silent on whether an edge exists, in either direction. The note itself says a sizing rule answers "how much", not "whether", and that a paper-trading build combining it with a directional signal would first need that signal's own edge to be demonstrated, which per the repository's standing findings it is not.

**Corrections after an independent verification pass (2026-09-25).** A separate verifier found no material mismatch and five minor ones in this section and in `SYNTHESIS.md`; all five were re-checked against the notes and corrected in place (rank 4 row and correction bullet, rank 1 correction bullet (i), scope statement above); the two that live only in `SYNTHESIS.md` (problem 21's `block8` slope, problem 22's use of "independently") are corrected there, and the full list is under "Corrections after an independent verification pass" at the end of the `SYNTHESIS.md` section. **[CORRECTED 2026-09-25]** (referee sweep) Two of those corrections concern wording that the later referee round superseded: the scope-statement reading of problem 20's DRO-Kelly result (replaced above: the certified zero is forced by the radius and is silent on edge) and problem 21's `block8` / ramp slope comparison (the earlier slope ranges and the ramp slope pair are withdrawn; see the sweep section below and `SYNTHESIS.md`).

# Referee sweep of problems 20-23 — corrections to the area-11 section above (added 2026-09-25)

*Added 2026-09-25, later the same day, on branch `docs/ledger-problems-20-27`. Append-only: this section and the `[CORRECTED 2026-09-25]` tags in the section above are the only changes; the pre-referee text is in git at `9753fb9`. This is the roadmap view of the section "Referee sweep of problems 20-23 (2026-09-25)" in `SYNTHESIS.md`, which carries the per-problem account, the retraction lists and the not-checked lists in full. Every statement is taken from the committed notes at the tips `da9c819` (20), `6893dfc` (21), `b129399` (22) and `edcb427` (23), read with `git show`; nothing was re-run for this update. The referees' own reports are not committed on those branches; the notes carry their findings and the correcting agents' responses.*

**What changed since the section above was written.** On 2026-09-25 problems 20, 21, 22 and 23 each received their **first independent referee round**, every referee reported MATERIAL_ISSUES (problem 20: 4 material and 5 minor findings; 21: 8 findings, 3 marked material; 22: 1 material and 6 minor; 23: 3 material and 4 minor), and each correcting agent re-checked every finding with fresh code before accepting or disputing it and committed labelled corrections at `da9c819` (20), `6893dfc` (21), `b129399` (22) and `edcb427` (23). **~~None of the four corrected texts has been re-refereed.~~** **[CORRECTED 2026-09-25 (second pass)]** Superseded: each of the four corrected texts was refereed once more (MINOR_ISSUES in every case; see the section at the end of this file). ~~Problems 24-27 are unchanged (`71891ad`, `b46d0c0`, `66728e3`, `c3f28d1`).~~ Problem 24 has since changed (second referee round; tip now `40b89b4`); problems 25-27 are unchanged (`b46d0c0`, `66728e3`, `c3f28d1`). The survey-rank table, the correction notes on the survey, the open residues, the verification-debt paragraph, the housekeeping line and the scope statement in the section above are corrected in place with tags; the earlier phrases "independent review recorded: none" for problems 21 and 23, "eight branches unpushed" and "DRO-Kelly independently reconfirms no edge" are retracted there.

**Outcome, per problem** (first referee round each; ~~corrected text not re-refereed~~ **[CORRECTED 2026-09-25 (second pass)]** the second-round outcomes are in the section at the end of this file).

- **20** (`bcf3b7b` to `da9c819`). *Retracted or narrowed:* attempt 4's "validating the mechanism" (an i.i.d. control now exists and supports serial dependence as the cause, with 0 false certificates in 600 independent-draw replications against 31%, but the gain from thinning cannot be attributed to dependence removal specifically); the description of the GARCH test law (persistence 1.09, infinite variance, tail index about 1.19; the published coverage pair also mixed two conventions); attempt 4's XAUUSD sizing move 84% to 58% (weekend filler; now 50% to 35% on the last 4000 real hourly returns, a different window from the published 4000 calendar hours; 66% to 49% on the same calendar window) and attempt 3's 8%-85% of capital (now 8%-63%); DRO-Kelly's "independent cross-validation of no edge" (its certified zero is forced by the size of the radius, and the data are silent on edge); Theorem D (narrower class, common alpha, weaker guarantee with an extra P(T < T_0) term, 0.53 at q0 = 5.3% for K1 = 1500, k = 80). *Survived:* Theorems A, B, C and the algebra of D (re-derived by hand by the referee); the CVaR-DRO composition for long positions; the BTCUSDT numbers; the applied bridge's Hill results (author's check, XAUUSD series). *Unchecked:* the applied bridge beyond its filler passage, the Hawkes result, the 1.35x sample-splitting cost, whether Carrasco-Chen's geometric beta-mixing covers an infinite-variance GARCH(1,1), and the further items in `SYNTHESIS.md`. **[CORRECTED 2026-09-25 (second pass)]** The second referee spot-checked the bridge's XAUUSD hourly Hill values, filler counts and BTC end date; the crisis-window sweep, the BTC two-week perturbation and the plateau-k selection remain unrefereed.
- **21** (`12c2231` to `6893dfc`). *Retracted or narrowed:* the "new lemma" is the source paper's own identity; the corollary was false (adaptive-stopping bias measured); "provably a design artifact", "rigorous proof" and "counterexample" are withdrawn (the right baseline, the paper's OPSR, was not run); the lower-bound sketch is invalid and retracted; speedup and slope ranges recomputed on 12 fresh seeds (CR-ETP / ETP mean-regret ratio 3.3 to 5.1 at T = 80,000 on constant and fast-oscillating M_t; ramp inconclusive) **[CORRECTED 2026-09-25 (second pass)]** (the 3.3 to 5.1 is one noisy 12-seed set: five sets give per-set ratios of 3.3 to 7.8 and pooled central estimates of 3.8 to 6.1, same direction in every set). *Survived:* the identity (trivial, and the paper's), the burn-in accounting, ETP's local slope of about 2/3, and CR-ETP's lower mean regret on two sequences as an unproved heuristic. **Nothing about the minimax rate is proved and no lower bound was obtained; tightness remains open.** *Unchecked:* the paper's Appendix D proof, CR-ETP-safe, the OPSR baseline, Kleinberg (2004), the published camera-ready.
- **22** (`52eb108` to `b129399`). *Retracted or narrowed:* the "impossibility" becomes **non-identification of the raw decoder read-out**: a post-hoc SVD gauge fix returns PCA's read-out exactly for a linear decoder at the global optimum (new Proposition 5, proved) and, in the tested runs, for the tanh-branch autoencoders (gauge-fixed contamination 0.213 / 0.119 / 0.086 against PCA's 0.213 / 0.120 / 0.088; the raw 0.71 / 0.79 / 0.82 is a read-out effect); Theorem 3 is demoted to an explanatory synthesis; Corollary 1 is a point outside PCA's feasible set; Theorem 1 is for the unregularised loss and is known for linear autoencoders (Kunin et al. 2019); "a fortiori for nonlinear DGPs" is withdrawn as unproved. *Unchecked:* any third-party re-implementation of the tanh autoencoder, Gu-Kelly-Xiu's architecture and loss (from memory), the Shen-Xiu slide deck, and all of the round's own additions. **[CORRECTED 2026-09-25 (second pass)]** Partly superseded: the second referee re-derived Proposition 5 and Proposition 1', recomputed Experiment 4 and independently re-implemented a tanh-branch autoencoder (6 runs); the round-2 edits are unrefereed.
- **23** (`49821cd` to `edcb427`). *Retracted or narrowed:* "provably invisible at any finite number of regimes" and "structurally incapable of ever confirming or refuting linear vs square-root"; Theorem B is a formal statement about the h^2 and h^3 regime-covariance coefficients, valid when all joint third moments vanish; curvature enters the regime means at order h^2 (new Proposition D, formal) and the covariances at order h^4 (Proposition E, computed not proved); Corollary C is coefficient-level only; "proved" is downgraded to "formally derived". **The data-wall statement was false:** `data/crypto_bookdepth` holds 1-minute taker_buy volume (BTC and ETH perp, 2023-2026), about 30-second depth snapshots and per-second ofi for two single days; no real-data test was run, and the column semantics are unestablished. *Unchecked:* Check B and round 3's numbers, the skewed-shock h^4 structure, the theorem statement of Rigobon (2003), and any real-data application.

**Cross-problem.** (i) Counted from the notes, referees caught material errors, or forced the retraction of a headline reading, that self-verification had missed in **5 of the 8 problems** (20, 21, 22, 23, 24); in 25, 26 and 27 they reported no material finding. The qualifications are in `SYNTHESIS.md`, cross-problem item (a): the core theorem layer of 20, 22 and 23 survived; the counting rule is mine; ~~problem 24's note carries no verdict label.~~ **[CORRECTED 2026-09-25 (second pass)]** Problem 24's note gives no verdict label for its first referee round but does for its second: MATERIAL_ISSUES, one material and four minor findings (a status finding on Theorem L1; no counterexample). **Recount after the second pass:** the second pass found a material issue in **problem 24 only**, and problems 20-23 drew MINOR_ISSUES in their second rounds, so the count of problems in which some referee round found a material issue or forced a headline retraction is still **5 of the 8** (20-24), the second pass adding no problem to it; problem 24 now has material findings in both rounds, 20-23 in the first only, and 25-27 (one round each) in neither. Across the 13 recorded referee rounds (two each for 20-24, one each for 25-27) the ledger's per-problem entries give MATERIAL_ISSUES 5 (the first rounds of 20, 21, 22, 23 and the second round of 24), MINOR_ISSUES 6 (the second rounds of 20, 21, 22, 23 and the rounds of 26 and 27) and no recorded verdict label 2 (24's first round and 25's round, recorded as "no error found, five minor findings"). The counting rule is mine. (ii) Survey ranks 1, 2 and 3 (problems 20, 21, 22) each drew MATERIAL_ISSUES, with 9, 8 and 7 findings; the survey's expectation that rank 1 carried the lowest correction risk is not borne out (counts of findings, not a severity-weighted measure). (iii) Problem 23's data wall is retracted; problem 26's unchanged note says "same wall as problem 23", which is now a stale cross-reference (its own wall, own-trade variation and metaorder identifiers, was not re-checked by this update).

**Verification debt after the sweep (replaces the clauses struck in the paragraph above).** ~~Every one of the eight problems has now had exactly one independent referee round, and no note records a second. The corrected texts of 20, 21, 22 and 23, and the corrected real-data section of 24 (re-checked by the agent that wrote it; Theorem L1 never refereed), have not been re-refereed; the corrections after the minor findings of 25, 26 and 27 were wording and scope edits, with no second round recorded.~~ **[CORRECTED 2026-09-25 (second pass)]** Superseded by the section "Second referee pass on problems 20-24" below: problems 20-24 have each had two independent referee rounds, problems 25-27 one each, and the second-round edits of 20-24 are not re-refereed; Theorem L1 of problem 24 is a conditional proof sketch (algebra re-derived by the second referee, hypotheses unverified). The referee reports for 20-23 are not committed. Unchanged from the paragraph above: the not-re-run and abstract-level items for 25, 26 and 27, and the arXiv-keyword nature of the searches in 25, 26 and 27.

**Housekeeping (corrects the line above).** The eight problem branches were pushed on 2026-09-25 to the private origin at their earlier tips (20 at `bcf3b7b`, 21 at `12c2231`, 22 at `52eb108`, 23 at `49821cd`, 24-27 at their current tips); ~~the four referee-round commits are local only until pushed.~~ **[CORRECTED 2026-09-25 (second pass)]** The first-round and second-round commits are all pushed (tips `3710a95`, `eb0045d`, `6da9be0`, `934551b`, `40b89b4` for 20-24; 25-27 unchanged). None of the eight is merged into `origin/main`; whether a pull request exists was not checked. `ROADMAP.md` and `SYNTHESIS.md` still have no entry for problems 9-19.

**Scope statement (unchanged in substance).** None of the results of problems 20-27 is a tradeable signal, and this update proposes no deployment, paper-trading or live step. Problem 20's DRO-Kelly outcome is silent on whether an edge exists: its certified zero is forced by the radius.

# Second referee pass on problems 20-24 — corrections to the sections above (added 2026-09-25)

*Added 2026-09-25, later the same day, on branch `docs/ledger-problems-20-27` (base `797b0b3`). Append-only: this section and the `[CORRECTED 2026-09-25 (second pass)]` tags in the two sections above are the only changes; the text as it stood before this update is in git at `797b0b3`. This is the roadmap view of the section "Second referee pass on problems 20-24 (2026-09-25)" in `SYNTHESIS.md`, which carries the per-problem account, each second referee's findings and not-checked list, and the retraction detail. Every statement is taken from the committed notes at the tips `3710a95` (20), `eb0045d` (21), `6da9be0` (22), `934551b` (23) and `40b89b4` (24), read with `git show`; nothing was re-run for this update. Three things were checked by command rather than read from a note: the branch tips of problems 20-27 against the remote-tracking refs in the local clone (`git rev-parse`; no fetch was run), that none of the eight tips is an ancestor of `origin/main` (`git merge-base --is-ancestor`), and the absence of any referee-report file at the five tips of 20-24 (by file name, apart from scripts and result JSON files). The second referees' own reports are not committed; the notes carry their findings, the correcting agents' responses and the referees' not-checked lists (all five notes give one).*

**What changed since the sweep section above.** On 2026-09-25 problems 20, 21, 22, 23 and 24 each received a **second independent referee round**, reviewing the corrected notes at their previous tips (`da9c819`, `6893dfc`, `b129399`, `edcb427` and `71891ad`). Problems 20-23 drew **MINOR_ISSUES** with no material finding (20: 7 minor findings; 21: 7 entries, of which 6 were requested edits and 1 a confirmation; 22: 5 minor findings; 23: 5 minor findings, plus two entries of the correcting agent's own on wording and citation status). **Problem 24 drew MATERIAL_ISSUES: one material and four minor findings.** The material finding concerns status, not correctness: **Theorem L1 was still called "proved by adaptation" in several places, but its hypotheses (V3-loc), (V4-loc) and (R) are new and not derived from Chen-Lam's global assumptions, and a whole-sample estimate of the loading directions attaining the error rate at the local exponents is not shown; L1 is now a conditional theorem with a proof sketch** (correction C5). Proposition 3 is rescoped to a class-minimax floor (C6) and the polylog / smoothness claim to Holder exponents beta in (0, 1] (C7). Nobody, neither the referee nor the correcting agent, found a counterexample to L1; the note calls this a change of status, not a claim that L1 is false. In every case the correcting agent re-checked each finding (with fresh code wherever a number was involved) before editing, and tagged the edits (`[REFEREE-2 2026-09-25 ...]` in the notes for 20-23; corrections C5-C10 in 24). The second-round commits are `3710a95` (20), `eb0045d` (21), `6da9be0` (22), `934551b` (23) and `40b89b4` (24); problems 25-27 are unchanged (`b46d0c0`, `66728e3`, `c3f28d1`). Each of the notes for 20-23 states that no theorem statement and no headline number was altered in its second round (restatements are recorded per problem below); problem 24's second round did change the status of L1 and the scope of Proposition 3.

**Outcome, per problem** (second referee round each; the round-2 edits are not re-refereed).

- **20** (`da9c819` to `3710a95`). MINOR_ISSUES, 7 minor findings. *Corrected or narrowed:* attempt 3's "probability >= 1 - beta" statements were stale after the Theorem D restatement and now read >= 1 - beta - P(T < T_0) on the restated class (the sizing layer adds no term of its own, and the extra term is 0 for the exact two-sided Pareto laws of attempt 3's experiments, so no number there changes); a code docstring still carried the retracted Sun and Boyd / Li attribution and "WRONG" (comment-only fix; the second referee re-read Li's introduction and confirms that Li says earlier work citing Sun and Boyd (2018) used simple returns, which is Li's characterisation and is still not checked against Sun and Boyd's own formulation); **the DRO-Kelly Sharpe figures are re-based**: the published "about 12" and "about 40" are calendar-hour (sqrt(8760)) values, on the real-hour basis (sqrt(5889)) the tested drifts 3e-4 and 1e-3 are about 9.9 and 32.9, the certification threshold lies between them near drift = r (3e-4 is not the threshold), and window by window the drift needed to certify is a Sharpe-equivalent of about 20 to 29 on the real-hour basis (24 to 36 on the 8760 basis); the conclusion is unchanged (the certified zero is forced by the radius; the data are silent on edge); the applied bridge's Hill confidence intervals assume i.i.d. draws exactly Pareto beyond the threshold, which its note never stated (on the GARCH test law dependent windows inflate the Hill estimate, split-1 mean 1.80 against 1.19 on independent draws with a true index of 1.19; not measured on the real series), so its "no dangerous-zone instance confirmed" reads "not confirmed under an i.i.d. pivot", not "refuted"; a factual error (the BTCUSDT and ETHUSDT files end 2026-08-01, not 2026-09-24); 11 gaps of 52 to 54 hours were missing from a continuity list (349 gaps over 6 hours in all, no unexplained hole). *Survived:* every headline number the second referee tested, including the i.i.d. control with its own simulator (150 replications: time-ordered series 29.3% false certificates, independent draws none), restated Theorem D, the GARCH facts and the filler counts; it found no retracted number surviving in the notes. *Still unchecked:* the second referee's list (in `SYNTHESIS.md`), in particular the applied bridge's crisis-window sweep, BTC two-week perturbation and plateau-k selection, attempt 3's table 5.4 CVaR rows, the power-test table, the 600-replication table, the Hawkes result and the numerics of Theorems A and B.
- **21** (`6893dfc` to `eb0045d`). MINOR_ISSUES, no material finding; 7 entries (6 requested edits, 1 confirmation). The second referee could not refute the corrected note (independent implementation of ETP and CR-ETP, 12 seeds at T = 80,000; the bias check reproduced with 150 seeds). *Corrected or narrowed:* the title, which read as "a heuristic beats [the bound]", is replaced (lower empirical regret on a sequence is consistent with any worst-case bound), while **the file name `attempt1_burnin_is_a_design_choice.md` still asserts the retracted conclusion and is deliberately not renamed** (a rename would break the link to that path in this ledger; the note leaves the rename to the coordinator and says to read the file name as historical); the alternation sequence `fast_osc` is inside the paper's own Assumption 6 (global mean reversion), whose guarantee is LazyOPSR (Theorem 4, O~(sqrt(T))), so both tested sequences are covered by the paper's own O~(sqrt(T)) results, and neither OPSR nor LazyOPSR was run; the "3.3 to 5.1" speed-up range is one noisy 12-seed set (five sets: per-set ratios 3.3 to 7.8, pooled 24-seed central estimates 3.8 to 6.1, same direction in every set); "strictly negative for non-constant M_t" for the per-round-tracking oracle holds in the four computed Beta cases, not in general (Jensen gives <= 0; a hand counterexample outside the tested class has regret exactly 0); stale labels in code comments; two observations about the paper's Appendix D (an index slip, and a possible factor-2 slip in Theorem 5's constant, unconfirmed by the authors, on which no claim of the note depends). No theorem or earlier number was altered. *Still unchecked:* OPSR and LazyOPSR (not run), CR-ETP-safe, the block8 and Beta(20,20) calibration rows, the slope fits and their intervals (by any independent party), the P1 / P2 steps of Appendix D (read for consistency, not re-proved), Cesa-Bianchi et al.'s statements (byline only), Kleinberg (2004) and the published camera-ready. The note says "refereed twice" must not be read as "every claim verified twice".
- **22** (`b129399` to `6da9be0`). MINOR_ISSUES, 5 minor findings. The second referee re-derived Proposition 5 and Proposition 1' by hand, reproduced the gauge-fix result with its own numpy and torch code, recomputed the Experiment 4 tables and the C11 check from the stored JSON, and **independently re-implemented a tanh-branch autoencoder** (its own torch code, hidden width 24, N = 200 and 500, 6 runs; it reports raw contamination 0.80 to 0.90 and projection-fixed read-outs within 0.0004 to 0.0062 relative Frobenius distance of PCA's; the correcting agent did not re-run it), so the earlier "no third party has re-implemented the tanh autoencoder" and "the additions are unrefereed" are superseded in part. *Added or narrowed:* prior art (Plaut 2018, arXiv:1804.10253, whose rule is the SVD of the decoder weights, stated there as a hypothesis, not the SVD of the fitted product used in Proposition 5; the decoder SVD is not invariant to the gauge of the unregularised optimum), and "Proven (new)" now means new to this note (Proposition 5 is Eckart-Young plus an SVD; Theorem 1 for a linear decoder is Kunin et al. 2019 Eq. 1 and for nonlinear decoders a one-line composition identity; Corollary 1 is Wei-Zhang's own rotation indeterminacy, per the referee and recorded by the note as confirmed); **Proposition 5 is exact only at the exact optimum and only for the row-centred read-out** (Wei-Zhang's estimator is uncentred, so the transfer of their theorems is not proved) **and is fragile away from the optimum where PCA's own contamination is small** (random-sign loadings, N = 800: an MSE excess of 1.8% of the noise variance gives gauge-fixed contamination 2.6 times PCA's; an adversarial family of non-optimal fits, not a trained autoencoder); the PCA benchmark (0.213 / 0.12 / 0.088) and the decay-exponent comparison are specific to the positive-loading design (random-sign loadings give 4.3 to 9.1 times smaller contamination, with an unresolved exponent); the back-solved rotation angles are 20.5 to 35.1 degrees from unrounded values (they were 20.3 to 34.1); both Wei-Zhang titles are recorded; the file name `attempt1_gauge_symmetry_impossibility.md` is a first-draft name the corrected content does not support and was deliberately not renamed. *Still unchecked:* the Shen-Xiu slide deck, Gu-Kelly-Xiu's architecture and loss (byline only), Wei-Zhang's proofs, Kunin et al.'s proofs, Baldi-Hornik, Bourlard-Kamp, tied-eigenvalue designs, the novelty of the nonlinear or shared-network extension of Theorem 1, and all round-2 additions.
- **23** (`edcb427` to `934551b`). MINOR_ISSUES, no material finding; 5 minor findings (R2-1 to R2-5) plus the correcting agent's entries R2-6 (verification wording) and R2-7 (citation-check status). *Narrowed:* **Proposition D is very fragile to regime drift of the shock means** (a drift enters the means at order h and curvature at order h^2, so a differential drift is amplified by 1/h: at h = 0.03 a drift of 0.34% of a shock's standard deviation moves q-hat by about 10%; a drift common to both regimes cancels); Proposition E's "cannot be absorbed once S >= 3" is **generic, not universal** (over 300 random regime sets the unabsorbed fraction of the h^4 signature ranges from 0.027% to 41% at S = 3, so an over-identification test can have almost no power at some designs; absorption at S = 2 and, with cubic coefficients free, at S = 3 and 4 are rank facts); Corollary C's equation and unknown counts stand (Jacobian ranks 6 / 9 / 12 / 14 in 50 random designs) but the truncated model is poorly conditioned at S = 4 and S = 5 alike; stale wording withdrawn. **Data statement refined** (found by the second referee, recomputed read-only by the correcting agent): the 1-minute perp bars are gap-filled, with zero-volume filler bars (244 in the BTC file, 149 in ETH, each a flat bar with exactly zero return); the bid1 / ask1 / bid2 / ask2 columns of the depth files are not prices and are, in the note's words, consistent with USD depth notional (semantics still unestablished); crypto_lowcap holds seven symbols in total, five beyond BTC and ETH; the ETH 1-minute file was checked (1,928,160 rows, no duplicates); no real-data test exists. *Still unchecked:* the arXiv bylines through the API (unreachable in round 2; abstract-page metadata and Crossref match), the closest prior papers' theorem statements, Check B and round 3's numbers, large-Monte-Carlo re-runs of the h^4 gap, general jets above h^4, Proposition D under skewed or dependent shocks, the size and power of an over-identification test, a line-by-line audit of the Newton solver and expectation routine, the semantics of the depth columns and of ofi, and the definition of taker_buy. The file name `attempt1_symmetric_shock_curvature_blindness.md` is a legacy name kept on purpose.
- **24** (`71891ad` to `40b89b4`). MATERIAL_ISSUES, one material and four minor findings; no counterexample found. *Material (C5):* **Theorem L1 is downgraded from "proved by adaptation" to a conditional theorem with a proof sketch.** (V4-loc) asks a whole-sample estimate of the loading directions to attain the error rate at the exponents local to the target time, which is not derived from Chen-Lam's global assumptions; (V3-loc), a bound for a sub-window noise matrix, is not implied by the whole-sample V3, which is weaker by a factor T/n; (R) is derived nowhere, and re-reading Chen-Lam's proof confirms that they use it without stating it. The algebra of steps 1-4 was re-derived by the correcting agent and by the second referee and is correct given the hypotheses (one constant repaired). The window-size corollary and the upper half of the "minimax rate of order 1/log d" statement inherit the conditionality. One numerical probe on one family (d = 300) found no violation of what the proof needs; whether a whole-sample estimate satisfies (V4-loc), or the weaker half-exponent condition the upper bound actually uses (the correcting agent's own remark, not referee-checked), is open. *Minor:* Proposition 3 is a **class-minimax** lower bound (its two-point pair needs the supremum of alpha_1 over time to be at most 1 - kappa_0/theta, which excludes the alpha_1 = 1, C = 1 design used in every simulation; a mirror pair, the correcting agent's addition, covers classes containing that design; **no floor is claimed at that corner member**) (C6); the (log d)^(1/beta) polylog is meaningful only for beta <= 1, and smoother-than-Lipschitz paths do not lower the exponent below 1 (C7); the label "L1" named two objects in code and tables, and an ordering / no-crossing assumption (A2) was implicit (C8); the retracted Experiment-4 output is flagged in its script docstring and JSON (C9). Real-data hygiene was added (C10; the referee's V2 numbers reproduced): no duplicate, zero-volume or trades <= 1 cells in V2, and single-day dominance in 8 of 51 V2 windows and 11 of 37 used V1 windows; no claim of the real-data section changed. *Still unchecked:* the numerics of Experiments 1-3, 5 and 6 (not re-run), Massacci's proofs and empirics, the unattributed JSPI change-point paper, the "Chudik et al. (2011)" and "Pesaran-Smith (2021a,b)" references (quoted from Massacci), and whether (V4-loc) is provable from global assumptions (neither proved nor refuted).

**Cross-problem.** (i) *Recount from the notes.* The second pass found a material issue in **problem 24 only**; problems 20-23 drew MINOR_ISSUES. The count of problems in which some referee round found a material error or forced the retraction of a headline reading is therefore still **5 of the 8** (20-24), as in the sweep section above, the second pass adding no problem to it; but problem 24 now has material referee findings in both of its rounds (the real-data artefact, then L1's status), while 20-23 have them in their first rounds only, and problems 25-27 have had one round each. Counted from the per-problem entries in this ledger, the 13 recorded referee rounds (two each for 20-24, one each for 25-27) carry these verdict labels: MATERIAL_ISSUES 5 (the first rounds of 20, 21, 22 and 23, and the second round of 24), MINOR_ISSUES 6 (the second rounds of 20, 21, 22 and 23, and the rounds of 26 and 27) and no verdict label recorded 2 (problem 24's first round, whose note gives the finding but no label, and problem 25's round, recorded as "no error found, five minor findings"). The counting rule is mine. (ii) *L1.* Problem 24's Theorem L1 is described nowhere in this ledger any longer as "proved by adaptation": it is a conditional theorem with a proof sketch whose algebra was re-derived by a second referee and whose hypotheses are unverified. (iii) *Data.* Problem 23's data situation is refined as above (filler bars, depth columns that the note calls consistent with USD depth notional (semantics unestablished), five lowcap symbols beyond BTC and ETH); problem 26's unchanged note still says "same wall as problem 23", a stale cross-reference, and its own wall was not re-checked by this update.

**Verification debt after the second pass (replaces the two paragraphs above headed "Verification debt after the referee sweep" and "Verification debt after the sweep").** Problems 20, 21, 22, 23 and 24 have each had **two** independent referee rounds; problems 25, 26 and 27 have had **one** each, and no note records a second for them. The second-round edits of 20-24 (tagged in the notes) have **not** been re-refereed, and nothing has been refereed three times. What each second referee did not check is summarised in the bullets above and listed in full in `SYNTHESIS.md`. Unchanged: the not-re-run and abstract-level items for 25, 26 and 27, the arXiv-keyword nature of the searches in 25, 26 and 27, and the fact that no referee report is committed for 20-24.

**Housekeeping (corrects the lines above).** The first-round and second-round commits of problems 20-24 are all pushed: the remote-tracking refs in the local clone show the tips `3710a95` (20), `eb0045d` (21), `6da9be0` (22), `934551b` (23) and `40b89b4` (24), with 25-27 unchanged at `b46d0c0`, `66728e3` and `c3f28d1`. None of the eight tips is an ancestor of `origin/main` (checked with `git merge-base --is-ancestor` for this update); whether a pull request exists was not checked. `ROADMAP.md` and `SYNTHESIS.md` still have no entry for problems 9-19.

**Scope statement (unchanged in substance).** None of the results of problems 20-27 is a tradeable signal, and this update proposes no deployment, paper-trading or live step. Problem 20's DRO-Kelly outcome remains silent on whether an edge exists: its certified zero is forced by the radius; the second pass only re-bases the Sharpe-equivalents quoted for the power test.

---

# Ledger backfill: problems 9-19, survey area 12, problems 28-29 (added 2026-10-18, corrected same day)

*Append-only. Each row cites the latest commit subject on its own branch. Where that subject gives no final verdict, the row says so and uses the project memory index for the verdict, labelled as such. Problem 9's latest commit is the NISQ run; its verdict comes from the earlier commit subject. Read each branch's SYNTHESIS.md and ROADMAP.md before citing any row as final.*

| # | item | status | problem / branch | latest branch evidence | independent review |
|---|---|---|---|---|---|
| 9 | Quantum amplitude estimation for this repo's Monte Carlo | NO-GO (noiseless-first analysis); NISQ hardware run on `ibm_marrakesh`, 34 QPU-seconds, adversarially confirmed | `problem9-quantum-monte-carlo` @ `3e4b724` | "QAE for this repo's Monte Carlo -- noiseless-first analysis, NO-GO"; "Adversarial verification of the NISQ hardware run: CONFIRMED, four corrections" | yes: adversarial verification |
| 10 | Quantum probability / path-integral formalism | NO-GO | `attempts/problem10-quantum_probability` | "quantum probability / path-integral formalism -- NO-GO"; "adversarial verification -- CONFIRMED, four corrections" (latest) | yes: adversarial verification |
| 12 | Network cointegration bridge | Theorem 1 confirmed; Theorem 2 refuted | `attempts/problem12-network-cointegration-bridge` @ `5519aa3` | "adversarial verification -- Theorem 2 refuted, Theorem 1 confirmed". Memory index had said "no-free-lunch confirmed"; the branch commit is authoritative | yes: adversarial verification |
| 13 | P/Q roughness invariance | placeholders completed; verdict not stated on branch | `attempts/problem13-pq-roughness-invariance` @ `ac69f87` | "complete unfilled placeholders, fix Novikov/algebra slips ... adversarially verified". Memory index verdict (math confirmed, data insufficient) not visible on the branch | adversarial verification (per commit) |
| 14 | LVR capture division | CONFIRMED (2 of 3 passes) | `attempts/problem14-lvr-capture-division` @ `30c62b7` | "second-pass adversarial verification -- CONFIRMED (2/3), two prose fixes" | yes: adversarial verification |
| 15 | Discrete hedging error under rough volatility | closed (after 3-way re-verification) | `attempts/problem15-discrete-hedging-rough-vol` @ `129d0c1` | "close last loose end from 3-way re-verification" | yes: three-way re-verification |
| 16 | Predatory rigidity | repaired after adversarial review; memory index says closed | `attempts/problem16-predatory-rigidity` @ `e537ea3` | "Proposition T/I multiplicity found by adversarial review"; "tighten Theorem T'/regime-N wording" | yes: adversarial review |
| 17 | Multi-curve genericity | repaired after review; memory index says closed | `attempts/problem17-multicurve-genericity` @ `df38b2d` | "correct Definition 5.8 citation overreach" | not stated on branch |
| 18 | Noise-robust lead-lag | repaired after re-verification; memory index says closed | `attempts/problem18-noise-robust-leadlag` @ `657529e` | "re-derive bandwidth-optimality (n^1/3, not sqrt(n)) and correct the asymptotic rate (~-0.8, not -1.272)" | yes: re-verifiers |
| 19 | MOT/SMOT (investment and forecasting survey) | existence, duality and uniqueness settled; applied candidates closed | `attempts/problem19-*` (six attempts) | Memory index: SPX/VIX a model-risk limit only; crypto CLOSED 2026-08-24; futures-options CLOSED, no build. Branch commits not re-read | not stated on branch |
| area 12 | Frontier financial paradigms survey | survey complete; shortlist ranked | `survey/area12-frontier-financial-paradigms` | 39 candidates from four sub-surveys; 12-item shortlist; top seven premises checked (items 1 and 2 hold, items 3 to 7 partly) | recorded in survey file |
| 28 | Prediction-market uniform-loss AMM | refereed, minor issues only | `attempts/problem28-prediction-market-uniform-loss-boundary` @ `b6c1a98` | "independent referee round (MINOR_ISSUES)" | yes: MINOR_ISSUES |
| 29 | N sellers sharing one AI model | refereed, minor issues only | `attempts/problem29-shared-ai-model-critical-fidelity-N` @ `2e2ca3b` | "independent referee round 2026-09-25 (MINOR_ISSUES)" | yes: MINOR_ISSUES |

**Correction log (2026-10-18, same day):** the first version of this section put "no-free-lunch confirmed" on problem 12 and named problem 10's branch without the `attempts/` prefix. Both are fixed above from the branch commits.

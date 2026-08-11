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

### Hedge-ratio theorem — pre-registered test on a **structurally pinned** `β₀`, 2026-08-11, branch `applications/problem7-statarb-pinnedpair` → **NOT RUN, decided pre-freeze**

Pre-registration `applications/problem7_statarb_pinnedpair_preregistration.md` (frozen at
`c56b925`); results + verification `applications/problem7_statarb_pinnedpair_results.md`; scripts
`applications/problem7_statarb_pinnedpair/*.py`; verification
`research/problem7_statarb/p7_pp_verify_{audit,sim,close}.py`.

**Why this round existed.** Round 3's own post-mortem prescribed it verbatim: an instrument whose
`β₀` is **structurally pinned** yet still estimated, plus a **pre-freeze power check** —
"`Θ` over the anchor-local window must be large enough that exact Model M passes the anchor-local
gate at ≥ 50 %, a pre-flight test any future round can run BEFORE freezing, on simulation alone."

**The instrument requirement was met, and met better than asked.** Two families of US-listed pairs
enumerated before the first fetch: equal-entitlement share classes / DLC legs (R1–R3) and
same-benchmark ETF pairs (R1′–R3′). In both the log-price cointegrating vector is exactly
`(1,−1)` by charter or by the creation/redemption mechanism, so **`β₀ = 1` and cannot
drift** — the confound that ended round 3 is structurally excluded, `ê = β̂ − β₀` is
**exact** rather than round 3's attenuated nested-window proxy (`Λ = 0.59–0.99`), no `T_L` window
is needed anywhere (killing round 3's forced deviation D1), and **Proposition 1's signed first
moment `E[e]` becomes observable for the first time in the programme**. 39 pairs enumerated, 32
screened on the first 40 % of post-2010 common history. `β̂` on this universe measures
0.55–1.05, i.e. the hedge ratio is genuinely estimated.

**Verdict: NOT RUN**, on the frozen §9.4 rule, fired **before the freeze** on simulation evidence
alone, with **no held-out quantity of any kind computed**. Clause 1: one qualifying pair (Z/ZG),
not three. Clause 2: pooled pre-freeze power of the signed primary **0.326** against ≥ 0.80.
Predictions (v)–(vi) (rate, path) had already been declared NOT RUN in advance on screening
evidence (0.00–2.57 band reversals per `τ = 63` against the 8 required, at
`c = c̃/s = 0.22–11.2`). **No PnL number exists in this round.**

**The central measured fact — a `Θ`-vs-fidelity frontier over the entire US pinned-pair
universe.** Fitting `κ_h = κ_∞ + ln(1+r)/h` to each pair's `κ_h` ladder splits the
spread into a genuine OU and an i.i.d. closing-print-noise share. **Every** liquid pair reaching
`Θ_∞ ≥ 13` over a trader-realistic lookback does so with a noise share of **11.5–44 %**
and ladder flatness **8–40** (round 3's instrument: 1.20). **Every** liquid pair whose spread
really is one OU (noise ≤ 3 %, flatness ≤ 3.3) — GOOG/GOOGL, HEI/HEI-A, EEM/IEMG, EFA/IEFA,
NWS/NWSA, FOX/FOXA — has a simulated gate pass rate of **0.016–0.42** at every feasible
lookback. Exactly one clean pair (Z/ZG) clears `Θ ≥ 13`, and one pair cannot form the panel of
three. The two populations are disjoint and the boundary is sharp: **fast reversion in these
spreads *is* closing-print noise.**

**Two further results, independent of the theorem.** (i) The anchor-local gate's pass probability
is a function of `Θ = κT` **alone** — flat to Monte-Carlo error across a **64× change in
the observation count** spanning the same calendar window, 50 % crossing at `Θ ≈ 13`. This is
attempt 1 §8's "span is not substitutable by frequency" now established at the level of the
*gate*, and it retires "sample intraday" as a repair permanently. (ii) A **first-order confound the
theory does not model**: errors-in-variables attenuation of `β̂` from closing-print noise in
the `I(1)` regressor enters at `O(1/T)` — the same order as Proposition 1's endogeneity bias.

**Data access, reported not worked around.** Yahoo's keyless `v8/finance/chart` works; **Stooq is
behind a JavaScript challenge and returns no CSV**. Seven tickers do not resolve, including **CUK**
— the Carnival plc leg, the last liquid genuine US-listed DLC and the single best structural
candidate in the brief. A paid data source would settle it.

#### Round-4 pinned-pair test — adversarial verification, 2026-08-11 → **CONFIRMED (verdict), with one DOWNGRADE and five corrections**

Three verification scripts importing nothing from the round
(`p7_pp_verify_audit.py`, `p7_pp_verify_sim.py`, `p7_pp_verify_close.py`; the first two were
written before a session crash, the third completes the pass).

**What reproduces.** *The data are real prices* — the committed `.npz` bars match publicly known
US closes (SPY 2020-01-02 = 324.87, BRK-B = 228.39, GOOGL = 68.434 post-split, GLD = 143.95,
QQQ = 216.16), worst relative error 8.8e−4 over seven spot checks. *The screening record* — all
32 pairs rebuilt from raw bars with independently written Corwin–Schultz / Roll /
Abdi–Ranaldo / AR(1) MLE / `a*(c)`-by-brentq / reversal counter / `κ_h` ladder: worst relative
disagreement **7.3e−15** over twelve fields; redone again through statsmodels QR-OLS and an FFT
autocovariance (genuinely different algebra): **4.8e−15** on `β̂`, **0.0** on `s`,
**2.0e−14** on `κ_∞`. *The calibration curve* — rebuilt with a plain per-window OLS
Dickey–Fuller (validated against `statsmodels.adfuller` to 4.4e−15) and a fresh seed: 50 %
crossing at `Θ ≈ 13` again, and the spread across the 64× change in `n` never exceeds 0.098
with no trend. *The per-pair gate* — every near-boundary cell re-run at `R = 150–250`; **no cell
flips a PASS** (HEI/HEI-A@1512, the one cell where a low-`R` pass disagreed, settles at **0.326**,
not the 0.539 an `R = 40` run gave). *Both decision clauses* re-evaluated from the raw JSONs:
pooled `z` 1.5071 and power 0.3256, identical.

**Pre-freeze integrity: clean.** An AST walk over all eight scripts finds **zero** slices indexing
past the screening split; the only held-out quantity any script reads is `n_heldout`, an integer
**length** used to size a simulation. `statpower.py` reads no price file at all. The §12 claim
"no `hash()` of a `str` anywhere" is **true** — the part-1 regex flagged three files, but all
three hits are the word `hash()` inside docstrings describing round 3's defect; `powercheck.py`'s
`hash_int` is a three-entry dict lookup. The one ordering disclosure the round makes itself
(family 2 enumerated after family 1's screen was read) is confirmed harmless: family 2 supplies no
pair that clears clause 1, so widening rescued nothing.

**The structural pin — tested empirically for the first time, and it holds.** On screening data
only: `β̂ − 1` against its own exact-Model-M sampling law at each pair's measured
`(κ_∞, s, σ_B, χ̂)` gives `|z| ≤ 2.33` for all ten focus pairs — **no pair
rejects `β₀ = 1`** at two-sided 1 % — and the ADF at the known `β₀` rejects a unit root
on 8 of 10, the two exceptions (GOOG/GOOGL `p = 0.163`, EFA/IEFA `p = 0.620`) being exactly the two
slowest clean pairs, i.e. the round's own low-`Θ` power problem, not evidence against the pin.
Bonus: **7 of 10 `z` values are negative** (mean −0.75), which is the sign the EIV violation
predicts — the first empirical trace of that channel in the programme.

**`κ_∞` is biased — upward, which strengthens the round.** Simulating exact OU (and OU +
i.i.d. noise) at known `(κ, r)` and at the round's own sample lengths, the ladder-OLS intercept
recovers the noise share accurately but overstates `κ` by a median **1.14–3.75×**, worst for
slow pairs. Re-measured at each pair's own geometry the bias is **1.16–2.39×**, so e.g. Z/ZG's
`Θ@1008` is really ≈ 16.3, not 22.2, and the clean five fall to `Θ@1008 = 1.2–5.9`. The
pre-registration's "`κ_∞` is the unfavourable choice" is right relative to the three
alternatives it tabulates and understated in absolute terms; the true frontier is **worse** than
reported.

**DOWNGRADE — "a second, independent pre-freeze failure" is wrong as written.** The primary's
power was measured at exactly **one** training span, `T = 504`, and never swept. But
`z ∝ (attenuation) × √n_windows` and those move oppositely in `T`. Two independent sweeps
(fresh code, two different seeds) agree: pooled power is **0.889 / 0.875 at `T = 126`**, above the
0.80 bar, then 0.62 / 0.32 / 0.21–0.23 / 0.17 / 0.05–0.09 at `T` = 252 / 504 / 756 / 1008 /
1250–1512. Clause 2 taken alone was avoidable inside the frozen spec.

**…and the verdict survives on a stronger basis — the joint `(T)` frontier.** Both clauses are
properties of the same span and must hold at **one** `T`. Measured together on the same panel:
`T = 126` gives power 0.875 and gate pass rates of **0.000–0.117**; `T = 1 008` gives gate pass
rates of 0.975–1.000 and power **0.167**. **No `T` in {126, 252, 504, 756, 1008, 1512} satisfies
both**, and — the new part — **neither does the relaxation the round refused in writing**:
noise ≤ 25 % delivers a symbol-disjoint panel of four passing the gate at `T = 1 008`, and is
then NOT RUN on *clause 2* instead, at power 0.167. Lowering the refused bar changes which clause
fires; it does not let the test run. The obstruction is one coupled constraint, not two independent
ones.

**Non-tautology of the primary — CONFIRMED, closing the round-3 defect.** `B̂` is identically
zero under the OP1-only model algebraically (`β₀` known ⇒ `e ≡ 0`), antisymmetric in
`χ` to Monte-Carlo error (Z/ZG +0.1385 / −0.1337; EEM/IEMG +0.0879 / −0.0876; HEI/HEI-A
+0.0621 / −0.0597), and consistent with zero at `χ = 0`. Round 3's `D_trip` failed all three.

**Five corrections (none changes the verdict; three strengthen it).** (1) The EIV/endogeneity ratio
"≈ 0.13 at SPY/IVV-like parameters" measures **0.25**, is `T`-independent, and ranges
**0.0017–1.76** across the universe — negligible (0.2–4.8 %) for the clean five, but
**25–51 %** for three of the four members of the relaxed panel clause 1 would have needed, which
is an independent reason the refusal was right. (2) The DOWNGRADE above. (3) `κ_∞`'s residual
upward bias. (4) The §3 non-resolving list omits **CENT-A** (seven tickers, not six). (5)
`verify_audit.json`'s `uses_python_hash` flags are regex false positives.

**Mandate compliance, graded honestly.** Of round 3's five requirements, **three were executed**
(structurally pinned instrument; pre-freeze power check; non-tautological primary) and **two are
design commitments the round never got to exercise** (held-out-calibrated nulls; disjoint training
windows on real data) — because a round that stops pre-freeze cannot build a null. That
distinction is not drawn in the pre-registration and is drawn here.

### Problem 7 — consolidated state of the **applied** programme after FOUR rounds (2026-08-11)

*(supersedes the three-round table below, which is retained because its reasoning stands)*

| | round 1 — NYMEX calendar spreads | round 2 — crypto perp–spot basis | round 3 — Binance spot×spot pairs | round 4 — US structurally pinned pairs |
|---|---|---|---|---|
| hedge ratio | contractual `(+1,−1)` | same asset, weight 1 | **estimated** (Engle–Granger) | **estimated, `β₀ = 1` structurally pinned** |
| theorem addressed | OP1 only | OP1 only | hedge-ratio theorem | hedge-ratio theorem |
| stated → verified verdict | REFUTING → **DOWNGRADED** | NOT RUN → **DOWNGRADED** | NOT RUN → **CONFIRMED** | **NOT RUN (pre-freeze) → CONFIRMED, one DOWNGRADE** |
| how far it got | full pipeline + PnL | screening + partial | held-out run, primary blocked at the gate | **stopped before the freeze** |
| what actually failed | the **instrument** — traded ≠ modelled series (the roll increment carried 55–124 % of the reversion) | the **regime** — `c = c̃/s` moved 1.32 → 4.86 between calibration and evaluation; 1 of 57 passed | the **parameter it gated on rather than defended** — `κ` collapsed market-wide, `Θ@730d` 14.36 → 2.52 over all 1 596 pairs | the **instrument class** — `Θ` and Model-M fidelity are in direct conflict across the *entire* US pinned-pair universe |
| PnL | yes (negative pre-cost in 3 of 4) | partial | **none** | **none** |
| by-product | martingale-placebo test: a negative `1/T` slope 66.5 % of the time, so "more data helped" is not evidence of an estimation-error law | below ≈ 2 band reversals/window the pipeline returns a negative rate on data that exactly obeys the theorem | validate the **gates** on ground truth; `Z_β` is blind to a `β₀` random walk 5× `β₀`'s size | the gate's power is a function of `Θ` alone (flat over 64× in `n`, crossing at `Θ ≈ 13`); the two blocking clauses are **coupled through `T`** |

**Four rounds, four obstructions, each named by the previous round's post-mortem and each
displaced by the next — and the failure moves strictly earlier each time.** Round 1 discovered
its defect *after* computing PnL; round 2 *during* evaluation; round 3 *at* the held-out gate;
round 4 *before the freeze*, on simulation alone, for the price of a screening pass. Round 3's
prescribed pre-flight check is what made that possible, and round 4 is its first successful use
— the cheapest single lesson of the programme, now demonstrated.

**Status of the two theorems as *evidence*, after four rounds.**

* **OP1** — proven, verified; **never confirmed or refuted on data.** Round 1 could not bear on
  it; round 2 could not run.
* **The hedge-ratio theorem** — proven, verified (with the standing `χ ≠ 0` DOWNGRADE);
  **confirmed 0 times, refuted 0 times, and actually tested 0 times in four rounds.** Rounds 1–2
  had no estimated hedge ratio by design. Round 3 is the only round whose primary ever reached real
  held-out data, and it did not run. Round 4's never reached data.
* The only real-data reading anyone has is round 3's exploratory set, and after verification it is
  **not** evidence for the mechanism: the headline test is non-negative by construction (99.5 % of
  its pooled value from that term); the one clean clause is graded inside a factor-7.7 band against
  a null mis-calibrated in `κ` for half the panel; and both non-construction-guaranteed
  quantities point **away** from the model.
* **Live edge — none, not even partially.** Rounds 3 and 4 computed **no PnL number at all**, by
  design and declared in advance; round 1's was negative before costs in 3 of 4 instruments and its
  one positive belongs to a series that fails to reject a unit root; round 2's was unusable.

**The honest overall conclusion.** The four rounds have converted "we have not tested it" into a
specific quantitative statement of *why it is hard to test*: the effect is `O(1/Θ)`, `Θ` large
needs span not frequency, fast reversion in a real liquid **pinned** spread is *measured to be
closing-print noise rather than Ornstein–Uhlenbeck*, and where `β₀` is not pinned its drift
is inseparable from the effect and the screens built to detect that drift have no power. That is a
transferable negative result about a **joint** identifiability requirement, not a refutation:
nothing measured in four rounds contradicts either theorem.

**What a round 5 needs** — a pinned `β₀` and a non-tautological primary are solved and carry
forward from round 4's pre-registration. The binding new requirement is **a single instrument that
satisfies clause 1 and clause 2 at the *same* `T`**, demonstrated on simulation before freezing,
together with noise share ≤ 10 % and `|χ| ≳ 0.3` on ≥ 3 symbol-disjoint members. Two
directions round 4 could not take: a genuine **DLC** (CUK's series is unobtainable on the free
endpoint) and **longer calendar spans** — more years, not finer bars. **And one honest
possibility:** round 4's obstruction is the first that is a property of an entire instrument
*class* rather than of one instrument choice, and the pattern — whatever mechanism pins
`β₀` is also what keeps the spread inside a closing print's noise floor — looks generic.
If a round 5 cannot exhibit such an instrument *on simulation alone*, the correct conclusion is not
"test harder" but that the hedge-ratio theorem's regime is not reachable in publicly tradable
instruments, and its honest status is a proven theorem with a measured, documented identifiability
obstruction.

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

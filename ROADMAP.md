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
| 7 | Break-even data-span theorem for OU statistical arbitrage (survey area #6, OP1(a)–(d)) | high tractability — every oracle-side ingredient is closed-form | attempt 1 adversarially verified 2026-08-06: **(a),(b) CONFIRMED; (c) CONFIRMED-as-sketch; (d)-as-posed REFUTATION CONFIRMED, (d′) PARTIAL as claimed; nothing REFUTED — but one real citation-audit failure (DOWNGRADED novelty/priority) and several cosmetic errors.** Every proof step re-derived by hand and every number rebuilt with fresh code that imports nothing from `op1_*.py` (erfi instead of dawsn, mpmath/brentq instead of the grid interpolant, different seeds): `research/problem7_statarb/verify_attempt1_part{A,B,C}.py`. **Lemma 1 CONFIRMED** — the ODE route (`u''−yu'=−1`, minimal solution `u'(y)=e^{y²/2}∫_y^∞e^{−v²/2}`) and the Borodin–Salminen speed convention `m=2dx/(σ²s')` both check out, the telescoping `∫_u^∞+∫_{−u}^∞=√(2π)` is exact, and the series↔closed-form identity re-derived by hand (`Γ(k−½)=(2k−2)!√π/4^{k−1}(k−1)!` collapses Bertram's coefficient to `√(2π)/(2^j j!(2j+1))`). Numerically: vs Bertram's series in 60-digit mpmath ≤**8.9e-16** on 7 asymmetric pairs; vs a genuinely analytics-free ODE/BVP integration ≤**2.6e-10**; vs an independent double quadrature ≤8.9e-16; vs direct MC of the traded OU, raw ratios 1.032–1.075 shrinking in `dt` and **0.99–1.01** once the BGK shift is applied to the *simulated* barriers (the equivalent, opposite-sign form of the attempt's own correction — which is stated and used correctly there). **Theorem 2 CONFIRMED** — Hessian re-derived by hand (the `d=nG'(α)` cancellation kills the `−2G'/d²+2nG'²/d³` pair; `(A,m)` picks up the factor 2 from `JᵀJ=2I₂`), re-verified symbolically by an independent sympy route (erfi from the start, no `collapse` substitution): residual **exactly** the zero matrix and both first derivatives exactly 0; numerically ≤**5e-9** (Richardson-extrapolated differences) at `c∈[0.01,20]`, `Φ_Am=0` to machine zero. The two facts the proof leans on were also checked: `sup_{A,m}Φ = Π*(c)` attained only at `(a*,0)` (grid excess ≤ −2e-8) and **no second stationary point** of `Φ` on a 900×900 `(α,β)` grid. **Lemma 2 CONFIRMED** — re-derived (`Var ρ̂=(1−ρ²)/n`, `Var v̂²=2v⁴/n`, delta method ⟹ `Var(ln ŝ²)=(2/n)(1+ρ²)/(1−ρ²)=2coth(κΔ)/n`; long-run-variance for the sample mean) and independently simulated at 60 000 reps: `Var(ln ŝ)` 0.006623/0.005065/0.001272/0.001242/**0.002719** vs predicted 0.006565/0.005104/0.001276/0.001252/**0.002705**, `Var(μ̂)/s²` 0.021330/0.019952/0.005030/0.004981/**0.010127** vs 0.021640/0.020104/0.005026/0.005002/**0.010207** (0.1–1.5%; the bold cell `T=200,Δ=0.5` is one the attempt never ran); MLE≡sample-moment equivalence and `bias(κ̂)T≈4.1–4.7` both reproduced. **Theorem 3 = OP1(a) CONFIRMED** — envelope step correct (`∂_uF=Φ_AΨ′=0`, `∂_mF=Φ_m=0` by evenness of `G(m+A)−G(m−A)`), so the `κ̂` bias really is annihilated at `O(1/T)`; the remainder's one dangerous term re-derived independently by Wick (`Cov(∫Z²,(∫Z)²)=2∫(∫γ)²≈8Ts⁴/κ²` ⟹ `E[um²]≈4/(κ²T²)`, `O(T⁻²)` not `O(T^{−3/2})` — correct); (H2) genuinely holds for the estimators used. Independent MC (60 000 reps/cell, fresh code, different seed): `𝒜_emp/𝒜` = 0.986/0.992/0.991/0.980/0.985/0.984 at `κT=400` across the six `(c,Δ)` cells, and **Richardson `2𝒜_emp(2T)−𝒜_emp(T)` lands within ±1.5σ of `𝒜` in all twelve pairs** (c=0.3: 1.3220/1.2971 vs 1.3191; c=1: 1.9095/1.9012 vs 1.8983; c=3: 4.2194/4.3081 vs 4.2639; the `Δ=1` cells reproduce the `φ_s/φ_μ` factors: 1.4356/1.4423 vs 1.4369, 2.0791/2.0642 vs 2.0928, 4.7030/4.8024 vs 4.7540). `R/Π̃*` matches the attempt's committed table to 5 decimals. **Corollary 5 CONFIRMED** — `sup_c Ψ′=0.941569` at `c=3.038547`, `max_c 𝒜/Q = 1.221638` over `c∈[1e−8,1e6]` ⟹ ŝ-channel ≤ **18.14%**, 6.09% at `c=0.3`, 21.20% at `κΔ=1` — every quoted digit. **Theorem 4 CONFIRMED** — identity verified to 1.7e-9 over 400 log-spaced `ρ∈[1e−4,1e4]` and over 240 000 fresh draws at `κT=2,5,20` (min `2A−c`=7.9e-3 at `c=3,κT=2`; zero violations, and with erfi arithmetic no float64 underflow at all); Remark 4.1 reproduced (`c̃_b=½c̃_true`, `ŝ=0.2` ⟹ margin −0.23 < 0, sign flip). **(b) CONFIRMED** — both asymptotic regimes re-derived by hand (`Q=1+a²/3+…`, `¼Ψ′²=a²/9+…` ⟹ `𝒜=1+(4/9)a*²`; `a*=c/2+2/c+…` ⟹ `𝒜=a*²−a*^{−2}=c²/4+2+O(c⁻²)`) and numerically (`𝒜(1e−4)=1.0012557` vs `1.0012552`; `𝒜(200)=10002.000000` vs 10002); the exact Gauss–Hermite break-even table reproduced to 3 digits in all six quoted cells; the `X4` calibrations reproduced (76/82/92/329/18 days); the large-cost calendar form `T*=(1/δ)[2/κ+c̃²/2σ²]` accurate to 0.1% at `c≈7–8` and 8% at `c≈1.6`, consistent with its stated `c≳5` scope. **(c) CONFIRMED as a sketch** — all the information arithmetic checks (`I(κ)=T/2κ`, `I(μ)=κT/2s²`, `I(s)=I(κ)(dκ/ds)²=2κT/s²`, cross term 0, and `(QΠ̃*/2s²)[Ψ′²s²/2κT+2s²/κT]=Π̃*𝒜/κT`), and Lemma 2's variances are exactly the Cramér–Rao bounds so attainment is real; but Hájek–Le Cam/van Trees are invoked rather than written out, and it inherits the two assumptions the attempt flags (frozen policies; ergodic optimality of thresholds). Unstated bonus: the same argument at spacing `Δ` gives the constant `𝒜(c,κΔ)`, which the plug-in also attains, so the result is not really continuous-record-only. **(d) refutation CONFIRMED and airtight** under the criterion OP1(d) actually poses (`R_i>0` a.s. + training-measurable selection + `Φ≤Π*` ⟹ positive expectation); scope note: it does **not** refute a finite-trading-horizon version, which the attempt itself lists as open (§10.4). **(d′) PARTIAL, as claimed, and every measurement reproduced**: null lemma `E[gross]` = +0.013±0.022 / −0.003±0.044 / −0.008±0.022 (0.6σ/0.1σ/0.4σ) with `E[net]≈−(c̃/2)E[units]`, 200 000 reps each; null tail medians 4.384/4.371/4.351 at `T=50/100/200` (attempt 4.379/4.357/4.341) and `λ̂` = 0.235/0.242/0.242 (mean-excess), 0.220/0.243/0.242 (survival fit); selection monotone increasing with fresh code (`κT=10`: 0.395→2.721, null fraction 0.956→0.816 as `N`:30→10⁴; `κT=20`: 0.482→16.264, 0.949→0.236) — no `N*` in range. The one step I actively tried to break — the claim that the null's trade count is *of order* `σ₀√τ/H` rather than its square (a quadratic-variation count gives the square) — **survives**: the right mechanism is Brownian local time at a *fixed* band, `D_{[−H,H]}(τ)≈L⁰_τ/2H`, and the measured log-log slope over a 16× range of `H` is **1.0099**. So `B ≍ c̃^{2/3}σ₀^{1/3}τ^{1/2}T^{−1/3}` stands. **DOWNGRADED — citation audit failure on Amaral arXiv:2608.00885.** The attempt read only the abstract and concluded Amaral's `θ*(θ*−φ)=s_G²` is "exactly the large-cost asymptotic … the correspondence is genuine and asymptotic only". Full PDF fetched and read here: Amaral says so *himself* in his introduction ("The band equation is the large-threshold asymptote of an exact first-order condition in the Dawson function, solved in Appendix B, at whose root the rate formula is exact"), and his **Appendix B has the exact result** — Prop. B.1 `E_{−θ}[T_{+θ}] = (√(2π)/α)∫₀^u e^{x²/2}dx = (π/α)erfi(u/√2)`, derived from scale/speed by *exactly* the `N(x)+N(−x)=1` telescoping Lemma 1 uses, and Prop. B.2's unique root of `u−γ=√2 D(u/√2)` (`γ=φ/s_G`), which is **verbatim** the survey's closed form (B) `c=2a−2D(a)`, with `R̃(θ_D)=αs_G√(2/π)e^{−u_D²/2}` **exact at that root** = verbatim closed form (C). Consequences: the `X3` cross-check ("89% apart at `c=0.1`") measures a formula Amaral explicitly labels an asymptote and explicitly discards below `γ≈0.28`; and the priority question the survey left open for (A),(B),(C) is now **settled against this repo** — all three are independently in Amaral, 1 Aug 2026. Also weakens Theorem 1's "not stated in the literature": Amaral's parametrisation by the single ratio `γ=φ/s_G` makes the *policy* half of `s`-sufficiency (`θ*=s_G u*(φ/s_G)=q(s)`) manifest; the estimation-theoretic Corollary 1.1 is still new. **No theorem depends on any of this** — Lemma 1's *asymmetric* case is still beyond Amaral's symmetric Prop. B.1, and Amaral contains no estimation error whatsoever, so OP1 itself is untouched — but the write-up must be corrected. **DOWNGRADED — mis-citation in Theorem 2's parenthetical.** Holý–Černý state `b*=−a*` for the *unconstrained* problem (4) as known ("The optimal solution (a\*, b\*) is known to satisfy the property b\* = −a\*", §3); the contour-plot sentence the attempt quotes belongs to the *risk-constrained* problem (6) ("suggests that **even in case (6)**, the symmetry condition is satisfied", §4.3) — the ellipsis hides "even in case (6)". Theorem 2's analytic symmetry proof is clean but is not filling the gap described. Everything else in the citation audit **CONFIRMED verbatim** from the fetched Holý–Černý PDF: Assumption 4's title *and* text, Bertram Thm 1's `Γ(k−½)` series, eqs (8)–(9), §5.3's `η` passage, "The optimal solution (a\*, b\*) is not known explicitly … and thus it is obtained numerically", and that §5 contains no estimator, distribution, variance, bias or rate. (Nuance for the survey, not the attempt: H–Č's abstract and Algorithm 1 call (4) "the convex optimization problem", so the survey's "strict monotonicity also gives uniqueness … which the sources above obtain only numerically" is slightly overstated.) **Technical/cosmetic:** (i) hypothesis (H1)'s literal moments (`E[u²]`, `E[u⁴]`) are stronger than needed and delicate — `ŝ²=v̂²/(1−ρ̂²)` has a right tail generated by `ρ̂→1` so the raw moments need not exist; the proof only ever uses truncated moments on `E_ε` plus `|F|≤Π*` off it, so it goes through, but (H1) should be restated with truncation (empirically invisible: 0 draws with `ρ̂≥1` in 400 000 at `T=25/50/100`, Hill tail indices 22/32/46). (ii) `op1_check_curvature.py` printed two wrong asymptotic labels (`1+(3c/2)^{2/3}/3` for `1+(4/9)a*²`, and `1+c²/4` for `2+c²/4`) — corrected in this pass, no stored number changes; `attempt1.md` and `op1_tables.py` were already right. (iii) `op1_check_lemma1.py`'s docstring calls the MC "Euler–Maruyama"; it is the exact Gaussian transition. (iv) §6 lists five surviving explanations, §10.5 and the original ROADMAP entry say four. (v) "over 3.6M replications … `2A−c>0` in every draw" — the T3 grid records only `frac(R≤0)` (1 draw in 120 000 in one cell), `min(2A−c)` only in T4b; the identity is analytic and was verified directly here, so the claim is true but is not what the committed script checked. (vi) framing: the punchline `κT*≈1/δ` ("82 trading days") is about the *expected long-run rate*, not about the variance of realised PnL over a finite horizon or the probability of a losing period — the attempt flags the finite-horizon gap in §10.4 but the punchline does not carry the caveat. (vii) the "envelope theorem annihilates the bias" headline is correct but the mechanism is the standard plug-in-at-an-optimum/Danskin phenomenon; the new content is the exact constant `𝒜(c)`, not the vanishing. **Reproducibility:** `op1_check_curvature.py` re-run regenerates its committed JSON bit-for-bit; every table quoted in `attempt1.md` is present and consistent in the committed JSONs. **Net:** the repo now holds a genuine, independently verified theorem (Lemma 1 + Thms 2–4 + Cor. 5,7 ⟹ `R = Π̃*[1 − 𝒜(c,κΔ)/(κT)] + O(T⁻²)` with `𝒜` elementary and explicit), new relative to everything reachable (Holý–Černý and Amaral both have zero estimation theory; six fresh literature searches found no plug-in analysis of a Bertram policy), and directly testable in an applied setting. Open exactly as the attempt says: `λ` analytically, the near-unit-root extreme-value law, uniformity as `c↓0`, rolling re-estimation, finite trading horizon, **hedge-ratio (`η`) error**, ergodic optimality of thresholds |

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

## Gate stage (2026-08-06 → 08-09) — `notes/problem8_synthetic_market_transport/gate_stage_results.md`

**Status: gate stage IN PROGRESS, not frozen. Current verdict: NO-GO on the frozen
protocol / FIX-FIRST.** Two of design §7.6's own INCONCLUSIVE triggers are live. No OOS
number has been computed and none may be until the gates clear — which is exactly the
property §7.6 was written to have.

**Arm Q0 (the quantum-premise test) — RUN, route stays closed.** `results/q0_ladder.json`:
Bernoulli RBM, `n_v = 64`, 3 seeds, 5,000 steps, held-out NLL with the negative phase
computed **exactly** by the hand-written enumerator versus CD-1 and CD-25.

| `n_h` | exact | CD-25 | CD-1 | seed sd |
|---|---|---|---|---|
| 16 | **36.372** | 36.845 | 37.760 | 0.09–0.79 |
| 20 | **36.380** | 36.804 | 37.151 | 0.07–0.21 |

Read against §3.6's pre-registered two-branch readout, the answer is *between* the
branches and closer to closure. Exact does beat CD-25 by ~0.47 nats, more than the
seed-to-seed spread, so the negative phase is not entirely free — but the **ladder is
flat** (`n_h = 20` is no better than 16), so the revival trigger, which requires the best
`n_h` to sit at the *top* of the ladder, does not fire: the useful model is nowhere near
the enumeration limit, and a better sampler has almost nothing to buy. **The quantum-RBM
route stays closed, now on the user's own data rather than by citation.** Caveat: `n_h`
∈ {16, 20} only — design §3.6 also specifies 25 plus a confirmatory 30, and those are unrun.

**G1 timestamp audit, G2 data QC, §7.3 positive control — PASS.** G2 declared two
deviations rather than repairing them: the usable history is 79.0 months, not the design's
82.8 (Binance Vision has no USDT-M 1-minute file before 2020-01, and the 2019-09 launch
window is a different, thinner source — excluded on evidence), leaving **1.04 months of
slack in the six-fold geometry, not 4.8**; and the §6.3 economic table re-measured on the
development region is slightly *better* than planned (60-min σ 86.9 bp vs 70, maker
break-even ρ **0.0414** vs 0.051, i.e. 1.91× the detectable ρ rather than 2.4×). The
positive control is decisive: HAR-RV beats the unconditional floor at OOS R² = 0.342,
DM t = +17.03, while the DIR leg's AR(1) gives −0.0027 — the pipeline sees known
volatility persistence and correctly sees no linear return predictability.

**Gate V2 (the stop condition) — found three errors before producing a verdict**, and the
verdict is still not clean. The inherited analytic AW target was the wrong formula
(`AW₂²(BM(s₁),BM(s₂)) = (s₁−s₂)²·T(T+1)/2` = 292.8 at the design's shape, not 9.6); the
conditioning-grid size was never fixed and the inherited default of 8 bins carries a
**−40 % bias**, so `bins = 16, σ_smooth = 0.5` was selected and frozen; and design §7.2's
"convergence in N" was the wrong test, because `ν_t` is *data*, not a sample — measured as
the Monte-Carlo error of the estimand alone the rate is **γ = 0.456**, consistent with the
`n^{−1/2}` claim that could only be verified at abstract level.

**First real dev-scale run (2026-08-09, RunPod RTX 4090) — the local-hardware blocker is
gone, and the run returned a substantive negative.** 40 epochs, `mid` rung (168 k params),
51,813 training anchors, N = 256 paths, 3,000 evaluation events, **7.4 minutes wall clock,
no errors** — against design §6.2's standing check of "examine the implementation if one
training run exceeds 0.5 h", 3.1 minutes per run passes comfortably. Three local crashes on
the 7.3 GB laptop were hardware, not code. Results in `results/gate_dev.json`, interpreted
in §D of the gate-stage doc and then **adversarially verified in §E**, which reproduced
every number and **downgraded the interpretation**:

- **The primary signal is near-degenerate, and half of that is structural.**
  `corr(s_dir, x_t z-score) = −0.985`: **97 % of `s_dir`'s variance is minus the trailing
  block return's z-score**, an input arm D also receives. The cause is not the entropic
  regularisation (both laws are standardised before Sinkhorn, so ε = 0.05 is *low*
  regularisation); it is that the barycentric map's slope is `a = sd(μ̂)/sd(ν) ≈ 0.22`
  against a measured calibrated benchmark of **0.855**. Two consequences, separately
  actionable: the generator is **~3.9× under-dispersed**, *and* even a perfect generator
  leaves `s_dir` ~92 % collinear with `x_t`, because `ν_t` is a 128-block *pooled* law while
  `μ̂_t` is a *one-block conditional* law, so the map must shrink. **Design §4.1 escaped the
  average-displacement collapse it anticipated and fell into a different one it did not.**
- **§7.6(iv) fires — the §7.4 fidelity gate fails.** The gate reports `pass: true`, but its
  `pass` field is `pass_kurt and pass_memorisation`: **criterion (b) is computed and never
  tested**, and the two ACFs it prints come from two different estimators (within-path
  60-sample demeaned for the simulator, full-series for the market), so the alarming
  0.134-vs-0.442 headline is an artefact. Re-measured like-for-like the market's within-hour
  lag-1 excess is 0.089 and the simulator's is 0.152 — the generator has *more* lag-1
  clustering, not less. But **implementing criterion (b) as written fails at 0 of 10 lags**,
  and by 4–26 sd even at the simulator's own effective sample size: the memory profile is
  too peaked at lag 1 and sits at the iid floor from lag 3, where the market retains
  0.007–0.033 of excess out to lag 10.
- **§7.6(i) is not cleared either — V2c passes only because of the defect.** The attenuation
  criterion (`0.025·λ ≥ 0.0217`, i.e. `λ ≥ 0.868`) passes at `λ = 0.9956`, but `σ_noise` is a
  Monte-Carlo error that scales with the *spread* of `μ̂`. Projected at a calibrated
  `a = 0.855`: `σ_signal` 0.145, `σ_noise` 0.282, **`λ = 0.457`, attenuated floor 0.0114 —
  a clear FAIL**, needing N ≈ 3,000–3,800 rather than 256. This is corroborated, not
  extrapolated: **V2's own Gaussian toy measured `σ_noise = 0.3082` at N = 256 — 4.24× the
  real run's 0.0726, matching the 3.88× dispersion ratio — and failed V2c at `λ = 0.634`.**
  §4.4 dismissed that failure as a toy artefact; it was the calibrated regime.
- **Design §7.4 is structurally blind to the defect that matters.** All three of its criteria
  — kurtosis of standardised returns, variance-normalised ACF, nearest-neighbour on
  per-path-normalised paths — are **scale-invariant**, so no dispersion or calibration error
  can trip them. A conditional generative model's calibration is the central fidelity
  property and the gate does not contain it.
- **What did pass on its merits.** `n_eff`: the measured DIR serial haircut is **0.675**,
  *milder* than the 0.6 planning figure, so trigger (iii) clears by 2.15× — and the frozen
  power table was deliberately **not** loosened to the implied `ρ = 0.0205`, which would have
  been post-hoc threshold shopping. Memorisation: simulated paths are *further* from training
  paths than held-out paths are (ratio 1.54), so there is no membership leakage.
- **A configuration defect worth more than its size.** The run used `bins = 8, σ = 0.25` —
  the pair V2 explicitly rejected — because `p8_gate_run._frozen()` reads `gate_v2.json`
  inside a bare `except Exception:` and **silently falls back**. Every `s_mag` number in the
  run is therefore on a rejected estimator. The same silent fallback would have applied to a
  60–120 GPU-h frozen protocol.
- **The dev P1 diagnostic cannot speak to the hypothesis and should not be read as if it
  could.** DIR `ρ = −0.078`, `t = −2.03` under Newey–West lag 2 — but the same file's lag-10
  inflation rescales it to **|t| = 1.95 < 1.96**, the design's own Holm level needs
  |t| ≥ 2.498, it is a selection-contaminated held-out tail rather than an OOS statistic
  (design §4.4 forbids OOS numbers on the dev region), there is no surrogate null, it is one
  regime draw so §7.6.2's fold-consistency and §7.6(v)'s sign-stability tests are
  unmeasurable — and 97 % of the regressor is `x_t`, so it mostly restates that D under-fits
  last-block momentum. §7.5's "too good to be true" trigger is not fired (0.078 < 0.15).

**What the gate stage still does not have:** V0 (recovery) and V1 (size/sharp control) unrun
at scale, V4 (surrogate size) unrun, `gate_v3.json` invalid because it used fallback serial
geometry rather than the measured one, and the capacity ladder never run — `mid` was
*asserted*, while §3.3 says the rung "is validation-selected rather than asserted" and that
`small` is "a live candidate and not a formality". §7.6 requires **V0–V4 all passed** before
any verdict.

**Next step, and it is not the frozen protocol.** In priority order: add a **calibration
gate** to §7.4 (PIT/coverage of `μ̂_t` against the realised next block, and the dispersion
ratio against the measured 0.855) — the check that would have caught this on day one, and it
is CPU-cheap; **fix the generator's under-dispersion**, since nothing downstream means
anything until `a ≈ 0.855`; implement §7.4(b) with the windowed estimator and a bootstrap CI
*inside* `pass`; make `_frozen()` raise and stamp the resolved `(bins, σ, ε, N, seed)` into
every output JSON; re-derive `N` from a re-measured `σ_noise` rather than adopting 512; amend
design §4.1 or the P1 regression for the **structural** `x_t` collinearity; then run the
ladder, V0, V1, V4 and re-run V3. Renting the 4090 for the frozen protocol before that would
buy a test of a signal that is 92–97 % a linear function of one of arm D's own inputs,
produced by a generator that fails the design's only fidelity gate with teeth.

**The honest summary of the gate stage so far: it is doing its job.** It has already
falsified two things the design assumed, before a single out-of-sample number exists, at a
cost of about 8 GPU-minutes.

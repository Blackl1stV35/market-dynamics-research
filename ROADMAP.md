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
process: cheap scoping gate first, and a negative answer is a reportable outcome.
Applications live on their own branches and are **not** allowed to feed back into
`notes/`/`papers/` claims without their own verification.

| app | question | status |
|---|---|---|
| `applications/horizon_orderflow` (branch `applications/horizon-structure-orderflow`) | P1's fast layer predicts the first momentum→reversal flip at h₁\* ≈ τ_m (attempt1 eq. 4.1), with attempt2 Thm 6 making that particular flip unconditionally masking-proof. Binance klines carry a *genuine* signed order-flow field (`takerBuyBaseAssetVolume` — aggressor side from the matching engine, not a tick-rule proxy), so τ_m is measurable for the first time in this program. Does the predicted flip match the real one? | stage-1 scoping **NO-GO** 2026-08-04; **adversarially verified 2026-08-04: CONFIRMED** — NO-GO stands and is strengthened; one supporting ground downgraded, one pre-declared diagnostic missing from the writeup. See `applications/horizon_orderflow/scoping.md`. **Follow-up scoping gate 2026-08-06 (branch `applications/orderflow-lowcap-scoping`): NO-GO** — the "less algorithmically efficient market" escape route is closed; see `applications/orderflow_lowcap_scoping.md` and the summary below |

**The horizon/order-flow stage-1 NO-GO (2026-08-04), in brief.** 4 y of 1-minute
BTCUSDT + ETHUSDT (1,769,843 contiguous minutes each).

*Pipeline validated first, so the NO-GO cannot be a bug*: on synthetic data generated by
attempt1's own fast layer, four independent routes to the flip agree within ±17%
(606.8 / 566.1 / 706.7 / 680.9 min) and (γ, τ_m) are recovered to 1% / 6%. This also
calibrates the formula's **intrinsic accuracy floor at ≈ 0.4 nats** — eq. (4.1) reads
398 where the true A-flip is 607, *on data generated by the theory itself*.

*What was measured.* The LMF exponent comes out clean and real: model-free log-log slope
of the flow sign ACF over lags 1–512 min is **γ = 0.575 (BTC) / 0.620 (ETH)**, with all
estimators in [0.41, 0.62] — the first non-proxy measurement of γ in this program. But
**τ_m is not identified**: the flow ACF is a power law to ~10³ min with *no* exponential
cutoff, then a pedestal flat out to 32 days, so (F1)'s Matérn form is misspecified and
estimates span 348 → 300,000 min (BTC, ~10³×). τ_G is worse — the (F2) fit runs to its
bound with 67% residuals. Hence h₁\* is predicted only to within 123 … 262,651 min (BTC),
an interval wider than the measurable horizon range.

*Why it is a NO-GO regardless.* Three independent grounds, any one sufficient:
(i) τ_m unidentifiable ⟹ no prediction; (ii) the fast layer **structurally forces
A(ℓ) > 0 as ℓ → 0** for all parameters and both orderings (θ ≈ 2βc_β(ωτ_G)^{−β} −
2β(ωτ_m)^{−2} → 0⁺), and attempt2 Thm 6 forbids blaming masking — but measured A(ℓ) is
**negative at all 62 log-spaced horizons from 1 to 1940 min in BTC** (all four calendar
years; t ≈ −2), so the initial momentum band whose top h₁\* *is* does not exist;
(iii) (F3) β = (1−γ)/2 fails by 2.4× (measured β ≈ 0.54–0.57 implies γ < 0), and with
(F3) dropped the calibrated model is monotone ⟹ constant-sign A by attempt2 Cor 3.3,
i.e. no flip at all — while the data has 2 (BTC) / 6 (ETH). Forcing the comparison
anyway gives d = |ln(measured/predicted)| ∈ {1.57, 2.04} even after per-symbol
cherry-picking of the τ_m estimator, vs a pre-registered GO bar of 1.0 and a 0.4-nat
noise floor.

*Two by-products worth keeping.* (1) **A correction to attempt1 (P1).** Its parenthetical
that "any i.i.d. pricing-error component ... contributes nothing to A at any horizon" is
wrong: i.i.d. error in the *log price* makes returns MA(1), not white, and since lag 1
enters A(ℓ) with weight ℓ − |1−ℓ| = 1 for **every** ℓ, such noise adds a constant
**−σ_ε² to A(ℓ) at all horizons** — a flat negative pedestal that manufactures a spurious
short-horizon reversal band and a spurious reversal→momentum flip. (P1) kills noise white
*in returns* only. A `min_lag` variant of `core.A_from_acf` removes it exactly; the BTC
reversal survives it, so the refutation is not a noise artifact. (2) **attempt1's
Proposition 2 is empirically corroborated** — real order flow is scale-free over the
accessible range, and Prop 2 then correctly predicts that no horizon can be extracted.

*Scope, stated narrowly.* This refutes (F1)–(F4) as a description of BTC/ETH at 1 min –
40 d. It touches neither Lemma 1, Prop 2, Prop 4, the band-slope results, nor anything in
attempt2. attempt1 §9 **predicted this outcome** — it said M1-scale data sits "inside this
theory's sub-τ_m leakage band, far below the daily-to-yearly flips the theory targets" and
explicitly declined to claim M1 support. The theory's target regime (days–years, equities)
remains untested; the useful finding is that the one asset class with freely available
genuine signed order flow is not a viable venue for testing it, and exactly why.

**Adversarial verification of the stage-1 scoping (2026-08-04): CONFIRMED.** The NO-GO
stands and is strengthened; the stage-2 skip was correct. What was independently checked
and reproduced:

- *Data provenance — clean.* `data/crypto_m1/*.npz` re-fetched live from
  `GET /api/v3/klines` at 3 random windows × 5 bars × 2 symbols: **exact match** on
  close, volume, `takerBuyBaseVolume`, quoteVolume and numTrades. 2,103,761 rows each,
  a single 81-min outage, `takerBuy ≤ volume` everywhere, taker-buy share
  mean 0.486 (BTC) / 0.497 (ETH), sd 0.215. This is genuine aggressor-side flow, not an
  accidental proxy: corr(q_t, r_t) = **0.408 (BTC) / 0.377 (ETH)** contemporaneously and
  0.011 / 0.004 at lag 1 — the signature of real trade direction, and nothing a tick
  rule applied to these same bars could have produced.
- *τ_m / γ — reproduced from scratch.* An independent implementation (no shared code)
  reproduces the flow-sign ACF to the digit (BTC ρ_q = .1209/.0408/.0128/.0038/.00111 at
  lags 1/10/120/720/46080) and **γ = 0.575 (BTC) / 0.620 (ETH)** over lags 1–512. Every
  entry of the γ, τ_m, τ_G, (F3), h₁\*, sensitivity, ρ(ℓ) and flip tables in `scoping.md`
  reproduces from the committed JSON. The "62 of 62 horizons ρ<0, ℓ = 1…1940" (BTC) and
  "31 of 31, ℓ = 1…85" (ETH) counts are exact.
- *The comparison was fair.* Units are minutes on both sides; the measured object is
  attempt1 Definition 1 verbatim; the flip compared to h₁\* is a **momentum→reversal**
  flip on both sides, so no direction was swapped to gain a match. The one favourable
  coincidence available (ETH h₁\*(ACF) = 92 vs a measured flip at 87) was found by the
  attempt itself and explicitly **refused** as the wrong-direction flip. The kernel
  constants match attempt2 Lemma 2 to 10⁻¹⁰, and (4.1) reproduces attempt1's own
  worked value (3.708 vs its 3.7).
- *Ground (ii) survives its own escape hatch.* Independent sweep over 125 (γ, τ_m, τ_G)
  combinations confirms θ(ω) > 0 at high frequency in both orderings. The only escape —
  pushing the momentum band above the 1-minute Nyquist — needs **τ_m < 1.63 min**, versus
  a smallest estimate anywhere in the run of 199 min. Closed.
- *(P1) correction — independently re-derived and correct.* p_obs = p + ε with ε i.i.d.
  gives C_obs(1) = C(1) − σ_ε², weight ℓ − |1−ℓ| = 1 at every ℓ, hence a constant −σ_ε²
  under A. A real and useful erratum to `attempt1.md` §2.
- *No implementable edge, and none is claimed.* The largest |ρ(ℓ)| anywhere is 0.053 at
  ℓ ≈ 1295 min, i.e. a **gross** 12.4 bp per round trip against ~20 bp round-trip spot
  taker fees, from an in-sample t ≈ −2 estimate on one 3.4-y window with no OOS split.
  Where the statistics are actually strong (ℓ = 5–31, |t| = 3–4.5) the gross edge is
  0.2–0.5 bp, two orders below any realistic cost.

Required corrections (none overturns the verdict):

1. **A pre-declared diagnostic is missing from `scoping.md`.** `measure_real.py`'s header
   promised to report "the flip of the flow-driven component |T|²S_qq alone". It was
   computed and stored (`real_results.json` → `residual.A_flow_flips`) and never appears
   in the writeup: the flow-driven part of returns **does** carry a short-horizon
   momentum band, flipping momentum→reversal at ℓ ≈ **3.07 min (BTC) / 4.13 min (ETH)**.
   Verified real, not a coherence-bias artifact — the sign is unchanged across
   nperseg 2¹⁷ → 2¹² (26 → 863 Welch segments) and under explicit
   |S_rq|² − S_rr S_qq/nseg debiasing. This is the only qualitatively theory-favourable
   result in the run and it must be reported. It does **not** rescue the theory — the
   flip sits 1.5–4.5 decades below every h₁\* prediction (d ≥ 3.7 at best) — so including
   it makes the quantitative mismatch worse, not better. But §6/§7's flat "the initial
   momentum band ... does not exist" needs the qualifier **"in total returns"**.
2. **Ground (iii) is downgraded from independent-and-sufficient to suggestive.** §4 says
   "τ_G, β — not measurable at all" (rms 0.665, τ_G at its bound) and then ground (iii)
   uses β = 0.536 to declare (F3) violated by 2.4×. Both cannot hold. Worse: the fitted
   G_∞ collapses to ≈ 0 in `fit_T_wmax1`, so (F2) degenerates to a pure power law with no
   permanent-impact plateau — only G_∞τ_G^β is identified, and the τ_G = 10⁶ fed into
   (4.1) is arbitrary rather than merely uncertain. Grounds (i) and (ii) are unaffected
   and each is independently sufficient.
3. **"No exponential cutoff in the data" is not established** (the load-bearing claim,
   "τ_m is unidentifiable", is). The full-sample pedestal (ρ_q ≈ 0.0011 out to 32 d) is
   the same size as the estimator's own demeaning bias; within 45-day chunks the flow ACF
   goes *negative* beyond ~8000 min (t = −5.7 BTC / −2.8 ETH). The two estimators are
   biased in opposite directions and bracket the truth — which widens the admissible τ_m
   range rather than narrowing it, so this strengthens ground (i).
4. **The pre-registration is not independently verifiable.** Everything landed in a single
   commit (`b446f8c`) and `measure_real.py`'s mtime is one minute before
   `real_results.json`; there is no timestamped artifact showing the frozen rule predates
   the run. Immaterial here — an unverifiable pre-registration inflates the risk of a
   spurious GO, not of a NO-GO, and the primary trigger (no momentum band exists at all)
   is threshold-free. Future applications should commit the header separately.
5. Cosmetic: §0 says "four years" where 3.36 contiguous years are analysed (the §2 table
   is correct); the "all four calendar years" stability claim holds for BTC but not ETH
   (2024 is positive at ℓ = 2) — `scoping.md` says "BTC's A(ℓ)" correctly, downstream
   summaries dropped the qualifier; and the "|" separator in §6's ETH ρ-row sits at
   1585 | 1753 rather than at ETH's actual first flip (87).

Untouched by all of this: `attempt1.md` Lemma 1, Prop 2, Prop 4 and the band-slope
results, and the whole of `attempt2_masking_lemma.md`. The two citations the scoping
leans on (attempt2 Thm 6 for masking-immunity of h₁\*, Cor 3.3 for monotone ⟹
constant-sign A) were checked against the text on `attempts/problem1-masking-lemma` and
are accurate, as is the correction of the task brief's framing (attempt1 §6 and its §6
table both make h₁\* momentum→reversal; the reversal→momentum flip is h₂\*, which depends
on τ_c, κ_f, τ_f and is not derivable from order flow).

**The low-cap follow-up scoping gate (2026-08-06): NO-GO, premise refuted with the sign
reversed.** `applications/orderflow_lowcap_scoping.md`, branch
`applications/orderflow-lowcap-scoping`. The stage-1 run left one live escape route: its
only theory-favourable finding — a momentum→reversal flip at 3.07 (BTC) / 4.13 (ETH) min
in the **flow-driven component** of returns — was real but economically small, and the
natural conjecture was that BTC/ETH are simply the most algorithmically efficient crypto
markets, so a thinner pair would have a higher flow-driven share of return variance and a
correspondingly larger effect. Tested on 2 y of 1-minute Binance USDT-M **perpetual**
data (1,051,199 minutes per symbol, zero gaps, identical sample) against five candidates
screened live for size, age and *observed* cost (1000PEPE, LINK, XMR, ARB, NEAR;
64–453× smaller than ETH by 24-h volume; round-trip cost 10.3–15.9 bp = 2×0.05 % taker +
one measured spread), reusing `horizon_orderflow/core.py` unmodified.

*The gate fails, backwards.* Debiased flow share (Welch 2¹², 512 segments): BTC **0.246**,
ETH **0.231** vs candidates **0.168–0.210** — every candidate LOWER, ratios 0.70–0.88 —
and across the seven symbols the share is *positively* rank-correlated with 24-h volume
(Spearman **+0.714**). Robust to: three definitions of signed flow (imbalance ratio, raw
signed volume — gap *wider*, 0.40 vs 0.21–0.30 — and sign only), two Welch resolutions,
coherence debiasing, restriction to periods < 10 min where the band lives, bar aggregation
to 5/15/60 min (kills the errors-in-variables story: the ratio stays 0.53–0.88 with no
trend toward 1), and half-year sub-periods (a candidate beats the BTC/ETH mean in 2 of 20
cells, both by < 3 %). The obvious explanation is refuted too: BTC-beta residualisation
*lowers* every alt's share (ETH 0.231→0.080, ARB 0.168→0.093), i.e. at 1-minute scale the
market factor is the most flow-coherent part of an alt's return, not exogenous dilution.

*Two further corrections.* (1) **The prior branch's flow-driven band was never priced**;
the "≈2× too weak" figure (12.4 bp vs ~20 bp) is its *total-return* number at ℓ ≈ 1295 min,
three decades above the 3–4 min flip. Priced here for the first time, the flow-driven band
is **0.05–0.29 bp against 10.0–15.9 bp of real cost — 36–200× short, not 2×** (consistent
with that branch's own 0.082/0.242 bp total-return figures at ℓ = 2/5 min, recomputed from
its committed JSON). (2) **The lever has a hard ceiling**: `edge_bp` scales linearly in the
flow share, which is bounded by 1, so raising it from 0.24 to 1.0 buys ≈ 4.1× against a
36–200× shortfall — the premise could not have worked even had it been true. And the
signature is not universal: XMR and NEAR show **no** flow-driven momentum band at any
horizon or setting, and where a band exists in the candidates it is statistically null
(12-chunk |t| ≤ 1.32 at ℓ = 3 min).

*Kept regardless of the verdict.* The stage-1 flow-band finding **replicates out-of-venue**
(perp flip 1.81 / 1.82 min for BTC/ETH, robust to nperseg and debiasing, vs 3.07 / 4.13 on
spot) — it is real. And a small reusable stylised fact: the flow-driven share of 1-minute
return variance runs 0.168 → 0.246 across 2.5 decades of market size, *rising* with
liquidity, stable to hourly aggregation, and not a market-factor artifact — the opposite of
the folk intuition that thin markets are more mechanically flow-driven. Flagged so it is
not mined later: total-return A(ℓ) at ℓ ≈ 3–5 days looks 3–5× better on the low-caps
(edge/cost 5.3–7.8 vs BTC 2.0), but that rests on 71–111 non-overlapping windows,
in-sample, over 7 symbols × 90 horizons with no multiple-testing control, and lives three
decades above the band this theory speaks to — it is a different project, not this
hypothesis succeeding.

## Process per problem

1. Attempt (Fable-5 agent): real construction/proof attempt, full literature grounding,
   explicit statement of what's proven vs assumed vs still missing.
2. Adversarial verification (separate Fable-5 agent, doesn't see the attempt's own framing
   uncritically): try to break every step, check against known counterexamples/impossibility
   results, check the result isn't just a relabeled known theorem.
3. Iterate if the verification finds a fixable gap; finalize (CONFIRMED / PARTIAL /
   STILL-OPEN-with-documented-obstruction) if not.
4. Commit to `notes/` (working) or `papers/` (finalized), update this file's status column.

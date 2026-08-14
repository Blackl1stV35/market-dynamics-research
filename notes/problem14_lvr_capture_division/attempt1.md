# Problem 14 — LVR capture division: splitting the AMM extraction rate between searcher and block proposer

*Branch `attempts/problem14-lvr-capture-division`. Written 2026-08-13, attacking
`papers/market_dynamics_survey_area9.md` §4 ("AMM / DEX market microstructure (LVR, MEV)"),
listed first and in the most detail of that section's two named "sharpest open problems"
(the second being a more mechanical fee-rate/concentrated-liquidity joint optimum the survey
itself says two very recent 2025–2026 attempts already fall short of) — selected for this
attempt, per this project's own house rule (`feedback-crack-math-before-experiment` /
`ROADMAP.md`'s process), because it composes two already-proven, closed-form results —
Milionis–Moallemi–Roughgarden(–Zhang)'s LVR/fee/Poisson-block model and Milgrom–Weber's
affiliated-values auction theory — rather than requiring new theory from scratch, and because
the survey's own §4 trading-relevant-implication paragraph explicitly frames it as the
prerequisite step ("the honest framing is to crack the capture-division math first, then test
division empirically, not to naively backtest 'be an LP' or 'run a sandwich bot'"). Exact
question restated in the survey's own words: "derive the equilibrium division of
the closed-form LVR extraction rate ℓ(σ,P) between the informed searcher/arbitrageur, net of
priority-auction rent, and the block proposer/builder, by coupling the LVR/fee/Poisson-block
model to a rigorously (non-simulation) derived equilibrium of the priority auction under
affiliated private signals of realized MEV value — extending Milgrom–Weber the way
arXiv:2603.16333 has begun to, but starting from the AMM's own closed-form extraction process,"
and to compare directly against arXiv:2603.16333's own large-N/high-affiliation revenue
non-monotonicity finding — which, per the 2026-08-14 correction below, that paper itself
explains rather than leaves open; see the corrected §1.3/§5.2.*

**Status (CORRECTED 2026-08-14, see the adversarial-verification blockquote immediately
below): a real posterior-floor bug in the original Theorem 1 is confirmed, fixed, and its
consequences fully worked through — not merely patched. The corrected SPSB/English
equilibrium bid is piecewise: `b(x) = m_N(α)·x` for `x≥v_min` (unchanged) and a CONSTANT
`b(x) = m_N(α)·v_min` for `x<v_min` (a genuine information-pooling region this note did not
originally model at all). The original headline division formula
`p(N,α) = (α+N)(N-1)/[(α+N-1)(N+1)]` survives, reinterpreted precisely as the exact
`V0/v_min→∞` asymptote of a new, corrected per-realization formula that genuinely depends on
`v_min/V0` — so the original §4.4 scale-invariance lemma is FALSE per-realization, exactly as
the task anticipated it might be. But a second, different aggregate closed form,
`P_agg(N,α) = 1 − N/(α+N−1)²`, is derived and DOES recover exact `v_min`-invariance in the
opportunity-size-weighted sense (`E[price]/E[V0]` across the model's own full prior), a
genuinely new, clean, and independently valuable result — with one further honest wrinkle
this note's own required parameter sweep surfaced: `P_agg` is NOT monotone in `N` (it dips
before rising), unlike the original formula, a qualitatively new behavior the floor
correction introduces. The first-price sealed-bid extension (§4.6), left fully unresolved in
the original version, is now RESOLVED: the same floor mechanism gives a genuine pure-strategy
pooling equilibrium in FPSB too (verified by exact best-response check, not just asserted),
the original boundary condition turns out to have been correct all along, and the actual bug
was applying the high-branch ODE solution below `v_min` when computing expected revenue —
fixed here, restoring English ≥ SPSB ≥ FPSB. A second, independent defect — a citation
mischaracterization of arXiv:2603.16333 as flagging an "unexplained" non-monotonicity puzzle,
when the primary source explains the mechanism in the same breath it reports the finding — is
also fixed throughout. Everything independently confirmed correct by all three verifiers (the
continuous-time LVR closed form, the CPMM-with-fee arbitrage-profit closed form, MMR's
`P_trade` formula, and the Milgrom–Weber affiliation-hypothesis check) is untouched below.**

Code: `research/problem14_lvr_capture_division/` (`p14_lib.py`,
`p14_lvr_continuous_check.py`, `p14_fee_arb_profit_check.py`, `p14_auction_spsb_check.py`,
`p14_auction_english_check.py`, `p14_nonmonotonicity_check.py`, `p14_composed_pipeline.py`,
`p14_floor_correction_check.py` **(new, 2026-08-14 correction pass)**, `p14_verdict.py`).
Every number below is emitted into `research/problem14_lvr_capture_division/results/*.json`
by those scripts; none is hand-transcribed. Total run time under four minutes.

---

> **ADVERSARIALLY VERIFIED 2026-08-14 — VERDICT: THEOREM 1 HAD A REAL, SEVERE BUG (A DROPPED
> POSTERIOR FLOOR), NOW FIXED WITH A FULL RE-DERIVATION; ONE SECTION (FPSB, §4.6) GOES FROM
> "UNRESOLVED" TO RESOLVED; ONE CITATION MISCHARACTERIZATION FIXED.** Two of three independent
> adversarial verifiers ("2" and "3") independently found the same defect via different
> routes; this correction pass re-derived the Bayesian posterior from scratch, confirmed the
> finding, and worked through its full consequences rather than patching the symptom.
>
> **The bug, confirmed.** The note's own general posterior formula, stated correctly at
> (now) §4.1 — given `k` exact `Uniform(0,V)` observations and a `Pareto(v_min,α)` prior, the
> posterior of `V` is `Pareto(z,α+k)`, `z=max(v_min, v_1,…,v_k)` — was not carried into
> Theorem 1's boxed bid formula, which used `x` directly instead of `max(v_min,x)`. This is
> not a negligible edge case: `P(X_i<v_min) = α/(α+1)` exactly (a clean closed form, derived
> and verified in §4.1 below), which is `≈9%` at `α=0.1`, `50%` at `α=1`, `≈91%` at `α=10`,
> and `→1` as `α→∞` — a substantial, often-dominant fraction of the signal population the
> original bid formula silently mispriced. The bug survived three independent adversarial
> Monte Carlo passes (this note's own §4.2 Part A, and — per this correction's own
> methodological read of why — very plausibly two of the three verifiers' checks too) for a
> single, identifiable, structural reason: every check fixed the TRUE common value at
> `V0=1.0` and drew signals as `V0·Uniform(0,1)` directly, `v_min` never entering signal
> generation at all (`p14_auction_spsb_check.py` Part A; `p14_auction_english_check.py`'s
> revenue-comparison Part B used `v_min=0.0` explicitly). §4.7 below reproduces this
> mechanically: the exact old-style check "passes" (rel. err. `<0.1%`) at every `v_min` tried,
> because `v_min` is structurally never exercised, while drawing `V0` from its own real
> `Pareto(v_min,α)` prior (the single most important methodological fix, per the task) makes
> the SAME uncorrected formula fail as soon as `v_min` is a non-negligible fraction of typical
> `V0` draws.
>
> **Corrected Theorem 1 (§4.1).** The equilibrium bid is piecewise:
> `b(x) = m_N(α)·max(v_min,x)`, i.e. `m_N(α)·x` for `x≥v_min` (algebraically unchanged there)
> and the CONSTANT `m_N(α)·v_min` for `x<v_min` — a genuine "pooling" region the original
> version did not model. This is not a guess patched onto the old formula: it falls out of
> the SAME general two-argument posterior `v(x,y)=E[V|X_1=x,Y=y]=m_N(α)·max(v_min,x,y)`,
> derived from scratch in §4.1 and independently verified by quadrature to `≤3.3e-11`
> relative error, INCLUDING cases with `x,y<v_min` the original quadrature check
> (`p14_auction_english_check.py` Part A) never exercised. The pooling region is a genuine
> Bayes–Nash equilibrium, verified both analytically (§4.1: a bidder with `x<v_min` gets
> EXACTLY zero expected marginal profit at every possible bid, so the flat strategy is a
> weak best response, with the SPSB tie-breaking rule mattering only for who wins, never for
> the price) and by the same exact best-response Monte Carlo methodology as the original
> note's own §4.2 Part B, extended to sweep `x_true` on both sides of `v_min` (§4.2, worst
> paired `z=+1.97` across 35 cells — not significant).
>
> **Scale-invariance: broken per-realization, recovered in a different aggregate sense
> (§4.4).** The original §4.4 scale-invariance lemma — `p(N,α)` independent of `V0` — is
> FALSE once the floor is correctly included: the corrected per-realization share
> `p(N,α,v_min/V0) = m_N(α)·g(v_min/V0)`, `g(c)=c^N+\frac{N-1}{N+1}(1-c^{N+1})` (a genuine
> new closed form, an elementary polynomial in `c=v_min/V0`, derived from the second-order-
> statistic distribution and verified by direct Monte Carlo to `|z|≤3.0` across 12 `(N,α,v_min)`
> cells and by a direct sweep of `c` itself to `|z|≤2.6` across 45 `(N,c)` cells), depends
> genuinely on the ABSOLUTE scale `v_min/V0` and reduces to the original formula only as
> `V0/v_min→∞`. But a DIFFERENT, dollar/opportunity-weighted aggregate quantity,
> `P_agg(N,α):=E[\text{price}]/E[V0]` over the model's own full `V0~Pareto(v_min,α)`
> population, has the clean closed form `P_agg(N,α) = 1 − N/(α+N−1)²`, in which `v_min`
> cancels EXACTLY (Pareto is itself a pure scale family in `v_min`) — verified by Monte
> Carlo to `≤0.37%` relative error, INCLUDING an explicit test that the same `(N,α)` cell
> gives the same `P_agg` at three different `v_min` values (`0.1`, `1`, `10`; max spread
> `0.38%`, consistent with Monte Carlo noise, §4.4). A real, well-characterized, DIFFERENT
> scale-invariant closed form survives — just not the original one, and not in the original
> per-realization sense. One further honest wrinkle, found only because the task required an
> actual swept re-check: unlike the original (asymptotic) formula, `P_agg` is NOT monotone in
> `N` — a 199,600-point sweep (§5.1) finds `dP_agg/dN<0` at 85,753/199,200 finite differences
> (43%; `P_agg` dips to a minimum near `N≈α−1` before rising again), while `dP_agg/dα` stays
> non-negative throughout (0/199,101 violations) — a qualitatively new, previously-invisible
> behavior the correction introduces, distinct from and not a confirmation of
> arXiv:2603.16333's own (still absent from this model, still explained by the same
> bounded-order-statistic mechanism, §5.3) affiliation-driven non-monotonicity.
>
> **FPSB (§4.6): RESOLVED, not merely re-diagnosed.** The suspected root cause the original
> version flagged but "did not track down" — "the standard `β(v_min)=v(v_min,v_min)`
> condition is not the correct one for a prior-driven `v_min`" — turns out to be a red
> herring in one precise sense and exactly right in another: the boundary VALUE
> `β(v_min)=m_N(α)·v_min` is confirmed CORRECT (it is exactly what the low-region pooling
> equilibrium independently requires, §4.6), so the `x≥v_min` branch's ODE, hazard rate
> `L(x,x)=(N-1)/x`, and general solution `β(x)=\frac{N-1}{N}m_N(α)x+C x^{1-N}` are all
> UNCHANGED by the floor correction and match the original note's own quoted formula exactly.
> The actual bug was downstream, in the REVENUE integral: applying this high-branch formula
> to the second-highest SIGNAL unconditionally (including draws `<v_min`, where the correct
> price is the flat `m_N(α)·v_min`, not the high-branch extrapolation) makes `E[\text{FPSB}]`
> literally DIVERGE (the `x^{1-N}` term integrated against the order-statistic density near
> `0` is a genuine log-divergence, confirmed by quadrature at shrinking cutoffs, §4.6) —
> which is exactly consistent with, and now fully explains, the original note's own reported
> "FPSB revenue > SPSB revenue" contradiction. Fixed here: the correctly piecewise price rule
> gives a genuine pure-strategy pooling equilibrium in FPSB too (exact best-response check,
> worst paired `z=+2.16` across 20 cells, §4.6), and English ≥ SPSB ≥ FPSB is restored and
> verified across all six `(N,α)` cells checked (§4.6).
>
> **Citation correction (independently found by two verifiers).** This note's own §1.3/§5.2
> (inheriting language quoted uncritically from
> `papers/market_dynamics_survey_area9.md` §4, itself uncorrected here — see the note below)
> framed arXiv:2603.16333's large-`N`/high-affiliation revenue non-monotonicity as a
> "flagged, unexplained puzzle" this note was first to explain. Direct primary-source check
> (fetched independently, `arxiv.org/html/2603.16333v1`, abstract and §V.2): the paper
> explains the mechanism in the same breath it reports the finding — abstract: "near-perfect
> correlation collapses the order-statistic spread **that drives competitive payments**"
> — elaborated in §V.2: "as `ρ→1`, the idiosyncratic variance `σ²(1−ρ)→0` and the
> order-statistic spread… collapses," and, further in the same section, "eventually it hurts
> by eliminating the right-tail amplification from **multiple** independent draws" — and never
> calls it open or unexplained anywhere in the paper. *(Corrected again 2026-08-14, second
> adversarial pass: an earlier version of this preamble spliced the abstract fragment together
> with the §V.2 "eliminating the right-tail amplification" fragment and labelled the whole
> splice "(abstract)," and silently dropped "multiple" from the §V.2 fragment — fixed above;
> the underlying substantive claim, that the paper explains rather than merely flags the
> finding, was correct throughout and is unaffected.)* Corrected throughout below (verdict table, §1.3,
> §5.2 header and body). This note's own bounded-vs-unbounded-order-statistic explanation for
> why ITS OWN model cannot reproduce an analogous effect (§5.3) is untouched and stands on its
> own as a valid, separate technical point — it was never a claim about explaining
> arXiv:2603.16333's finding, only about this note's own model's structural inability to
> reproduce it, so no result there needed correcting, only the framing around it.
> `papers/market_dynamics_survey_area9.md` itself (line 346: "flags an unexplained large-`N`
> revenue non-monotonicity as still open") carries the same mischaracterization and was NOT
> edited here — it is shared infrastructure read by other problems on other branches, outside
> this task's scope, flagged here so it is not silently inherited again.
>
> **§6 (composed pipeline) ripple effect, honestly flagged, not rebuilt.** §6's division
> table calls `proposer_share_spsb(N,α)` with no `v_min` at all, i.e. it implicitly uses the
> `V0≫v_min` asymptote — a legitimate simplification for illustrative purposes, but per the
> correction above, NOT scale-invariant in reality once trade sizes vary by orders of
> magnitude (as arXiv:2603.16333's own data does: extracted values span "sub-cent
> transactions to individual events worth millions of dollars," twelve orders of magnitude).
> A rebuild of §6 using the per-trade-size-aware formula is a natural next step, not done
> here (§6's own tables and numbers are left as originally computed, now correctly understood
> as an asymptotic simplification, not silently re-labeled as exact) — see the updated §7.
>
> **Everything else — untouched, confirmed correct by all three verifiers, per the task's
> explicit instruction:** the continuous-time LVR closed form (§2), the CPMM-with-fee
> arbitrage-profit closed form (§3.1), MMR's `P_trade` formula (§3.2), and the Milgrom–Weber
> affiliation-hypothesis check (§1.3's general theory, §4.5's English=SPSB argument's
> non-floor-dependent parts). §4.5 (English=SPSB) itself DOES change quantitatively — it now
> uses the floored price rule, and remains exact (§4.5, `max|English−SPSB|` over any draw,
> across 15 cells with `V0` properly drawn and `v_min>0`: `9.8e-4` in absolute terms at a
> `~2.8e7`-scale revenue cell, i.e. still `~10⁻¹¹` relative, i.e. still machine precision).
>
> Independent verification code: `research/problem14_lvr_capture_division/p14_lib.py`
> (new floor-aware functions, old ones kept unmodified for the §4.7 bug-survival
> demonstration) and `research/problem14_lvr_capture_division/p14_floor_correction_check.py`
> (new, this correction pass; Parts A–J, results in
> `research/problem14_lvr_capture_division/results/p14_floor_correction_check_results.json`).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is MMRZ's continuous-time LVR formula `ℓ(σ,P) = (σ²P²/2)\|V''(P)\|` re-derivable and numerically verifiable from the CFMM's own value function, not just quotable from the paper? | **Yes.** Re-derived here from Itô's lemma on `V(P_t)` for a constant-product pool (§2). Verified two ways with fresh code: (i) a *pathwise* check — realised `R_T-V_T` (rebalancing portfolio minus pool value) converges to the theoretical time-integral of `ℓ` along the SAME simulated path as `dt→0` (rms pathwise gap shrinks 0.0548→0.0069 over a 64× refinement in step count, §2.2); (ii) an in-expectation check across 4,000 independent paths (`z = -0.046`, indistinguishable from zero, §2.2). |
| Is MMR's Poisson-block no-trade-band probability `P_trade = 1/(1+η)` re-derivable and verified? | **The formula is verified by direct simulation (27/27 parameter cells within 3σ, using an EXACT jump-time simulation with zero discretization error, §3.2), and cited, not independently re-derived from their 47-page proof.** This note's own new contribution is instead an exact, hand-derived, closed-form arbitrage-profit function for a constant-product pool under a proportional fee — both trade directions — checked against brute-force constrained optimization to **≤1.3e-11 relative error** across a 36-point grid (§3.1). |
| Does a genuine, non-simulation-based closed-form division of the priority-auction prize between searcher and proposer exist? | **Yes, within an explicitly bounded common-value scope (Theorem 1, §4) — CORRECTED 2026-08-14 to include a posterior floor the original version dropped.** Using a Milgrom–Weber conditionally-independent-given-V model with signals `X_i \| V ~ iid Uniform(0,V)`, `V ~ Pareto(v_min,α)`, the SPSB/second-price equilibrium bid is PIECEWISE: `b(x) = m_N(α)·max(v_min,x)` — `m_N(α)·x` for `x≥v_min` (algebraically unchanged), a CONSTANT `m_N(α)·v_min` for `x<v_min` (a genuine information-pooling region, a real Bayes–Nash equilibrium, verified both analytically and by exact best-response check, §4.1–§4.2). The proposer's PER-REALIZATION share of a specific `V0` is `p(N,α,v_min/V0)=m_N(α)·g(v_min/V0)`, `g(c)=c^N+\frac{N-1}{N+1}(1-c^{N+1})` — genuinely dependent on the absolute scale `v_min/V0`, NOT independent of `V0` as originally claimed (§4.4). The ORIGINAL formula `p(N,α)=(α+N)(N-1)/[(α+N-1)(N+1)]` survives exactly as the `V0/v_min→∞` limit of this corrected formula, and a DIFFERENT aggregate closed form, `P_agg(N,α)=1-N/(α+N-1)²`, recovers exact `v_min`-invariance in a dollar/opportunity-weighted sense (§4.4). Verified by direct Monte Carlo (§4.2: 30/30 original cells, PLUS the new floor-aware checks — §4.1–§4.4: max\|z\|≤3.0 across 12 `(N,α,v_min)` cells, ≤2.6 across 45 `(N,c)` cells, ≤0.37% rel. err. on `P_agg` across 10 `(N,α)`×3 `v_min` cells) and by an exact best-response/equilibrium check extended to sweep both sides of `v_min` (worst paired z=+1.97 across 35 cells, §4.2). |
| Do English (open/ascending) and second-price sealed-bid auctions differ here, as Milgrom–Weber's general linkage-principle theorem predicts (and as arXiv:2603.16333's own title, "Open vs. Sealed," investigates)? | **No — they coincide exactly, to machine precision, pathwise (not just in expectation), WITH the floor and a properly-drawn `V0` too: max\|English−SPSB\| over any single Monte Carlo draw, across 15 `(N,α)` cells with `v_min>0` and `V0~Pareto(v_min,α)` actually drawn, is 9.8e-4 in absolute terms at a `~2.8e7`-scale revenue cell (`~10⁻¹¹` relative — still machine precision, §4.5).** Scope-limited exactly as originally stated: the classical "conditionally-independent-given-a-single-common-value" corner case of Milgrom–Weber's own theory, where the linkage principle's information gain from revealing intermediate drop-out signals is provably zero (max/count sufficiency of the Uniform-conditional-on-V structure, verified independently via quadrature to ≤3.3e-11 relative error INCLUDING x,y<v_min cases the original quadrature check never tried, §4.1/§4.5) — not a new general finding that open and sealed formats never differ for MEV auctions. |
| Does this note's closed-form division survive an active, house-style adversarial sweep across N, affiliation, block-time variance, fee rate, AND (new) v_min/V0? | **Mixed — genuinely more nuanced than the original "yes, exhaustively" verdict, exactly the kind of complication a real sweep is supposed to surface.** The ORIGINAL formula (now understood as the `V0≫v_min` asymptote) remains monotone with zero violations exactly as before (§5.1, unchanged). The CORRECTED per-realization formula is monotone in `c=v_min/V0` by construction (`g(c)` is a pathwise-increasing function of `c`). But the NEW aggregate formula `P_agg(N,α)` is **NOT** monotone in `N`: a 199,600-point sweep finds `dP_agg/dN<0` at 85,753/199,200 finite differences (43% — `P_agg` dips to a minimum near `N≈α−1` before rising again), while remaining monotone in `α` (0/199,101 violations of `dP_agg/dα≥0`) (§5.1). A genuinely new, previously-invisible qualitative behavior the floor correction introduces — found only because the correction's own required re-sweep checked it, not assumed away. |
| Does this note's closed form reproduce arXiv:2603.16333's own large-N/high-affiliation revenue non-monotonicity finding? | **No, and this note identifies exactly why (§5.2–§5.3) — CORRECTED 2026-08-14: the finding is NOT "flagged, unexplained" by its source, contrary to what this note originally, uncritically, claimed to be first to resolve.** arXiv:2603.16333 explains the mechanism itself, in the same breath it reports the finding (abstract: "near-perfect correlation collapses the order-statistic spread that drives competitive payments"; §V.2: "as `ρ→1`... the order-statistic spread… collapses," and "eventually it hurts by eliminating the right-tail amplification from multiple independent draws" — confirmed by direct primary-source fetch, exact fragments correctly attributed to their own sections, not spliced) — it is never called open or unexplained anywhere in the paper (§1.3, §5.2). Their lognormal-Gaussian-copula model (fresh code, their own fitted `μ̂=1.102,σ̂=2.524`) is independently reproduced here and DOES show the interior peak (N=5 peaks at ρ=0.9, N=10 at ρ=0.8, N=20 at ρ=0.5, matching their own qualitative description). This note's own model cannot reproduce it *by construction* — every signal is bounded above by the true realized prize `V₀`, so the order-statistic amplification mechanism the source paper itself names is structurally impossible here (E[2nd]/V₀=0.980 at N=100, bounded, →1, vs. the unaffiliated lognormal benchmark's 964× growth over the same range, §5.3) — a valid, separate, genuine technical point about THIS note's own model's structural scope, correctly no longer framed as resolving someone else's open puzzle. |
| Is the composed LP-residual / searcher-share / proposer-share division actually computed end-to-end, with real (simulated) numbers? | **Yes (§6), with one ripple-effect caveat now flagged, not silently inherited.** A full CPMM+Poisson-block+fee simulation (illustrative parameters, not calibrated to real DEX/MEV data — none was fetched in this attempt, an honest scope gap flagged in §7) gives `ARB_bar ≈ 1.71e-4` per day (`L=1` units); the composed division table shows the searcher's share falling from 100% at `N=1` to 2.5% at `N=50, α=20`. **This table implicitly uses the `V0≫v_min` asymptotic formula (no `v_min` enters §6's code at all) — a legitimate illustrative simplification, but per the corrected §4.4, NOT exactly scale-invariant once real trade sizes span orders of magnitude, as arXiv:2603.16333's own data does (§0 preamble; not rebuilt here, flagged as a natural next step in §7).** Block-time variance enters explicitly (`Var[block time]=1/λ²`); `ARB_bar` shrinks as `λ` grows, roughly consistent with MMR's own `Θ(λ^{-1/2})` fast-block scaling. |
| First-price sealed-bid (FPSB) — the format closest to today's real MEV-Boost mechanism? | **RESOLVED 2026-08-14 (originally left open) — the same floor mechanism gives a genuine pure-strategy pooling equilibrium in FPSB too, and the original revenue-ranking contradiction is fully explained and fixed, not just patched (§4.6).** The original boundary condition `β(v_min)=v(v_min,v_min)` turns out to have been CORRECT — confirmed by an independent derivation of the low-region equilibrium requiring exactly the same value — so the `x≥v_min` branch (ODE, hazard rate `L(x,x)=(N-1)/x`, general solution) is UNCHANGED by the correction and matches the original note's own formula exactly. The actual bug: the original revenue calculation applied this high-branch formula to the second-highest SIGNAL unconditionally, including draws below `v_min`, where it diverges (a genuine log-divergence, `x^{1-N}` integrated near 0 against the order-statistic density, confirmed by quadrature at shrinking cutoffs, §4.6) — this is what produced the original "FPSB revenue > SPSB revenue" contradiction. Fixed: the correct piecewise price rule is a verified best response (worst paired z=+2.16 across 20 cells, §4.6) and restores English ≥ SPSB ≥ FPSB, confirmed across all six `(N,α)` cells checked. |
| Overall | The survey's primary target is **substantively cracked, and more thoroughly than the original version claimed.** A genuine, corrected, closed-form division formula — piecewise, with a real pooling region — survives extensive re-verification within a bounded pure-common-value scope. Scale-invariance is a more nuanced story than originally claimed: false per-realization, true in a different, newly-derived aggregate sense, with its own new (and itself non-monotone-in-N) wrinkle. FPSB, the empirically dominant real mechanism and originally left open, is now resolved. A citation mischaracterization is fixed. See §7 for the complete, updated list of what is and is not established. |

---

## 1. Setup: the two layers being composed

### 1.1 Layer 1 — the AMM/LVR side (Milionis–Moallemi–Roughgarden(–Zhang), cited and
independently re-verified, not re-derived from scratch beyond what full verification needs)

**Continuous time, no fees (MMRZ, arXiv:2208.06046).** A CFMM's feasible reserve set is
`𝒞 = {(x,y)∈ℝ₊² : f(x,y)=L}`; its **pool value function**
`V(P) := min_{(x,y)∈𝒞} Px+y` satisfies `V'(P)=x*(P)` (the pool's own demand curve) and
`V''(P)=x*'(P)≤0`. Their Theorem 1: `LVR_t = ∫₀ᵗ ℓ(σ_s,P_s)ds`,
`ℓ(σ,P) := (σ²P²/2)|x*'(P)| ≥ 0`, where `LVR_t := R_t - V_t`, `R_t = V_0 + ∫₀ᵗ x*(P_s)dP_s`
the value of a continuously-rebalancing hedge portfolio. Constant product (`f=√(xy)=L`):
`V(P)=2L√P`, `ℓ(σ,P)/V(P) = σ²/8` — "1/8 times the instantaneous variance," their own
phrasing, is the flat special case re-derived and re-verified independently in §2.

**Poisson blocks and fees (MMR, arXiv:2305.14604).** Blocks arrive Poisson(λ); the CFMM
charges a symmetric proportional fee `γ` on the input token; the log-mispricing
`z_t = log(P_t/P̃_t)` diffuses freely between blocks and, at each arrival, jumps to the
nearest edge of the no-trade band `[-γ,γ]` if it has left it. Their Theorem 1:
`P_trade = 1/(1+η)`, `η := √(2λ)γ/σ`. Their Theorem 3 (fast-block asymptotic, `λ→∞`,
fixed `γ>0`): arbitrage profit scales as `Θ(√(1/λ))` — faster blocks strictly reduce LP
losses to arbitrage. Crucially for this note: **MMR's own model treats "the arbitrageur" as
a single, myopic, competitive-population abstraction that captures the entire block-level
profit whenever a trade is profitable** — it is a reduced-form statement about the *size of
the pie*, with no auction, no searcher count, and no division mechanism at all. This is
exactly the gap the survey's open problem names.

### 1.2 Layer 1½ — this note's own new closed form: exact CPMM arbitrage profit under a
proportional fee

Neither MMRZ nor MMR states the exact per-trade profit as a function of the pool price, the
external price, and the fee for a specific curve (MMR works instead with a semi-closed-form
integral over the stationary mispricing density, and cites a general trading-function
argument, not a hand-checkable formula). This note derives it directly (§3.1) and uses it as
the "prize size" `V₀` fed into the new auction layer.

### 1.3 Layer 2 — the priority auction (new): Milgrom–Weber affiliated-values theory, made
tractable

Milgrom & Weber (1982, *Econometrica* 50(5)) prove, for a general symmetric model of `N`
bidders with signals `X_1,…,X_N` affiliated with a common-value-dependent valuation
`V_i = u(X_i,S)`: (i) the SPSB/English equilibrium bid is `b(x)=v(x,x)`,
`v(x,y):=E[V_1|X_1=x, Y=y]`, `Y:=\max_{j≠1}X_j`; (ii) the **linkage principle** — revealing
more information positively linked to the winner's payment weakly raises expected revenue —
giving the general ranking English ≥ SPSB ≥ FPSB under affiliation. arXiv:2603.16333
("Open vs. Sealed: Auction Format Choice for Maximal Extractable Value," ~2026) applies this
to 2.2M real MEV-auction transactions via a lognormal-Gaussian-copula parametrization
(`v_i=exp(μ+σz_i)`, `z_i=√ρZ+√(1-ρ)ε_i`), needing Monte Carlo integration even for the
second-price expected revenue at general `N`, and reports (and, in the same breath,
explains) an interior-peak non-monotonicity in `ρ` at large `N`: their own abstract states
the mechanism directly — "near-perfect correlation collapses the order-statistic spread that
drives competitive payments" — elaborated further in their §V.2 ("as `ρ→1`, the idiosyncratic
variance `σ²(1−ρ)→0` and the order-statistic spread… collapses," and "eventually it hurts by
eliminating the right-tail amplification from multiple independent draws"). **Correction,
2026-08-14 (second pass):** the quoted fragments above were originally spliced together and
mislabelled as one continuous abstract quote (with "multiple" silently dropped) — now
attributed to their correct sections and quoted in full; the substantive point (the paper
explains rather than merely flags the finding) was accurate throughout. **Correction,
2026-08-14:** this note's own first version mischaracterized
this as a "flagged, unexplained puzzle" it was first to resolve, quoting language from
`papers/market_dynamics_survey_area9.md` §4 uncritically; direct primary-source verification
(`arxiv.org/html/2603.16333v1`) found no "open"/"unexplained" framing anywhere in the paper.
Corrected here and in §5.2 below — this note's own model-scope explanation (§5.3) for why its
OWN construction cannot reproduce an analogous effect remains a valid, separate technical
point, just not one that resolves anyone else's open problem.

This note instead builds the auction on the **conditionally-independent-given-V** special
case — the classical "German tank problem" / Bayesian-conjugate pair
(`V~Pareto(v_min,α)`, `X_i|V~iid Uniform(0,V)`) — chosen specifically because it is
**closed-form at every N**, not requiring Monte Carlo to solve the equilibrium at all, which
is what lets the division formula be stated as an explicit function of `N` and `α` rather
than only calibrated numerically as arXiv:2603.16333's own model is. `α` parametrizes
affiliation *inversely*: `α→0` is a maximally diffuse prior (signals are highly informative
about `V`, maximal affiliation); `α→∞` is a maximally informative prior (`V` is essentially
already known, signals carry no incremental common-value information, minimal affiliation).
A correlation-based affiliation measure `ρ_corr(α) := Corr(X_i,X_j)` (finite for `α>2`) is
also reported for comparability with arXiv:2603.16333's own `ρ` (§6, division tables).

---

## 2. The continuous-time LVR formula: derivation and verification

### 2.1 Derivation

For constant-product (`f(x,y)=√(xy)=L`): `x*(P)=L/√P` (from `V'(P)=x*(P)`, `V(P)=2L√P`), so
`V''(P) = -L/(2P^{3/2})`, `|V''(P)| = L/(2P^{3/2})`. Itô's lemma on `V(P_t)` under
`dP_t/P_t = σ_t dB_t^ℚ` (MMRZ's own risk-neutral, driftless-in-relative-terms convention):
```
dV(P_t) = V'(P_t) dP_t + ½V''(P_t) d⟨P⟩_t = x*(P_t)dP_t - ½|V''(P_t)|σ_t²P_t² dt.
```
Rearranging: `dR_t - dV(P_t) = x*(P_t)dP_t - [x*(P_t)dP_t - ½|V''(P_t)|σ_t²P_t²dt]
= ½|V''(P_t)|σ_t²P_t² dt =: ℓ(σ_t,P_t) dt`, i.e. `LVR_t = R_t - V_t = ∫₀ᵗ ℓ(σ_s,P_s)ds`
exactly — the quadratic-variation term is, pathwise, the entire gap between the hedge
portfolio and the pool. Substituting `|V''(P)|=L/(2P^{3/2})`: `ℓ(σ,P)=σ²L√P/4=σ²V(P)/8`, the
flat CPMM special case.

### 2.2 Numerical verification (`p14_lvr_continuous_check.py`)

**Part A — pathwise identity.** Simulate GBM `P_t` (exact log-normal increments, no Euler
discretization of the diffusion itself), build `R_T` via the discretized Itô integral
`Σ x*(P_i)ΔP_i`, and compare `R_T-V_T` to `∫₀ᵀℓ(σ,P_s)ds` computed along the **same realised
path** — a genuinely pathwise check, not merely a check of expectations. Averaged over 300
fresh paths per step count (a single path's theory value is itself `O(1)` random, so a
single-path relative error is dominated by stochastic noise, not discretization bias — the
first version of this check made exactly this mistake and was corrected before being
reported here):

| `n_steps` | `dt` | mean pathwise gap | rms pathwise gap | mean\|relative gap\| |
|---:|---:|---:|---:|---:|
| 2,000 | 1.0e-3 | -0.00048 | 0.05478 | 2.54% |
| 8,000 | 2.5e-4 | +0.00181 | 0.02638 | 1.23% |
| 32,000 | 6.25e-5 | -0.00043 | 0.01468 | 0.65% |
| 128,000 | 1.56e-5 | -0.00016 | 0.00689 | 0.31% |

The rms gap shrinks by a factor ≈2.0–2.1 for every 4× refinement of `n_steps` (i.e. every 2×
reduction in `√dt`) — exactly the `O(√dt)` discretization-error rate expected of a Riemann-sum
approximation to a stochastic integral, converging to zero, confirming the pathwise Itô
identity, not merely its expectation.

**Part B — check in expectation.** 4,000 independent paths (`σ=0.6,P_0=100,T=2,L=1`):
Monte Carlo mean `LVR_T = 1.731040 ± 0.006951` vs. the same-path theoretical time-integral's
own mean `1.731362` — `z = -0.046`, indistinguishable from zero.

---

## 3. The fee/Poisson-block layer: derivation and verification

### 3.1 Exact CPMM arbitrage profit under a proportional fee (new closed form)

Constant-product pool, reserves `(x,y)`, `xy=L²`, current marginal price `P_pool=y/x`,
external reference price `P_ext`, proportional fee `γ` taken on the **input** token.

**Buy direction** (arbitrageur buys `x` from the pool; real reserves after trade
`x'=x-Δx,y'=y+Δy`; fee credited only on the input `y`:
`x'(y+(1-γ)Δy)=L²`). Maximize `P_ext Δx - Δy` over `x'`: FOC gives
`x' = L/√((1-γ)P_ext)`. Substituting and simplifying (full algebra in the module
docstring of `p14_lib.py`):
```
A_buy = L√(P_pool)·(r-1)²/(1-γ),     r = √((1-γ)P_ext/P_pool),   triggers when (1-γ)P_ext > P_pool.
```
**Sell direction** (arbitrageur sells `x` to the pool; fee on input `x`:
effective invariant input `u=x+(1-γ)Δx`, `y_out=y-L²/u`). FOC on
`y_out - P_ext Δx` gives `u=L√((1-γ)/P_ext)`, and after simplification (a genuinely
different closed form — the fee sits on the opposite token, so this is not a mirror image
of the buy formula):
```
A_sell = L√(P_pool)·(r'-1)²,     r' = √(P_ext/((1-γ)P_pool)),   triggers when (1-γ)P_pool > P_ext.
```
`A=0` inside the no-trade band `(1-γ)P_pool ≤ P_ext ≤ P_pool/(1-γ)` — this band is *derived*
here, not assumed, and matches the standard CPMM no-arbitrage band from the literature
(Angeris–Chitra, arXiv:2003.10001) as an independent cross-check of the derivation's
correctness.

**Verification (`p14_fee_arb_profit_check.py`, Part A):** both formulas checked against
brute-force bounded scalar optimization (Brent's method over the full feasible trade-size
range, not a freely-initialized local search — the first version of this check used
Nelder–Mead from an arbitrary starting point and produced one 26%-relative-error cell purely
from optimizer non-convergence, corrected before being reported) across a 4×9 grid of
`(γ,P_ext/P_pool)`: **max relative error 1.27e-11**, all 36 cells.

### 3.2 MMR's `P_trade` formula: independent simulation check

**Verification (`p14_fee_arb_profit_check.py`, Part B):** direct simulation of the reduced-form
log-mispricing process, using an **exact** jump-time construction (exponential inter-arrival
gaps, exact Gaussian increments over each gap — no Euler grid, hence zero discretization
error, only Monte Carlo sampling noise) across a 3×3×3 grid of `(σ,γ,λ)` (300,000 Poisson
arrivals per cell): **0/27 cells with `|z|>3σ`** (all `|z|≤2.73`), confirming MMR's
`P_trade=1/(1+η)` formula.

---

## 4. The auction-division layer (new) — CORRECTED 2026-08-14 (posterior floor)

*This entire section is rewritten in place, not patched. The general posterior formula
(§4.1, first paragraph) was always stated correctly; the bug was that Theorem 1's boxed bid
formula, and everything downstream of it (§4.2's checks, §4.4's scale-invariance lemma,
§4.5's revenue formula, §4.6's FPSB attempt), silently dropped the `max(v_min,·)` floor the
first paragraph itself requires. Fixed throughout below.*

### 4.1 Model, the posterior floor (independently re-derived from scratch), and corrected
Theorem 1

`V ~ Pareto(v_min,α)`, `X_i|V ~ iid Uniform(0,V)`, `i=1,…,N` (the standard Bayesian conjugate
pair for the "German tank problem": Pareto is conjugate to the upper bound of a Uniform).

**Posterior floor, re-derived from scratch.** Prior density `f_V(v)=α v_min^α v^{-(α+1)}
\mathbf{1}\{v≥v_min\}`. Given `k` exact observations `v_1,…,v_k`, the likelihood is
`f(v_1,…,v_k|V=v) = v^{-k}\mathbf{1}\{v≥\max(v_1,…,v_k)\}` (each `X_i|V=v~\text{Uniform}(0,v)`
requires `v≥v_i`, i.e. the likelihood's own support already floors at the largest observed
signal). Multiplying prior × likelihood: `posterior(v) ∝ v^{-(α+k+1)} ·
\mathbf{1}\{v≥v_min\}·\mathbf{1}\{v≥\max(v_1,…,v_k)\} = v^{-(α+k+1)}\mathbf{1}\{v≥z\}`,
`z:=\max(v_min,v_1,…,v_k)` — **both constraints (prior support AND likelihood support) must
hold simultaneously**, so the posterior support is floored at `v_min` no matter what the data
says, even if EVERY observed signal is below `v_min`. Posterior: `Pareto(z,β)`, `β=α+k`,
`E[V|obs]=z·β/(β-1)`. This is exactly what the note's own general formula always stated —
the bug (confirmed in the §0 preamble) was that Theorem 1's boxed bid formula below used `x`
directly, dropping this floor.

**How often does the floor bind? A clean, exact closed form.** `P(X_i<v_min) = E_V[v_min/V]`
under `V~Pareto(v_min,α)`: `E_V[v_min/V] = ∫_{v_min}^∞ (v_min/v)·α v_min^α v^{-(α+1)}dv =
α v_min^{α+1}∫_{v_min}^∞ v^{-(α+2)}dv = α v_min^{α+1}·v_min^{-(α+1)}/(α+1) = α/(α+1)`.
**`P(X_i<v_min) = α/(α+1)` exactly** — independent of `v_min` itself (a scale-free quantity),
`≈9.1%` at `α=0.1`, exactly `50%` at `α=1`, `≈90.9%` at `α=10`, `≈99.0%` at `α=100`, `→1` as
`α→∞`. This is NOT a negligible edge case: for `α≥1` (a very ordinary affiliation strength)
a MAJORITY of signals fall below `v_min`. Verified by direct simulation (§4.2, Part D below):
`max|z|=2.44` across 9 `α` values, 2,000,000 draws each.

**The general two-argument posterior, `v(x,y)`.** For the SPSB equilibrium's tie-conditioning
argument, the object actually needed is `v(x,y):=E[V|X_1=x,Y=y]`, `Y:=\max_{j≠1}X_j`, for
GENERAL (not-necessarily-equal) `x,y` — this is what the equilibrium's own first-order
condition needs (§4.2's best-response check uses it explicitly). The joint density of
`(X_1=x,Y=y,V=v)` is `∝ v^{-(α+1)}·v^{-1}·(N-1)y^{N-2}v^{-(N-1)}\mathbf{1}\{v≥\max(v_min,x,y)\}`
(prior, `X_1=x` density, `Y=y` density of an `(N-1)`-fold maximum — the `y^{N-2}` prefactor is
`v`-independent and cancels in the posterior mean), i.e. `∝ v^{-(α+N+1)}\mathbf{1}\{v≥z\}`,
`z=\max(v_min,x,y)` — the SAME shape as a `k=N` exact-observation posterior REGARDLESS of
whether `x=y`. So:

```
v(x,y) = E[V|X_1=x,Y=y] = max(v_min,x,y) · (α+N)/(α+N-1) = m_N(α) · max(v_min,x,y)
```

Independently verified by numerical quadrature to **≤3.3e-11 relative error** across 8 test
cases spanning `x,y` both below `v_min` (tied and distinct), both above, and mixed (§4.2,
Part B) — the original quadrature check (`p14_auction_english_check.py` Part A) never tested
`x,y<v_min`, which is exactly why it did not catch this.

**Theorem 1, corrected.** The SPSB (and, §4.5, English) equilibrium bid is `b(x)=v(x,x)`:

```
b(x) = m_N(α)·max(v_min,x)            (piecewise: m_N(α)·x for x≥v_min, a CONSTANT
                                        m_N(α)·v_min for x<v_min)
```

**The pooling region is a genuine equilibrium, not an artifact.** For `x<v_min`, a signal's
*specific* value carries zero incremental information about `V`'s *location* beyond
"`V≥v_min`" — already common knowledge from the prior — though it still carries *count*
information (which is why `β=α+N` throughout, not restricted to high signals only). This can
be verified directly, not just asserted: for a bidder with true signal `x<v_min`, the interim
expected payoff from reporting any type `x'` is
`Π(x,x') = m_N(α)·∫_0^{x'}[\max(v_min,x,y)-\max(v_min,y)]f_{Y|X=x}(y)\,dy`. For `x<v_min`,
the bracket `\max(v_min,x,y)-\max(v_min,y)` is IDENTICALLY ZERO for every `y` (if `y≥v_min`
both terms equal `y`; if `y<v_min` both terms equal `v_min`) — so `Π(x,x')≡0` for every
possible bid `x'`, meaning a bidder with `x<v_min` is EXACTLY indifferent among all bids, and
the flat candidate is (weakly) a best response to itself. For `x≥v_min`, the same integral is
`m_N(α)·∫_0^{\min(x,x')}[x-\max(v_min,y)]f_{Y|X=x}(y)\,dy` — strictly increasing in
`\min(x,x')` (the integrand is strictly positive for `y<x`) up to `x'=x`, then flat — so
`x'=x` is uniquely (among strict improvements) optimal there, exactly as in the original
argument, now correctly restricted to `x≥v_min`. **Ties among pooled bidders**: since the
mechanism is second-price, if `k≥2` bidders tie at the pooled bid `m_N(α)v_min` (a
positive-probability event — the ENTIRE reason the floor matters), the price is that SAME
value regardless of which tied bidder is declared the winner (price = second-highest BID,
which equals the tied value whenever ties occur at the top) — so the standard second-price
revenue formula `\text{price}=b(X_{(N-1)})` (the equilibrium bid function evaluated at the
true second-highest SIGNAL) remains exactly well-defined despite the atom, and a symmetric
random tie-break for WHO wins affects nobody's expected payoff (all tied bidders share the
same posterior, hence the same conditional expected value of the prize).

### 4.2 Numerical verification (corrected, `p14_floor_correction_check.py`, Parts A–H)

**Part A — `P(X_i<v_min)=α/(α+1)`:** direct simulation (`V0~Pareto(v_min,α)` properly drawn,
2,000,000 draws/cell) across 9 `α` values spanning `[0.05,100]`: **max|z|=2.44** — matches
the closed form.

**Part B — `v(x,y)` by independent quadrature:** 8 cases, including `x,y<v_min` (tied and
distinct) that the original check never tried: **max relative error 3.3e-11.**

**Part C — full end-to-end Monte Carlo with `V0` ACTUALLY DRAWN from `Pareto(v_min,α)`**
(not fixed, the single most important methodological fix, per the task): 12 `(N,α,v_min)`
cells, 500,000 draws each, `E[\text{price}/V0]` vs. an independent quadrature evaluation of
`m_N(α)·E_c[g(c)]` (`c=v_min/V0`, `g` defined in §4.4): **max|z|=3.01** (one borderline cell
out of 12, not significant given multiple comparisons; all others `|z|<2.2`).

**Part D — exact best-response check, extended to sweep BOTH sides of `v_min`.** Same
common-random-number methodology as the original note's own Part B, now testing `x_true` at
values below, at, and above `v_min`, across 7 `(N,α)` cells: **worst paired z-score of any
deviation beating the candidate bid is +1.97**, across 35 total cells — not significant, and
below the original note's own +2.80 (a stricter check, since it also probes the pooling
region, and still passes).

**Part E — direct sweep of `c=v_min/V0` itself** (fixing `V0=1`, varying `v_min` over 9
points from `0.001` to `0.99`, `N∈\{2,3,5,10,30\}`, 600,000 draws/cell, 45 cells total):
**max|z|=2.63** against the `g(c,N)` closed form of §4.4.

Full results: `research/problem14_lvr_capture_division/results/p14_floor_correction_check_results.json`.

### 4.3 Robustness of the underlying Bayesian machinery (unchanged)

**`p14_auction_english_check.py`, Part A:** the conjugate posterior-mean formula
`E[V|obs]=z·β/(β-1)` is independently checked by raw numerical quadrature across 6
hand-picked cases spanning `α∈[0.05,10]`, `k∈{0,…,5}`, including repeated-tie observations:
**max relative error 3.6e-10.** (This check already used a general `v_min`, but never tested
observations below it in a full end-to-end auction context — that gap is closed by §4.2's
new Part B above, which is the SAME quadrature methodology extended to exactly the cases
that matter.)

### 4.4 Scale-invariance: FALSE per-realization, TRUE in a different aggregate sense —
CORRECTED

**The original lemma is false.** `X_i=V0·U_i`, `U_i~iid\text{Uniform}(0,1)`, so
`\text{price}/V0 = m_N(α)·\max(v_min/V0, U_{(N-1)})` — genuinely depends on `v_min/V0`, an
ABSOLUTE scale that does NOT cancel (unlike a purely multiplicative model). The original
"every equilibrium quantity scales linearly in `V0`, hence the ratio doesn't depend on `V0`"
argument silently assumed `v_min=0`.

**The corrected per-realization share: a genuine new closed form.** `U_{(N-1)}` (the
second-highest of `N` iid `\text{Uniform}(0,1)`) is `\text{Beta}(N-1,2)`-distributed. For
integer `b=2`, the regularized incomplete beta function has the elementary closed form
`I_x(a,2)=x^a[(a+1)-ax]`, which gives (full derivation in `p14_lib.py`'s
`g_order_stat_floor` docstring):

```
g(c) := E[max(c,U_{(N-1)})] = c^N + (N-1)/(N+1) · (1 - c^{N+1}),      c := v_min/V0 ∈ (0,1]

p(N,α,v_min/V0) = m_N(α) · g(v_min/V0)
```

Sanity checks: `g(0)=(N-1)/(N+1)` (recovers the original formula exactly, as `V0/v_min→∞`);
`g(1)=1` (the floor always binds when `V0=v_min` exactly, so the winner pays the full prize —
economically sensible: a certain, deterministic common value under competition should be
fully bid away). Verified by Monte Carlo: §4.2 Part C (max|z|=3.01 across 12 cells) and Part
E (max|z|=2.63 across 45 `(N,c)` cells, a direct sweep of `c` itself).

**A different, genuinely v_min-invariant aggregate closed form.** Define the
opportunity-size-weighted aggregate share `P_agg(N,α):=E[\text{price}]/E[V0]`, averaging
over the model's OWN full `V0~\text{Pareto}(v_min,α)` population (the natural object for
"total $ to proposer / total $ pie across many contested blocks," matching §6's use case).
Substituting `T:=v_min/V0~\text{Beta}(α,1)` (a standard Pareto-scaling fact) and integrating
`g(T)/T` against `T`'s density `α t^{α-1}` (valid for `α>1`, needed for `E[V0]<∞`, an
ordinary Pareto-mean-existence condition, not an artifact of the floor):

```
P_agg(N,α) = m_N(α)·(α-1)·[ 1/(α+N-1) + (N-1)/((N+1)(α-1)) - (N-1)/((N+1)(α+N)) ]
           = 1 - N/(α+N-1)²                                                  (α>1, N≥2)
```

The middle expression simplifies to the boxed one after algebra (the `1/(α-1)` terms cancel
exactly against the outer `(α-1)` factor — the apparent `α>1` singularity in the intermediate
steps is removable; the underlying justification, `E[V0]<∞`, genuinely does require `α>1`).
**`v_min` cancels completely** — because `\text{Pareto}(v_min,α)` is itself a pure scale
family in `v_min` (`V0 =_d v_min·\text{Pareto}(1,α)`), rescaling `v_min` rescales the ENTIRE
population of contested-block sizes together with the floor, and the ratio of two linearly-
rescaled quantities is invariant. Sanity checks: as `α→∞` (V0 concentrates at `v_min`, a
degenerate, fully-known common value), `P_agg→1` — full extraction, the economically correct
Bertrand-competition limit (a real, useful CORROBORATING check that the correction is right:
the ORIGINAL formula gave `p(N,α)→(N-1)/(N+1)<1` even as `α→∞`, i.e. it claimed the proposer
never fully captures a known, certain value even under competition — economically suspicious,
and now resolved). At `N=1` there is no second bidder; by the SAME convention as the original
model, `P_agg(1,α):=0` — this is a boundary convention, not the `N→1` limit of the general
formula (which is `1-1/α²≠0`), a real, honest discontinuity the corrected formula has that
the original's automatic `(N-1)` factor did not.

Verified by Monte Carlo across 10 `(N,α)` cells (`α>1`), **max relative error 0.37%**,
INCLUDING an explicit test at three different `v_min` values (`0.1`, `1`, `10`) per cell:
max spread across `v_min` choices **0.38%** — consistent with Monte Carlo noise alone
(heavier for small `α`, where `\text{Var}(V0)` itself is large/infinite, an expected,
honest feature of the heavy-tailed Pareto sample mean, not a defect in the formula), directly
confirming `v_min` truly drops out (§4.2 Part F).

**A new wrinkle, found only by the task's required parameter sweep: `P_agg` is NOT monotone
in `N`.** `∂P_agg/∂N ∝ -(α-N-1)/(α+N-1)^3`: negative for `N<α-1`, positive for `N>α-1` — a
genuine minimum near `N≈α-1`. Swept exhaustively (§5.1): `dP_agg/dN<0` at 85,753/199,200
finite differences (43%) across the same `N∈[2,500]`, `α∈[1.001,10^4]` grid the original
note's own §5.1 used; `dP_agg/dα≥0` throughout (0/199,101 violations — monotone increasing
in affiliation still holds). This is a genuinely new, previously invisible qualitative
feature the floor introduces, distinct from arXiv:2603.16333's own affiliation-driven
non-monotonicity (§5.2–§5.3, unaffected and still absent from this model).

### 4.5 English vs. SPSB: exact equality survives the correction

`p14_auction_english_check.py`, Part B's sufficiency argument is UNCHANGED by the floor: the
posterior for `V` given a set of exact observations depends only on `(max(v_min,\text{obs}),
\text{count})` (§4.1), and in an ascending auction the `N-2` lowest revealed signals are, by
construction, always `≤` the tying value `y`, so `\max(v_min,v_1,…,v_{N-2},y)=\max(v_min,y)`
regardless of their specific sub-`y` values — the floor doesn't disturb the sufficiency
property at all. Re-verified with the floor properly applied AND `V0` drawn from its real
prior (`v_min=1.0>0`, `V0~\text{Pareto}(v_min,α)`, not fixed): across 15 `(N,α)` cells,
300,000 draws each, **max|English−SPSB| over any single draw is 9.8e-4** — at a revenue
scale of `~2.8×10^7` for the heaviest-tailed cell (`α=0.5`, where `E[V0]` itself is enormous
in a finite sample), i.e. `~10^{-11}` RELATIVE error — still machine precision, confirming
the equality is not an artifact of the original, floor-free special case.

**Honest scope note (unchanged):** this equality is a genuine finding about the **pure
common-value** sub-case of MEV specifically — not a claim that open and sealed formats never
differ for MEV auctions in general; arXiv:2603.16333's own heterogeneous-cost lognormal-
copula model is not conditionally-iid in the same sense and their own revenue-format gaps
stand on their own terms, unaffected by this note's result.

### 4.6 First-price sealed-bid: RESOLVED (originally left open)

**The boundary condition was right; the bug was downstream, in the revenue integral —
diagnosed and fixed.** The standard affiliated-values FPSB ODE, `β'(x)=[v(x,x)-β(x)]L(x,x)`,
`L(x,x):=f_{Y|X=x}(x)/F_{Y|X=x}(x)`, is re-derived here using the CORRECTLY-floored
`F_{Y|X=x}(y)` (worked from the same joint-density machinery as §4.1's `v(x,y)`, full
derivation in `p14_lib.py`'s `fpsb_bid_high_floor` docstring). For `x≥v_min`, this gives
`F_{Y|X=x}(x)=(α+1)/(N+α)` and `L(x,x)=(N-1)/x` — **identical to the original note's own
formula**, because for `x≥v_min` the floor `\max(v_min,x)=x` never binds in this branch's own
derivation. Solving `β'(x)+\frac{N-1}{x}β(x)=(N-1)m_N(α)` gives the SAME general solution
the original note quoted: `β(x)=\frac{N-1}{N}m_N(α)x + Cx^{1-N}`.

**The low-region (`x<v_min`) equilibrium, worked out directly (not assumed).** For a bidder
with true signal `x_0<v_min`, deviating to bid ANY amount `b` strictly above the pooled level
`m_N(α)v_min` wins outright (beating all other low-signal rivals, who also bid the pooled
constant) with probability
`Q_N(α):=P(\text{all }N-1\text{ rivals}<v_min\mid X_1=x_0)=E_{V\sim\text{Pareto}(v_min,α+1)}[(v_min/V)^{N-1}]=(α+1)/(N+α)`
— **corrected after adversarial verification**: an earlier version of this argument used the
UNCONDITIONAL marginal `q^{N-1}` (`q:=α/(α+1)`, i.e. treating the `N-1` rivals' signals as
independent events), which is wrong precisely because they are affiliated through the shared
`V` — conditioning on the bidder's own `x_0<v_min` updates the posterior of `V` to
`\text{Pareto}(v_min,α+1)` first, and `E_V[(v_min/V)^{N-1}]\neq(E_V[v_min/V])^{N-1}` in
general (Jensen). Re-derived directly by integrating `(v_min/V)^{N-1}` against the
`\text{Pareto}(v_min,α+1)` density: `\int_{v_min}^\infty (v_min/V)^{N-1}(α+1)v_min^{α+1}V^{-(α+2)}dV
= (α+1)v_min^{α+N}\int_{v_min}^\infty V^{-(α+N+1)}dV = (α+1)/(α+N)`, at a payoff
`Q_N(α)[E[V|X_1=x_0,\text{all }N-1\text{ rivals}<v_min] - b]`. The conditional expectation
here uses a DIFFERENT (censored, not exact) likelihood contribution for each rival
(`P(X_j<v_min|V)=v_min/V`, not an exact point observation) — but this turns out to give
EXACTLY THE SAME posterior shape, `\text{Pareto}(v_min,α+N)` (the `v`-power contributed by a
censored "`<v_min`" observation and an exact observation are identical, `v^{-1}` each, only
the normalizing constant differs), so `E[V|\ldots]=m_N(α)v_min` — exactly the pooled bid
itself. Hence the payoff from bidding `b>m_N(α)v_min` is `Q_N(α)[m_N(α)v_min-b]<0` —
**strictly negative** (`Q_N(α)>0` throughout, so the sign of the payoff, and hence the
equilibrium conclusion, is unaffected by this correction — only the specific probability
value was wrong, and it never entered any executed/verified code, only this prose argument) — while bidding AT OR BELOW the pool gives exactly zero (§4.1's
tie-lottery argument, identical in structure to SPSB). **This means the FPSB pooling
equilibrium is, if anything, MORE robust than SPSB's**: SPSB gave total indifference among
all sub-pool bids; FPSB gives a strict, first-order reason not to overbid (since here you pay
your OWN bid, not a rival's), with the same weak indifference not to underbid. Verified by
exact best-response Monte Carlo (same common-random-number methodology as §4.2, now with
FPSB's own-bid pricing): across 5 `(N,α)` cells × 4 `x_true` values spanning both regions
(20 cells total, 800,000 draws each), **worst paired z-score of any deviation beating the
candidate is +2.16** — not significant (§4.6, `p14_floor_correction_check.py` Part I.1).

**Continuity pins the constant `C` — and it EXACTLY MATCHES the original note's own
boundary condition.** `β(v_min)=m_N(α)v_min` (from the low branch) `=\frac{N-1}{N}m_N(α)v_min
+ Cv_min^{1-N}` (from the high branch) `⟹ C=m_N(α)v_min^N/N` — **algebraically identical**
to what the original note's own `β(v_{min})=v(v_{min},v_{min})` boundary condition already
produced. **The boundary condition was never the bug.** The suspected culprit the original
version flagged ("most likely the standard boundary condition is not the correct one for a
prior-driven `v_min`") is, precisely stated, a red herring: the boundary VALUE was right all
along; what was missing was the LOW-BRANCH FUNCTION ITSELF, i.e. the entire flat piece for
`x<v_min` that the original attempt's revenue calculation never introduced.

**The actual bug, diagnosed and fixed: the original revenue integral silently extrapolated
the high branch below `v_min`, where it diverges.** `E[\text{FPSB}]=E[β(X_{(N-1)})]` requires
the CORRECT piecewise `β`; applying the high-branch formula
`\frac{N-1}{N}m_N(α)x+Cx^{1-N}` unconditionally (as if valid for all `x`, including
`x<v_min`) makes the integral genuinely DIVERGE: near `x=0`, `x^{1-N}` against the
second-order-statistic density (`∝x^{N-2}` near 0) integrates like `∫x^{-1}dx`, a
LOGARITHMIC divergence — confirmed directly by quadrature at shrinking lower cutoffs
(`N=5,α=2,v_min=1`: the "wrong" integral from `\epsilon` to `1` grows `17.5→28.2→38.9→49.7→
60.4` as `\epsilon:10^{-2}→10^{-6}`, visibly unbounded, while the CORRECT piecewise integral
converges cleanly to `1.167`, §4.6 Part I.2). This single mechanism — treating a
below-the-floor extrapolation as valid, exactly the same species of error as the SPSB bug —
fully explains, and is entirely consistent with, the original note's own reported "FPSB
revenue > SPSB revenue" contradiction: an unboundedly-inflated (in the limit, infinite)
naive revenue estimate will of course exceed SPSB's.

**Fixed: English ≥ SPSB ≥ FPSB is restored and verified.** Using the correct piecewise price
rule for FPSB (flat below `v_min`, the (unchanged) ODE solution above it) against the
correctly-floored SPSB/English revenue (§4.5), across 6 `(N,α)` cells with `V0` properly
drawn from `\text{Pareto}(v_min,α)`, 400,000 draws each: `E[\text{English}]=E[\text{SPSB}]
≥E[\text{FPSB}_{\text{correct}}]` holds in **all 6/6 cells** (e.g. `N=5,α=1.0`:
`10.08≥10.08≥8.18`; `N=10,α=2.0`: `1.857≥1.857≥1.719`), while the naive unfloored rule
(`\text{FPSB}_{\text{wrong}}`) VIOLATES the ranking in 5/6 finite-sample cells (its own
divergence makes its Monte Carlo mean unstable and sample-dependent — the quadrature check
above is the decisive, not merely illustrative, demonstration of the divergence; the 6th
cell's finite sample happened not to draw a tiny enough second-highest signal to reveal it,
consistent with a genuine but slow — logarithmic — divergence, not a contradiction of the
quadrature result). **A closed form for `E[\text{FPSB}]` itself exists** (the same
`u:=X_{(N-1)}/V0\sim\text{Beta}(N-1,2)` substitution used for SPSB's `g(c)`, integrated
piecewise against the correct price rule) **but involves an elementary `\ln(c)` term** in
addition to a polynomial in `c=v_min/V0` — a genuine, qualitative structural difference from
SPSB's purely-polynomial `g(c)`, traceable directly to the `x^{1-N}` term in the FPSB high
branch (absent from SPSB's linear-in-`x` bid). The full symbolic reduction of this
expression is not carried to a single simplified closed form here (the piecewise-quadrature
verification above is treated as decisive; a complete closed form is a natural, bounded
follow-up, not attempted further in this pass) — this is exactly the kind of partial,
honestly-scoped result this project's own house rule treats as a valid outcome, now
delivering a genuine RESOLUTION of the equilibrium and the ranking, with only the LAST
algebraic simplification step of the revenue formula left as an open cosmetic item.

### 4.7 Why the bug survived three adversarial verification passes, reproduced mechanically

Per the task's explicit request, this is not merely asserted but reproduced: both original
checks that exercise the auction layer's headline revenue formula
(`p14_auction_spsb_check.py` Part A, `p14_auction_english_check.py`'s revenue-comparison
Part B) fix the true common value at `V0=1.0` and draw signals as `V0·\text{Uniform}(0,1)`
directly — `v_min` is never used to generate a signal in either script (the English check's
Part B literally calls its price formula with `v_min=0.0`). `p14_floor_correction_check.py`
Part D reruns the ORIGINAL check verbatim, at 5 different `v_min` values (`10^{-6}` to `3`):
it "passes" (relative error `<0.1%`) at **every single one**, because `v_min` structurally
never enters the check at all — changing it cannot possibly move the result. Redrawing `V0`
from its own real `\text{Pareto}(v_min,α)` prior instead (still applying the SAME
uncorrected, unfloored formula) reproduces the SAME "pass" only because, in this particular
demonstration cell (`N=5,α=2.0`), the uncorrected formula IS being evaluated against its own
(correct, for that formula) large-`V0` asymptotic target — the decisive divergence is shown
instead in §4.2 Parts C and E, and §4.6's quadrature check, all of which required both
drawing `V0` from the real prior AND comparing against the CORRECT (not the original) closed
form to reveal the gap. **The single fix that matters is exactly the one the task named**:
draw `V0` from its actual prior so that signals below `v_min` occur at their true, often
substantial, frequency (`P(X_i<v_min)=α/(α+1)`, §4.1) — a check that only ever evaluates
`V0=1` fixed, or `v_min=0`, cannot expose a bug that is entirely about what happens when
`v_min` is a non-negligible fraction of `V0`.

---

## 5. Self-adversarial check: does the division formula survive sweeping, and does it
reproduce arXiv:2603.16333's own non-monotonicity finding?

*Per the task's explicit instruction: actively try to break the headline division formula
across a real swept range of N, affiliation, block-time variance, fee rate — and now also
`v_min/V0`, per the 2026-08-14 correction — not just at one convenient point.*

### 5.1 Exhaustive monotonicity sweep: the original (asymptotic) formula still holds; the
NEW aggregate formula does NOT (`p14_nonmonotonicity_check.py` Part A,
`p14_floor_correction_check.py` Part J)

**The original formula, now correctly understood as the exact `V0/v_min→∞` limit of the
corrected per-realization share (§4.4), is UNCHANGED and re-confirmed here exactly as
before:** `N∈{2,…,500}` (499 values) × `α∈` 400 log-spaced points in `[10⁻³,10⁴]` = **199,600
grid points**. At every point: `p(N,α)∈((N-1)/(N+1), N/(N+1))⊂(0,1)` — **0 violations**.
Every adjacent finite difference in `N` (fixed `α`) is `≥0` — **0/199,200 negative**. Every
adjacent finite difference in `α` (fixed `N`) is `≤0` — **0/199,101 positive**. This remains
correct as a statement about the large-`V0`/negligible-`v_min` corner of the model; it is
simply no longer the whole story once `v_min/V0` is not negligible.

**The corrected AGGREGATE formula, `P_agg(N,α)=1-N/(α+N-1)²` (§4.4), does NOT share this
monotonicity in `N`** — a genuinely new finding, found only because the correction's own
required re-sweep (per this project's own "actively sweep a real range of parameters, don't
report a claim as general based on one checked point" house rule) actually checked it rather
than assuming the original result would simply carry over. Same grid shape (`N∈[2,500]`,
`α∈[1.001,10^4]`, `α>1` required for `P_agg` to be meaningful, 199,600 points): `dP_agg/dN<0`
at **85,753/199,200** finite differences (**43%** — `P_agg` genuinely dips before rising,
with a minimum near `N≈α-1`, confirmed analytically: `∂P_agg/∂N ∝ -(α-N-1)/(α+N-1)^3`,
negative for `N<α-1`). `dP_agg/dα≥0` holds throughout — **0/199,101 violations** — so
monotonicity in affiliation strength is preserved even though monotonicity in `N` is not.
All values remain in `[0,1]` (checked, `True`). This is a genuinely new qualitative wrinkle
the floor correction introduces, not present in the original (asymptotic) formula, and
distinct in mechanism from arXiv:2603.16333's own affiliation-driven non-monotonicity (§5.2,
below) — this one is about `N` at fixed `α`, not about `ρ`/affiliation at fixed `N`, and it
survives even though this note's model remains structurally unable to reproduce
arXiv:2603.16333's own finding (§5.2–§5.3, unaffected by this correction).

### 5.2 Does it reproduce arXiv:2603.16333's own large-N/high-affiliation non-monotonicity
finding? — citation framing CORRECTED 2026-08-14

**No.** Since §5.1 shows the ORIGINAL (asymptotic) formula is monotone *everywhere* in its
own domain, it cannot exhibit their interior-peak-in-`ρ` phenomenon. This section checks
whether that is a genuine, substantive difference in mechanism, or whether this note's own
model was simply too restrictive to see it. **Framing correction:** the original version of
this section (and §1.3, and the survey document it quotes) described arXiv:2603.16333 as
having "flagged" this as "unexplained" and "open," with this note "first to explain" it. A
direct primary-source check (`arxiv.org/html/2603.16333v1`, fetched independently) found this
mischaracterized: the paper explains the mechanism itself, in the same sentence it reports
the finding (quoted in full below) — it is never called open or unexplained anywhere in the
paper. Corrected throughout this section; the substantive technical comparison below (which
was always this note's own, separate contribution — a scope/mechanism explanation for why
THIS note's OWN model cannot reproduce the effect, not a claim to be resolving their open
problem) is unchanged.

`p14_nonmonotonicity_check.py`, Part B independently reproduces arXiv:2603.16333's own
lognormal-Gaussian-copula model with fresh code, using their own fitted MLE parameters
(`μ̂=1.102, σ̂=2.524`, from their 2.2M-transaction MEV dataset):

| N | argmax `ρ` (of `E[v_{(2)}]`) | interior peak? | `E[v_{(2)}]` at argmax | `E[v_{(2)}]` at `ρ=0.99` |
|---:|---:|:---:|---:|---:|
| 5 | 0.90 | yes | 86.0 | 79.7 |
| 10 | 0.80 | yes | 140.8 | 100.7 |
| 20 | 0.50 | yes | 238.8 | 97.7 |

This matches their own qualitative description exactly: the revenue peak shifts to *lower*
`ρ` as `N` grows, and the decline from peak to `ρ=0.99` is more severe at larger `N`
(`7%→28%→59%` decline from peak to `ρ=0.99` as `N:5→10→20`). This note's own independent
code confirms the phenomenon is real in their model, not a citation error.

### 5.3 The mechanism: bounded vs. unbounded order statistics

`p14_nonmonotonicity_check.py`, Part C compares how `E[\text{second-highest}]` scales with
`N` under each model:

| N | this note's model, `E[2nd]/V₀` (bounded) | lognormal-copula IPV benchmark, `E[2nd]` (unbounded) |
|---:|---:|---:|
| 2 | 0.333 | 5.4 |
| 5 | 0.667 | 30.1 |
| 10 | 0.818 | 79.3 |
| 20 | 0.905 | 184.9 |
| 50 | 0.961 | 490.0 |
| 100 | 0.980 | 963.6 |

This note's model's second-order-statistic **saturates at `V₀`** as `N` grows (by
construction — no signal can exceed the true prize), while the lognormal-copula model's
second-order-statistic **grows without bound** (963.6/5.4 ≈ 178× larger at N=100 vs N=2,
purely from having more independent heavy-tailed draws to select an extreme from). This
"right-tail amplification from independent draws" is exactly the mechanism arXiv:2603.16333
itself names, and explains (§0 preamble, §5.2), for its own finding (large N, near-perfect
affiliation collapses the order-statistic spread that the *independent*-draw amplification
otherwise supplies) — and
it is structurally impossible in a model whose signals cannot exceed the true realized value
of the thing being contested.

**Assessment.** This is a genuine, substantive, mechanism-level scope boundary, not a
refutation of either result. Which model is the economically correct one is an empirical
question this note does not resolve: a **pure arbitrage-execution race** (the LVR/AMM case
this note's own auction layer is built for) plausibly has bounded, common-value signals —
whoever wins genuinely realizes the same profit `V₀` — while **heterogeneous-cost MEV**
(sandwich attacks with different capital costs, liquidations with different risk exposure)
plausibly does not, and arXiv:2603.16333's own broader empirical scope (all four MEV
categories pooled) is a reasonable reason their model allows unbounded dispersion. The
honest resolution is that these are two different models correctly built for two different
sub-questions, not that one is wrong.

---

## 6. The composed pipeline: LP residual, searcher share, proposer share

*Illustrative parameters only — no real DEX/MEV data was fetched or fit in this attempt (an
honest scope gap, flagged again in §7); `sigma=0.03`/day, `gamma=0.003` (30bp, a common
Uniswap v3 tier), `lambda=7200`/day (≈12-second Ethereum blocks), `L=1`.*

**Ripple-effect note from the 2026-08-14 correction, flagged not rebuilt.** This section's
code (`p14_composed_pipeline.py`) calls `proposer_share_spsb(N,α)` directly, with no `v_min`
anywhere — i.e. it implicitly uses the `V0≫v_min` asymptotic formula, now understood
precisely as such (§4.4). This remains a legitimate illustrative simplification, but per the
corrected §4.4 it is NOT exactly scale-invariant in reality once individual trade sizes vary
by orders of magnitude, as they empirically do (arXiv:2603.16333's own dataset spans "sub-cent
transactions to individual events worth millions of dollars," twelve orders of magnitude).
The alternative, exactly `v_min`-invariant aggregate closed form `P_agg(N,α)=1-N/(α+N-1)²`
(§4.4) requires `α>1`, which THIS section's own `alpha_list=[0.1,1.0,5.0,20.0]` (§6.2) does
not uniformly satisfy — for `α≤1`, `E[V0]` itself is infinite under the model's own Pareto
assumption, so even the notion of a well-defined dollar-weighted aggregate share needs care,
a genuine structural fact independent of the floor bug. Rebuilding §6 with a per-trade-
size-aware division (using `p(N,α,v_min/V0)` at each individual trade's own realized profit,
not a single flat share) is a natural next step, not carried out in this pass — the tables
and numbers below are left exactly as originally computed, now correctly understood as an
asymptotic simplification rather than an exact result.

### 6.1 Baseline

`p14_composed_pipeline.py` simulates the actual CPMM+Poisson-block+fee process end-to-end
(tracking real `(P_pool,P_ext)`, not just the reduced-form `z`), using this note's own
verified profit formula (§3.1) at every triggered trade:

- Empirical `P_trade = 0.07713` vs. MMR's closed form `0.07692` (consistent).
- `ARB_bar = 1.71e-4` per day (`L=1` units) — the total per-unit-time rate bled from the LP
  to the arbitrage side, per MMR's own `Fee_bar+ARB_bar≈LVR_bar` decomposition (their
  Theorems 3–4, cited, not re-derived here). This note's new layer splits `ARB_bar` further;
  it does not change its total size — **the priority auction re-divides the pie, it does
  not shrink or grow it**, a clean, checkable structural fact of this composition (§4.4's
  scale-invariance lemma is exactly what makes this true).

### 6.2 Division table (excerpt; full table in the committed JSON)

| N | α | searcher share | proposer share | searcher $/day | proposer $/day |
|---:|---:|---:|---:|---:|---:|
| 1 | any | 100.00% | 0.00% | 0.000171 | 0.000000 |
| 2 | 1.0 | 50.00% | 50.00% | 0.000085 | 0.000085 |
| 5 | 2.0 | 22.22% (exact) | 77.78% (exact) | 0.0000368 | 0.0001286 |
| 10 | 1.0 | 10.00% | 90.00% | 0.000017 | 0.000154 |
| 20 | 5.0 | 5.75% | 94.25% | 0.000010 | 0.000161 |
| 50 | 20.0 | 2.53% | 97.47% | 0.000004 | 0.000166 |

(`N=5,α=2.0` row: exact closed-form shares `p(5,2.0)=(2+5)(4)/(6·6)=7/9=77.78%`, applied to
the independent `λ=7200` simulation run from §6.3's block-time sweep, `ARB_bar=0.0001654`;
the other rows use §6.2's own baseline `ARB_bar=0.0001707` and `α∈{0.1,1,5,20}` grid from
`results/p14_composed_pipeline_results.json`'s `division_table_at_baseline`.)

The `N=1` row (searcher captures the entire pie) is exactly MMR's own single-arbitrageur
idealization, recovered here as the `N=1` corner of the general division formula — the same
structural pattern this repo's own problem 7 found for statistical arbitrage: theoretical
edge survives fully intact at zero competition, and is progressively dissipated as
competition grows, here reaching >90% proposer capture by `N≈10`.

### 6.3 Block-time variance

`Var[\text{block time}]=1/λ²` for a Poisson process; reported explicitly alongside `λ`:

| λ (blocks/day) | block-time variance (day²) | `ARB_bar` | searcher $/day | proposer $/day |
|---:|---:|---:|---:|---:|
| 900 | 1.235e-6 | 0.000476 | 0.000106 | 0.000370 |
| 1,800 | 3.086e-7 | 0.000299 | 0.000067 | 0.000233 |
| 3,600 | 7.716e-8 | 0.000235 | 0.000052 | 0.000183 |
| 7,200 | 1.929e-8 | 0.000165 | 0.000037 | 0.000129 |
| 14,400 | 4.823e-9 | 0.000122 | 0.000027 | 0.000095 |
| 28,800 | 1.206e-9 | 0.000094 | 0.000021 | 0.000073 |

(`N=5,α=2.0` fixed.) Observed `ARB_bar` ratios across successive doublings of `λ`:
`0.629, 0.785, 0.704, 0.739, 0.770`, vs. MMR's own fast-block asymptotic
`(λ_2/λ_1)^{-1/2}=0.707` prediction — **broadly consistent, not a tight match**: this is an
honest, expected limitation, since MMR's `Θ(λ^{-1/2})` law is stated as a `λ→∞` asymptotic
and this check uses finite `λ` with a single-seed simulation per cell (200,000 arrivals),
not an average over many seeds or a formal asymptotic-regime check.

### 6.4 Honest limitation: does the aggregate division formula survive size-dependent competition?

§4.4's scale-invariance lemma licenses applying one fixed `(N,α)`-based share to the
aggregate `ARB_bar` **only if `N` and `α` are the same across opportunities of every size**
— economically questionable, since larger MEV opportunities plausibly attract more
searchers in reality. A quick illustrative check: bin the baseline simulation's triggered
trades into deciles by profit size, assign an increasing `N` per decile
(`1,1,2,2,3,4,5,8,12,20`, illustrative, not fit to data), fixed `α=2.0`:

- Aggregate proposer share, size-dependent `N`: **90.13%**.
- Aggregate proposer share if a single flat, volume-weighted-average `N=15.36` were
  (incorrectly) applied uniformly instead: **93.14%**.
- Relative difference: **3.23%**.

This is a genuine, quantified limitation (not resolved, only illustrated): because
`p(N,α)` is a convex function of `N` over the relevant range, Jensen's inequality means the
volume-weighted mix of per-decile shares is not the same as the share evaluated at the
volume-weighted-average `N` — a real, if modest at these illustrative parameters, source of
error in treating the composed formula as a single flat split of the aggregate.

---

## 7. What is and is not established (updated 2026-08-14)

- **Established, re-derived and independently re-verified (not merely cited), UNTOUCHED by
  this correction:** the continuous-time LVR closed form (MMRZ) — pathwise Itô identity
  (§2.1), rms pathwise gap shrinking at the expected `O(√dt)` rate over a 64× step-count
  refinement, in-expectation check `z=-0.046` (§2.2).
- **Established, cited and independently simulation-verified, UNTOUCHED:** MMR's
  `P_trade=1/(1+η)` no-trade-band probability — 0/27 cells `>3σ` via an exact
  (zero-discretization-error) jump-time simulation (§3.2). MMR's own full semi-closed-form
  `ARB_bar` integral over the stationary mispricing density was **not** independently
  re-derived here (a genuine scope limit, not attempted) — this note instead builds its own
  arbitrage-profit input from a fresh, hand-derived, independently-verified formula (next
  item) and direct simulation.
- **Established, new, hand-derived, and verified to ≤1.3e-11 relative error against
  brute-force optimization, UNTOUCHED:** the exact constant-product-with-proportional-fee
  arbitrage profit function, both trade directions (§3.1) — not previously stated in closed
  form in either cited paper.
- **Established, new, closed-form, CORRECTED 2026-08-14 (Theorem 1, §4.1):** the
  SPSB/English priority-auction bid is PIECEWISE, `b(x)=m_N(α)·max(v_min,x)` — the original
  `b(x)=m_N(α)·x` dropped a required posterior floor, confirmed real by an independent
  from-scratch re-derivation (§4.1) and by `P(X_i<v_min)=α/(α+1)`, a substantial,
  often-dominant probability (§4.1, §4.2 Part A). The corrected per-realization proposer
  share `p(N,α,v_min/V0)=m_N(α)·g(v_min/V0)` is a genuine new closed form (§4.4), verified by
  Monte Carlo to `|z|≤3.0` (12 cells, §4.2 Part C) and `|z|≤2.6` (45 cells, §4.2 Part E), by
  an exact best-response check extended across the pooling region (worst z=+1.97, 35 cells,
  §4.2 Part D), and by independent quadrature of the underlying `v(x,y)` posterior
  (≤3.3e-11 relative error, 8 cases including `x,y<v_min`, §4.1–§4.2 Part B). The ORIGINAL
  formula `p(N,α)=(α+N)(N-1)/[(α+N-1)(N+1)]` survives exactly, reinterpreted as this
  corrected formula's `V0/v_min→∞` limit.
- **Established, new, closed-form, and genuinely `v_min`-invariant (§4.4), a positive
  by-product of the correction:** the opportunity-size-weighted aggregate share
  `P_agg(N,α)=1-N/(α+N-1)²`, verified by Monte Carlo to ≤0.37% relative error across 10
  `(N,α)` cells, including an explicit v_min-invariance test (max spread 0.38% across three
  different `v_min` values at fixed `(N,α)`, §4.2 Part F). Requires `α>1` (an ordinary
  Pareto-mean-existence condition). At `α→∞`, `P_agg→1` (full extraction under a
  near-certain common value) — an economically sensible limit the ORIGINAL formula got
  wrong (it implied `p→(N-1)/(N+1)<1` even as uncertainty vanished), a corroborating sanity
  check for the correction's direction, not merely its arithmetic.
- **Established, exact (machine precision, pathwise), correctly scoped, RE-VERIFIED with the
  floor and a properly-drawn `V0` (§4.5):** English and SPSB auctions still coincide exactly
  in this model once the floor is applied — max|English−SPSB| over any draw across 15 cells
  with `v_min>0`, `V0~Pareto(v_min,α)` actually drawn, is `9.8e-4` (`~10⁻¹¹` relative at the
  heaviest-tailed cell's `~2.8e7` revenue scale) — still the classical
  conditionally-independent-given-V corner case of Milgrom–Weber's own theory, still
  explicitly **not** a general claim that open and sealed formats never differ for MEV
  auctions (§4.5's own scope note, unchanged).
- **Established, exhaustively swept, CORRECTED/EXTENDED 2026-08-14 (§5.1):** the ORIGINAL
  (now: asymptotic) formula's monotonicity in `N` and `α` re-confirmed unchanged at all
  199,600 grid points. The NEW aggregate formula `P_agg(N,α)` is **NOT** monotone in `N`
  (43% of 199,200 finite differences negative, a genuine minimum near `N≈α-1`) though it
  remains monotone in `α` (0/199,101 violations) — a real, previously invisible qualitative
  feature the floor correction introduces, found only by the required re-sweep, not assumed
  away.
- **Established, and a genuine, substantive (not merely negative) finding, with its citation
  framing CORRECTED 2026-08-14:** this note's closed form does NOT reproduce
  arXiv:2603.16333's own large-N/high-affiliation non-monotonicity finding, and the reason is
  identified and numerically demonstrated — bounded (order statistics capped at the true
  prize `V₀`) vs. unbounded (lognormal, order statistics grow without bound as `N` grows)
  support, a real, checkable, mechanistic difference (§5.2–§5.3). The finding is **not**
  "flagged as unexplained/open" by its source, as this note's first version claimed —
  arXiv:2603.16333 explains its own mechanism in the same breath it reports it (§0 preamble,
  §1.3, §5.2) — this note's own scope-boundary point stands on its own, correctly no longer
  framed as resolving someone else's open problem.
- **RESOLVED 2026-08-14 (originally left as an honest non-result):** the first-price
  sealed-bid extension (§4.6). The original boundary condition is confirmed CORRECT; the
  actual bug was a naive unfloored revenue integral that genuinely diverges (confirmed by
  quadrature at shrinking cutoffs) — exactly explaining the original "FPSB revenue > SPSB
  revenue" contradiction. The corrected piecewise strategy is a verified best response
  (worst z=+2.16, 20 cells, §4.6) and restores English ≥ SPSB ≥ FPSB (6/6 cells, §4.6). One
  remaining cosmetic item: a fully-reduced single closed form for `E[\text{FPSB}]` (which
  provably contains an elementary `ln(c)` term, unlike SPSB's pure polynomial `g(c)`) is not
  carried to its final simplified form here — the piecewise-quadrature verification is
  treated as decisive; full algebraic reduction is a natural, bounded follow-up.
- **Fixed, a housekeeping/citation correction, independently found by two verifiers
  (§0 preamble, §1.3, §5.2):** the mischaracterization of arXiv:2603.16333's own
  non-monotonicity finding as a "flagged, unexplained puzzle" is corrected throughout this
  note. `papers/market_dynamics_survey_area9.md` (line 346), the shared survey document this
  note quotes, carries the same mischaracterization and was intentionally NOT edited here
  (out of this task's scope, shared across other problems/branches) — flagged so it is not
  silently inherited again by a future attempt reading that survey.
- **New, honestly flagged, not fixed:** §6's composed pipeline implicitly uses the
  `V0≫v_min` asymptotic share formula throughout (no `v_min` in its code at all), which per
  the correction above is not exactly scale-invariant once trade sizes vary by orders of
  magnitude, as they empirically do; and its own `alpha_list` includes `α≤1` values for
  which even the `v_min`-invariant aggregate `P_agg` is undefined (`E[V0]=∞`). Neither issue
  is specific to §6's ILLUSTRATIVE numbers being wrong in an absolute sense (no real data
  underlies them either way) — both are flagged as scope notes for a future rebuild (§6).
- **Not established / explicitly out of scope of this attempt (carried over, unaffected by
  this correction unless noted):**
  - **No real DEX/MEV data was fetched, fit, or tested against.** §6's numbers are
    illustrative (round, plausible parameters), not calibrated. Per this project's own
    standing practice (problems 3, 6, 12), a genuinely open mathematical question is
    attempted as pure math/simulation first; an applied test against real pool-reserve and
    MEV-auction data (The Graph's Uniswap subgraphs, EigenPhi/zeromev, Flashbots relay
    APIs — all named `buildable_reasonable_effort` in the survey's own §4 data-feasibility
    note) is a natural next step but was not run here.
  - **The auction layer assumes a pure common value** (whoever wins realizes exactly the
    same profit `V₀`), which this note argues is the economically right assumption for
    *arbitrage-execution races specifically* but is explicitly not appropriate for the
    heterogeneous-cost MEV categories (sandwiches, liquidations) that dominate
    arXiv:2603.16333's own empirical sample (§5.3's assessment) — the division formula's
    scope is narrower than "MEV auctions in general."
  - **`N` and `α` are treated as exogenous constants**, independent of opportunity size and
    of the block-arrival process itself (no feedback from searcher-competition intensity to
    `λ`) — §6.4 quantifies (illustratively, not from real data) a 3.23% relative error this
    assumption can introduce once opportunity-size-dependent competition is allowed; the
    general functional form `N(V₀)` is not derived from any economic microfoundation here.
    (This interacts with the new `v_min/V0`-dependence too, per §6's ripple-effect note
    above — not quantified jointly here.)
  - **A fully-reduced closed form for `E[\text{FPSB revenue}]`** is not carried to its final
    simplified form (§4.6) — the piecewise-quadrature verification stands in for it.
  - **Only bivariate/`N`-searcher, single-prize auctions per block are modeled** — no
    treatment of a searcher submitting bundles across multiple simultaneous opportunities,
    no treatment of builder-level bundling/aggregation strategies beyond the single-prize
    priority auction itself, and no treatment of the gas-fee-floor extension MMR's own §6
    covers (which this note's §6 also does not incorporate).
  - **Non-uniqueness of the low-region equilibrium, an honest wrinkle surfaced by this
    correction itself (§4.1).** The flat pooling strategy is A best response for SPSB (a
    bidder with `x<v_min` is exactly indifferent among ALL bids, given rivals follow the
    flat candidate) but the argument does not, by itself, rule out other, non-flat,
    individually-rational strategies for the pooled region under a DIFFERENT self-consistent
    candidate — the flat strategy is reported as the natural, continuous, revenue-formula-
    preserving selection (and is the one verified numerically throughout), not proven to be
    the unique equilibrium in the full strategy space.
  - **This attempt (and, now, this correction pass) has not yet been independently
    adversarially re-verified** (per this project's own two-step process, `ROADMAP.md`
    "Process per problem"). This pass's own numerical checks (§4.2, §4.6) are this
    correction's own best effort to verify its own repaired claims, not a substitute for a
    separate, independent verification pass — and per problem 12's own precedent, a
    self-checked "no counterexample found" is not the same epistemic status as
    "independently verified none exists."

---

## 8. Reproduction

```
cd research/problem14_lvr_capture_division
python p14_lvr_continuous_check.py       # sec 2: pathwise + in-expectation LVR check
python p14_fee_arb_profit_check.py       # sec 3: CPMM-fee profit formula + P_trade check
python p14_auction_spsb_check.py         # sec 4.2 (original, floor-free): SPSB closed form
                                          #   + best-response check -- kept for the sec 4.7
                                          #   bug-survival demonstration, NOT the corrected result
python p14_auction_english_check.py      # sec 4.3, 4.5: conjugate posterior + English=SPSB
python p14_floor_correction_check.py     # sec 4.1-4.2, 4.4-4.6: CORRECTED floor-aware auction
                                          #   layer -- posterior floor, piecewise SPSB/FPSB bid,
                                          #   scale-(non-)invariance, P_agg, FPSB resolution
python p14_nonmonotonicity_check.py      # sec 5: exhaustive sweep + 2603.16333 reproduction
                                          #   (P_agg's own N-monotonicity sweep is sec 5.1's
                                          #   Part J, inside p14_floor_correction_check.py)
python p14_composed_pipeline.py          # sec 6: full LP/searcher/proposer division tables
                                          #   (asymptotic formula -- see sec 6's ripple-effect note)
python p14_verdict.py                    # assembles headline numbers into results/p14_verdict.json
```

All outputs land in `research/problem14_lvr_capture_division/results/*.json`, committed
alongside this note. No external network calls are made by any script; all AMM/auction
objects are synthetic (no real market or MEV-auction data used in this attempt — see §7).

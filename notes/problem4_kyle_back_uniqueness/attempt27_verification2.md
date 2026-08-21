# Problem 4, Attempt 27 — Adversarial Verification #2

**Verdict: CONFIRMED**, with one process-integrity defect found and repaired (does not
change any mathematical conclusion). Attempt 27 does **not** claim to close (SGN₂),
(SGN₂⁺_κ), (CAP), Gap G2, or OP-A — it states repeatedly and explicitly (§0 items 1–6,
§1.3, §5, §6, §9.1, §10) that all of these remain open, and delivers exactly what it
claims: a proven pointwise ratio-coupling estimate (Theorem J.2), the exact geometry of
attempt 26's surviving small-D corner including a proven ½-pincer (Theorem J.3), an
explicit early-horizon window on which the corner is empty (Corollary J.4), and an
honestly-labeled residual conjecture (RATIO) with numerical (not proof) support. This is
**not** the capstone claim the task brief was calibrated for, so I did not need to
re-derive the full V.4←S.1←G.6←Z.6←Q.3/Q.4 chain from scratch — attempt 27 adds nothing
new to that chain (§1.3 restates attempt 26's already-twice-verified bookkeeping
unchanged) — but I still applied maximum scrutiny to everything genuinely new this
round.

## What I independently re-derived and confirmed

1. **State-system and F citations.** Re-checked attempt 25's (Ẑ_y) (Theorem Q.1(ii)),
   σX̄ = β²χDZ̄, and Lemma Q.2's F = −2β²χ[D·SP + C̃η₁ + Cη₂] against the primary text;
   the code's RHS1/RHS2/F match exactly.
2. **Lemma J.1 (R1–R3).** Re-ran the script (after the fix below); independently
   re-verified in a fresh sympy session that the F-factorization, the R5 ν-chain
   identities (including both coefficient extrema min(1−x)(1−3x) = min x(3x−2) = −1/3),
   and R3's linearization identities are exact residual-0 identities — matches attempt
   27's own R1/R3/R5 exactly.
3. **Theorem J.2's proof, term by term (the round's analytic core).** I independently
   redid every Young-inequality split in §3.2 by hand: both mismatch splits
   (u∂_yv ≤ (w/2)∂_yv² + u²/(2w); wv∂_yu ≤ ½∂_yu² + w²v²/2) reduce the gradient parts to
   exactly 𝒢/2 as claimed; every zeroth-order leftover (u-quartic, v-quartic, v-cubic,
   the two source pieces) reduces via R3's exact identities and |δ|,|s| ≤ 2c to the
   stated bounds; summing reproduces the stated **A = 16c²+5+2/w** and
   **B = 4c²/√w+8c²+c+5/2** exactly, including the specific slack the note itself
   reports. This is a real, correctly-executed Bernstein/comparison argument.
4. **Theorem J.3's corner geometry.** Independently verified the D_sym(κ) values
   (0.884387/0.634477/0.462965) by direct root-finding of ψ−1 = 0 and confirming exactly
   one root lies in (0, 1/√(3κ)) for all three κ; verified G₁(δ=0)/D² has no real root in
   (0,2] and is positive at D=1 for all three κ; verified g_crit(κ) via a fresh
   200,000-point scan (0.4961/0.4921/0.4842, matching to the printed digits at 10× the
   committed resolution).
5. **Corollary J.4's windows.** Re-derived τ_flr(κ) = 0.2757/0.3366/0.3878 by hand from
   Corollary Q.7's floor formula (correctly cited from attempt 25) and D_sym; re-ran
   `a27_windows.py` (reproducible) and cross-checked the ratio-route crossing times
   against an independent `scipy.integrate.solve_ivp` (rtol=1e-12) integration of the
   same ODE — agree to 4 decimals, so the forward-Euler dt=1e-6 grid is not
   under-resolved.
6. **Numerics — genuinely reproduced, not fabricated.** I re-ran all three models
   (`ref`, `quad`, `asym`) from the committed, unmodified solver at both committed
   resolutions. Every printed figure matched the committed `a27_ratio_{ref,quad,asym}.txt`
   exactly, and matched §7's prose summary (peak-and-turn on ref, deceleration on quad,
   still-growing on asym; vmax pinned at 0.5000 exactly on quad; the ν-vs-g\* crossing
   pattern) to the stated digits.
7. **Citations to attempts 22–26.** Confirmed Theorem Z.6 (attempt 24) bounds Ψ=½(ζ₁²+ζ₂²)
   under (CAP)_c+(REG⁴) — not a bound on ∂ₓζ, as Lemma J.0 claims; confirmed Lemma G.1
   (attempt 23) gives D∈(0,2); confirmed Corollary Q.7's exact floor formula and
   Proposition Q.6's exact cap formula (attempt 25); confirmed both of attempt 26's
   adversarial verifications reached CONFIRMED, so G₁, 𝔅(κ), T.2/T.5/T.6, N.1 are sound
   inputs.

## The defect found and fixed

The committed `a27_ratio_identities_out.txt` (from commit `7ba7cec`, unchanged through
the final `41329e9`) is **not** a clean "ALL CHECKS PASS" run — it is a crash traceback:
`poly.count_roots(0, 1/sp.sqrt(3*kv))` raises `CoercionFailed` on this sympy (1.14.0)
because `count_roots` requires a QQ-convertible (rational) bound, and `1/sqrt(3κ)` is
irrational. This killed the script partway through R4 (only κ=1/8's D_sym had printed);
**R5 and R6, and two of three D_sym cases, never actually executed in the committed
artifact**, despite the note's "(machine checks R4–R5)" / "R6" labels and the file's
absent "ALL CHECKS PASS" line. I fixed it (`poly.real_roots()` + exact algebraic
comparison against the irrational bound, avoiding the QQ conversion) and re-ran to
completion — every value R4–R6 was supposed to produce came out exactly as the note
claims (see items 4–5 above), so **this was a real but non-mathematical rigor lapse**:
the underlying identities are all genuinely correct, but the thread's own standard
("every numerical claim traces to real committed runnable code") was not met by the
originally committed run. I judged this cleanly fixable and fixed it directly rather
than merely flagging it. No other script had this issue (`a27_windows.py` and
`a27_ratio_numerics.py` both ran clean on first try and reproduced their claimed
outputs exactly).

## Scope discipline

Grepped the note for every mention of (SGN₂)/(CAP)/Gap G2/OP-A: all are consistently
labeled OPEN, with no closure language anywhere, including in the summary and both
self-assessment sections. Grepped `a27_*.py` for TODO/PLACEHOLDER/FIXME/NotImplemented:
none found.

## Not independently re-derived

The V.4←S.1←G.6←Z.6←Q.3/Q.4 composition chain and attempt 19–21's off-branch
multiplicity result — unchanged by this round, already twice-verified per attempt, and
not touched by any new claim here.

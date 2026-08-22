# Verification 1 of Attempt 5 — general time-set dichotomy for problem 19

**Verifier 1 of 2**, independent adversarial pass. Branch
`attempts/problem19-general-time-set-dichotomy` (confirmed genuinely new: diverges from
`attempts/problem19-mixed-cone-identification` tip `3446870`, 9 new commits, most recent
`5d098b4`). Target: `attempt5_general_time_set_dichotomy.md` + `research/problem19_mot_duality/p19_generalT_lp.py`.

## Verdict: **CONFIRMED**, with three cleanly-fixable precision issues applied directly.

The round's claimed results — Theorem A (identification/closedness at right-accumulation
points, weakening GTT's `T₀=T` to the strictly weaker `T^ra=T`), Theorem C/C′ (order sandwich
at right-isolated points, sharp), Theorem E (attainment genuinely fails there, bounded
`S`-continuous cost), Theorem B (the resulting dichotomy `T^ra=T` ⟺ closedness/attainment), and
Theorem D (the value reduction survives for arbitrary `T` under a new one-sided freeze-modulus
assumption (FM)) — all check out on independent re-derivation. The residual open question
(P19.5-a: is (FM) actually necessary, or does GTT's Prop. 3.15(i) hold for arbitrary `T`
verbatim?) is honestly reported as open, not oversold as closed. Scope discipline held: no
drift into uniqueness, unbounded/quasi-sure costs, or the K-shaving side quest.

## What was independently re-derived and confirmed

**Citations against GTT's primary source.** Downloaded the arXiv e-print (`arxiv.org/e-print/1507.01125`,
`MT21.tex`, 2459 lines — byte-identical, diff-confirmed, to a copy already present locally) and
checked every quoted passage verbatim: the `T₀` definition (line 709), Lemma 3.7(i)/(ii) and its
three-line proof of (ii) (lines 711–780), Example 3.8 (783–793), Proposition 3.15(i) and its
proof including the exact gapped sentence "It follows by the same arguments in the proof of
Lemma 3.7 that P∈M(µ)" (870–903). All match the note's quotes exactly, confirming (a third time
in this thread) that the located gap is real and correctly characterized.

**Theorem A's mechanism (§3–4).** Independently re-derived Lemma 3.2's core step: for
`P_n ⇒*_D P`, the truncated time-averaged functional `Φ_M(ω)=∫ρ(t)(φ(ω_t)∧M)dt` converges,
`E^{P_n}[Φ_M]→E^P[Φ_M]`, via Fubini + Jakubowski's fdd-convergence-off-a-countable-set (already
imported as (J2)) + dominated convergence — this is a *cleaner and more directly sourceable*
argument than the note's original citation (see fixes below), and it is what deletes the
exceptional set `𝒯` from the identification step. Traced Corollary 3.4's asymmetric (L)/(U)
bounds and Theorem A's proof line by line: the lower bound needs no right-accumulation (holds
at every `t∈T`); the upper bound needs `T∩(t,t+ε)≠∅` for all `ε`, i.e. exactly `t∈T^ra` — this
is where and only where right-accumulation is used, and no connectedness or left-side structure
of `T` enters anywhere. This directly answers the brief's core adversarial question: the proof
does **not** smuggle back `T=[0,1]`'s structure.

**Theorem E's counterexample.** Recomputed the peacock feasibility (`δ_0 ≤_cx ν` and `≤_cd`,
mean-zero Jensen check), recomputed `E^P[ξ]<0` for every feasible `P` (right-continuity at the
constrained `t*` forces `h(t)→1`), and recomputed `E^{P^s}[ξ]→0` for the escaping family `P^s`.
Both halves independently reproduce; the construction is sound.

**Theorem D / (FM).** Traced the freeze-and-identify mechanism (Step 2 of Theorem D's proof)
against attempt 1's already-twice-verified Prop. 6.2(ii) (the closed-diagonal portmanteau
argument), which it reuses essentially verbatim — confirmed this reuse is legitimate by reading
attempt 1's proof directly.

**Numerics.** Re-ran `p19_generalT_lp.py` fresh in an isolated directory (Python 3, scipy
1.17.1/HiGHS). All five experiments (G1–G5) reproduced deterministically; `diff` against the
committed `p19_generalT_run_log.txt` is byte-identical (exit 0). No TODO/PLACEHOLDER/FIXME/
NotImplemented found in the note or the code.

**Scope check.** §0 and §11 explicitly confirm nothing touches uniqueness, unbounded/quasi-sure
costs, or the K-shaving side quest — confirmed by reading. The note also correctly declines the
brief's suggested (and incorrect) hypothesis that attempt 3's Sion-minimax route is what
generalizes (§2.1: "the Sion route is not what closes the gap... a false lead") — this is an
accurate self-correction, not an oversight to be caught.

## Issues found and fixed directly

1. **Citation over-reach in Lemma 3.1 (used by Lemma 3.2/Cor. 3.4, the round's core device).**
   The note cited `[GTT, Rmk 3.3(ii)]` for `S`-continuity of `ω↦∫ρ(t)g(ω_t)dt` for *general*
   continuous `ρ` and bounded continuous `g`; GTT's remark literally covers only
   `f(t,x)=x_i, |x|` with no `t`-weight. **Fix applied:** replaced Lemma 3.1 with a
   self-contained proof of exactly the (weaker, sufficient) fact actually used — convergence of
   `E^{Q_n}[∫f(t,X_t)dt]` along `⇒*_D` — derived directly from (J2) + Tonelli + dominated
   convergence, with no dependence on GTT's remark.
2. **Theorem E's own `S`-continuity claim** (needed as a literal property of `ξ`, not just a
   law-convergence fact, to instantiate Theorem B's clause (c)) is *not* covered by the fix
   above. I traced this to Jakubowski's actual 1997 paper: fetched a 2017 follow-up paper by
   Jakubowski himself (`arXiv:1609.00215`) which cites his own 1997 Theorem 2.3
   (`S`-relative-compactness) and Corollary 2.9 (subsequential pointwise convergence off a
   countable set) verbatim under those numbers — confirming the general pathwise fact **is**
   true and properly sourceable to Jakubowski (1997) directly, not to GTT's narrower remark.
   Added this derivation and citation in place of the bare `[GTT, Rmk 3.3(ii)]` pointer.
3. **Headline numerics error.** "a 990-instance LP check" — the actual count (matching §9's G5
   table and the code: 2 peacock instances × 2 model cones × 495 swept laws) is 1980, not 990.
   Corrected in the headline paragraph.

None of these affect the mathematical conclusions; all three were citation/bookkeeping
precision issues, now resolved with the underlying claims confirmed true.

## Soft spot noted, not independently fully re-verified

Lemma 7.2(ii)'s multi-window "composed freeze" estimate (needed for Theorem D under (FM) for
costs with more than one right-isolated time) is sketched rather than fully spelled out, as the
note's own §10.2 item 1 already flags. I traced the single-window case in full and found it
correct; the telescoping argument across disjoint windows is plausible and uses only that
`f_{F,η}` fixes `T` pointwise (confirmed), but I did not reconstruct the full multi-window
estimate line by line. This is consistent with — not contradicting — the note's own honest
audit, so it does not change the verdict, but a second verifier should look at it.

## Commit / push

Applied the three fixes above directly in `attempt5_general_time_set_dichotomy.md`. Committed
locally and pushed to `attempts/problem19-general-time-set-dichotomy`.

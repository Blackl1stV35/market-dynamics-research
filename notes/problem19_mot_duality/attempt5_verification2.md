# Problem 19, attempt 5 — independent adversarial verification #2

**Verdict: CONFIRMED.** Attempt 5's package (the `T^ra=T` dichotomy for closedness/attainment,
and the (FM)-conditional value reduction for arbitrary `T`) is correct, honestly scoped, and
independently reproducible. The one item attempt 5 itself leaves open (P19.5-a: whether [GTT,
Prop. 3.15(i)] is true *unconditionally*, without (FM)) is accurately reported as open, not
oversold as closed — the note never claims to have proven the literal GTT statement, only a
version of it under a new, honestly-flagged hypothesis that provably covers every payoff class
used anywhere in attempts 1–4.

## What I independently re-derived / re-fetched

**Primary source.** Downloaded GTT's arXiv e-print (`MT21.tex`, 2459 lines — matches attempt 5's
claimed length exactly) and read the relevant passages directly. All of attempt 5's verbatim
quotations check out to the letter: `T₀` definition (line 709), Lemma 3.7 statement and full
proof (711–777), Example 3.8 (783–793), Proposition 3.15(i) statement and full proof (870–905),
including the exact "bolded gap sentence" ("It follows by the same arguments in the proof of
Lemma 3.7 that `P∈M(µ)`") with no `T₀=T` hypothesis anywhere in part (i). This independently
confirms the gap is real and confirms attempt 1's original Remark 5.4 paraphrase was accurate —
and attempt 5's own re-derivation from source is faithful, not looser than the original.

**Attempt 3's actual fix.** Re-read attempt 3 §5–6 directly. Confirmed attempt 5's diagnosis in
§2: the Sion-minimax argument (attempt 3's Prop. 5.2) is used *only* to prove one-period
Strassen-type nonemptiness (feeding Corollary 5.3/6.3), and plays no role in the continuum-to-
finite identification step (Theorem 6.2), which instead uses a two-sided worst-of-put squeeze
between constrained grid points. So attempt 5's claim that "the Sion route is a false lead" for
generalizing to right-isolated `T` is correct, and it correctly resists the natural but wrong
reading the brief flagged (task 2 handled correctly, by refuting rather than accepting the
premise).

**Task 1 (hidden dependence on `T=[0,1]` connectedness).** I traced Theorem A's proof step by
step: the *lower* bound needs only lower-limit density of `S` in `T` (inherited verbatim as
GTT's own hypothesis for Prop. 3.15(i), not a new assumption); the *upper* bound is the only
place `t∈T^ra` is used, via Lemma 4.3(ii), which needs only `T∩(t,t+ε)≠∅` — no left-structure,
no total-order/interval argument beyond the real line's order. The separating example
`T=(ℚ∩[0,1])∪{1}` (totally disconnected, `T^ra=T`, `T₀={1}`) is correctly computed (I checked
both facts by hand) and numerically exercised by experiment G3 with a maximally adversarial `T`
(every point below 1 right-isolated). I found no place where `[0,1]`'s connectedness or GTT's
`T₀=T` condensation requirement is silently smuggled back in.

**Task 3 (Theorem E counterexample).** Re-derived by hand in full: the peacock, the `S`-continuity
of `ξ` via Lemma 3.1/[GTT Rmk 3.3(ii)], the strict-negativity argument for every feasible `P`
(right-continuity of paths at `t*` forces `h(t)→1`), and the near-optimal sequence `P^s` with
value `→0⁻`. Both halves check out; the construction is sound and the "sup not attained" claim is
correctly proved (every feasible value strictly negative, but values approach 0).

**Numerics.** Independently re-ran `p19_generalT_lp.py` (scipy 1.17.1 / numpy 2.5.2 / HiGHS) in
an isolated directory, fresh from the committed source. Output is bit-for-bit identical to the
committed `p19_generalT_results.json` (diffed programmatically; only `wall_seconds` differs,
14.2s vs. the logged 13.6s). All five experiments (G1–G5) reproduce exactly, including the exact
`-ρ(0)/N` scaling in G1, the 495/495 order-sandwich agreement in G5 across all four
instance/cone combinations, and the `α(η)=η` vs. `α(η)≡1` dividing-line in G4. Grepped the note
and code for TODO/PLACEHOLDER/FIXME/NotImplemented — none found.

## Soft spots checked, not found to be errors

Per the note's own §10.2 flags: (1) Lemma 7.2(ii)'s multi-window (FM) bound — re-derived; since
the windows `(t*,σ(t*))` are pairwise disjoint (Lemma 4.2) and `f_{F,η}` is identity outside all
of them, the bound is additive over windows directly (a disjoint-support decomposition, not
really a "chain of compositions" as the note's phrasing suggests) — the constants and the final
inequality are correct, just described slightly loosely. (2) Right-continuity of `p(τ)` via
backward-submartingale convergence — the uniform-in-`t` `L¹` bound it needs is genuinely supplied
by attempt 1's Thm 4.3 Step 0. Neither is a bug.

## Scope

Confirmed the round stayed in bounds: no uniqueness claims, no unbounded/quasi-sure cost results,
no K-shaving side-quest content — each mentioned only as forward pointers in §11, matching the
brief's exclusions.

## Citation check

GTT Prop. 3.15(i)/Lemma 3.7(ii)/`T₀` definition/Example 3.8: verified against primary LaTeX
source, verbatim match. No new literature citations beyond attempt 1's list needed re-checking
(the §1.6 fresh-sweep entries are the same as attempt 1's, plus two 2026 items already
cross-checked in attempt 1's own verification rounds).

Commit: pending (this report), on branch `attempts/problem19-general-time-set-dichotomy`.

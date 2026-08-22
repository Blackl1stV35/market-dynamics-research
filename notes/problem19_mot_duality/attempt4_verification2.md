# Problem 19, attempt 4 — independent adversarial verification #2

**Verifier.** Independent adversarial verifier #2 of 2. Branch
`attempts/problem19-mixed-cone-identification`, confirmed genuinely new via `git fetch --all &&
git branch -a --sort=-committerdate` (8 commits ahead of its parent tip
`attempts/problem19-rd-worstof-put-reduction` at `56f887a`, touching only new files). Verifier #1's
report (commit `a33e24a`, already pushed) was present on the branch when I reached this stage; I
read it in full. Rather than duplicate its coverage, this report (a) independently re-derives the
load-bearing proofs by hand from the note's own definitions, cross-checking #1's specific claims
where our passes overlap, and (b) contributes genuinely new, independently-written numerical
checks on cones and constructions **not used anywhere in the note or in verifier #1's report** —
this is where the incremental adversarial value lies. Both verifiers agree; both reached
**CONFIRMED**.

Prerequisite reading done before this round: attempt 1 in full (§§0–9, esp. Def. 2.1–2.7, Ex.
3.1–3.2, Lem. 4.1–4.2, Thm 5.3, 6.4/6.5), attempt 2 substantially (§§0–7: the three one-sided
repair devices — long-only Doob barrier, affine-tail class, killing device — and the one-sided
Föllmer–Kramkov penalty), attempt 3 in full (§§0–11) plus both of its verification reports, and
attempt 1/2's four verification reports (confirming their CONFIRMED status). All are twice-CONFIRMED
prior to this round, as attempt 4 itself states.

## Verdict: **CONFIRMED**

## What I independently re-derived by hand (agreeing with, and extending, verifier #1)

- **Lemma 2.3** (`dom φ* ⊆ −K*` characterization of `K`-nonincreasing convex functions) and
  **Lemma 3.1** (`K*` = the supermartingale-portfolio directions, via a Doob–Meyer
  uniqueness argument in the "(ii)⟹(i)" direction and a deterministic-path argument in "(ii)⟹(i)"
  reversed): both correct, routine given attempt 3's cone-free machinery.
- **Theorem 4.3** (`K*`-worst-of puts identify, every pointed `K`): the reduction
  `h_{z,u}(x) = h_u(Ax)` for `A` the invertible matrix of `d` linearly independent legs is exact
  algebra; existence of `d` linearly independent elements of `K*` whenever `span K* = R^d` is a
  standard linear-algebra fact about spanning sets (not special to cones), correctly invoked.
- **Theorem 4.4** ((ii)⟺(iii)⟺(iv), and both directions of (i)⟺(ii)): re-derived the "(ii)⟹(iii)"
  half-space argument in full (the relatively-open-subset-of-a-closed-half-space step is correct),
  the bipolar identifications `(R^d)^*=\{0\}`, `(\{y:⟨y,v⟩≥0\})^*=R_+v`, and the Fourier
  counterexample (`U := R^d\setminus(K^*\cup-K^*)` open and symmetric because `K^*\cup-K^*` is
  closed and symmetric under negation; `\mathrm{supp}\,\hat\theta\subset U` forces
  `\hat\theta(ta)=0` for every `a\in K^*`, `t\in\mathbb R`, since `ta\in K^*\cup-K^*`). No
  smuggling of `R^d_+`-specific structure anywhere in this argument — it is genuinely about `K^*`
  alone, matching §3's own structural diagnosis.
- **Proposition 4.6** (non-pointed `K`: nothing identifies, tightness/attainment fail): the
  `φ(x+l)=φ(x)` identity for `l\in L_K` is a two-line sandwich (`l\in K` then `-l\in K` at the
  shifted point), correctly used, and the transplant of attempt 1's Example 3.1 into a lineality
  direction is faithful.
- **§5's item-by-item audit.** This is the task's specific item 2, and I re-checked it was done
  with real rigor rather than rubber-stamped: **Proposition 5.6** (killing breaks for every
  `K\subsetneq R^d_+`) is a genuine, falsifiable, correct finding that contradicts attempt 3's own
  closing claim. I re-derived its "(⟹)" counterexample arithmetically for a *different* concrete
  instance than the note's own (`d=2`, `K=R_+\times\{0\}`, `x=(0.5,0.5)`, `p=0.05`) and it
  reproduces exactly: `y=(1-px)/(1-p)`, mean `px+(1-p)y=(1,1)` (a genuine martingale, hence trivially
  in `\mathcal S_K^+` for *every* cone `K`), killed drift `=-px=(-0.025,-0.025)`, which fails the
  cone-membership check in coordinate 2 (`-0.025\neq 0`) exactly because `x\notin K`. By contrast,
  **Proposition 5.3** (`\mathcal A^s_K` = `K^*`-valued strategies) is correctly found to transfer,
  via the Doob–Meyer-compensator argument (`\langle z,A\rangle` nondecreasing for each
  `z\in K^*`, hence `A_t-A_s\in K^{**}=K` by bipolarity) — the note states this "a.s. simultaneously
  for all `z\in K^*`" tersely; the standard fix (countable dense subset of `K^*\cap S^{d-1}$, then
  extend by continuity/linearity in `z` for a fixed choice of the conditional-expectation random
  variable) is spelled out explicitly two paragraphs earlier in §5.1's own audit of the tightness
  argument, so this is terseness, not a gap. **Theorem 6.1** (collapse for the product cone): the
  "`\pm x^j` is `K`-invariant for `j>p`" step, the mean-equality-at-endpoints-forces-constant-mean
  step, and "constant-mean supermartingale is a martingale" (`Z:=X_s^j-E[X_t^j|F_s]\ge0`,
  `E[Z]=0\Rightarrow Z=0`) are all correct and require no cross-coordinate interaction — each
  `j>p` is handled independently, so there is no leakage between blocks.

## Independent numerics — new cones, new code, not in the note

I wrote fresh Python (no imports from `p19_rd_lp.py`/`p19_mixedcone_lp.py`) and tested cones the
note never uses, to avoid simply re-executing the same experiment:

1. **Theorem 4.4's trichotomy criterion**, tested by direct sampling on **11 cones** across `R^2`
   and `R^3` (a bare ray, a full line, `R^2_+`, an acute wedge `\mathrm{cone}\{(1,0),(1,1)\}`, a
   half-plane, an irregular pointed 3-D cone `\mathrm{cone}\{(1,0,0),(0,1,0),(1,1,2)\}`, the octant,
   a non-pointed slab, etc.) — `pointed \wedge \dim K\le1 \iff K^*\cup(-K^*)=R^d$` agreed on all 11.
2. **Theorem 4.3** (worst-of identification) on the **irregular 3-D cone** above (not tested in the
   note, whose own experiments use only `K=R^2_+\times\{0\}$ and a ray in `R^2`): full column rank
   (`125/125`) on a `5^3` grid using two independently-sampled random triples of legs
   `z_1,z_2,z_3\in K^*$, once the strike grid is widened enough to cover `\langle z_i,x\rangle`'s
   actual range (my first attempt under-ranged the strikes and got rank `119/125` — a test-design
   artifact, not a defect in the theorem; diagnosed and fixed by checking the projection range
   directly).
3. **Theorem 6.1** (collapse), positive control, via a genuinely different 3-time-point path-space
   LP (own kernel, own enumeration, `K=R_+\times\{0\}` in `d=2`): `P_K - P_{R^2_+} = -4\times10^{-17}$.
4. **Theorem 6.3(ii)** (collapse fails for non-face cones), on a cone the note never tests
   (`K=\mathrm{cone}\{(2,1),(1,2)\}\subset R^2_+`, pointed, full support, `\dim K=2`, not a
   coordinate face). My first attempt (a value-gap LP with a generic smooth payoff on a
   hand-built multi-step kernel) found **no** value gap — this is a real methodological finding
   worth recording, not a refutation: it shows a value gap requires a *discriminating* payoff and
   is not automatic from `\mathcal S_K(\mu)\subsetneq\mathcal S_{R^2_+}(\mu)$ alone, so a generic
   LP search can miss it. The theorem's actual claim is the *set*-level one
   (`\exists P\in\mathcal S_{R^2_+}(\mu)\setminus\mathcal S_K(\mu)`), and I verified that directly
   by exact reproduction of the note's own recipe with fresh numbers on this new cone:
   `k_0=(3,3)\in K` (all coords `>0`), `x=(1,0)\notin K$ (confirmed:
   solving `c_1(2,1)+c_2(1,2)=(1,0)` gives `c_2=-1/3<0`), `c=0.2`, `a=(0.3,0)=0.3x\notin K`,
   path `\omega_0=(1,1)\to\omega_{1/2}=(0.7,1)\to\omega_1=(0.4,0.4)`: both increments are
   componentwise `\le0` (so `\delta_\omega\in\mathcal S_{R^2_+}(\mu)$ for
   `T=\{0,1\}`, `\mu_0=\delta_{(1,1)}`, `\mu_1=\delta_{(0.4,0.4)}`), but the first increment
   `-a=(-0.3,0)` is **not** in `-K` (since `a\notin K`), so `\delta_\omega\notin\mathcal S_K(\mu)`.
   This confirms Theorem 6.3(ii)'s witness construction exactly, on a fresh cone, by direct
   algebra rather than LP search.
5. **Citations.** Independently fetched Pinelis (arXiv:1501.06599 abstract): confirmed
   one-dimensional, characterizes dual cones of monotone/convex-derivative function cones, does
   **not** address determining subclasses — matches the note's characterization exactly.
   Searched independently for "mixed cone" martingale/supermartingale transport (2026 sweep,
   several query variants, including a lead — Doldi–Frittelli's "Entropy Martingale Optimal
   Transport," whose "convex cone of hedging instruments" I confirmed via its own abstract refers
   to a martingale-constrained entropic penalty, not a mixed drift-cone structure across
   coordinates) — found nothing that anticipates §6's product-cone collapse theorem or §4's
   trichotomy, consistent with the note's claim that this slot is empty.

## Scope discipline (items 4, 6)

Confirmed: §0's "explicitly out of scope" list (general-`T` right-isolated points, uniqueness,
quasi-sure/measurable costs, [BDN]'s unbounded family, attempt 2's Remark 5.5) is respected
throughout — nothing in §§1–8 proves or numerically probes any of these. `grep` for
TODO/PLACEHOLDER/FIXME/NotImplemented/XXX in the note and `p19_mixedcone_lp.py`: clean.

## Numerics reproduction

Reran `p19_mixedcone_lp.py` fresh end-to-end (fresh interpreter, scipy 1.17.1) and diffed the
regenerated JSON against the committed one programmatically: **zero differences outside
`wall_time_seconds`** (M1's rank-125 identification for both families on the bounded grid; M2's
three-resolution aliasing/separation-ratio table including the `5306.7`× ratio and 5-significant-digit
spread-put agreement; M3's `2.8\times10^{-17}`/`-4.2\times10^{-17}` gaps and the two unbounded-LP
rows; M3b's `0.716354940292499` / `0.736753418572559` / `2.04\times10^{-2}` gap; M4's monotone
sequence; M5's 100/100 agreement; M6's `0.500`-drift killing failure and its partial-killing repair;
M7's exact `d/R` attainment). Restored the working tree afterward.

## What I did not re-verify from primary sources this round

Sion's minimax theorem, Kantorovich duality, and [FK]/[GTT] primary text — these are inherited
black boxes already independently re-fetched and checked twice each across attempts 1–3's four
verification rounds, and attempt 4 adds no new claim against them beyond the cube/mixed
support-function specialization (`\delta_{K^*\cap[-n,n]^d}$), which is an elementary and correctly
computed generalization of the already-verified ball case. Theorem 7.6/7.7's full measure-theoretic
bookkeeping (the unconstrained mixed-cone layer) was checked structurally (block separation in
Lemma 7.1/7.4/7.5, the box-vs-ball "why the box" argument inherited correctly from attempt 3) but
not re-derived line-by-line to the same depth as §4 and §6; I found nothing suspicious and it
follows attempt 3's already-twice-verified template closely.

## Fixes applied

None needed — no error found, independently, in agreement with verifier #1.

## Bottom line

Both verifiers, working independently and with disjoint numerical coverage (different cones,
different code, one genuine test-design pitfall discovered and correctly diagnosed rather than
mistaken for a refutation), reach the same conclusion: the identification trichotomy (Theorem 4.7)
is correct and fully general; the audit of attempt 3's "cone-generic" claim was performed with
real rigor and correctly overturned it for exactly one device (the killing lemma); the product-cone
SMOT package is proved correctly with no cross-block leakage; the non-face-cone boundary (Theorem
6.3) is sharp and honestly reported as settling the identification/collapse question while leaving
the second duality layer for non-face cones as a precisely-located open problem; scope discipline
holds; citations check out. **CONFIRMED.**

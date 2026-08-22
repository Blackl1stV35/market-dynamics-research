# Problem 19, attempt 6 — independent adversarial verification #2

**Verdict: CONFIRMED.** Attempt 6's package is mathematically sound, honestly scoped, correctly
adapts (rather than transplants) the classical machinery to the supermartingale/cone setting, and
is bit-for-bit numerically reproducible. I worked independently before reading
`attempt6_verification1.md` (verifier 1), and converged on the same substantive findings —
including catching, by hand, the identical internal inconsistency in Proposition H's proof that
verifier 1 already found and fixed. That convergence is itself evidence for the round's
correctness. Branch confirmed genuinely new (`attempts/problem19-uniqueness-gauge-rigidity`, 6
commits ahead of `attempts/problem19-general-time-set-dichotomy`, verifier 1's commit `2d41aed`
already at tip when I started).

## Scoping (task 5): correctly done

Attempt 5 §11.2(c) states verbatim: uniqueness is well-posed only under `T^ra=T`, or via
`ε`-optimizers. I re-read attempt 5's §11.2(c) directly and confirmed attempt 6 §1.1 quotes it
exactly. Attempt 6 then does *both* halves attempt 5 offered: §§2–8 work under `T^ra=T` (flagship
`T=[0,1]`, where attempt 5's Theorem A/Cor. 4.4 guarantee an optimizer, twice-confirmed); §9
(Props. 9.1–9.2) shows the `ε`-optimizer route also fails to rescue uniqueness, for two
independent reasons (the gauge itself is `ε`-free; attempt 5's Theorem E escaping family is also
`ε`-optimal). It never assumes an optimizer where attempt 5 proved none exists.

## What I independently re-derived (not just re-read)

**Theorem R, numerically and by hand, via code I wrote from scratch** (not copied from
`p19_uniqueness_lp.py`): reconstructed the peacock `(m_0,m_1,m_2)`, verified `P^a` is feasible and
martingale for `a∈{1/6,1/4,1/3,1/2}`; independently re-derived the forcing chain — the `(Z_0,Z_1)`
kernel forced by `s=0` from nonnegativity of `q_2=-s`, the `(Z_1,Z_2)` kernel forced by the `±2`
atoms of `m_2` being extremal, the residual fiber at `Z_1=0` forced to `⅓(δ_{-1}+δ_0+δ_{+1})`, and
the final one-parameter freedom `a∈[1/6,1/2]` from `a+a'=2/3` plus nonnegativity — all match
exactly. I then built an **independent brute-force LP** over *all* feasible 3-time martingale
couplings with these marginals (different indexing/constraint-construction code than the note's),
and its targeted-probe width came out `0.166666667`, matching `1/6` and matching
`ψ·P^{1/2}-ψ·P^{1/6}` exactly — corroborating that `{P^a}` genuinely *is* the whole feasible set,
not merely a sub-family. Chain-cost constancy (european/additive/chain_absdiff/chain_varswap) and
the lookback formula `E[sup_t X_t]=¼(8/3-a)`, value `-13/24` at `a=1/2`, all reproduced exactly.

**Lemma 6.1 (splitting rigidity)**: re-derived both directions from the definitions — the
order-interval reduction `v(g)∈-[0,y]_K`, fact (α) from the defining property of a face
(`w+w'∈F, w,w'∈K ⟹ w,w'∈F`), fact (β) (`θy∈relint([0,y]_K)`) via `relint(A∩B)=relint A∩relint B`
when the relative interiors meet. Checked Corollary 6.1b's four cases by direct computation of
`L, L^⊥, Q_L`, and hand-verified the `K=R_+` strict-drift collapse (`L=R`, `Λ(g)=∫g\,dν`, rigid iff
Dirac) against U4's designed instances (A)–(E), and the `R^2` collinear-vs-triangular distinction
(U5) via an explicit rank-3 affine-independence check by hand (collinear points give a rank-2
`[1,x,y]` matrix — not rigid; a genuine triangle gives rank 3 — rigid). All match.

**Lemma 6.2's `⟸` direction (gluing-set singleton)**: traced the disintegration, the definition
`A:={z_0:∫f\,dν_{z_0}>∫f\,dκ_1(x,\cdot)}`, the barycentre-convexity argument
(`x-K` convex ⟹ `bar(ν_1),bar(ν_2)∈x-K`), the reconstitution
`θν_1+(1-θ)ν_2=κ_1(x,\cdot)`, and the non-triviality `∫f\,dν_1>∫f\,dν_2`. This is correct. One
**minor, unflagged** technical point (not in the note's own soft-spot list, and distinct from the
measurable-selection gap it does flag for the `⟹` direction): finding "a bounded measurable `f`"
that separates `ν_{z_0}` from `κ_1(x,\cdot)` on a *positive-measure* set of `z_0` (rather than a
possibly `z_0`-dependent witness) needs a countable separating family for probability measures on
`R^d` (standard: a countable dense class of bounded Lipschitz test functions, then countable
subadditivity picks out one function positive on a positive-measure set). This is routine Polish-
space measure theory, exactly the caliber of step glossed elsewhere in this six-round thread, and
does not affect correctness — noted for completeness, not a downgrade.

**Task 2 (adaptation, not transplant) — verified directly.** Corollary 6.1b(iii)/Remark 6.1c is
exactly the check the brief asked for: I confirmed by hand that for `K=R_+` with strict drift
(`y>0`), `L=\mathrm{span}(F)=R` (since the minimal face of `R_+` containing a strictly positive
point is `R_+` itself), so `L^\perp=\{0\}` and `\Lambda(g)=\int g\,d\nu` collapses to a 1-D map —
rigid **only if `\nu` is a Dirac**. This is a genuine, non-cosmetic departure from the martingale
binomial-fiber criterion, and the note is explicit that Nutz–Stebegg's canonical supermartingale
couplings do *not* have this property (§7.5) — so BDN's construction provably cannot be "the"
optimizer for the cost classes at issue. This is the opposite of copy-pasting the martingale
result; the round correctly identifies where the analogy breaks.

## Citation check — independently fetched (not reused verifier 1's fetches)

- **Nutz–Stebegg–Tan** (arXiv:1703.10588, via ar5iv): fetched fresh. Verbatim matches on all three
  quoted claims — *"if μ₀ is a Dirac mass, the typical case is that there are infinitely many
  left-monotone couplings"*; *"left-monotone transports are not Markovian in general, even if
  uniqueness holds (Example 7.17)"*; *"the bivariate projections P₀ₜ...are uniquely determined"*.
- **Pass–Hiew** (arXiv:2506.05505, via arxiv.org/html): fetched fresh. Remark 2.2 verbatim:
  *"The set of such couplings is always non-empty, since we can take κ213=κ21κ23 to be product
  measure. This is in fact the only glueing which is also Markovian."* Lemma 4.1 verbatim:
  *"If μX⪯cμY and |supp(μY)|=2, the set of martingale couplings ΠM(μX,μY) is a singleton."* Both
  exact matches; also confirmed Theorems 4.2/4.5/4.8 exist as uniqueness results under marginal/
  cost-structure assumptions, matching the note's characterization.
- **[BDN]** (arXiv:2212.14174): abstract fetched fresh — confirmed it makes only a construction/
  existence claim (Markovian iteration of one-period optimal supermartingale couplings), **no**
  uniqueness claim, matching the note exactly.
- **Beiglböck–Juillet** (arXiv:1208.1509, via ar5iv): fetched fresh. Theorem 1.9 confirmed:
  monotone ⟺ optimal ⟺ left-curtain, for costs `c(x,y)=h(y-x)` with `h'` strictly convex (the
  Spence–Mirrlees analogue) — consistent with the note's black-box use.
- **Ghoussoub–Kim–Lim** (arXiv:1508.01806): confirmed title/authors and the "concentrated on
  extreme points of the convex hull of the support" finding, matching the note's characterization.
- **Henry-Labordère–Touzi** (Finance Stoch. 20, 2016): confirmed existence/venue.

## Numerics — independently rerun

Fresh isolated-directory run of `p19_uniqueness_lp.py` (scipy 1.17.1/numpy 2.5.2/HiGHS): console
log byte-identical to the committed `p19_uniqueness_run_log.txt` (modulo wall time), JSON results
programmatically equal (excluding `wall_seconds`). Grepped note + code for
TODO/PLACEHOLDER/FIXME/NotImplemented: none found.

## Scope discipline (task 7)

Confirmed via §0 and the item-by-item audit in §11: no drift into unbounded/quasi-sure costs, no
K-shaving content, no re-litigating attempt 5's P19.5-a — each appears only as a forward pointer.

## On verifier 1's one fix

Verifier 1 corrected Proposition H's proof (`E^{P*}[h_n]=p_n` → `≤ p_n`, since only the static
part prices exactly to `E^\mu` under every feasible `P`, while the dynamic part's expectation is
merely nonpositive, not zero, in general). I derived this exact same correction independently
before reading verifier 1's report. The fix is correct and does not touch the theorem's conclusion,
which only ever used `≤`. Nothing further to fix here.

## Summary against the seven checklist items

1. Genuine multiplicity counterexample (Theorem R): sound, both couplings/whole segment feasible,
   equal value under every chain/marginal cost, genuinely distinct (`E[Z_0 1_{Z_2=1}]` strictly
   monotone in `a`). Confirmed independently, analytically and numerically.
2. Sufficient condition (Theorem D6, chain costs + rigidity): proof correct; the supermartingale
   adaptation is genuine and non-trivial (drift destroys rigidity — a real cone-specific fact, not
   a copy-paste).
3. Weaker salvage (Prop. 8.1, Prop. H): both true and non-vacuous — U7's off-support/on-support
   split (`0/60` vs `5/60`) is exactly the evidence that Prop. H is a real, non-trivial statement
   rather than a restatement of full uniqueness.
4. Honesty/completeness: the non-chain case (P19.6-a) is correctly left open, not oversold; the
   measurable-selection soft spot is correctly flagged and correctly shown (by verifier 1, and
   independently confirmed by me) not to touch Theorem D6(c)'s positive direction.
5. Scoping around `T^ra=T`: correct, both offered options pursued.
6. Citations: all independently re-fetched and verbatim/substantively confirmed.
7. Scope discipline: confirmed.

## Commit / push

Committed this report (`attempt6_verification2.md`) on branch
`attempts/problem19-uniqueness-gauge-rigidity`. No changes to the note or code were needed beyond
verifier 1's already-applied fix. Pushed to origin.

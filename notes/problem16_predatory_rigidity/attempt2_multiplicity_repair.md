# Problem 16, Attempt 2 — Multiplicity repair: the real content of Propositions T and I

*2026-08-14. Repair agent (Fable-5), responding to three independent adversarial verifiers
of `notes/problem16_predatory_rigidity/attempt1.md`. Companion verification:
`research/problem16_predatory_rigidity/verify_multiplicity_repair.py` (checks M1–M8, all
passing; does not replace attempt1's own `verify_free_player_rigidity.py`, whose S1/S2
symbolic-ODE checks are untouched by this repair).*

*Status: this document is a REPAIR, not a rewrite. It does NOT edit attempt1.md's own
text. It states explicitly, section by section, what attempt1.md got right (and why),
what is REFUTED AS STATED, and what the corrected replacement claim is — following this
project's own standing convention (problem 4's `attempt2_symmetric_sector.md`, problem
7's `attempt2_hedgeratio.md`, problem 15's `attempt2_driftless_hedge_repair.md`). Tags:
PROVEN, KNOWN, VERIFIED NUMERICALLY, PARTIAL, CONJECTURED, GAP, REFUTED, SUPERSEDED —
same convention as attempt1.md and problem 5's own attempt1.md.*

---

## 0. What was wrong, what this document fixes, and the headline correction

Three independent adversarial verifiers reviewed attempt1.md. Their combined findings,
re-derived and independently re-checked here (not merely copied):

1. **Proposition T** (attempt1 §4.1: "terminal-side rigidity destroyed… unique
   equilibrium for any convex cost") is **REFUTED AS STATED**. Verifier 2's counterexample
   — `N=3`, `λ=1`, `κ=3`, proportional cost `c_T^F(b)=κ|b|`, distressed forcing `b^D=0` —
   is real: alongside the claimed unique solution `(b^1,b^2)=(0,0)` there are two more,
   `(6,-6)` and `(-6,6)`, all satisfying the exact per-player subdifferential inclusions.
   This document reproduces that counterexample exactly (§1, check M1), explains *why*
   attempt1's own methodology could not have found it (it only ever solved the symmetric
   1-D reduction), reconciles this with verifier 1's independent (theoretical, not
   example-based) finding of the same gap, and explains why verifier 3 reported no
   counterexample (§1.4).

2. **Proposition I** (attempt1 §4.2: the boxed "iff" existence/uniqueness statement) is
   **REFUTED AS STATED**. Verifier 3's counterexample — the true root of the proportional
   cost's FOC at target `−30` is `a=66` *exactly*, not "no solution" as attempt1's own
   script claimed — is a pure grid-truncation artifact of attempt1's own committed script
   (`[-40,40]` grid), and the *true* qualitative shape is close to the reverse of what
   attempt1 claimed: large targets are *safely, uniquely* solvable; small/medium targets
   are where multiplicity lives. This document re-derives the correct three-regime
   taxonomy (§2) with a real proof of the previously-unproven direction (existence for
   "below-threshold" costs, via a graph-connectedness argument, §2.2), replacing the
   flawed formal "iff".

3. **Unification (item 2 of the repair brief)**: both phenomena are shown here to be the
   *same* underlying mechanism (§3) — more precisely and more generally than the brief's
   own hypothesis anticipated. The mechanism is not "kinks cause trouble at both ends
   with opposite sign"; it is a clean $2\times2$ structure (individual-player map vs.
   symmetric-ansatz map, at $t=0$ vs. $t=T$) in which exactly one of the two maps at each
   endpoint is *unconditionally* well-behaved for every convex cost, and which one it is
   flips between endpoints because of problem 5's own Lemma 1(i)/(ii) sign asymmetry.
   This is a real, confirmed unification, stated as Theorem U (§3).

Items 3–6 (missing forward reference, quantifier substitution, N1 script narrative,
citations) are fixed in §5.

**Headline correction, precisely.** Attempt1's headline verdict — "rigidity survives as
an inequality on one side, disappears on the other" — undersold the truth. The corrected
picture is:

- **Existence** of *a* symmetric free-player equilibrium is exactly as attempt1 said:
  unconditional at $t=T$ (any convex cost), and holds *far more broadly* than attempt1
  claimed at $t=0$ (not just above a curvature threshold — also for the entire "at most
  linear growth" class attempt1 mis-analyzed as failing, e.g. the proportional cost
  itself). Genuine non-existence is confined to a narrow resonant knife-edge class, not
  "anything at or below threshold."
- **Uniqueness**, which attempt1 conflated with existence throughout, is the part that
  actually fails, and it fails on **both** sides, in a precisely dual way: at $t=T$ it
  can fail *within* a single equilibrium (free players legitimately split into different
  camps — verifier 2's counterexample); at $t=0$ it can fail *across* equilibria (free
  players are always forced to agree with each other, but there can be more than one
  value they could all agree on).

---

## 1. Proposition T: resolving the three-way disagreement

### 1.1 The two maps that attempt1 conflated

Assume, as attempt1 §4 does, that all $N-1$ free players play identically in any given
equilibrium — this is *forced*, not an ansatz, but only at $t=0$ (established below,
§1.5, and unaffected by anything in this repair). Write the per-player terminal jump
condition (attempt1's own Lemma 1(ii)/(10), inherited unchanged from problem 5) for a
free player $i$ *without* pre-imposing symmetry across the other free players:

$$-\tfrac{\lambda}{2}S_T^{-i} \in \partial c_T^F(b^i), \qquad S_T^{-i} = \sum_{j\ne i,\,j\text{ free}} b^j + b^D.$$

Let $S := \sum_{j\text{ free}} b^j$ (sum over **all** $N-1$ free players, including $i$
itself). Rearranging, for **every** free player $i$:

$$g_T^{\mathrm{ind}}(b^i) := \partial c_T^F(b^i) - \tfrac{\lambda}{2}b^i \;\ni\; -\tfrac{\lambda}{2}(S+b^D) =: c. \tag{T-ind}$$

This is the *individual* map: it says every free player's own block must map, under one
**shared correspondence** $g_T^{\mathrm{ind}}$, to the **same** value $c$ — but it does
**not** say the players' blocks themselves are equal, only that they land on a common
level of $g_T^{\mathrm{ind}}$. Attempt1's own $\psi_T$ (its equation (10)) is the special
case obtained by *additionally assuming* $b^i=b^F$ for every free player and substituting
$S=(N-1)b^F$:

$$\psi_T(b) := \partial c_T^F(b) + \tfrac{\lambda}{2}(N-2)b, \qquad \psi_T(b^F)\ni -\tfrac{\lambda}{2}b^D. \tag{T-sym}$$

These are **two different maps** (opposite sign on the linear term, different
coefficients), and attempt1's Proposition T proof (correctly) only ever analyzed
(T-sym). (T-sym)'s good behavior says nothing about whether *other*, non-identical,
combinations of blocks can also satisfy (T-ind) — and they can.

### 1.2 What (T-sym) actually establishes — PROVEN, unaffected

$\psi_T = \partial h_T$ with $h_T(b):=c_T^F(b)+\tfrac{\lambda}{4}(N-2)b^2$, a sum of a
convex function and a *strictly* convex quadratic (coefficient $>0$ for $N\ge3$) — so
$h_T$ is strictly convex and superlinear (since $c_T^F\ge0$), hence $\partial h_T$ is
**unconditionally** (for *every* $c_T^F$ in the standing class, no exceptions) strictly
monotone and surjective. This is attempt1's own proof and it is entirely correct: **for
every $b^D\in\mathbb R$ there is exactly one value $b^F$ making the fully-symmetric
profile $b^1=\cdots=b^{N-1}=b^F$ a consistent solution of the symmetric-ansatz equation,
and this profile is a genuine Nash equilibrium.** What attempt1's proof does *not* show —
and what its own statement of Proposition T incorrectly claimed — is that this is the
*only* equilibrium.

### 1.3 What (T-ind) governs, and why it is conditional — the actual gap

$g_T^{\mathrm{ind}} = \partial h_T^{\mathrm{ind}}$ with
$h_T^{\mathrm{ind}}(z) := c_T^F(z) - \tfrac{\lambda}{4}z^2$ — this time **subtracting** a
convex quadratic, so convexity of $h_T^{\mathrm{ind}}$ (equivalently, injectivity of
$g_T^{\mathrm{ind}}$, equivalently, "no two free players can honestly disagree") is
**not automatic**. This is exactly verifier 1's independently-found gap ("$M_T$ is a
difference, not automatically monotone"), now identified as the *precise* mathematical
object responsible: **global uniqueness of the free-player terminal equilibrium holds if
and only if $g_T^{\mathrm{ind}}$ is injective on $\mathbb R$**, which holds whenever
$c_T^F$ is $\lambda/2$-strongly convex *everywhere* (curvature $\ge\lambda/2$
uniformly — note this is $N$-*independent*, unlike (T-sym)'s threshold), and can fail —
generically does fail — whenever $c_T^F$ has a kink, or its curvature crosses $\lambda/2$
anywhere without a kink (§1.6 below).

**Theorem T′ (corrected Proposition T).** For $N\ge3$ and $c_T^F$ in the standing class:

&nbsp;&nbsp;(a) [**Existence, unconditional — PROVEN, = attempt1's original claim**] A
symmetric equilibrium exists and is unique *within the symmetric class*, for every
$b^D\in\mathbb R$, via (T-sym).

&nbsp;&nbsp;(b) [**Uniqueness, conditional — REPLACES attempt1's claim**] This symmetric
equilibrium is the *only* Nash equilibrium (over the full $(N-1)$-dimensional joint
system, allowing free players to disagree) if and only if $g_T^{\mathrm{ind}}$ is
injective on $\mathbb R$ — sufficient condition: $c_T^F$ is strictly
$\lambda/2$-strongly-convex everywhere, or $c_T^F$ is $C^1$ with curvature uniformly
strictly below $\lambda/2$ everywhere -- **not** "at-or-below": curvature *exactly equal*
to $\lambda/2$ everywhere is the resonant case $g_T^{\mathrm{ind}}\equiv0$ (see M8), the
single most degenerate, least injective case possible, so the boundary must be excluded
(both give an injective, monotone-in-*some*-direction
$g_T^{\mathrm{ind}}$). Whenever this fails — any kink, or curvature crossing $\lambda/2$
— **genuine additional (asymmetric) equilibria exist for a nonempty set of $b^D$.**

### 1.4 The flagship counterexample, exactly, and why the three verifiers disagreed

$N=3$ ($N-1=2$ free players), $\lambda=1$, $\kappa=3$, $c_T^F(b)=\kappa|b|$, $b^D=0$.
$g_T^{\mathrm{ind}}(z) = \kappa\,\mathrm{sgn}(z) - \tfrac12 z$ (for $z\ne0$; the interval
$[-\kappa,\kappa]$ at $z=0$). This is **strictly decreasing on each of $z>0$ and $z<0$
separately** but has an *upward jump* at the kink (from $-\kappa$ to $+\kappa$), so its
two decreasing branches' ranges **overlap**: branch $z>0$ covers $(-\infty,\kappa)$,
branch $z<0$ covers $(-\kappa,\infty)$, and their overlap $(-\kappa,\kappa)$ is exactly
where multiple free players can land on the same $c$ via different $z$. Solving (T-ind)
exactly (check M1, exhaustive enumeration over all 6 possible ways to partition 2 players
into $\{+,0,-\}$ branches, no grid, no tolerance) gives **exactly two equilibria** (three
labeled solutions, since $(6,-6)$ and $(-6,6)$ are the same equilibrium up to relabeling
the two interchangeable free players):

```
(b1,b2) = (0, 0)      -- attempt1's claimed unique solution
(b1,b2) = (-6, 6)      [= (6,-6) relabeled]  -- verifier 2's counterexample, CONFIRMED
```

Both satisfy $-\tfrac{\lambda}{2}S_T^{-i}\in\partial c_T^F(b^i)$ exactly (residual $0$),
and — since $c_T^F$ is convex and each player's own reduced objective (opponents fixed)
is convex — FOC-satisfaction is genuine global optimality: **these are real Nash
equilibria, not spurious critical points**, exactly as verifier 2 argued.

**Reconciling the three verifiers.** Verifier 1 found the *theoretical* gap
($g_T^{\mathrm{ind}}$'s non-automatic monotonicity) without necessarily constructing an
explicit counterexample. Verifier 2 constructed the exact counterexample above.
Verifier 3 reported "fully CONFIRMED, no subtlety, no counterexample possible." All three
are reconcilable, not in disagreement about the mathematics once the right object is
named: **verifier 3's search — like attempt1's own proof and its own companion script's
N1 check — only ever tested the symmetric-ansatz map (T-sym)**, which genuinely *is*
unconditionally fine (§1.2); it never independently solved the full $(N-1)$-dimensional
joint system or checked $g_T^{\mathrm{ind}}$'s own injectivity. A "no counterexample
found" report from a search that never looked at the object where the counterexample
lives is a true negative about that search, not a valid confirmation of the broader
claim. Verifier 1's theoretical finding and verifier 2's explicit construction correctly
triangulate on the same, real gap; verifier 3's search space was too narrow to see it —
this is not a flaw unique to verifier 3, it is *exactly* attempt1's own blind spot,
inherited.

### 1.5 General-$N$ band, and the sufficient condition for uniqueness — VERIFIED NUMERICALLY (M2, M3, M4)

Independent sympy re-derivation (check M2, not copied from any hand algebra) of the
general "$m$ free players on the positive branch, $N-1-m$ on the negative branch" family:

$$z_+(N,m,b^D) = \frac{4N\kappa - \lambda b^D - 4\kappa m - 6\kappa}{\lambda(N-2)}, \qquad
  z_-(N,m,b^D) = \frac{-\lambda b^D - 4\kappa m + 2\kappa}{\lambda(N-2)},$$

valid ($z_+>0$, $z_-<0$) exactly for $b^D \in \left(\dfrac{2\kappa(1-2m)}{\lambda},\ \dfrac{2\kappa(2N-2m-3)}{\lambda}\right)$.
For $m=1$ this is $\left(-\dfrac{2\kappa}{\lambda},\ \dfrac{2\kappa(2N-5)}{\lambda}\right)$
— at $N=3$: $(-6,6)$, matching §1.4 exactly; the union over valid $m$ has outer extent
$\left(-\tfrac{2\kappa(2N-5)}{\lambda},\ \tfrac{2\kappa(2N-5)}{\lambda}\right)$, which
**grows with $N$** (checked numerically for $N\in\{3,4,5,6\}$, sign-validity and exact FOC
residual, check M2). Sweeping $b^D\in\{2,5.9,6,6.1,10\}$ at $N=3$ (matching verifier 2's
own sweep, check M3, via the exact partition-enumeration method, not a grid): **2
equilibria for every $b^D$ strictly inside $(-6,6)$, merging at the boundary, exactly 1
outside** — reproducing verifier 2's own reported sweep exactly.

The sufficient condition for global uniqueness (§1.3) is independently confirmed (check
M4): with $c_T^F(z)=5z^2/2$ (curvature $5 \gg \lambda/2=0.5$), the exact
partition-enumeration method finds **only** the symmetric solution at every $b^D$ tested,
with the unique closed-form symmetric value matching to machine precision — in sharp
contrast to the kinked case.

### 1.6 Multiplicity is not a kink artifact — a smooth counterexample (new, beyond any verifier's report)

A kink is the sharpest way to break injectivity of $g_T^{\mathrm{ind}}$/$\psi_0$, but not
the only way. Checked here (§2.4/M5/M6) via a smooth, $C^1$, kink-free cost whose
curvature is *above* the relevant threshold near the origin and *below* it in the tails:
the individual/symmetric map develops a genuine interior local extremum, and target
values inside the extremum's range have three roots, not one — multiplicity from pure
curvature-crossing, with no non-differentiable point anywhere. See §2.4 for the full
worked example (done on the $t=0$ side; the identical mechanism is confirmed to apply at
$t=T$ too, via M5's direct non-monotonicity check on $g_T^{\mathrm{ind}}$ for the same
cost family — not separately re-run as a full root count at $T$, to avoid duplicating an
already-verified mechanism).

---

## 2. Proposition I: the actual existence/uniqueness structure

### 2.1 What attempt1 got backwards

Attempt1's boxed claim: (11) [$\psi_0(a^F)\ni\tfrac{\lambda}{2}a^D$] "has a solution for
every $a^D$ iff $c_0^F$ is strictly $\tfrac{\lambda}{2}(N-2)$-strongly convex with
superlinear margin," with the proportional cost (`case (d)`) cited as failing "for large
targets." Verifier 3's exact hand computation is decisive: for the pure proportional cost
$c_0^F(a)=\kappa|a|$ and target $-30$ (i.e. $a^D=-60/\lambda$), the FOC's true root is
$a=66$ **exactly** — attempt1's own committed script reported "MISS" only because its
grid was $[-40,40]$. Re-solving with exact algebraic branch inversion (check M7) rather
than a finite grid: **every tested target solves, including $\pm900$ and $\mp9000$**, and
the target $-30$ root is confirmed at exactly $66.000000$.

The qualitative structure is close to the *reverse* of attempt1's claim: **large
$|a^D|$ has a unique solution; small/medium $|a^D|$ (inside a bounded band around the
kink) has three.** Existence never fails for the proportional cost, at any target.

### 2.2 The corrected three-regime taxonomy — PROVEN

Recall $h_0(a):=c_0^F(a)-\tfrac{\lambda}{4}(N-2)a^2$, so $\psi_0=\partial h_0$.

**(E1) Above threshold, with margin — PROVEN, attempt1's cases (a),(e), unaffected.**
If $h_0$ is convex with superlinear growth at both ends, $\partial h_0$ is surjective
(standard convex-subdifferential fact — Rockafellar) and, if $h_0$ is additionally
*strictly* convex, injective too: **exists and is unique**, for every $a^D$.

**(E2) Below threshold in the sense of finite recession slope — NEW, PROVEN, corrects
attempt1's case (d).** If $c_0^F$ has *finite* one-sided recession slopes
$m_\pm := \lim_{a\to\pm\infty} D^{\pm}c_0^F(a)$ at both ends (i.e. $c_0^F$ grows at most
linearly — includes the proportional cost, $c_0^F\equiv0$, and many other shapes attempt1
never considered), then **$\psi_0$ is always surjective too — existence holds for every
$a^D$, no exceptions.**

*Proof (graph-connectedness, replacing attempt1's hand-wavy necessity paragraph — this is
the actual fix to verifier 1's rigor complaint).* $\partial c_0^F$, as a subset of
$\mathbb R^2$, is the graph of a maximal monotone operator on $\mathbb R$ with convex
compact (interval) values and closed graph; a standard fact for such operators on
$\mathbb R$ is that this graph is a **connected** curve (no gaps — if it had a genuine
jump discontinuity that skipped a value $v$, that $v$ would still be attained, since
monotone operators on $\mathbb R$ have graphs equal to the closure of $\{(a,v): v\in\partial c_0^F(a)\}$,
which is connected by the intermediate-value property of monotone real functions and
their upper/lower envelopes). Subtracting the continuous linear function
$\tfrac{\lambda}{2}(N-2)a$ from the second coordinate is a **shear map** on $\mathbb R^2$,
a homeomorphism, hence preserves connectedness: $\psi_0$'s graph is connected too, so its
*range* (projection onto the second coordinate) is an interval. Since
$D^+c_0^F(a)\le m_+<\infty$ for all $a$, $\psi_0(a)\le m_+-\tfrac{\lambda}{2}(N-2)a
\to-\infty$ as $a\to+\infty$ (using $N\ge3$); symmetrically $\psi_0(a)\to+\infty$ as
$a\to-\infty$. An interval unbounded in both directions is all of $\mathbb R$. $\blacksquare$

Uniqueness within (E2) is **not** automatic: if $c_0^F$ is additionally smooth with
curvature uniformly *strictly below* the threshold everywhere (e.g. $c_0^F\equiv0$;
**not** "at-or-below" -- curvature exactly *at* the threshold is the resonant case (b)
below, $\psi_0\equiv0$, the most degenerate possible), $\psi_0$
is a smooth, strictly *decreasing* (still injective, order-reversing) bijection — unique.
If $c_0^F$ has a kink (the proportional case) or its curvature crosses the threshold
anywhere without a kink (§2.4), $\psi_0$ is **not** injective and multiple symmetric
values can solve the same target.

**(N) Resonant knife-edge — PROVEN, attempt1's cases (b),(c), correctly scoped, preserved.**
Genuine non-existence for large $|a^D|$ occurs *only* in the narrow regime where
$c_0^F$'s growth asymptotically matches the threshold quadratic
$\tfrac{\lambda}{4}(N-2)a^2$ closely enough that $c_0^F$ itself has *finite recession
slope* (no superlinear growth) rather than diverging faster than linear as in (E2) --
$h_0$ need not be bounded (case (c) below has $h_0(a)=\kappa|a|-\tfrac{\lambda}{4}(N-2)a^2\to
-\infty$), only non-superlinear-growing, a correction to this repair's own first-draft
wording independently caught by re-verifier 2. Attempt1's cases (b) [$C=C^*$ exactly, no kink: $\psi_0\equiv0$,
solves *only* $a^D=0$ — with total degeneracy: every $a$ works at that one target] and
(c) [$C=C^*$ plus a kink: $\psi_0\equiv\kappa\,\mathrm{sgn}(a)$, range exactly
$[-\kappa,\kappa]$, genuinely fails for $|a^D|>2\kappa/\lambda$] are both **correctly
analyzed instances of this narrow resonant class** and are preserved unchanged — but
their scope must be read as this specific knife-edge, not "anything at or below
threshold" as attempt1's single "iff" implied.

### 2.3 What this means for attempt1's disjunction

Attempt1's own summary ("the admissible class *is* strictly larger than quadratic… but
there is a real, sharp threshold inequality") was directionally right about *shape* but
wrong about *where the boundary sits and what fails there*. The corrected picture: the
"threshold inequality" attempt1 described is real for **uniqueness**, not existence — and
even for uniqueness, the relevant condition is not "$C>C^*$" in a single number but
"curvature uniformly on one side of $C^*$, or margin above it" (§2.2's E1/E2 split).
Existence genuinely fails only on the measure-zero resonant boundary between E1 and E2 —
a much smaller failure set than attempt1 claimed, and located exactly where attempt1
correctly worked out cases (b)/(c), not where it claimed case (d) failed.

### 2.4 Multiplicity without a kink — smooth curvature-crossing example (VERIFIED NUMERICALLY, M6)

$c_0^F(a) = \kappa(\sqrt{a^2+1}-1)$, $\kappa=3$, $N=3$: smooth ($C^\infty$), convex,
curvature $c_0^{F\prime\prime}(a) = \kappa(a^2+1)^{-3/2}$, equal to $\kappa=3$ at $a=0$
(*above* the threshold $C^*=(\lambda/2)(N-2)=0.5$) and $\to0$ as $|a|\to\infty$ (*below*
threshold). $\psi_0(a) = \kappa a/\sqrt{a^2+1} - 0.5a$ has a genuine **interior** local
maximum at $a=1.51721\ldots$, value $1.74625\ldots$ (sympy-exact critical point; matches
the numerically-found grid maximum to $10^{-3}$), and — by the function's oddness — a
mirror local minimum at $a=-1.51721\ldots$. Root-counting confirms:

```
target = 0.500  ->  3 roots   (a ≈ -6.94, 0.21, 4.88)
target = 1.000  ->  3 roots   (a ≈ -7.95, 0.45, 3.80)
target = 1.746  ->  3 roots, two nearly merging near the local-max value
target = 2.000  ->  1 root
target = 5.000  ->  1 root
```

**Multiplicity is a curvature-crossing phenomenon, not a kink-specific one** — kinks are
the sharpest special case (an infinite/jump curvature crossing concentrated at a point),
but any convex cost whose curvature crosses the relevant threshold generically produces
the same qualitative behavior. This is new content beyond what any of the three
verifiers reported, and it directly informs the unification below: it rules out a
"kinks vs. no kinks" reading of items 1/2 in favor of the sharper "individual-vs-
symmetric-map injectivity" reading.

### 2.5 The intra- vs. inter-equilibrium distinction

$g_0^{\mathrm{ind}}(z) := \partial c_0^F(z) + \tfrac{\lambda}{2}z$ — the individual map at
$t=0$, obtained the same way as (T-ind) but from Lemma 1(i) instead of (ii) — is the
**sum** of a monotone operator ($\partial c_0^F$) and a *strictly increasing* map
($\tfrac{\lambda}{2}\mathrm{id}$), hence **unconditionally strictly monotone for every
$c_0^F$ in the standing class, no exceptions, no threshold** (VERIFIED NUMERICALLY, check
M5, across four qualitatively different cost families including the ones whose
symmetric-reduced map is *not* monotone). This is exactly problem 5's own P1 mechanism
(attempt1 §1.1 already noted this correctly), now shown to survive completely intact in
the free-player setting: **free players are always forced to play identically at $t=0$,
with zero exceptions** — this part of attempt1's framing ("forced, not an extra ansatz")
is fully correct and, if anything, now proven more rigorously.

Consequently, multiplicity at $t=0$ can **only** take the form of *multiple candidate
values for the one shared $a^F$* — i.e. multiple *distinct, mutually exclusive, each
internally-symmetric* equilibria (§2.4's three roots are three different possible
worlds, not three free players disagreeing within one world). At $t=T$, by contrast,
$g_T^{\mathrm{ind}}$ is only *conditionally* monotone (§1.3), so multiplicity there can
take the *stronger* form of free players disagreeing **within a single equilibrium**
(§1.4's $(6,-6)$). Same underlying mechanism, genuinely different qualitative character —
this refinement is stated explicitly because the task asked for exactly this level of
precision (§3).

---

## 3. Theorem U: the unification (item 2, confirmed and sharpened)

The repair brief's hypothesis — that items 1 and 2 might be "the same underlying
phenomenon at the two different endpoints" — is **CONFIRMED**, in a more precise and
more general form than the hypothesis anticipated.

**Theorem U.** At each endpoint $t\in\{0,T\}$ there are two candidate maps: the
*individual* map (one free player's own condition, opponents' realized blocks entering
linearly) and the *symmetric-ansatz* map (the same condition after assuming all free
players share one value). Exactly one of the two is **unconditionally** well-behaved
(monotone/coercive for *every* convex cost in the standing class, no threshold, no
exceptions) at each endpoint, and which one flips between $t=0$ and $t=T$:

| | individual map | symmetric-ansatz map |
|---|---|---|
| **$t=0$** | $g_0^{\mathrm{ind}}=\partial c_0^F + \tfrac{\lambda}{2}\mathrm{id}$ — **unconditional** (sum of two monotone pieces). Forces all free players to agree, always. | $\psi_0 = \partial c_0^F - \tfrac{\lambda}{2}(N-2)\mathrm{id}$ — **conditional**. Governs whether/how-many shared values exist (§2). |
| **$t=T$** | $g_T^{\mathrm{ind}}=\partial c_T^F - \tfrac{\lambda}{2}\mathrm{id}$ — **conditional**. Governs whether free players *can* legitimately disagree (§1). | $\psi_T = \partial c_T^F + \tfrac{\lambda}{2}(N-2)\mathrm{id}$ — **unconditional** (sum of two monotone pieces, one strict). Exactly one symmetric value always exists. |

The pattern: **whichever map has the coupling term entering with a $+$ sign is the
unconditional one**, and it is a $+$ for the individual map at $t=0$ but a $+$ for the
*symmetric-ansatz* map at $t=T$ — a diagonal flip traceable directly to problem 5's own
Lemma 1(i) [$t=0$, giving $+\tfrac{\lambda}{2}S_0^{-i}\in\partial c_0^F$] vs. Lemma 1(ii)
[$t=T$, giving $-\tfrac{\lambda}{2}S_T^{-i}\in\partial c_T^F$] sign difference, composed
with the *further* relative sign flip that "individual" and "symmetric-ansatz" pick up
when you go from "coupling to $N-2$ *other* free players" (symmetric-ansatz) to
"coupling to the aggregate *including yourself*" (individual) — the same $N-2$ vs.
"self-inclusive aggregate" bookkeeping distinction problem 5's own P1 argument already
turns on.

**Consequence, stated as the corrected single theorem replacing attempt1's two separate
Propositions:**

> For $N\ge3$, at *each* endpoint of the free-player block-trading game, exactly one of
> {existence of a fully-symmetric equilibrium value, forced agreement among free players}
> holds unconditionally for every convex cost in the standing class, and the *other*
> property is conditional on the cost's curvature relative to a threshold ($\lambda/2$ at
> $t=T$, individual; $\tfrac{\lambda}{2}(N-2)$ at $t=0$, symmetric-ansatz). Below/crossing
> that threshold, the conditional property fails not by producing *non-existence* but by
> producing **multiplicity** — of two different flavors (inter-equilibrium at $t=0$,
> intra-equilibrium at $t=T$) traceable to which property was already unconditionally
> guaranteed at that endpoint. Genuine non-existence is confined to a *third*, narrow,
> resonant regime (only identified and only possible on the $t=0$ side, since $\psi_T$'s
> unconditional coercivity leaves no room for a resonant failure at $t=T$ — see remark
> below) where the conditional map's growth exactly cancels against the threshold.

**Remark (a T-side resonance too, but a purely degenerate one).** There is a $t=T$
analogue of the $t=0$ resonant class: if $c_T^F(z)=\tfrac{\lambda}{4}z^2$ *exactly*
(curvature exactly $\lambda/2$ — problem 5's own terminal magic constant!), then
$g_T^{\mathrm{ind}}(z)\equiv0$ identically (VERIFIED NUMERICALLY, check M8: max deviation
from $0$ is exactly $0.0$ over $z\in[-1000,1000]$). This is not a failure of existence
(the symmetric branch via $\psi_T$ is completely unaffected, since $\psi_T$'s good
behavior is unconditional) — it is the **most severe possible form of non-uniqueness**:
every free player's individual FOC becomes vacuous, so *any* combination of blocks
summing to $-b^D$ is an equilibrium, a whole $(N-2)$-dimensional continuum, not just
finitely many. This is a striking, independently-discovered illustration of the same
mechanism sitting exactly at the boundary between the "always monotone" and "possibly
non-monotone" regimes of Theorem U — worth flagging as a curiosity, though it is a
measure-zero coefficient choice, not a generic phenomenon.

---

## 4. Consequences for §5 (player $N$'s own residual rigidity) — gap G2 sharpened, not closed

Attempt1 §5 derives $c_0^D(z)=\tfrac{\lambda}{2}(N-1)\int_0^z\Phi(w)\,dw$ where
$\Phi:a^D\mapsto a^F$ is "the implicit solution of (11)," flagging its well-definedness
as an unverified assumption (gap G2). This repair sharpens — but does not close — that
gap:

- $\Phi$ **is** a genuine, well-defined, single-valued function exactly in regime (E1)
  (above threshold with margin) and in the smooth/no-curvature-crossing sub-case of
  regime (E2) (§2.2).
- $\Phi$ is **provably not single-valued** — a genuine multi-valued correspondence, with
  the multiplicity occurring for a real, nonempty band of $a^D$ — in the kinked or
  curvature-crossing sub-case of (E2), **including the proportional cost**, which
  attempt1's own §6 (relation to Brunnermeier–Pedersen / Carlin–Lobo–Viswanathan /
  Schöneborn–Schied) explicitly discusses as the economically most natural predator
  cost. This is a concrete strengthening of G2 from "unverified" to "known to fail for
  the leading economic example," and it means §5's own coupling result should be read as
  conditional on the free players' cost being in the well-behaved sub-class — a strictly
  narrower, more honest scope than attempt1's own PARTIAL rating already signaled, but
  now for a specific, identified reason rather than a generic hedge.

Gap G2 as originally stated (surjectivity of $x^D\mapsto a^D$) is **untouched by this
repair** — it is a different question (about the map from inventories to induced
blocks, not about the free players' own reaction function) and remains exactly as
flagged: **STILL-OPEN.**

### Consequence for §6's economic discussion

Attempt1 §6 item 1 claimed Proposition T shows predators "genuinely face no rigidity
constraint at all" on the unwind side. This needs a one-clause correction, not a
retraction: predators face no *existence* constraint (any convex cost gives *a* genuine
equilibrium), but a kinked or otherwise non-strongly-convex shared predator cost can make
the *unwind-stage outcome itself* multiple and coordination-dependent (verifier 2's
$(6,-6)$ vs. $(0,0)$ are both rational, both stable, and represent qualitatively
different market outcomes — one where predators net out, one where they actively take
opposite bets on the unwind). This is, if anything, a more interesting economic finding
than attempt1's original one: **tractable predator costs may buy existence for free but
can leave the actual behavior of the predator pool genuinely indeterminate** — a
first-principles candidate explanation for why the cited papers' own equilibrium
constructions default to strictly convex (quadratic) costs even on the side where this
repair shows existence never required it.

---

## 5. Items 3–6

### 5.1 Item 3 — the missing §3.3 forward reference

Attempt1 §1.2 twice invokes "§3.3" to justify restricting free players to zero terminal
cost ("Case A") as "losing no generality of consequence." Grep-confirmed (as verifier 3
found): no §3.3 exists anywhere in the document. Per the task's own guidance and given
that attempt1 §4 never actually invokes a nonzero $g^F$ (Case B), the honest fix is
**explicit rescoping, not a retroactive proof**: **every result in attempt1.md and in
this repair is scoped to Case A (zero terminal cost for free players) only.** The claim
that this "loses no generality of consequence" is **withdrawn as unsupported** — a
general terminal cost $g^F$ would introduce a genuine subgradient self-consistency
requirement (the subgradient $\eta^F$ of $g^F$ depends on $X^F_T$, which is itself an
output of the equilibrium being solved for — a fixed-point condition, not a constant),
and nothing in attempt1.md or this repair analyzes it. This is a real scope limitation,
newly and explicitly acknowledged, not a gap that has been closed.

### 5.2 Item 4 — quantifier substitution

Attempt1 §1.2 commits to testing existence "for every $x\in\mathbb R^N$," matching
problem 5's own Theorem R quantifier. But Proposition D (attempt1 §3, unaffected by this
repair) means free players' blocks never depend on $x^F$ at all — so the entire weight of
that quantifier rests on whether $x^D\mapsto a^D/b^D$ (the distressed player's *own*
flow-pinning map) is onto $\mathbb R$, which is exactly gap G2, flagged in attempt1 as
"plausible by direct analogy" and **still unverified** (§4 above). Accordingly:
**every existence/uniqueness claim in attempt1 §4 and in this repair's Theorems T′, I′,
and U should be read as claims about "for every $a^D,b^D\in\mathbb R$" (established
here), not "for every $x\in\mathbb R^N$" (would additionally require G2 closed).** This
downgrade is stated explicitly here, superseding attempt1's own "PROVEN"/"VERIFIED
NUMERICALLY" framing wherever it implicitly suggested the stronger, $x$-quantified
claim. No progress on closing G2 itself was made in this repair round (it is a
genuinely separate question from the multiplicity issue that motivated this repair) —
verifier 1's sharpening (the free-players'-response map $\Phi$ is generically nonlinear
once $c_0^F$ isn't quadratic, and is now additionally known to be multi-valued in the
kinked/curvature-crossing sub-case — §4 above) stands as the clearest statement of the
obstruction. **G2 remains STILL-OPEN.**

### 5.3 Item 5 — N1 script narrative mismatch

Attempt1's prose blamed "finite-grid edge misses at the largest targets" for N1's `MISS`
entries. The actual N1 output (re-run and inspected directly for this repair) shows
`MISS` at targets $-1$ and $+1$ specifically — not the largest swept targets — for both
the pure-proportional and quadratic-plus-kink terminal families. **The real cause**
(confirmed by direct inspection of the script's own `subgrad_quad_plus_kink` helper): the
kink's true subdifferential *interval* $[-\kappa,\kappa]$ is represented, for the purpose
of the numerical sweep, by the single value $\{0\}$ at the grid point $b=0$; nearby grid
points evaluate to values close to $\pm\kappa$, so a naive sign-change/nearest-point
search never lands inside $(-\kappa,\kappa)$ even though $b=0$ genuinely solves the
set-valued inclusion for *any* target in that interval. This repair's check M7 fixes the
diagnostic (exact branch inversion plus explicit interval-membership testing for the
kink) and confirms **every** target solves, including $-1$ and $+1$, with exact-zero
residual — the underlying Proposition T *existence* claim (§1.2 above) was never in
doubt; only N1's own narrative describing its output was wrong, exactly as item 5
diagnosed.

### 5.4 Item 6 — citations

**(a)** The reference list's "P. Carlin" is corrected to **B. Carlin** (Bruce Ian Carlin;
confirmed via Rice University, UCLA Anderson, and the paper's own PDF byline).

**(b)** The Schöneborn–Schied citation, inherited uncritically from the area10 survey
document, cited the paper as *Finance and Stochastics* 13 (2009) 181–204 — this is a
**venue/title mismatch**: that journal entry is a *different* Schöneborn paper ("Risk
aversion and the dynamics of optimal liquidation strategies in illiquid markets," a
single-investor HJB/PDE problem, not about predatory trading or multiple competitors at
all). The actual stealth-vs-sunshine/predatory-trading paper, per dblp's complete listing
of Schöneborn's publications, was never formally journal-published — it exists as an
SSRN/MPRA/EFA-2008 working paper. Corrected below (§ References). This citation is used
only for motivation/commentary (attempt1 §6), never load-bearing for any proof; the fix
is a correction, not a proof-affecting change. The same fix is applied separately, as
its own final step, to `papers/market_dynamics_survey_area10.md` on branch
`survey/area10-predatory-credit-latency-rates-hedging` (not part of this branch's diff).

---

## 6. Updated honest accounting

**SUPERSEDED by this repair (attempt1's own text unedited, corrected here):**
  - §4.1 Proposition T ("unique equilibrium for any convex cost") — REFUTED AS STATED;
    replaced by Theorem T′ (§1): existence unconditional, uniqueness conditional on
    $g_T^{\mathrm{ind}}$'s injectivity, explicit counterexample and general-$N$ band
    reproduced and extended.
  - §4.2 Proposition I (the boxed iff) — REFUTED AS STATED; replaced by the three-regime
    taxonomy of §2 (E1/E2/N), with a real proof (graph-connectedness) of the previously
    unproven E2 existence direction, and the qualitative reversal (large targets safe,
    small/medium targets multiple) established and verified.
  - §5's coupling derivation — narrowed (not overturned): $\Phi$ is now known to be
    genuinely multi-valued in a specific, economically central sub-case (§4 above).
  - §6 item 1's "no rigidity constraint at all" — narrowed to "no existence constraint,
    but a real uniqueness/coordination consideration" (§4 above).
  - §1.2's "§3.3 shows Case A loses no generality" — withdrawn as unsupported; explicit
    Case-A-only rescoping substituted (§5.1).

**CONFIRMED, and now on firmer footing than attempt1 itself established:**
  - §1.1's re-confirmation of problem 5's model (hard-constrained, shared cost) —
    unaffected.
  - §2's inherited FOCs, no-interior-jumps, single-leg reduction — unaffected.
  - §2.3's interior ODE re-derivation (S1/S2) — unaffected, not touched by this repair.
  - §3's Proposition D (decoupling) — unaffected, and now load-bearing for Theorem U's
    clean $2\times2$ structure.
  - The "all free players play identically at $t=0$, forced not an ansatz" claim — now
    proven fully unconditionally (§2.5), stronger than attempt1's own framing suggested,
    since attempt1 never separately checked whether the *same* claim could fail at $t=T$
    (it can, and does — §1).

**Gaps, updated:**
  - (G1) unchanged (adapted/predictable-time equilibria) — STILL-OPEN.
  - (G2) sharpened, not closed (§4) — STILL-OPEN, now with a concrete example of where
    $\Phi$ fails to be single-valued.
  - (G3) unaffected by this repair (uniqueness-ansatz gap that attempt1 flagged is, in a
    real sense, exactly what this repair resolves for the *terminal* side — the
    "asymmetric free-player equilibrium" attempt1's own G3 worried about is now proven
    to exist, for a real set of $b^D$; G3 as originally posed is therefore CLOSED in the
    "yes, it can happen" direction at $t=T$, and CLOSED in the "no, it cannot happen" at
    $t=0$ (§2.5), so it can be removed from the open list; NEW gap (G6) below replaces
    it with the more precise remaining question.)
  - (G4), (G5) unchanged.
  - **(G6, new)** A fully general (necessary-and-sufficient, for *arbitrary* convex
    costs, not just the piecewise-linear and one smooth example worked here) closed-form
    characterization of when $g_T^{\mathrm{ind}}$/$\psi_0$ fail to be injective is not
    established — the sufficient conditions of Theorems T′/I′ are proven rigorously, and
    two structurally different counterexample families (kink, smooth curvature-crossing)
    are verified, but the boundary of the phenomenon in full generality (e.g., could a
    cost with curvature *never* crossing the threshold but with an unbounded number of
    small oscillations produce multiplicity by an entirely different route?) is
    CONJECTURED-consistent but not proven. Flagged honestly as STILL-OPEN, of
    secondary importance to G1/G2.

**Calibration.** The repair brief's own framing — "resolve the three-way disagreement
with a real, independently-rechecked resolution" — is met: verifier 2's counterexample is
reproduced exactly and generalized (general-$N$ band, smooth analogue); verifier 3's
"no counterexample" is explained, not dismissed; verifier 1's theoretical gap is shown to
be the *same* gap verifier 2 found concretely, and is fully closed with a clean
sufficient-and-largely-necessary condition (Theorems T′, I′). The unification hypothesis
(item 2) is not just confirmed but sharpened into a genuine theorem (Theorem U) with a
mechanical explanation (the Lemma 1(i)/(ii) sign flip, composed with the individual-vs-
symmetric-ansatz bookkeeping flip) — this is the kind of "redo the actual subdifferential
algebra term by term" progress this project's house rules call for, matching attempt1's
own stated aspiration more completely than attempt1 itself achieved.

---

## References

- This repo, `notes/problem16_predatory_rigidity/attempt1.md` — the document this repairs;
  cross-referenced throughout, not edited.
- This repo, `notes/problem5_nplayer_execution/attempt1.md` — Rigidity Theorem R and its
  proof apparatus (Lemmas 1–3), re-read directly (not paraphrased) as the primary source
  for every inherited claim used above (§1.1, §1.3, §2.1 of attempt1; Lemma 1(i)/(ii),
  Lemma 2(c), Lemma 3's P1–P4).
- `papers/market_dynamics_survey_area10.md` (branch
  `survey/area10-predatory-credit-latency-rates-hedging`), §2.
- M. Brunnermeier, L. Pedersen, *Predatory Trading*, J. Finance 60(4) (2005) 1825–1863.
- B. Carlin, M. Lobo, S. Viswanathan, *Episodic Liquidity Crises: Cooperative and
  Predatory Trading*, J. Finance 62(5) (2007) 2235–2274. [name corrected from attempt1's
  "P. Carlin" — item 6a]
- T. Schöneborn, A. Schied, *Liquidation in the Face of Adversity: Stealth vs. Sunshine
  Trading*, SSRN working paper (also circulated as an MPRA paper and presented at EFA
  2008); **not** *Finance and Stochastics* 13 (2009) 181–204, which is a distinct
  single-investor paper by Schöneborn (correction to attempt1's citation — item 6b).
- S. Campbell, M. Nutz, *Optimal Execution among N Traders with Transient Price Impact*,
  arXiv:2501.09638v2, Math. Finance (2026) — underlying problem 5's model, inherited
  unchanged here.
- R. T. Rockafellar, *Convex Analysis*, Princeton University Press (1970) — standard
  facts on maximal monotone operators on $\mathbb R$ (connectedness of the graph,
  surjectivity of the subdifferential of a superlinear convex function) used in §2.2's
  proof.

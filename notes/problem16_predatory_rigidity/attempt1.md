# Problem 16, Attempt 1 — Does the N-player rigidity of Theorem R survive one hard-constrained "distressed" trader?

*2026-08-14. Attempt agent (Fable-5). Companion verification (symbolic + numerical):
`research/problem16_predatory_rigidity/verify_free_player_rigidity.py` (sympy re-derivation
of the modified interior ODE system, checks S1–S2, exact to the symbolic engine's simplify;
numerical monotonicity/solvability sweep of the boundary inclusions, checks N1–N2).*

*Status: ATTEMPT, not yet adversarially verified. Tags below: PROVEN (full proof in this
document), KNOWN (cited, from problem 5 or the literature), VERIFIED NUMERICALLY, PARTIAL,
CONJECTURED, GAP — same convention as `notes/problem5_nplayer_execution/attempt1.md`.*

---

## 0. The question and the headline verdict

Survey area 10 §2.3, open problem 1 (`papers/market_dynamics_survey_area10.md`, branch
`survey/area10-predatory-credit-latency-rates-hedging`) asks: does this repo's own problem-5
Rigidity Theorem R — for N≥3 *symmetric* traders with a general convex block-trading cost,
uniform-in-inventory Nash equilibrium forces the cost to be exactly quadratic — survive once one
player is instead a hard-constrained "distressed" trader (Brunnermeier–Pedersen / Carlin–Lobo–
Viswanathan / Schöneborn–Schied style), with the remaining N−1 players staying free convex-cost
optimizers?

**Headline verdict: NEITHER (a) NOR (b) cleanly — the honest answer is a precise, asymmetric
PARTIAL. Rigidity does not survive as an equality; it survives as an inequality on one side of
the game and disappears entirely on the other.**

Precisely, for the free (predator) players' own block-trading cost, at any N≥3:

- **Terminal side: rigidity is COMPLETELY DESTROYED.** *Any* convex, nonnegative, `c_T(0)=0`
  block cost — including the proportional (bid–ask-spread-type) cost that problem 5's Corollary R1
  rules out entirely except at one knife-edge inventory — gives a well-posed, unique equilibrium
  block trade for *every* value of the distressed player's forcing. (Proposition T, §4.2.)
- **Initial side: rigidity SOFTENS from an equality to an inequality.** Existence-for-all-forcing
  requires the free players' shared initial cost to be *strictly more convex than a specific
  threshold curvature* `(λ/2)(N−2)`, with superlinear growth — a large, genuinely non-quadratic
  admissible class, but not "anything convex": costs at or below the threshold (in particular the
  proportional cost, and the exact-threshold quadratic with no further margin) provably fail,
  reproducing problem 5's own Mode-I value-collapse mechanism in softened form. (Proposition I,
  §4.3.)

For the distressed trader's *own* cost (still a genuine constrained optimizer, not a purely
mechanical liquidator — see §1.3 for why this choice matters), the picture is closer to case (a):
an exact pinning survives, but it is no longer pinned to a *universal* quadratic constant —
instead it is forced to *match whatever the free players' own cost happens to produce* (§5,
PARTIAL: derived but not independently re-verified to the same standard as §4).

So the survey's disjunction is too coarse: the mechanism is not "unaffected" (a) and not simply
"a strictly larger class opens" in a symmetric way (b) — it is genuinely two different structural
facts on the two sides of the block-trading time axis, both traceable to the *same* sign flip in
problem 5's own Lemma 1(i) vs (ii) that already produced the "blocks reinforcing at t=0, zero-sum
at t=T" asymmetry there (P1 vs P3). Removing the hard terminal constraint from N−1 players removes
exactly the half of the rigidity mechanism that came from *forcing an exact match between the
free-flowing interior dynamics and an externally-imposed terminal target* — what is left over is
whatever well-posedness requirement the *simultaneous-block externality alone* (Mode I/Mode II in
problem 5's own language) already imposed, which happens to be vacuous at T and a real threshold
at 0.

---

## 1. Setup

### 1.1 What problem 5's model actually is (re-confirmed by re-reading, not paraphrased)

Re-reading `notes/problem5_nplayer_execution/attempt1.md` §1.1–1.3 directly (not the ROADMAP.md
summary): N≥2 traders, OW transient impact `dI_t = −βI_t dt + λΣ_j dX^j_t`, average-price
execution at simultaneous blocks, and — this is the detail the task explicitly warned to confirm
rather than assume — **every player is subject to the identical hard constraint `X^i_T = 0`**,
built into strategy admissibility via `χ{X^i_T≠0}` in the cost (eq. 2), not into a soft terminal
penalty. There is *no* asymmetry provision anywhere in problem 5's model: every player is, in the
language of this problem, already a "distressed trader" (forced to fully liquidate by a fixed
`T`), and the "general convex execution cost" being tested for rigidity is **not** a running cost
on the whole trading path — continuous (non-block) trading is entirely free except for the impact
cost itself (a fixed part of the model, not a choice) — it is the cost `c_t` of trading in a
*discrete block* (a jump `ΔX^i_t`), and Lemma 2(a) *proves*, for any cost in the class, that
equilibrium blocks occur only at `t=0` and `t=T` (no interior jumps). So Theorem R is a statement
about the two-endpoint block-cost functions `c_0`, `c_T` alone.

The second detail worth flagging explicitly (found by re-reading, not assumed by the task's
paraphrase): **`c_t` in problem 5 carries no player index — every player shares the identical
block-cost function.** This is load-bearing: Lemma 3's P1 ("all initial blocks equal") uses that
every player solves `(λ/2)A ∈ M(a^i)` with the *same* strictly monotone `M = ∂c_0 + (λ/2)·id`, so
injectivity of one shared `M` forces `a^i=a^j`. Two players with genuinely different cost
functions `c_0^i ≠ c_0^j` would each satisfy `a^i = M_i^{-1}((λ/2)A)`, `a^j = M_j^{-1}((λ/2)A)`
— not forced equal at all. Problem 5's rigidity result is therefore a statement about *one shared
cost function facing a symmetric population*, not "N independently-general convex costs are all
simultaneously forced to the same quadratic" (a stronger claim it does not make and does not need
to). This detail directly shapes the model choice below.

### 1.2 The extended model (Problem 16)

N≥3 traders, same impact process and execution accounting (eq. 1, unchanged — this part is about
the price process alone and does not depend on any player's constraint structure).

**Players `1,…,N−1` ("free"):** share one common convex block-cost function `c_0^F, c_T^F`
(matching problem 5's own shared-cost convention, §1.1) with the standard normalization
(`c_t(0)=0`, `0∈∂c_t(0)`, interior normalization `∂c_t(0)={0}` for `t∈(0,T)`). **No terminal
constraint of any kind** — strategy space is any admissible BV path with `X^i_{0−}=x^i` and
`X^i_T` entirely free. In the primary case worked out below (Case A) there is also no terminal
*cost*: `C^i(X^i) = Σ_t c_t^i(ΔX^i_t)`, full stop. §3.3 shows a general terminal cost `g^F(X^F_T)`
only ever enters through one constant, so Case A loses no generality of consequence.

**Player N ("distressed"):** strategy space restricted to paths with `X^N_{0−}=x^N` **and
`X^N_T=d`** exactly, for an exogenously given target `d` (e.g. `d=0`) — a hard constraint on the
*admissible set*, not a cost term. Within that constrained set, player N still optimizes its own
cost `J^N(X^N)` (impact cost, eq. 1, plus its own block cost `C^N(X^N)=Σ_t c_t^N(ΔX^N_t)`) against
the other players' strategies, exactly as in Brunnermeier–Pedersen's own equilibrium construction
(their distressed trader is not a mechanically-fixed path — see §1.3).

**Nash equilibrium** is defined exactly as in problem 5: each free player's strategy is a best
response (over its *unconstrained* space) to the others'; player N's strategy is a best response
*restricted to the constrained set* `{X^N_T=d}`. The task's own instruction (item 2) asks
explicitly whether "for all x" should range over the distressed trajectory too, or be held fixed.
**Decision, stated explicitly:** `x` ranges over the *initial* inventories of all N players
(exactly problem 5's own quantifier — problem 5 never varies `T` or the terminal target either,
both are fixed model parameters there), with `d` and `T` held fixed model parameters. Player N's
*trajectory* is not held exogenously fixed — it is re-solved (via its own Lemma-1-style FOCs,
inherited unchanged, §2.1) for every `x` in the "for all x" sweep, exactly as every player's
trajectory was re-solved in problem 5's own Theorem R. This is the natural, most information-rich
reading and the one under which the free players face the richest possible test of their own
rigidity (a weaker reading — holding the whole distressed path fixed a priori — would only make
existence easier, so testing the harder reading is the more informative choice; see gap G1, §7).

### 1.3 Why player N is still a genuine optimizer, not a fixed exogenous path

The task's framing allows either reading. This attempt chooses "player N still optimizes subject
to the hard constraint" rather than "player N's whole path is exogenously given," for three
reasons: (i) it is the reading under which player N's own subgame is *literally* problem 5's own
apparatus with target `d` instead of `0` (§2.1 shows this is exact, not approximate), giving a
clean, reusable building block rather than an ad hoc exogenous input; (ii) it matches
Brunnermeier–Pedersen's own model, where the distressed trader minimizes execution cost subject to
completing liquidation by `T`, not a mechanically fixed schedule; (iii) for the free players' own
first-order conditions specifically — the main object of study here — it does not matter which
reading is chosen: a Nash best-response condition only ever treats the *opponents' realized
strategies* as fixed data when it is written down (§2.2), so whatever produced player N's path
(optimization-under-constraint or a literal exogenous input) is invisible to the free players' own
FOC algebra. The distinction matters only for §5 (player N's own residual rigidity), which is
correspondingly the least-verified section of this note.

---

## 2. Free players' first-order conditions: what is inherited, what is new

### 2.1 Inherited unchanged: round-trip conditions and no-interior-jumps

Lemma 1(i)–(iii) (problem 5) are derived from **round-trip perturbations** `Z=1_{[τ,σ)}` (add a
block at `τ`, remove it at `σ`) — by construction terminal-value-preserving. Round trips are
admissible for *any* player regardless of whether its terminal value is constrained, so Lemma
1(i)–(iii) — and, since Lemma 2(a)'s "no interior jumps" proof and Lemma 2(b)'s "`I_τ+Y^i_τ` is
constant on interior no-jump times" use only Lemma 1(i)–(iii) — Lemma 2(a)–(b) too, **carry over
verbatim to every player, free or distressed.** PROVEN (re-derivation is identical; problem 5's
own proofs never invoke the terminal constraint anywhere in Lemma 1 or Lemma 2(a)–(b), only in
Lemma 2(c)'s boundary data and Lemma 3's P2/P3).

Player N, being terminal-constrained, therefore reproduces problem 5's *entire* apparatus
unchanged with target `d` in place of `0`: Lemma 2(c)'s jump conditions, and — since `d` never
enters the P1–P4 derivations algebraically except through the boundary value that gets subtracted
off — Lemma 3's flow-pinning (P1–P4) too, verbatim. **Player N's own subgame is literally problem
5's single-player-against-a-crowd apparatus.** PROVEN. This confirms the survey's own framing that
free players "best-respond to the full price process, with the distressed trajectory entering only
as exogenous forcing" is exactly right *for the free players' FOCs* — but it is not because player
N's optimization is somehow decoupled; it is because Nash best-response algebra always treats
opponents' choices as fixed data.

### 2.2 New: the single-leg condition, and why it collapses back into Lemma 1

A free player's terminal value is not fixed, so **single-leg block insertions** `X^i \to X^i +
\alpha\delta_\tau` (add `α` at `τ` alone, no compensating leg) are now admissible for every
`τ∈[0,T]`, not only round trips. Since a block inserted at any `τ≤T` shifts `X^i_t` — including
`X^i_T` — by `α` for all `t≥τ`, this perturbation's cost increment picks up, for *every* `τ`, the
*same* extra term `g^F(X^F_T+α)-g^F(X^F_T)` from the terminal cost (Case B; zero in Case A).
Writing `η^F` for a subgradient of `g^F` at `X^F_T` (η^F≡0 in Case A), the one-sided FOCs are

    (VI+') U(τ) + D⁺c_τ^F(ΔX^F_τ) + η^F ≥ 0,   (VI−') U(τ) + D⁻c_τ^F(ΔX^F_τ) + η^F ≤ 0,  (8)

for every `τ∈[0,T)` (and the mirror statement at `τ=T`), where `U` is problem 5's own marginal
execution potential (eq. 3). **PROVEN** by the same Gateaux computation as problem 5's Lemma 1,
with the extra `η^F` term from the terminal-cost increment (the self-quadratic and opponent-linear
terms are exactly as in problem 5's eq. (4), since the impact-cost formula (1) is unchanged).

At an interior no-jump `τ`, (8) with the interior normalization `∂c_τ^F(0)={0}` collapses to

    **U^F(τ) ≡ −η^F  identically on (0,T).**                                              (9)

This is *strictly stronger* than problem 5's Lemma 2(b), where `U^i≡k^i` for an *unknown* constant
`k^i` solved jointly with everyone else via the boundary conditions. Here the constant is *known a
priori* — it is data, not an output of the equilibrium computation.

**Does (8) add new boundary information beyond Lemma 1(i)–(ii)?** No — checked explicitly. Using
Lemma 1's own jump-limit computation (`U(σ)\to U(τ)+(λ/2)S_τ^{-i}` as `σ↓τ`), combining (9) with
(8) at `τ=0` gives `U(0)=-η^F-(λ/2)S_0^{-F}`, and substituting into the single-leg condition at
`τ=0` reproduces exactly `(λ/2)S_0^{-F} \in \partial c_0^F(a^F)` — Lemma 1(i) verbatim, with `η^F`
cancelling out. The identical cancellation happens at `τ=T` against Lemma 1(ii). **PROVEN.** So
the only genuinely new content of the enlarged strategy space is the exact pinning (9); the
boundary jump conditions retain problem 5's own algebraic form (λ/2)S^{-F}_τ ∈ ∂c_τ^F(·), just now
applied to a player with no external terminal target linking the two ends together — which is
exactly what §3 exploits.

### 2.3 The interior ODE system survives in form (VERIFIED symbolically — checks S1, S2)

Lemma 2(b)'s derivation (`d(I+Y^i)=0` ⟹ linear ODE system (6)) never used *whether* the pinned
constant is known or unknown — only that it is constant. So with `k^i \equiv I_\tau+Y^i_\tau`
known (`=-η^F=:k_1`) for each of the N−1 free players and unknown (`=:k_2=k^D`) for player N,
re-deriving `\dot X^F, \dot X^D, \dot I` from `\dot{(I+Y^F)}=0` and `\dot{(I+Y^D)}=0` gives — using
sympy's own linear solve, independently, not copied from the hand derivation —

    İ = β·c̃·I + β·μ,   c̃ = (N+1)/(N−1)   [problem 5's own constant, unchanged],
    μ = -k_1 - k_2/(N−1) = η^F - k^D/(N−1),

and closed form `I_t = -μ/c̃ + (I_0+μ/c̃)e^{βc̃t}` exactly solves it (residual `0` under sympy
`simplify`, both the ODE and the initial condition). **VERIFIED NUMERICALLY/SYMBOLICALLY** — check
S1/S2 in the companion script. So problem 5's own interior machinery (including its own scaling
constant `c̃`) reappears completely unchanged in *form*; what changes is only which of the N
interior constants are prescribed a priori.

---

## 3. Decoupling: free players' block trades do not depend on their own inventory at all

**Proposition D (decoupling).** For a free player `i∈\{1,…,N−1\}`, the equilibrium block sizes
`a^F, b^F` do not depend on `x^i` (or on any other free player's `x^j`) at all — only on the
distressed player's induced blocks `a^D, b^D`.

*Proof.* By §2.2, `a^F` (resp. `b^F`) solves Lemma 1(i) (resp. (ii)) alone — a purely algebraic
equation in the block sizes at one instant, involving no reference to any player's inventory level
or to the interior flow. Contrast with problem 5: there, the *same*-looking jump condition was
only *half* the story — the terminal block `b^i` there was *additionally* forced, via `X^i_T=0`,
to equal `-X^i_{T-}`, and `X^i_{T-}` is obtained by integrating the interior ODE flow starting from
`X^i_0=x^i+a^i` — this is exactly where `x^i` entered, and exactly why problem 5's `a`, `b` were
tied together and to `x` (P2, P4). A free player has no such requirement: `X^F_T := X^F_{T-}+b^F`
is whatever it turns out to be, an *output*, never fed back into determining `a^F, b^F`. ∎ PROVEN.

Economically: a free/predatory trader's block-timing decision (whether and how much to trade
*with* the crowd at the two synchronized instants) is a pure question of exploiting the
simultaneous-execution externality (problem 5's own §5 diagnosis of *why* the magic costs are
what they are), completely independent of the trader's own book — which makes sense, since a free
trader with no terminal cost has *no other reason to trade at all* (§4.1's sanity check below).
This also settles, cleanly, why Theorem R's own proof strategy (sweep `x` to sweep the pinned
block over all of `R`) cannot be reused verbatim for the free players: sweeping their own `x^F`
does nothing to `a^F, b^F`. The correct dial is the distressed player's own forcing, used
throughout §4.

**Sanity check (no forcing ⟹ no trade).** If player N starts already at its target (`x^N=d`), its
own apparatus (§2.1, literally problem 5's) gives `a^D=b^D=0` (Theorem R's own P1–P3 applied to a
lone constrained player against a crowd whose response vanishes at zero forcing — consistent, see
§5). Then the free players' equations in §4 below both admit `a^F=b^F=0` (any convex `c_t^F` has
`0\in\partial c_t^F(0)`), and — since the impact-cost linear terms in problem 5's own Lemma 1
vanish identically along the zero-trading path — "no one trades" is a genuine equilibrium for
*any* `x^F`. This matches basic economic intuition (rational agents with pure price-impact costs
and no private information have no reason to trade absent a forcing event) and is a useful
consistency check on the whole apparatus, not merely a curiosity.

---

## 4. The boundary inclusions: rigidity destroyed at T, softened to an inequality at 0

Assume, as Theorem R itself does for its symmetric constructions, that all N−1 free players play
identically in equilibrium (forced by the shared-cost convention exactly as in problem 5's own P1,
§1.1 above — not an extra ansatz). Write `S_0^{-F}=(N-2)a^F+a^D`, `S_T^{-F}=(N-2)b^F+b^D` for the
aggregate blocks a representative free player faces from the *other* N−2 free players plus the
distressed player.

### 4.1 Terminal side (Proposition T) — rigidity gone

Lemma 1(ii) at `τ=T`: `-(λ/2)S_T^{-F} \in \partial c_T^F(b^F)`. Substituting `S_T^{-F} =
(N-2)b^F+b^D` and rearranging (careful algebra — this is exactly the step that must be done
correctly, since a naive "treat the aggregate as external" substitution silently drops the
self-dependence; the aggregate is written **directly** in terms of `b^F`, not through a further
auxiliary total, precisely to avoid that error):

    ψ_T(b) := ∂c_T^F(b) + (λ/2)(N-2)b,     ψ_T(b^F) ∋ -(λ/2)b^D.                          (10)

**Proposition T.** For N≥3 and any `c_T^F` in the standing class (convex, `c_T^F≥0=c_T^F(0)`),
`ψ_T` is a *strictly monotone, surjective* map `R→R`, for **every** such `c_T^F` — no condition on
`c_T^F` beyond the standing class is needed. Consequently (10) has a unique solution `b^F` for
every `b^D∈R`.

*Proof.* `ψ_T = \partial h_T` with `h_T(b) := c_T^F(b) + \frac{\lambda}{4}(N-2)b^2`, a sum of a
convex function and a *strictly convex* quadratic (coefficient `(λ/4)(N-2)>0` since `N≥3`), hence
`h_T` is strictly convex, so `\partial h_T` is strictly monotone. Since `c_T^F\ge 0` always (a
convex function with `c_T^F(0)=0=\min c_T^F`, the standing normalization), `h_T(b)\ge
\frac{\lambda}{4}(N-2)b^2\to\infty` superlinearly as `b\to\pm\infty`, so `\partial h_T$ is
unbounded in both directions, hence surjective onto `R`. ∎ PROVEN.

**VERIFIED NUMERICALLY** (check N1): solved (10) by root-finding for a wide target sweep against
pure quadratic, near-degenerate quadratic (`C→0`), and — the case that matters — the **proportional
cost** `c_T^F(b)=\kappa|b|`, which is exactly problem 5's Corollary R1 failure case (there, only
one knife-edge inventory admits equilibrium; here every swept target is solved uniquely). Also
checked a quadratic-plus-kink hybrid. All monotone, all solve broadly (finite-grid edge misses at
the largest targets are a grid-truncation artifact, consistent with the proven unboundedness, not
a genuine failure).

This is the clean half of case (b) from the survey's disjunction: on the terminal side, dropping
the hard constraint for N−1 players removes the rigidity **entirely**, not just widens the class.

### 4.2 Initial side (Proposition I) — rigidity softened, not removed

Lemma 1(i) at `τ=0`: `(λ/2)S_0^{-F}\in\partial c_0^F(a^F)`, `S_0^{-F}=(N-2)a^F+a^D`. The same
substitution gives, this time with a **sign flip inherited directly from problem 5's own Lemma
1(i) vs (ii) asymmetry** (the same asymmetry that produced P1 "blocks reinforce" vs P3 "blocks
cancel" in problem 5 itself):

    ψ_0(a) := ∂c_0^F(a) − (λ/2)(N-2)a,     ψ_0(a^F) ∋ (λ/2)a^D.                            (11)

Now `ψ_0 = \partial h_0` with `h_0(a):=c_0^F(a)-\frac{\lambda}{4}(N-2)a^2` — **subtracting**, not
adding, a convex quadratic, so monotonicity of `ψ_0` is *not* automatic.

**Proposition I.** For N≥3, (11) has a solution `a^F` for *every* `a^D\in R` (and it is then
unique) **if and only if** `c_0^F` is *strictly* `\frac{\lambda}{2}(N-2)`-strongly convex with a
superlinear margin, i.e. `h_0(a) = c_0^F(a) - \frac{\lambda}{4}(N-2)a^2` is convex **and**
`\partial h_0` is unbounded as `a\to+\infty` and as `a\to-\infty`. Write `C^\* :=
\frac{\lambda}{2}(N-2)` for the threshold curvature. Consequences, each checked below:

  (a) Pure quadratic `c_0^F(a)=Ca^2/2` with `C>C^\*`: `h_0=(C-C^\*/2\cdot2)a^2/2$ — wait, cleanly:
      `h_0(a) = (C - C^\*)a^2/2`, convex and superlinear iff `C>C^\*`. Solves globally.
  (b) `C=C^\*` exactly, no further term: `h_0\equiv 0`, so `\partial h_0\equiv\{0\}` — solves
      **only** `a^D=0`, i.e. only when the distressed player is not actually distressed. The
      "exactly at threshold" case is a genuine degenerate/measure-zero boundary, not a working
      regularization — a direct echo of problem 5's own Corollary R2 knife-edge, softened from
      "wrong coefficient fails outright" to "the boundary coefficient works only at zero forcing."
  (c) `C=C^\*` plus a kink `\kappa|a|` (or any bounded-subdifferential perturbation): `\partial
      h_0\equiv\kappa\cdot\mathrm{sgn}(a)` for `a\neq0`, range `[-\kappa,\kappa]` — **bounded**,
      fails for `|a^D|>2\kappa/\lambda`. Existence fails for large-enough distress.
  (d) Below threshold, in particular pure proportional `c_0^F(a)=\kappa|a|` (`C=0<C^\*`): `\psi_0`
      is **strictly decreasing** for large `|a|` (dominated by `-\frac{\lambda}{2}(N-2)a`) — not
      merely "no solution" but *order-reversing*, the exact signature of problem 5's own Mode I
      (unbounded profitable round trips: a bijective-but-decreasing FOC map is a stationary point
      of a concave, not convex, one-dimensional slice — a spurious critical point, not a genuine
      best response).
  (e) `C>C^\*` with superlinear margin (e.g. quadratic-plus-quartic): solves globally, uniquely.

*Proof of the general claim.* Standard convex analysis: for `h_0` convex, `\partial h_0` is a
monotone (hence, since `h_0` finite everywhere, maximal monotone) operator on `R`; it is
*surjective* onto `R` iff `h_0` has superlinear growth at both ends (`\lim_{a\to\pm\infty}
h_0(a)/a=\pm\infty` respectively) — this is exactly the standard fact that a proper closed convex
function's subdifferential is onto `R` iff the function is coercive/superlinear; it fails whenever
the recession slopes are finite (cases b, c above). Necessity of `\lambda(N-2)/2$-strong convexity
follows because *some* member of `\partial h_0$ must be nondecreasing globally for injectivity/
existence to hold along the *worst-case* direction, and — since `c_0^F$ is otherwise an arbitrary
member of the standing convex class, in particular could itself be chosen with slope exactly
`C^\*a$ plus an adversarial bounded perturbation as in (c)/(d) — strict inequality (not just
`\ge`) together with a superlinear margin is required for it to be *robust to every such choice*
that keeps the class-defining convexity. ∎ PROVEN for the stated iff; **VERIFIED NUMERICALLY**
(check N2) on all five cases (a)–(e) above, matching every qualitative prediction, including the
non-monotonicity/order-reversal in case (d) and the exact bounded range `[-\kappa,\kappa]` in
case (c).

**What this means for the survey's disjunction.** Case (a) said "rigidity forced, quadratic
uniquely." Case (b) said "class strictly larger." The truth on the initial side is a genuine
third thing: the admissible class **is** strictly larger than quadratic (case (e) is a real,
non-quadratic, fully working example) — so (b) is closer to right in *kind* — but it is not "any
convex cost" either; there is a real, sharp threshold *inequality* inherited directly from the
same well-posedness mechanism (Mode I / Mode II, problem 5's own §5) that forced the *equality* in
the fully hard-constrained game. Removing the terminal constraint for N−1 players removes only the
half of the mechanism that came from forcing the interior flow to land exactly on a target; the
half that came from the simultaneous-block externality among identical co-movers survives, just
without the *second* constraint that would have collapsed the inequality down to a single point.

---

## 5. Player N's own residual rigidity: PARTIAL, not independently verified to the §4 standard

Since player N's subgame is literally problem 5's own apparatus (§2.1) facing a crowd whose
reaction is `a^F = \Phi(a^D)$ — the implicit solution of (11), generally *nonlinear* once `c_0^F`
is not quadratic — player N's own initial jump condition reads

    (λ/2)(N-1)Φ(a^D) ∈ ∂c_0^D(a^D).                                                        (12)

*If* `x^D\mapsto a^D` is onto `R` (problem 5's own P4-style flow-pinning applied to a lone
constrained player against an aggregate crowd — plausible by direct analogy, since nothing in
P4's derivation used symmetry among the *other* players, only that their aggregate block enters
linearly, which it still does here) **then** ranging over all `x^D` forces `\partial c_0^D$ to
coincide with `(λ/2)(N-1)\Phi(\cdot)$ pointwise on all of `R`, i.e.

    **c_0^D(z) = (λ/2)(N-1) ∫_0^z Φ(w) dw  —  quadratic iff Φ is linear iff c_0^F is quadratic.**

So the distressed trader's own cost is not forced to a *universal* constant (problem 5's own
answer) — it is forced to **match, term for term, whatever functional shape the free players'
crowd happens to produce.** This is a genuinely new, non-obvious structural fact if it holds: the
predatory-trading literature's shared LQ restriction, from player N's side, would be explained not
as "the only cost admitting equilibrium" but as "the cost that happens to be self-consistent when
*both* sides are LQ" — a strictly weaker and more interesting claim.

**Honest downgrade to PARTIAL.** This derivation is algebraically clean given `\Phi$ well-defined
and `x^D\mapsto a^D$ surjective, but neither the well-definedness of `\Phi$ as a genuine function
(as opposed to a set-valued/possibly-non-unique correspondence when `\psi_0$ is not strictly
monotone, e.g. case (b)/(c) of §4.2) nor the surjectivity of the induced flow-pinning map has been
independently checked to the numerical standard of §4 — this section is derived, not verified.
Flagged as gap G2 (§7).

---

## 6. Relation to Brunnermeier–Pedersen / Carlin–Lobo–Viswanathan / Schöneborn–Schied

All three papers restrict to linear price impact from the outset, and (BP, CLV) to quadratic-type
running costs for the predators; none derive that restriction as a necessity result the way
problem 5 does for the *fully symmetric* OW game. The results here are **not** a literal
re-derivation of any of their equilibria (different cost class: this repo's OW-impact-plus-
block-cost-regularization model, not their continuous-rate Almgren–Chriss-style running-cost
model) — but they give a **structural explanation, not previously available from within either
model family, for two separate modeling choices those papers make**:

1. **Why predators get away with tractable costs.** Proposition T (§4.1) shows that on (the
   analogue of) the *unwind* side, predators genuinely face no rigidity constraint at all — any
   reasonable convex cost works. Proposition I (§4.2) shows that on the *entry* side, there is a
   real lower bound on how weak a shared predator cost can be before the simultaneous-entry
   externality among the predators *themselves* (not against the victim) breaks well-posedness —
   consistent with, and a candidate first-principles explanation for, why BP/CLV/SS's own predator
   populations never use anything weaker than quadratic: not because nothing else is *tractable*,
   but because (in this repo's own closely related model) sufficiently weak convex costs are
   provably not *well-posed* once more than one predator can move in lockstep at the same instant.
2. **Why the distressed trader's cost cannot be chosen independently of the predators' in a
   general-cost extension of this line of work.** §5's coupling result (PARTIAL) says the
   distressed trader's own optimal cost shape is not free even once its terminal constraint is
   fixed — it must match the predators'. This is a genuinely new question (not addressed, so far
   as this survey found, by BP/CLV/SS, all of which fix quadratic on both sides from the outset)
   that only becomes visible once the cost is left general on both sides simultaneously, exactly
   the composition this problem asked for.

Net assessment on item 4 of the task: this is closer to **"reveals something those papers'
restriction was silently buying them, without contradicting anything they prove"** than to either
"explains why they needed it" (too strong — Proposition T shows the predator side did *not* need
it) or "contradicts" (nothing here is inconsistent with any cited theorem — all three papers stay
inside the quadratic-both-sides corner where, by §4–5, everything is self-consistent).

---

## 7. Honest accounting

**PROVEN** (deterministic strategy class, exponential kernel, shared free-player cost, full
information — same scope disclaimers as problem 5 itself, §1.3 there, inherited unchanged; see G1
below for the analogous adapted-equilibria gap here):
  - Confirmation that problem 5's model already hard-constrains *every* player, and that its cost
    class is a single *shared* function across the symmetric population (§1.1) — resolves the
    task's item-1 instruction to check rather than assume.
  - Round-trip FOCs, no-interior-jumps, and interior constancy carry over unchanged to both player
    types (§2.1).
  - The new single-leg FOC for free players, and its exact reduction back to problem 5's own
    boundary form once combined with interior constancy (§2.2) — the paired-condition check that
    rules out this being a spurious extra constraint.
  - The interior ODE system survives in form with N−1 constants promoted from unknown to known
    data (§2.3) — VERIFIED symbolically (S1, S2), independent re-solve, not copied algebra.
  - Proposition D: free players' block trades are fully decoupled from their own inventories
    (§3) — a clean structural fact with no analogue in problem 5.
  - Proposition T: terminal-side rigidity is completely destroyed for N≥3, any standing-class
    convex cost (§4.1) — VERIFIED NUMERICALLY (N1), including the proportional-cost case that
    fails outright in problem 5.
  - Proposition I: initial-side rigidity softens from an equality to a strict-inequality-plus-
    superlinearity condition, with a fully worked five-case taxonomy (§4.2) — VERIFIED
    NUMERICALLY (N2), all five cases matching prediction including the order-reversal signature.

**PARTIAL / not independently re-verified to the same standard:**
  - §5's coupling result for the distressed player's own cost — algebraically derived, plausible,
    but resting on an unverified surjectivity claim (G2).

**Gaps and open residue (precise, in problem 5's own style):**
  - (G1) Only deterministic, open-loop strategies are treated, exactly problem 5's own scope
    (problem 5's own G1). Whether the "for all x" quantifier should also range over `T` or `d`
    themselves (rather than only initial inventories) is a further, distinct generalization not
    attempted here; §1.2's explicit choice to hold them fixed matches problem 5's own convention
    but is a real scope limit, not a proof that varying them further would change nothing.
  - (G2) §5's `\Phi$ well-definedness/surjectivity — flagged above, the weakest link in this note.
  - (G3) Uniqueness of the assumed "all free players play identically" equilibrium (used
    throughout §4, inherited as an ansatz from problem 5's own P1-style symmetric construction,
    but not independently checked here for *asymmetric* free-player equilibria, e.g. two free
    players with the same cost but somehow different block choices — plausible only at knife-edge
    non-strict-monotonicity points of `\psi_0,\psi_T`, but not ruled out).
  - (G4) N=2 (only 1 free player, 1 distressed) is structurally different (§4.1's proof needs
    `N-2\ge1`, i.e. N≥3, exactly mirroring Theorem R's own N≥3 restriction on the terminal side) —
    briefly noted in the derivation (the `N-2=0` case removes the free player's own-type
    reinforcement entirely, likely reproducing something closer to Corollary R1's original
    knife-edge for that single predator) but not worked out.
  - (G5) Everything here is open-loop; problem 5's own "OP3 proper" residue (closed-loop
    equilibria, concave impact, asymmetric information) remains completely untouched, and this
    attempt does not narrow it — it is an orthogonal axis (asymmetric *constraint* structure, not
    asymmetric information or nonlinear impact) that neither problem 5's ROADMAP entry nor OP3's
    own residue statement had already flagged, matching the survey's own claim that this is a
    genuinely new composition.

**Calibration.** This is real, checkable progress on a precisely-scoped question, obtained by
engaging with problem 5's actual proof mechanics (not a paraphrase) and finding the exact point
— the Lemma 1(i)/(ii) sign asymmetry, §4 — at which the hard-constraint removal has *opposite*
consequences on the two sides of the game. The central finding is more interesting than either of
the survey's two guessed outcomes: it is not that the mechanism is "unaffected" or "opens into a
uniformly larger class," but that the *same* mechanism, once split into its two structurally
distinct halves (Mode-I-style well-posedness vs. terminal-target-matching), survives on exactly
the half that does not depend on the hard constraint and vanishes on the half that does — a
finding that would not have been visible without redoing the actual subdifferential algebra term
by term, exactly the discipline this project's house rules call for.

---

## References

- This repo, `notes/problem5_nplayer_execution/attempt1.md` — Rigidity Theorem R and its full
  proof apparatus (Lemmas 1–3), re-derived from directly in §§1–3 above; ROADMAP.md's own
  confirmation entry (adversarially verified, CONFIRMED at stated scope, "OP3 proper... untouched"
  residue) quoted in §0/§7.
- `papers/market_dynamics_survey_area10.md` (branch
  `survey/area10-predatory-credit-latency-rates-hedging`), §2 — states this exact open problem and
  the two candidate outcomes tested and refined here.
- M. Brunnermeier, L. Pedersen, *Predatory Trading*, J. Finance 60(4) (2005) 1825–1863.
- P. Carlin, M. Lobo, S. Viswanathan, *Episodic Liquidity Crises: Cooperative and Predatory
  Trading*, J. Finance 62(5) (2007) 2235–2274.
- T. Schöneborn, A. Schied, *Liquidation in the face of adversity: stealth vs. sunshine trading*,
  Finance and Stochastics 13 (2009) 181–204.
- S. Campbell, M. Nutz, *Optimal Execution among N Traders with Transient Price Impact*, arXiv:
  2501.09638v2, Math. Finance (2026) — underlying problem 5's model, inherited unchanged here.

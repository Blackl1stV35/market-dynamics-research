# Problem 5 (OP3), Attempt 1 — Why N-player Obizhaeva–Wang equilibria fail to exist, and rigidity of the Campbell–Nutz regularization

*2026-08-02. Attempt agent (Fable-5). Companion numerical verification:
`research/problem5_nplayer_execution/verify_flow_pinning.py` (all checks pass at machine
precision for two unrelated parameter sets, N=3 and N=5).*

*Status of this document: ATTEMPT, not yet adversarially verified (Roadmap step 2 pending).
Every claim below is labeled PROVEN (with proof in this document, at the stated scope),
KNOWN (literature, cited), VERIFIED NUMERICALLY, PARTIAL, or CONJECTURED. "Proven" always
means "in the stated model and strategy class", never "true of markets".*

---

## 0. Scope decision

OP3 (general N-player adversarial execution) is not attackable in one pass and I did not
try. Of the candidate sub-questions, I chose (a): **precisely characterize why equilibria
fail to exist in the N-player Obizhaeva–Wang (OW) game of Campbell–Nutz
[arXiv:2501.09638v2, Math. Finance 2026], and determine whether their block-cost
regularization is the minimal/unique fix.** Concretely, this attempt asks and answers,
within a precisely stated class:

> **Q.** Consider the frictionless N-player OW execution game, regularized by an
> *arbitrary convex block-trade cost* c_t(ΔX_t) (not necessarily quadratic; e.g. a
> proportional/spread-type cost κ|ΔX|, a power cost |ΔX|^p, an asymmetric cost, a
> flat-near-zero cost). For which (c_0, c_T, (c_t)_{t∈(0,T)}) does a Nash equilibrium
> exist for **all** initial inventory profiles x ∈ R^N?

The headline result (Theorem R below): **within this class the Campbell–Nutz quadratic
cost is the unique answer** — uniform-in-inventory existence *forces* c_0(z) =
λ(N−1)z²/4 and c_T(z) = λz²/4 exactly (for N ≥ 3; for N = 2 the initial-cost half is
proven and the terminal-cost half is reduced to an explicit one-dimensional condition,
left open). In particular no proportional (bid–ask-spread-type) block cost, no
non-quadratic power cost, and no flat-near-zero cost restores existence except on a
measure-zero set of inventories. Alongside, I give a sharp two-mode taxonomy of *how*
existence fails (Section 5), which answers the "what exactly goes wrong" part of
sub-question (a).

What this attempt does **not** touch: closed-loop/Markovian equilibria (sub-question b),
concave impact (sub-question c), non-exponential kernels, asymmetric information. See
Section 8 for the precise open residue.

### Relation to the literature (what is KNOWN vs what is new here)

KNOWN (Campbell–Nutz = CN, arXiv:2501.09638v2): in the OW game with *quadratic*
time-dependent block costs ϑ_t(ΔX)²/2, equilibrium exists iff ϑ_0 = λ(N−1)/2 and
ϑ_T = λ/2 (their Theorem 4.5, four-case table); without any block cost there is no
equilibrium; the magic block cost is the ε→0 limit of instantaneous-cost equilibria
(their Theorem 5.1). KNOWN (CN randomization paper, arXiv:2503.08833): randomized
strategies are strictly dominated for strictly positive-definite kernels and *general
convex trading costs*; equilibria are unique in that generality. KNOWN (Nutz–Prosperi,
arXiv:2512.11765): the same magic constants arise endogenously in the high-frequency
limit of the discrete-time game; quadratic costs only. KNOWN (Schied–Strehle–Zhang,
SIAM JFM 2017): the N=2 case with equal block costs.

NEW in this attempt (to the best of my knowledge, after searching for follow-ups):
1. the extension of the jump first-order conditions to arbitrary convex block costs
   (subdifferential inclusions, Lemma 1);
2. the observation that the equilibrium *flow and blocks are pinned independently of the
   block-cost function* (Lemma 3, "flow-pinning") — this is what converts CN's
   quadratic-class uniqueness into rigidity over the whole convex class;
3. Theorem R (rigidity/uniqueness of the regularization over all convex block costs) and
   its corollaries (impossibility of spread-type and power-type block costs);
4. the two-failure-modes taxonomy with the explicit value-collapse rate (Proposition M1)
   and the spectral knife-edge statement (Proposition M2);
5. the scaling-symmetry explanation of why quadratic is forced (Remark 6.1), and the
   precise identification of which friction families evade the rigidity argument
   (Section 7 — TV-proportional costs; posed as a sharp open problem).

Items 1–3 are theorems with proofs below (deterministic strategy class; see the scope
box in Section 1.3). Items 4–5 are proven statements plus interpretation.

---

## 1. Model (CN's, generalized in the cost term)

### 1.1 Strategies, impact, execution accounting

N ≥ 2 traders, horizon [0,T]. Trader i's inventory X^i is càdlàg, of bounded variation,
X^i_{0−} = x^i, constant after T, with full liquidation X^i_T = 0 enforced. This attempt
works in the class of **deterministic** strategies except where noted (Section 1.3).

Impact (OW): dI_t = −βI_t dt + λ Σ_j dX^j_t, I_{0−} = 0, so
I_t = λ ∫_{[0,t]} e^{−β(t−s)} Σ_j dX^j_s, with λ, β > 0. Affected price S = P + I with P
a càdlàg square-integrable martingale (P drops out of deterministic-strategy costs; CN
Prop. 2.2).

Execution accounting: continuous trading at t transacts at S_{t−}; a block ΔX^i_t
transacts at S_{t−} + (1/2)ΔS_t, i.e. all agents trading a block at the same instant
receive the *average* execution price. KNOWN (CN §2, Schied–Strehle–Zhang): this is
expected-cost-equivalent to breaking simultaneous-execution ties uniformly at random, so
none of what follows is an artifact of one tie-breaking convention; it is the canonical
symmetric rule.

By CN Proposition 2.2, trader i's cost given deterministic opponents X^{−i} is

    J(X^i) = λ [ (1/2) ∫∫_{[0,T]²} e^{−β|t−s|} dX^i_s dX^i_t
                 + ∫_{[0,T]} ( ∫_{[0,t)} e^{−β(t−s)} Σ_{j≠i} dX^j_s ) dX^i_t
                 + (1/2) Σ_{t∈[0,T]} ΔX^i_t Σ_{j≠i} ΔX^j_t ]
             + C(X^i),                                                          (1)

### 1.2 The generalized cost class

    C(X^i) = Σ_{t∈[0,T]} c_t(ΔX^i_t) + χ{X^i_T ≠ 0},                            (2)

where each c_t : R → [0,∞) is convex, finite, with c_t(0) = 0 (so 0 is a minimum and
0 ∈ ∂c_t(0), and ∂c_t(z) ⊂ [0,∞) for z > 0, ⊂ (−∞,0] for z < 0 — both used
repeatedly). Standing **interior normalization**: for t ∈ (0,T), c_t is differentiable
at 0 with c_t'(0) = 0 (equivalently ∂c_t(0) = {0}). This includes CN's class
c_t = ϑ_t z²/2 and all pure endpoint-block-cost families; it *excludes* interior
proportional costs — deliberately, see Section 7 where that exclusion is shown to be
exactly the boundary of the rigidity phenomenon. **c_0 and c_T are arbitrary convex**
(this is the point).

CN is the special case c_0 = ϑ_0 z²/2, c_T = ϑ_T z²/2, interior c_t = ϑ_t z²/2.

### 1.3 Scope box (strategy class)

All *necessity* results below are proven for Nash equilibria in the class of
deterministic admissible strategies. Reasons this is the honest natural scope, and what
is known outside it:

- Randomized equilibria: ruled out in this exact cost generality by CN's companion paper
  (arXiv:2503.08833; strictly positive-definite kernel + convex trading costs ⇒
  de-randomization strictly improves). So the class left open is FM-adapted
  non-randomized equilibria.
- FM-adapted equilibria: CN's jump FOCs (their Lemma E.1/E.3) hold for adapted
  strategies at predictable times, and my Lemma 1 generalizes verbatim at that level
  (conditional-expectation form). What I have **not** done is the adapted version of the
  flow-pinning Lemma 3 (CN's own extension of non-existence to adapted strategies is the
  "major technical hurdle" of their Appendix E). This is gap (G1) in Section 8.
- Within the deterministic class the results are complete at the stated N-scope.

Uniqueness (at most one equilibrium) holds in the general convex-cost setting — KNOWN,
CN randomization paper §5; also CN Prop. 2.4 for their class. I use it only for
interpretation, never in a proof below.

---

## 2. Lemma 1 (generalized jump first-order conditions) — PROVEN

Notation: for τ ∈ [0,T] define the **marginal execution potential**

    U(τ) := λ ∫_{[0,T]} e^{−β|τ−t|} dX^i_t
            + λ ∫_{[0,τ)} e^{−β(τ−t)} Σ_{j≠i} dX^j_t
            + (λ/2) Σ_{j≠i} ΔX^j_τ .                                            (3)

U(τ) is the derivative of trader i's impact cost with respect to adding an infinitesimal
block at τ; it is CN's Υ (their Lemma E.1) with the block-cost term stripped out.

Let D⁻c, D⁺c denote left/right derivatives of a convex function, ∂c = [D⁻c, D⁺c].

**Lemma 1.** Let X = (X^1,…,X^N) be deterministic admissible and suppose X^i is optimal
for J(·; X^{−i}) with cost (2). Then, writing S^{−i}_τ := Σ_{j≠i} ΔX^j_τ:

  (i)  [right comparison] for every τ ∈ [0,T):
       (λ/2) S^{−i}_τ ∈ ∂c_τ(ΔX^i_τ);
  (ii) [left comparison] for every τ ∈ (0,T]:
       −(λ/2) S^{−i}_τ ∈ ∂c_τ(ΔX^i_τ);
  (iii) [interior constancy] U(τ) = U(σ) for all τ, σ ∈ (0,T) at which no trader jumps.

For CN's quadratic costs ∂c_τ(z) = {ϑ_τ z}, (i)–(ii) are exactly CN's (E.2) and (E.1).

*Proof.* Fix 0 ≤ τ < σ ≤ T and the round trip Z = 1_{[τ,σ)} (block +1 at τ, −1 at σ;
X^i + αZ is admissible for all α ∈ R and preserves X^i_T). Substituting into (1)–(2):

    h(α) := J(X^i + αZ) − J(X^i)
          = α [U(τ) − U(σ)] + α² λ(1 − e^{−β(σ−τ)})
            + [c_τ(ΔX^i_τ + α) − c_τ(ΔX^i_τ)] + [c_σ(ΔX^i_σ − α) − c_σ(ΔX^i_σ)].   (4)

The linear coefficient U(τ) − U(σ) is CN's Gateaux computation (their proof of Lemma
E.1, with the ϑ-terms removed; I re-verified the computation, and the numerical check C3
validates the resulting sign conventions end-to-end against their closed forms). The
quadratic coefficient is the kernel energy of the round trip:
(λ/2)∫∫e^{−β|t−s|}dZ dZ = λ(1 − e^{−β(σ−τ)}).

Optimality gives h(α) ≥ 0 for all α; dividing by α and letting α ↓ 0, α ↑ 0:

    (VI+)  U(τ) − U(σ) + D⁺c_τ(ΔX^i_τ) − D⁻c_σ(ΔX^i_σ) ≥ 0,
    (VI−)  U(τ) − U(σ) + D⁻c_τ(ΔX^i_τ) − D⁺c_σ(ΔX^i_σ) ≤ 0.                    (5)

(One-sided derivatives of the convex terms exist and the difference quotients are
monotone in α, so the limits are legitimate.)

Now take limits along no-jump times (jump times of the profile are countable, so
sequences of no-jump times approaching any τ from either side exist; the kernel is
continuous and bounded, so dominated convergence applies to each Stieltjes integral):

- Right comparison at τ ∈ [0,T): let σ ↓ τ along no-jump times. A direct computation
  from (3) gives U(σ) → U(τ) + (λ/2)S^{−i}_τ (the one-sided opponents' integral picks
  up the *full* opponents' atom at τ, while U(τ) contained only half of it; the own-side
  integral is continuous in the time argument). Since ΔX^i_σ = 0 and (for σ interior)
  ∂c_σ(0) = {0} by the interior normalization, (5) becomes
  D⁻c_τ(ΔX^i_τ) ≤ (λ/2)S^{−i}_τ ≤ D⁺c_τ(ΔX^i_τ), i.e. (i).
- Left comparison at τ ∈ (0,T]: let σ' ↑ τ along no-jump times and use the pair
  (σ', τ) in (5). Now U(σ') → U(τ) − (λ/2)S^{−i}_τ, giving (ii).
- (iii): with ΔX^i_τ = ΔX^i_σ = 0 and interior normalization, (5) collapses to
  U(τ) ≥ U(σ) and U(τ) ≤ U(σ). ∎

*Remark (where the model's structure enters).* The (λ/2) in (i)–(ii) is precisely the
discontinuity of the marginal execution price across a simultaneous block: trading
*with* the crowd at τ transacts at the average price, trading immediately after
transacts at the full post-impact price; the difference per unit is half the crowd's
dislocation, λ/2 · S^{−i}_τ. This "simultaneous-execution externality" is the engine of
everything below, and it survives any symmetric tie-breaking rule (Section 1.1).

---

## 3. Lemma 2 (equilibrium structure: no interior jumps, interior ODE) — PROVEN

**Lemma 2.** Let X be a deterministic Nash equilibrium for the cost class of §1.2. Then:

  (a) No trader jumps at any τ ∈ (0,T).
  (b) On (0,T) every X^i is absolutely continuous, and with
      Y^i_t := λ ∫_{(t,T]} e^{−β(s−t)} dX^i_s the processes (I, Y^1,…,Y^N, X^1,…,X^N)
      satisfy the linear ODE system

        İ  = β (I − Σ_j Y^j) / (N−1),
        Ẏ^i = −β (I − Σ_j Y^j) / (N−1),
        Ẋ^i = β (I + (N−1)Y^i − Σ_j Y^j) / (λ(N−1)),                            (6)

      with boundary data I_0 = λ Σ_j a^j, X^i_0 = x^i + a^i, Y^i_T = λ b^i,
      b^i = −X^i_{T−}, where a^i := ΔX^i_0, b^i := ΔX^i_T.
  (c) [jump conditions] (λ/2) Σ_{j≠i} a^j ∈ ∂c_0(a^i) and
      −(λ/2) Σ_{j≠i} b^j ∈ ∂c_T(b^i) for every i.

System (6) is CN's Lemma 4.4; part of the point is that it is *independent of the block
costs*, which never enter the interior dynamics.

*Proof.* (a) Fix τ ∈ (0,T). Lemma 1(i)+(ii) give ±(λ/2)S^{−i}_τ ∈ ∂c_τ(ΔX^i_τ) for
every i. Write S := Σ_j ΔX^j_τ, so S^{−i} = S − ΔX^i_τ. If ΔX^i_τ > 0 then
∂c_τ(ΔX^i_τ) ⊂ [0,∞), and membership of both signs forces S^{−i}_τ = 0, i.e.
S = ΔX^i_τ; likewise for ΔX^i_τ < 0. If ΔX^k_τ = 0 for some k, the interior
normalization gives ∂c_τ(0) = {0}, so S^{−k}_τ = 0, i.e. S = ΔX^k_τ = 0; then every
nonzero jump would equal S = 0, contradiction — so all jumps vanish. If instead *every*
trader jumps (no such k), then S = ΔX^i_τ for all i; summing this over i gives
NS = Σ_i ΔX^i_τ = S, so S = 0 (N ≥ 2), and then each ΔX^i_τ = S = 0, contradiction.
Either way there are no interior jumps.

(b) By (a) and Lemma 1(iii), U is constant on the no-jump times of (0,T), which is
co-countable; U restricted to (0,T) is right-continuous (dominated convergence in (3)
along arbitrary σ ↓ τ, using no interior atoms), hence U ≡ k^i on (0,T). With no
interior atoms, (3) rearranges (splitting the own-integral at τ) to
U(τ) = I_τ + Y^i_τ. Both I and Y^i are BV; as measures on (0,T),

    dI = −βI dt + λ Σ_j dX^j,      dY^i = βY^i dt − λ dX^i

(the second by the product rule for BV functions applied to
Y^i_t = λe^{βt}∫_{(t,T]}e^{−βs}dX^i_s). Constancy gives d(I + Y^i) = 0, i.e.

    λ Σ_{j≠i} dX^j = β (I − Y^i) dt      for every i.                           (7)

So Σ_{j≠i} dX^j ≪ dt for each i; summing over i, (N−1) Σ_j dX^j ≪ dt, hence each
dX^i = Σ_j dX^j − Σ_{j≠i} dX^j ≪ dt (this is where N ≥ 2 is essential — the
*single-player* OW problem has no such forcing). Solving the linear system (7) for the
rates gives exactly (6); the boundary data are definitional. (c) is Lemma 1(i) at τ=0
and (ii) at τ=T. ∎

VERIFIED NUMERICALLY (checks C3, C4): along CN's closed-form equilibrium, I_t + Y^i_t is
constant on (0,T) to ~1e−15 for every player, and the jump conditions hold exactly.

---

## 4. Lemma 3 (flow-pinning) and Theorem R (rigidity) — PROVEN at stated scope

### 4.1 Flow-pinning

**Lemma 3.** Let X be a deterministic Nash equilibrium for inventories x, under *any*
cost family in the class of §1.2. Write x̄ := (1/N)Σx^i, ā := (1/N)Σa^i etc. Then:

  (P1) All initial blocks are equal: a^i = ā for every i.
  (P2) Terminal deviation blocks are pinned, independently of every c_t:
       b^i − b̄ = −(x^i − x̄)/(1 + βT).
  (P3) If some player k has zero terminal-block deviation (b^k = b̄; by P2 this holds
       whenever x^k = x̄, in particular for every player when x is symmetric, and for
       the "bystander" players in any configuration with N ≥ 3 and some x^k = x̄), then
       the mean terminal block vanishes: b̄ = 0, hence Σ_i b^i = 0 and
       b^i = −(x^i − x̄)/(1 + βT) for all i. [This scoped statement is all that is
       proven and all that Theorem R uses; whether b̄ = 0 holds for N = 2 with
       nonsymmetric x and arbitrary convex c_T is part of gap (G2).]
  (P4) Under the hypothesis of P3 (some player with b^k = b̄, so that b̄ = 0 — in
       particular for symmetric x, the only case Theorem R uses), the mean initial
       block is pinned, independently of every c_t:
       ā = (g_0 − 1) x̄, where g_0 ∈ (0,1) is CN's constant (Theorem 4.5); explicitly
       ā = −x̄ · κ*(N,β,T) with

         κ* = [1 + βN((N−1)TE + 2(E−1)/(βc̃)) / ((N−1)(NE+1))]^{−1} ∈ (0,1),
         E := e^{βc̃T},  c̃ := (N+1)/(N−1).

*Proof.* (P1): By Lemma 2(c), (λ/2)(A − a^i) ∈ ∂c_0(a^i) for every i, where A := Σa^j.
Equivalently (λ/2)A ∈ ∂c_0(a^i) + (λ/2)a^i =: M(a^i). M is the sum of the monotone
operator ∂c_0 and the strictly increasing map (λ/2)id, hence strictly monotone: if
z₁ < z₂ carried a common value w ∈ M(z₁) ∩ M(z₂), there would be g_k ∈ ∂c_0(z_k) with
g₂ − g₁ = (λ/2)(z₁ − z₂) < 0, contradicting monotonicity of ∂c_0. So all a^i coincide.

(P2): From (6), Ẏ^i is the same for all i, so Y^i_t − Ȳ_t ≡ Y^i_T − Ȳ_T = λ(b^i − b̄).
Then Ẋ^i − Ẋ̄ = β(Y^i − Ȳ)/λ = β(b^i − b̄), a constant. Integrating over (0,T) with
X^i_0 − X̄_0 = (x^i − x̄) + (a^i − ā) = (x^i − x̄) (by P1) and
X^i_{T−} − X̄_{T−} = −(b^i − b̄):

    (b^i − b̄)(1 + βT) = −(x^i − x̄).

(P3): Let k be a player with b^k = b̄. Lemma 2(c) for k reads
−(λ/2)(B − b^k) ∈ ∂c_T(b^k) with B = Nb̄, i.e. −(λ/2)(N−1)b̄ ∈ ∂c_T(b̄). If b̄ > 0
then ∂c_T(b̄) ⊂ [0,∞) while the left side is < 0 — contradiction; symmetrically for
b̄ < 0. So b̄ = 0, and the display for b^i follows from P2. (Note only monotonicity and
c_T(0) = 0 = min c_T are used — no smoothness, no specific form.)

(P4): Take means in (6). With u := I − NȲ one gets u̇ = βc̃u, and I + Ȳ ≡ k̄ constant,
so I_t = (Nk̄ + u_0 e^{βc̃t})/(N+1) and Ẋ̄ = β(2I − k̄)/(λ(N−1)). The boundary data
(I_0 = λNā, Ȳ_T = λb̄ = 0, X̄_{T−} = −b̄ = 0, X̄_0 = x̄ + ā) give three linear
equations in (u_0, k̄, ā); eliminating u_0, k̄ yields

    x̄ + ā [ 1 + βN((N−1)TE + 2(E−1)/(βc̃)) / ((N−1)(NE+1)) ] = 0.

The bracket is 1 + (positive) for all admissible parameters, so the system is never
degenerate and ā = −κ* x̄ with κ* ∈ (0,1) as displayed. ∎

VERIFIED NUMERICALLY (checks C1, C2): the linear system reproduces CN's
ā = (g_0 − 1)x̄ to 1e−16 at two unrelated parameter sets, and P2 matches CN's f-jump.

**The point of Lemma 3.** The interior dynamics, the liquidation constraint and the
*monotonicity* (not the specific form) of the block costs already pin the equilibrium
blocks as explicit linear functions of the inventories. The block-cost function has no
freedom left to influence *which* blocks occur — it can only be consistent with them or
not. Existence is therefore a pointwise compatibility condition on ∂c_0, ∂c_T along
one-parameter families of pinned blocks, and demanding it for all inventories sweeps out
the whole real line. That is the rigidity mechanism.

### 4.2 Theorem R (rigidity of the regularization)

**Theorem R.** Consider the N-player OW game with cost class §1.2 (arbitrary convex
c_0, c_T; interior costs normalized as stated). Suppose a deterministic Nash equilibrium
exists for every inventory profile x ∈ R^N. Then:

  (i) [initial cost, N ≥ 2]  c_0(z) = λ(N−1)z²/4 for all z ∈ R,
  (ii) [terminal cost, N ≥ 3] c_T(z) = λz²/4 for all z ∈ R.

Conversely (KNOWN, CN Theorem 4.5(1)) these costs do give existence for every x. Hence
for N ≥ 3, Campbell–Nutz's block cost is the **unique** convex block-cost regularization
under which the game is solvable uniformly in inventories.

*Proof.* (i) Fix z ∈ R and choose the symmetric inventory x^i ≡ x̄ := −z/κ* (κ* ≠ 0 by
P4). Let X be the assumed equilibrium. By P1–P2, all deviations vanish, so b^i = b̄ for
all i; by P3 (applicable since every player has zero deviation) b̄ = 0. P4 then pins
ā = −κ*x̄ = z. The initial inclusion (Lemma 2(c)) with all a^j = z reads

    (λ/2)(N−1) z ∈ ∂c_0(z).

As z ∈ R was arbitrary, ∂c_0 contains the line z ↦ λ(N−1)z/2 on all of R. A finite
convex function is recovered from any subgradient selection by integration, so
c_0(z) = c_0(0) + ∫_0^z λ(N−1)s/2 ds = λ(N−1)z²/4. 

(ii) Fix w ∈ R, N ≥ 3, and take the zero-sum inventory x = (s, −s, 0, …, 0) (so
x̄ = 0) with s := −w(1+βT), chosen so that the pinned deviation of player 1 equals w:
by P2, b¹ − b̄ = −(x¹ − x̄)/(1+βT) = −s/(1+βT) = w. Let X be the assumed equilibrium.
By P1, initial-block deviations vanish; by P2 the terminal blocks are b = b̄𝟙 + d with
d = (w, −w, 0, …, 0). Any player k ≥ 3 has d^k = 0, so P3 applies and gives b̄ = 0.
Then B = 0 and player 1's terminal inclusion reads

    −(λ/2)(B − b¹) = (λ/2) b¹ ∈ ∂c_T(b¹),   with  b¹ = w.

As w ∈ R was arbitrary, ∂c_T contains the line z ↦ λz/2 on all of R, so
c_T(z) = λz²/4. ∎

*Remark (N = 2, gap G2).* For N = 2 there is no zero-deviation player and step (ii)
reduces to: for every z > 0 there must exist b̄ ∈ R with
−λb̄ ∈ Ψ(b̄ − z) ∩ Ψ(b̄ + z), where Ψ(w) := ∂c_T(w) − (λ/2)w. The magic cost is Ψ ≡ {0}
(then b̄ = 0 works for all z). I verified that several natural non-quadratic candidates
(constant Ψ ≠ 0; compactly-supported convex perturbations; small monotone-preserving
oscillations) all violate the condition for large z, using 0 ∈ ∂c_T(0) and the
monotonicity bound (slope of ∂c_T ≥ 0), but I do not have a proof that the condition
forces Ψ ≡ {0} in general. CONJECTURED: it does. (For quadratic c_T this is covered by
Schied–Strehle–Zhang / CN — KNOWN.)

### 4.3 Corollaries — PROVEN (via Lemma 3, same scope)

**Corollary R1 (spread-type block costs never work).** Let c_0(z) = κ₀|z|,
c_T(z) = κ_T|z| with κ₀, κ_T > 0 (proportional/bid-ask-spread-type block cost). Then
the set of inventories x for which a deterministic equilibrium can exist is
Lebesgue-null. Explicitly: (initial side) a nonzero common block a = −κ*x̄ must satisfy
the smooth-point condition κ₀ sgn(a) = (λ/2)(N−1)a, which pins |a| = 2κ₀/(λ(N−1)) and
hence the knife-edge inventory level |x̄| = 2κ₀/(λ(N−1)κ*) (unless x̄ = 0, when no
initial block is required and the inclusion holds with slack); (terminal side) every
player with nonzero pinned deviation needs |b^i| = |x^i − x̄|/(1+βT) = 2κ_T/λ — all
nonzero deviations must have one common magnitude. VERIFIED NUMERICALLY (check C6).
The economically natural "spread friction on blocks" therefore cannot regularize the
game: it has the wrong *scaling* (Section 6).

**Corollary R2 (power costs never work).** c_0(z) = κ|z|^p with p ≠ 2 (p > 1): the
smooth-point condition κp|a|^{p−1}sgn(a) = (λ/2)(N−1)a holds only at one |a| ≠ 0, hence
only at one |x̄| — knife-edge again. Same for the terminal side (N ≥ 3). For p = 2 with
the wrong coefficient: KNOWN, CN Theorem 4.5(2)–(4); my Lemma 3 + Lemma 2(c) reproduce
their entire four-case existence table (the FOC becomes the linear eigenvalue condition
of Section 5, Mode II), which I re-derived and verified numerically (check C5).

**Corollary R3 (flat-near-zero costs never work).** If c_0 vanishes on [−m, m] for some
m > 0, then wherever the pinned block satisfies 0 < |ā| ≤ m, the inclusion requires
0 = (λ/2)(N−1)ā ≠ 0 — impossible; and for |ā| > m the smooth part again knife-edges.
So "free small blocks" destroy existence for an open set of inventories: the exact
quadratic marginal cost is needed at *every* block size, not just for large blocks.

---

## 5. The failure mechanism, precisely (answers to sub-question (a)) — PROVEN + interpretation

The prompt's question: is non-existence a contraction failure of the best-response map,
a departure from the admissible space, or a genuine matching-pennies-style
non-existence? Answer: **none of those in general — there are exactly two distinct
failure modes, neither of which is a fixable technicality.**

### Mode I: value-collapse (no/flat block cost at a time where opponents block)

**Proposition M1.** In the naive game (all c_t ≡ 0), let X^{−i} be deterministic
admissible with S^{−i}_{τ*} = Σ_{j≠i}ΔX^j_{τ*} ≠ 0 at some τ* ∈ [0,T]. Then
inf J(·; X^{−i}) = −∞. Explicitly, for τ* < T the strategies
X^i + α_σ (1_{[τ*,σ)}) sgn-oriented, with σ ↓ τ* along no-jump times and block size
α_σ = |L(σ)| / (2λ(1 − e^{−β(σ−τ*)})) where L(σ) := U(τ*) − U(σ) → −(λ/2)S^{−i}_{τ*},
achieve

    J(X^i + α_σ Z_σ) − J(X^i) = − L(σ)² / (4λ(1 − e^{−β(σ−τ*)})) → −∞
                                 at rate  ~ (λ/16β) (S^{−i}_{τ*})² · (σ−τ*)^{−1}.

(For τ* = T, mirror the round trip to enter at σ < T and exit at T.)

*Proof.* Immediate from (4) with c ≡ 0: h(α) = αL(σ) + α²λ(1−e^{−β(σ−τ*)}), minimized
at α_σ, plus the limit L(σ) → −(λ/2)S^{−i}_{τ*} computed in Lemma 1's proof (choose the
round-trip orientation so that αL < 0). ∎

Interpretation. Two structural facts conspire:

  (V1) The average-price rule at simultaneous blocks creates a *jump discontinuity of
       size (λ/2)S^{−i} in the marginal execution price* at the opponents' block time —
       a linear-in-size profit for a straddling round trip (enter with the crowd at the
       average price, exit an instant later at the full-impact price).
  (V2) The OW kernel's energy form is strictly positive definite but **not coercive on
       fast round trips**: the energy of a round trip of unit size over [τ, τ+σ] is
       λ(1−e^{−βσ}) → 0. Functional-analytically: the exponential kernel's quadratic
       form is an H¹-type norm of the *impact potential*, and the linear functional
       induced by an opponents' profile with atoms contains a **causal/antisymmetric
       component that is unbounded with respect to that form** (its symmetric part is
       form-bounded by Cauchy–Schwarz; the discontinuity (V1) lives entirely in the
       antisymmetric part). A convex quadratic-plus-linear functional whose linear part
       is outside the form's dual is unbounded below.

So in Mode I the best-response *correspondence is empty-valued* — and in the natural
"leaves the admissible space" sense: the minimizing sequences are round trips whose
block sizes diverge while their energy per unit profit stays bounded; their limits are
not BV paths. This is not matching-pennies (randomization provably cannot restore
existence — KNOWN, arXiv:2503.08833), and no better fixed-point theorem can help,
because best responses do not exist at any candidate profile with blocks; profiles
*without* blocks are excluded by Lemma 3 (blocks are flow-required whenever x ≠ 0:
b-deviations ≠ 0 unless x symmetric, ā ≠ 0 unless x̄ = 0). This re-proves CN's
non-existence for c ≡ 0 in the deterministic class by a different (shorter) route, and
sharpens "no optimizer exists" (their Prop. E.4(iii)) to "the value collapses to −∞
at an explicit rate".

### Mode II: knife-edge (strictly convex smooth block costs with the wrong marginal)

With c_0, c_T smooth and strictly convex, best-response values are finite on round-trip
directions (the block cost restores coercivity there: h(α) ≥ αL + α²·D²c > −∞), and the
failure is of a completely different nature. The jump conditions become the *linear
eigenvalue system* (quadratic case; general smooth case analogously through c'):

    [(ϑ_0 + λ/2) Id − (λ/2) 𝟙𝟙ᵀ] a = 0,      [(ϑ_T − λ/2) Id + (λ/2) 𝟙𝟙ᵀ] b = 0.

Spectra: the initial matrix has eigenvalue ϑ_0 + λ/2 − λN/2 on span{𝟙} (zero iff
ϑ_0 = λ(N−1)/2) and ϑ_0 + λ/2 > 0 on the zero-sum subspace; the terminal matrix has
ϑ_T − λ/2 + λN/2 > 0 on span{𝟙} and ϑ_T − λ/2 on the zero-sum subspace (zero iff
ϑ_T = λ/2). Meanwhile Lemma 3 pins the *required* blocks: a ∈ span{𝟙} \ {0} whenever
x̄ ≠ 0, and b in the zero-sum subspace \ {0} whenever x is not symmetric. Hence:

> **Existence requires each jump-FOC matrix to be singular precisely on the subspace in
> which the flow demands nonzero blocks** — span{𝟙} at t=0, the zero-sum subspace at
> t=T. This is a codimension-one condition on each coefficient: the knife-edge.

Equivalently: the block subgame at each endpoint is a linear coordination game whose
unique fixed point is 0 for generic coefficients; the liquidation flow demands a
*nonzero* block; consistency requires the coordination game to be exactly degenerate
(eigenvalue 1 of the best-response slope, an entire line of fixed points) so that the
flow can select from the line. Any perturbation of the coefficient collapses the line
back to {0}. So Mode II is: **the KKT system is inconsistent — necessary conditions
individually satisfiable, jointly overdetermined** — again not a contraction/cycling
phenomenon and not a compactness technicality. VERIFIED NUMERICALLY (check C5:
least-squares residual of the full linear system is 0 at the magic coefficient,
bounded away from 0 off it, for x̄ ≠ 0).

### Why the magic coefficients are what they are

At the magic point the FOC says: marginal block cost = (λ/2) × (aggregate opponents'
block). By (V1), (λ/2) × (opponents' block) is exactly the *execution-price improvement
per unit that a trader extracts from their competitors' concurrent blocks*. So:

> **The unique existence-restoring block cost charges each trader precisely the value of
> the simultaneous-execution externality they enjoy.** At t=0 the equilibrium blocks are
> common (P1), so opponents' aggregate = (N−1)×own, giving ϑ_0 = λ(N−1)/2; at t=T the
> blocks are zero-sum (P3), so opponents' aggregate = −own, giving ϑ_T = λ/2. The
> N-dependence of ϑ_0 and the N-independence of ϑ_T are the two subspace geometries.

This gives the "economic characterization of the minimal friction" asked for in the
survey's OP3(c), within this model class — with the twist that the friction is not
minimal but *unique* (Theorem R), and it is simultaneously the Γ-limit selection of
both the vanishing-instantaneous-cost family (KNOWN, CN Theorem 5.1) and the
high-frequency discrete-time family (KNOWN, Nutz–Prosperi). Theorem R explains from
*inside* the limiting class why all regularization routes must land on the same point:
there is nowhere else to land.

---

## 6. Why quadratic — the scaling symmetry — PROVEN via Theorem R, stated as principle

**Remark 6.1.** The impact cost (1) is a quadratic form in the trading measures: the
whole frictionless game is 2-homogeneous under (x, X) ↦ (rx, rX), and Lemma 3 shows the
pinned equilibrium blocks scale *linearly* in x. A block-cost family compatible with
existence for all x must have a subdifferential that meets a *linear* function along the
entire pinned-block ray — and a convex function whose subdifferential contains a linear
function on R is exactly that quadratic. Proportional costs (1-homogeneous) and p-power
costs (p ≠ 2) break the symmetry, and Corollaries R1–R2 are the quantitative form of
that mismatch. This is the conceptual content of Theorem R: **the OW game's exact
LQ-scaling leaves room for exactly one friction shape.** It also delimits the result:
any model feature that breaks 2-homogeneity (nonlinear impact, signal terms) voids this
argument — consistent with the survey's observation that the LQ boundary "appears
essential to every known solution".

---

## 7. The friction family that evades rigidity — sharp open problem (CONJECTURED)

The interior normalization ∂c_t(0) = {0}, t ∈ (0,T), is not cosmetic: it is exactly
what makes Lemma 1(iii) an *equality* (constancy of U) and hence makes the flow rigid.
Consider instead the economically natural **proportional cost on all trading**
(total-variation/spread cost)

    C_TV(X^i) = κ ∫_{[0,T]} |dX^i_t|,   κ > 0.

Then every comparison in (5) acquires slack ±κ from both legs of the round trip:

  - the interior condition becomes the band |U(τ) − U(σ)| ≤ 2κ (no ODE pinning; the
    flow becomes a differential inclusion with a no-trade-region structure familiar
    from single-agent transaction-cost problems);
  - the endpoint inclusions gain width 2κ (no knife-edge);
  - Mode I's exploitation is capped: the straddling round trip's marginal profit
    (λ/2)|S^{−i}| is dominated by its cost 2κ as soon as κ ≥ (λ/4)|S^{−i}|, so the
    value-collapse mechanism shuts off for κ above an inventory-dependent threshold.

All three failure mechanisms identified in this note are therefore simultaneously
disabled — but the constructive tools (linear ODE, closed forms) are disabled with
them. **Open Problem 7.1 (proposed):** in the N-player OW game with cost C_TV and no
block costs, prove or refute: for every x there is κ̄(x) < ∞ such that a Nash
equilibrium exists for all κ > κ̄(x). A positive answer would be, to my knowledge, the
first *robust* (open-set-of-frictions, non-knife-edge) equilibrium existence result for
a multiplayer transient-impact game, and the natural next attempt on this problem. My
expectation (CONJECTURED, from the band structure): existence holds for κ large with a
no-trade/impulse equilibrium, and the interesting question is the minimal κ̄(x) and
whether κ̄ ~ λ|x|·const, matching Mode I's threshold scaling.

---

## 8. Honest accounting: what is proven, what is not, and the exact gaps

Proven here (deterministic strategy class, exponential kernel, full information):
  - Lemma 1 (generalized jump FOCs; subdifferential form) — new at this generality.
  - Lemma 2 (no interior jumps; interior AC + ODE forced by the FOC; independent
    re-derivation of CN Lemma 4.4) — result KNOWN for quadratic costs, proof extended.
  - Lemma 3 (flow-pinning, c-independent blocks; nondegeneracy for all parameters) —
    new as a statement; implicit computations exist inside CN's quadratic-class proofs.
  - Theorem R (rigidity: uniform-in-x existence forces the CN quadratic block cost;
    initial side N ≥ 2, terminal side N ≥ 3) — new.
  - Corollaries R1–R3 (impossibility of spread-type, power-type, flat-near-zero block
    costs) — new.
  - Proposition M1 (value-collapse with explicit rate) — sharpens CN Prop. E.4(iii).
  - Mode II spectral characterization + externality-pricing interpretation — new
    packaging of CN's Theorem 4.5 content; the subspace statement is, I believe, the
    sharpest available answer to "what exactly fails".

Verified numerically against CN's published closed forms (two unrelated parameter sets;
script in repo): flow-pinning constants, interior constancy, jump FOCs, Mode-II
residuals, proportional-cost knife-edge. All at machine precision.

Gaps and open residue (precise):
  (G1) Adapted (non-randomized, FM-predictable) equilibria: Lemma 1 extends (CN's
       Lemma E.1/E.3 machinery is already adapted-ready), but the flow-pinning Lemma 3
       needs a conditional version; CN's Appendix E does the analogous extension for
       quadratic costs at real length. Until done, Theorem R's hypothesis is
       "deterministic equilibrium for every x". Randomized equilibria are excluded
       (KNOWN, arXiv:2503.08833).
  (G2) N = 2 terminal-side rigidity: reduced to the explicit one-dimensional condition
       in Remark 4.2; CONJECTURED to force the magic cost; not proven.
  (G3) Sufficiency at knife-edge points (e.g. Corollary R1's exceptional inventory):
       necessity arguments only; I did not verify that an equilibrium actually exists
       there (global optimality under nonsmooth costs unverified). Stated as "at most".
  (G4) Non-exponential kernels: everything here uses the OW kernel's Markovian
       structure (the ODE reduction). CN conjecture singular kernels need no
       regularization; my Mode-I diagnosis is consistent (singular kernels price blocks
       out and restore round-trip coercivity), but nothing here proves it.
  (G5) The original OP3 remains open in all its hard directions: closed-loop equilibria,
       concave impact, asymmetric information. This attempt characterizes and closes
       the regularization question for one tractable corner; it does not advance the
       closed-loop or nonlinear-impact frontiers.

Calibration: this is genuine but incremental progress — a complete answer to the
"why does existence fail and is the fix canonical" sub-question within the block-cost
class (modulo G1/G2), obtained by extending the machinery of the very recent CN line of
work rather than by inventing new machinery. The deepest structural lesson extracted:
existence in the frictionless N-player game fails not for want of better fixed-point
theorems but because the simultaneous-execution externality is a linear arbitrage
against a non-coercive energy form (Mode I), and any friction that restores existence
uniformly must both restore coercivity and *exactly price that externality*, which the
model's 2-homogeneity permits only one convex cost to do (Theorem R). The natural
escape hatch — frictions with subdifferential bands everywhere, i.e. proportional
transaction costs on all trades — is identified as the sharp next open problem (7.1).

## References

- S. Campbell, M. Nutz, *Optimal Execution among N Traders with Transient Price
  Impact*, arXiv:2501.09638v2, Math. Finance (2026). [CN]
- S. Campbell, M. Nutz, *Randomization in Optimal Execution Games*, arXiv:2503.08833v2.
- M. Nutz, A. Prosperi, *High-Frequency Analysis of a Trading Game with Transient Price
  Impact*, arXiv:2512.11765.
- A. Schied, E. Strehle, T. Zhang, *High-frequency limit of Nash equilibria in a market
  impact game with transient price impact*, SIAM J. Fin. Math. 8 (2017) 589–634.
- A. Schied, T. Zhang, *A market impact game under transient price impact*, Math. Oper.
  Res. 44 (2019) 102–121.
- X. Luo, A. Schied, *Nash equilibrium for risk-averse investors in a market impact
  game with transient price impact*, Market Microstructure & Liquidity 5 (2019).
- E. Strehle, *Optimal execution in a multiplayer model of transient price impact*,
  Market Microstructure & Liquidity 3 (2017).
- A. Obizhaeva, J. Wang, *Optimal trading strategy and supply/demand dynamics*,
  J. Fin. Markets 16 (2013) 1–32.
- Survey context: `papers/execution_impact_survey.md` (§1.4, §4 OP3) in this repo.

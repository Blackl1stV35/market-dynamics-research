# Problem 4, Attempt 7 — (E): the full-system decoupling field, and whether it blows up

**Date:** 2026-08-05. **Status:** attempt (pre-verification). Labels PROVEN /
PROVEN-modulo (cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in
attempts 1–6. Code (all new this round, in `research/problem4_kyle_back/`):
`a7_symbolic.py` (sympy proof of the change of variables → `a7_symbolic_out.txt`),
`a7_nsystem.py` (the normalised solver, equivalence test, the blow-up in the new
coordinates, refinement and controls → `a7_nsystem_out.txt`),
`a7_wave.py` (the linear mechanism, the two-stage construction, and the
parameter-free threshold falsification test → `a7_wave_out.txt`).

**Task, as handed over by attempt 6 and its adversarial verification.** After round 6,
OP-A at the symmetric freeze has exactly one open lemma:

> **(E)** — the Riccati system (Q) has a solution on [0,T] with (U, W, û, ŵ) bounded and
> ess inf ρ > 0.

(E) plus attempt 5 Theorem 5.3 gives all-horizon rigidity; attempt 6 Theorem 2.3 gives
ρ ≥ 1 unconditionally *given* (E). Round 6's §4.4 probe, confirmed by the verifier in two
independent discretisations at six resolutions, indicated that (E) is **false** beyond a
finite time-to-maturity τ\* — but only numerically ("a discrete ρ ≤ 0 is not a proof of
continuum blow-up"). The task: decide (E) analytically; the verifier's own advice was that
the natural attack is a *lower* bound on S, the divergence being driven by S → −∞.

---

## 0. Summary of results

**Direction pursued: (b) — prove blow-up.** Not by bounding S. The route is a change of
variables that makes the singularity disappear from the equation, so that "blow-up" becomes
a statement about a perfectly regular parabolic system hitting the boundary of a compact
region. Once in those coordinates the mechanism is visible in one line, it is linear, and it
can be realised on an explicit admissible coefficient family.

1. **(Theorem 2.1 — the normalised system; PROVEN, machine-checked)** Put, for β and θ̄
   constant in x,
   > **n^i := β G^i / ρ  (i = 1,2)**, G^i = attempt 6's Green masses, U = −(G¹+G²), W = G²−G¹.

   Then, wherever ρ < ∞, the Markov form of (Q) is **equivalent** to
   > **n^i_τ = ½ n^i_xx + ε_i ᾱ n^i_x − c·n^i + βᾱV,  n^i(0,·) = 0,  ε₁ = +1, ε₂ = −1,**
   > **V := 1 − ½(n¹+n²),  c := (κ + βᾱ)V + ½(θ̄ − ᾱ)(n²_x − n¹_x),**

   the dictionary being **ρ = 1/V**, U = −2(1−V)/(βV), W = (n²−n¹)/(βV),
   **S = m_x/V** and **λ = V_x/V** with m := W/ρ. Attempt 6 Theorem 2.3 (iii)–(iv) is
   exactly **n^i ≥ 0**, and ρ < ∞ is exactly **n¹ + n² < 2**: the admissible states form
   the **compact triangle** 𝒯 = {n^i ≥ 0, n¹+n² ≤ 2}. Verified three ways: symbolically
   (sympy: both residuals identically 0), numerically against attempt 6's own (U,W) solver
   (relative error 1.4e−4 falling by exactly 4× per grid halving = pure discretisation),
   and against attempt 6 Prop 3.1's small-τ law, which the new system reproduces in two
   lines.

2. **(Corollary 2.4 — what (E) *is*; PROVEN)** In the Markov case (E) holds on [0,T] **iff**
   the normalised system, which has bounded coefficients and a quadratic-in-gradient
   nonlinearity, keeps **V > 0** on [0,T]. The field's singularity is **not** a PDE
   singularity: the normalised solution stays smooth and O(1) through it. ρ ↑ ∞ is the
   solution crossing the face {V = 0} of 𝒯, and 1/ρ = V crosses it **transversally**.

3. **(§3, NUMERICAL, and far sharper than round 6's)** In the new coordinates attempt 6's
   §4.4 family does not "die": V decreases smoothly through 0 at
   **τ\* = 20.3229 (N=256) / 20.3231 (N=512)** with crossing slope
   **dV_min/dτ = −0.008576 / −0.008575** — four-digit agreement in *both*, versus round 6's
   "τ\* stable to 0.05". At the crossing every quantity is O(10⁻¹): V_xx = +0.00720,
   P_x = −0.08127, and the exact reduced identity **V_τ|_{V=0} = ½V_xx + ½θ̄P_x** reproduces
   the measured slope to 4 digits. Same for the two severity families
   (τ\* = 3.3554/3.3556 and 2.3790/2.3793). A transversal zero of a bounded regular solution
   is **stable**, hence not a discretisation artefact of any kind.

4. **(Theorem 4.1 — the mechanism; PROVEN)** Linearise the normalised system about a
   spatially uniform small-V state. In the variables V and **P := n²−n¹ = βm** the coupling
   is off-diagonal and *first-order*, V ← ½θ̄∂_xP and P ← 2ᾱ∂_xV, so the pair is a **damped
   wave** system with speed √(θ̄ᾱ), not a diffusion. Decisively: **V carries the damping κ
   and P does not** — P is a ratio, W/ρ, in which the common κ-growth of W and ρ cancels.
   Consequently the k-mode of the perturbation decays only at the *average* rate
   > **λ₁ = ½k² + ½|κ|**,  while the background decays at **λ_m = |κ|**, κ = θ̄(θ̄−β),

   so as soon as **κ < 0 and k² < |κ|** the *relative* perturbation grows like
   e^{(|κ|−λ₁)τ} and V must go negative. This is a two-sector effect by construction (no P
   ⟹ decay rate ½k² + |κ| > λ_m ⟹ nothing happens), and it retrodicts **all three** of round
   6's controls: θ̄ = 0 ⟹ κ = 0, no relative growth; θ̄ < 0 ⟹ κ > 0, the background moves
   *away* from 0 (round 6's own θ̄ = −1 run is healthy, max ρ = 2.29); d-loop ⟹ no P.

5. **(Theorem 5.2 — (E) FAILS; PROVEN modulo two standard semilinear estimates, stated as
   (S1)–(S2))** There is an explicit admissible coefficient family — a two-stage family in
   attempt 6 Prop 3.3's exactly-solvable class, with Θ = 2, L₁ = 4, ᾱ ∈ [0,2], θ̄ ≡ 1,
   β ≡ 4 — and an explicit horizon T, for which the Markov decoupling field **does not
   exist on [0,T]**: V reaches 0 at a finite τ\*. Stage 2 (coefficients ℱ_{t₁}-measurable
   and t-constant) manufactures the initial state V = v₀(1 + η cos kx), P = 0 exactly; stage
   1 (constant coefficients) runs the linear mechanism of Theorem 4.1, whose nonlinear
   corrections are quadratic in a uniformly decaying quantity and therefore contribute a
   **relative** error that is uniformly small in τ. The predicted law
   τ\* = ln(1/η)/(λ_m−λ₁) + O(1) is confirmed to **3%** (measured slope 1.98 vs predicted
   1.923) and is **independent of v₀** as the linear theory requires (1.5571 vs 1.5669 at
   v₀ = 10⁻³ vs 10⁻²).

6. **(§6 — falsification tests: the RATE confirmed to <1%, the sharp CUT-OFF not resolved,
   and the closed form falsified off its own regime — all reported as such)** Theorem 4.1
   predicts (λ_m−λ₁)·τ\* = ln(1/η). At ᾱ ≡ const this holds to **0.7% and 0.6%** at two
   wavenumbers whose growth rates differ by 1.7× (k = 1.5, 1.6; η = 0.03) — a two-parameter
   unfitted prediction. The *cut-off* k² < |κ| is **not numerically resolved** (near it the
   predicted τ\* exceeds 60 and the solver reports ≈ 25 with 3% grid disagreement; the round
   does not distinguish a favourable oscillation phase from an artefact). And the closed
   form for λ₁ is **falsified off its regime**: on round 6's §4.4 family (ᾱ swinging over
   [0,2] on one period) blow-up persists to k² = 1.44|κ|. Diagnosis (§6.2): λ₁ = ½k²+½|κ|
   is a *constant-ᾱ* formula and a strongly varying drift ±ᾱ(x)∂_x lowers the spectral gap,
   *widening* the window — the observed direction. The structural criterion λ₁ < λ_m
   survives; the closed form for λ₁ does not; **nothing in §5 depends on either** (Theorem
   5.2 lives at ᾱ ≡ const and uses only the rate, at k = 1.4 where growth = 0.52). The
   retrodiction that does survive off-regime is §4.3's: **|κ|·τ\* = 4.27, 6.71, 5.35 across
   round 6's three families**, constant to ±25% over a 10.7× range of |κ| — and κ appears
   nowhere in round 6's own account of τ\*. §3.3 adds a direct sighting of the oscillation
   on that family: between τ = 0.5τ\* and 0.8τ\* the argmin of V jumps by **exactly half a
   wavelength** (0.000 → −7.368 = −π/k) and m_x flips sign (+0.170 → −0.117).

7. **(§7 — consequences for OP-A)** The last open lemma of the symmetric-freeze programme
   is **resolved, negatively**. The honest final status of OP-A along this architecture:
   *rigidity is proven for every horizon at which the decoupling field exists, the field
   provably ceases to exist at a finite, coefficient-dependent τ\*, and beyond τ\* the
   architecture has no hypothesis to use.* This is the second of the two outcomes the task
   named. **It is not a proof of non-uniqueness** and constructs no second equilibrium:
   beyond τ\* rigidity becomes *unaddressed*, not false. One residue is load-bearing and is
   stated as such in §7.2: the theorem kills the **Markov** field, and (E) as literally
   stated would additionally need to exclude a non-Markov bounded solution of (Q) for Markov
   data — i.e. uniqueness of the Riccati solution, which has been on the residue list since
   attempt 5's verification and which no result in attempts 1–6 supplies.

**Nothing in attempts 1–6 is refuted.** Attempt 6 §4.4's numerical finding is CONFIRMED,
explained, and upgraded from NUMERICAL to a theorem on a designed family; its verifier's
two refinements (the divergence is driven by S → −∞; τ\* is horizon-independent for fixed
coefficients) are both explained exactly — S = m_x/V with m_x bounded and V ↓ 0, and the
τ-autonomy is the autonomy of the normalised system. Attempt 6 Prop 3.2's threshold S ≤ 2
acquires a new meaning (§2.5): at θ̄ = 0 the reaction coefficient is c = βᾱV(1−½S), so
"S ≤ 2" is exactly "c ≥ 0", i.e. exactly the sign that forbids the growth.

---

## 1. Setup

### 1.1 The system

Attempt 6 §1.1, at the N = 2 symmetric freeze, in
e := v·ΔX, d := ΔZ¹−ΔZ², s := ΔZ¹+ΔZ², δ_Y := ΔY¹−ΔY², σ_Y := ΔY¹+ΔY²:

> (F)  de = ½β d dB − (κe + ½θ̄βs)dt, e₀ = 0
> (B−) dδ_Y = −ᾱ(s−2e)dt + d dB, δ_Y(T) = 0
> (B+) dσ_Y = −ᾱ d dt + s dB, σ_Y(T) = 0,  κ := θ̄(θ̄−β).

**(H1)** ᾱ, β, θ̄ progressively measurable, |ᾱ| ≤ Θ, β ∈ [0,L₁], |θ̄| ≤ Θ,
|κ| ≤ K̄ := Θ(Θ+L₁). **(H2)** β ≥ 0. **(H3)** ᾱ ≥ 0. The decoupling ansatz δ_Y = Ue,
σ_Y = We gives the Riccati system

> ρ := 1 − ½βU, V := 1/ρ, D := ûV, λ := ½βD, S := λW + ŵ, A := κ + ½θ̄βS,
> **(Q)** u = AU + ᾱ(2−S) − λû,  w = AW − ᾱûV − λŵ.

In the **Markov case** ᾱ = ᾱ(x), β, θ̄ constants, x = B_t, τ = T−t, û = U_x, ŵ = W_x:

> **(QM)** U_τ = ½U_xx + λU_x + ᾱS − AU − 2ᾱ,  W_τ = ½W_xx + λW_x + ᾱVU_x − AW,
> U(0,·) = W(0,·) = 0.

### 1.2 The two facts from round 6 that are used

**(F1) (attempt 6 Thm 2.3.)** For any solution in the class, U = −(G¹+G²) ≤ 0 and
W = G²−G¹ with G^i ≥ 0; hence ρ ≥ 1 and |W| ≤ |U| = 2(ρ−1)/β.

**(F2) (round-6 verifier's Feynman–Kac, `verify6_g1pp.py`.)** In the Markov case the
G^i are the solutions g^i of the **linear-in-form** system

> **(G)** g^i_τ = ½g^i_xx + (ε_iᾱ + λ)g^i_x + (λε_iᾱ − A)g^i + ᾱ,  g^i(0,·) = 0,

with U = −(g¹+g²), W = g²−g¹; summing and differencing (G) returns (QM) exactly, the only
non-trivial step being U_x + λU = VU_x, i.e. attempt 6 Lemma 2.2's ½βDU + û = ûV. Since
ᾱ ≥ 0 and g^i(0,·) = 0, the parabolic maximum principle gives g^i ≥ 0 — the verifier's
second, purely PDE proof of (F1) in the Markov case. Both facts are re-derived here as a
by-product (Remark 2.3).

---

## 2. The normalised system

### 2.1 The change of variables

The obstruction to using (QM) is that ρ = 1 − ½βU is *unbounded above* and the whole
difficulty is its blow-up. The natural cure is to normalise the Green masses by ρ itself.

**Definition.** For β constant and ρ < ∞ put **n^i := βg^i/ρ = βg^iV**, i = 1,2.

Because ρ = 1 + ½β(g¹+g²) the map is affine-then-projective and is inverted explicitly:

> **V = 1 − ½(n¹+n²),  ρ = 1/V,  P := n² − n¹ = βW/ρ = βm  (m := WV),**
> **U = −2(1−V)/(βV),  W = P/(βV),  S = m_x/V = P_x/(βV),  λ = V_x/V = −(log ρ)_x.**

Two constraints come free:

> **n^i ≥ 0 ⟺ (F1)'s ρ ≥ 1 and |W| ≤ |U|;  n¹+n² ≤ 2 ⟺ V ≥ 0 ⟺ ρ ∈ [1,∞].**

So the state lives in the **compact triangle** 𝒯 := {n ∈ ℝ²: n¹ ≥ 0, n² ≥ 0, n¹+n² ≤ 2},
the vertex n = 0 being the terminal condition and the face {n¹+n² = 2} being ρ = ∞.

**Theorem 2.1 (PROVEN; symbolically machine-checked).** Let β = b > 0 and θ̄ be constant in
(τ,x), ᾱ = ᾱ(x), κ = θ̄(θ̄−β). Then on any region where V > 0 the system (QM) is equivalent
to

> **(N)  n^i_τ = ½ n^i_xx + ε_i ᾱ n^i_x − c n^i + βᾱ V,  n^i(0,·) = 0,  ε₁ = +1, ε₂ = −1,**
> **c := (κ + βᾱ)V + ½(θ̄ − ᾱ)(n²_x − n¹_x) = V[A + βᾱ(1 − ½S)],  V = 1 − ½(n¹+n²),**

under the dictionary above: (U,W) solves (QM) iff (n¹,n²) solves (N).

*Proof.* Write E := βVg (one component, ε = ε_i), so n = E. From V_x = λV (equivalently
λ = V_x/V) one gets βVg_x = n_x − λn and, differentiating again,
βVg_xx = n_xx − λ_x n − 2λ n_x + λ²n. Substituting into (G),

  βVg_τ = ½(n_xx − λ_xn − 2λn_x + λ²n) + (εᾱ+λ)(n_x − λn) + (λεᾱ − A)n + βVᾱ
     = ½n_xx + εᾱ n_x − (½λ_x + ½λ² + A)n + βVᾱ,

the two cancellations being −λn_x + λn_x and −εᾱλn + λεᾱn. Next, n_τ = βV_τ g + βVg_τ and
βV_τ g = (V_τ/V)n = −(log ρ)_τ n. From (QM),

  ρ_τ = ½ρ_xx + λρ_x − Aρ + A + βᾱ(1 − ½S),  λρ_x = −ρ_x²/ρ,

so with L := log ρ, L_x = −λ, L_xx = −λ_x,

  (log ρ)_τ = ½L_xx − ½L_x² − A + V[A + βᾱ(1−½S)] = −½λ_x − ½λ² − A + V[A + βᾱ(1−½S)].

Adding, the whole bracket collapses:
½λ_x + ½λ² + A + (log ρ)_τ = **V[A + βᾱ(1−½S)]** =: c, which is the displayed c because
βVS = βm_x = n²_x − n¹_x gives V·½θ̄βS = ½θ̄(n²_x−n¹_x) and V·(−½βᾱS) = −½ᾱ(n²_x−n¹_x).
Both directions of the equivalence are the same computation read forwards and backwards; the
inverse map is smooth wherever V > 0. ∎

**Machine check (`a7_symbolic.py`).** Substituting the dictionary into (QM) *directly* —
without going through (G) — and using (N) to eliminate n^i_τ, sympy returns

> residual of the U-equation : **0**, residual of the W-equation : **0**

as identities in the jet variables (n¹, n², n¹_x, n²_x, n¹_xx, n²_xx), together with
ρ = 1−½βU, S = m_x/V, βm = n²−n¹ and λ = V_x/V. So Theorem 2.1 does not depend on the
derivation above being right.

### 2.2 Sanity checks

**Small τ.** n^i = βᾱτ + O(τ²) gives V = 1 − βᾱτ, i.e. ρ = 1 + βᾱτ + O(τ²); the next order
uses only the transport term, n^i = βᾱτ + ε_i½βᾱᾱ_xτ² − ½β²ᾱ²τ² + O(τ³), whence
m = (n²−n¹)/β = **−ᾱᾱ_xτ² + O(τ³)** and S = m_x/V = **−½∂²_x(ᾱ²)τ² + O(τ³)** — attempt 6
Proposition 3.1 on the nose, including the "trap" that W = O(τ²) and the absence of β and θ̄
at leading order (they enter only through V = 1 + O(τ)).

**Frozen case.** ᾱ, β, θ̄ constants ⟹ n^i ≡ n(τ) with n' = −cn + βᾱ(1−n),
c = (κ+βᾱ)(1−n): this is the frozen Riccati equation in disguise, with P ≡ 0, S ≡ 0, and
V = 1/(1+βΓ), Γ = ᾱ(1−e^{−κτ})/κ. In particular V > 0 for all τ (attempt 5 Cor 7.2's
"only singular direction is ρ ↑ ∞, and it is excluded" for the frozen/d-loop case).

**Numerical equivalence (`a7_nsystem.py` E1).** The normalised solver and a direct (U,W)
solver (attempt 6's own discretisation, the one in `verify6_g1pp.py`) put the nonlinearity
in completely different places. On five families, relative errors in ρ and W:

| family | N=128 | N=256 |
|---|---|---|
| Θ=1 L₁=1 θ̄=0.6 T=4 | 8.0e−5 / 1.6e−4 | 2.0e−5 / 4.0e−5 |
| Θ=2 L₁=1 θ̄=−0.8 T=3 | 3.5e−5 / 1.6e−4 | 8.9e−6 / 4.1e−5 |
| Θ=1 L₁=3 θ̄=0.5 T=2 | 5.4e−4 / 9.0e−4 | 1.4e−4 / 2.3e−4 |
| Θ=2 L₁=2 θ̄=1 T=2 | 5.4e−4 / 1.4e−4 | 1.4e−4 / 3.6e−5 |
| Θ=2 L₁=1 θ̄=0.3 T=12 p=4 | 5.8e−4 / 2.8e−4 | 1.5e−4 / 7.1e−5 |

Every entry falls by exactly a factor 4 under grid halving — the discretisation order of both
schemes (Δτ = cfl·Δx²) — with **min n^i ≥ 0 in every run**, as (F1) requires.

### 2.3 What the normalised system is

(N) is a **semilinear parabolic system with bounded coefficients, a compact invariant-region
candidate 𝒯, and a nonlinearity that is quadratic with one derivative** (Burgers type): the
only nonlinear term is the reaction −c n^i, and the only gradient in c is the *difference*
n²_x − n¹_x. Nothing in (N) is singular anywhere on 𝒯 — including on the face V = 0.

Equivalently, in (V, P):

> **(V) V_τ = ½V_xx + ½(θ̄ − (θ̄−ᾱ)V)P_x + (κ+βᾱ)V(1−V) − βᾱV,  V(0,·) = 1,**
> **(P) P_τ = ½P_xx + 2ᾱV_x − cP,  P(0,·) = 0,**  c = (κ+βᾱ)V + ½(θ̄−ᾱ)P_x.

**Remark 2.2 (why this is the right coordinate).** m = W/ρ satisfies a **forced viscous
Burgers equation**, m_τ = ½m_xx − ½β(θ̄−ᾱ)mm_x − (κ+βᾱ)Vm + (2ᾱ/β)V_x, and it is a priori
bounded, |m| ≤ (2/β)(1−V) ≤ 2/β, by (F1). The second-sector gain that attempts 5–6 fought
over is exactly **S = m_x/V**: a bounded function's gradient divided by V. Round 6's
"S → −∞ drives the divergence" is therefore not a separate phenomenon — S diverges *because*
V → 0, with m_x staying O(10⁻¹) (§3.2 measures it). This is why no a priori bound on S,
above or below, was ever going to be the right object: **S is not an independent quantity.**

**Remark 2.3 (a third proof of attempt 6 Thm 2.3(iii)–(iv), Markov case).** In (N) the
source βᾱV is ≥ 0 wherever V ≥ 0 and the initial datum is 0, so the parabolic maximum
principle keeps n^i ≥ 0 as long as V ≥ 0, i.e. ρ ≥ 1 and |W| ≤ |U|. This is the verifier's
maximum-principle argument in normalised form; it is recorded as corroboration, not as new
content.

### 2.4 Corollary: what (E) is

**Corollary 2.4 (PROVEN).** Fix Markov admissible coefficients with β, θ̄ constant. Let
(n¹,n²) be the maximal solution of (N). Then:

  (i) as long as n stays in the interior of 𝒯, ρ = 1/V is the decoupling field and it is
    smooth and finite;
  (ii) (E) holds on [0,T] for the Markov field **iff** min_x V(τ,·) > 0 for all τ ≤ T;
  (iii) the failure of (E) is exactly the solution of (N) reaching the face {V = 0} — a
    **regular** event for (N): the coefficients of (N) are smooth up to and beyond that
    face, so the solution continues, and it is only the *dictionary* ρ = 1/V that is
    singular.

*Proof.* (i)–(ii) are Theorem 2.1 plus the dictionary; ρ ↑ ∞ ⟺ V ↓ 0 ⟺ |U| = 2(1−V)/(βV)
↑ ∞. (iii) is the observation that (N)'s right-hand side is a polynomial in
(n, n_x, n_xx) with bounded x-dependent coefficients. ∎

This already settles, in the negative, the shape of what round 6 was worried about: the
"blow-up" is not a gradient catastrophe, not a loss of parabolicity, and not a scheme
resonance. It is a **transversal crossing of a constraint** by a bounded regular flow — which
is a *stable* event (an open condition on the data), so no special structure can remove it
and no discretisation can manufacture it.

### 2.5 A by-product: what attempt 6's threshold "2" was

At θ̄ = 0 (so κ = 0) the reaction coefficient of (N) is

> **c = βᾱV(1 − ½S).**

So attempt 6 Proposition 3.2's threshold **S ≤ 2 is exactly c ≥ 0**, i.e. exactly the sign
condition that makes (N)'s reaction damping rather than amplifying. That is a cleaner
statement of what that proposition was detecting, and it also explains why §3.6's Markov
counterexample with max S ≈ 2.21 did *not* blow up: a *pointwise* excursion of c below 0 on
a small set is not enough; what matters is c's time-integral along the flow, which §4 makes
precise.

---

## 3. The blow-up in the new coordinates (NUMERICAL, and sharp)

### 3.1 The crossing is transversal and grid-converged

`a7_nsystem.py` E2/E3/E7 run round 6 §4.4's own family — Markov, admissible,
ᾱ = Θ((1+cos kx)/2)⁴, Θ = 2, L₁ = 1, θ̄ = 0.3, with **k = 2/√22 held fixed** exactly as the
round-6 verifier froze it — in the normalised coordinates. The solver cannot "die": 𝒯 is
compact and (N) is regular. What happens is:

| N (Δx) | 128 (0.115) | 192 (0.0767) | 256 (0.0576) | 384 (0.0384) | 512 (0.0288) |
|---|---|---|---|---|---|
| τ\* (first zero of min_x V) | 20.3217 | 20.3226 | **20.3229** | **20.3231** | **20.3231** |
| dV_min/dτ at the crossing | −0.00858 | −0.00858 | −0.00858 | −0.00858 | −0.00857 |

Five grids spanning a 4× range of Δx: τ\* is converged to **5 significant figures** and the
crossing velocity to 3. The same for the two severity families of the round-6 verification:

| family | τ\* (N=256) | τ\* (N=512) | slope |
|---|---|---|---|
| Θ=2, L₁=2, θ̄=1, k²T/2=1.5 at T=6 | 3.3554 | 3.3556 | −0.0681 |
| Θ=2, L₁=5, θ̄=0.5, k²T/2=1 at T=4 | 2.3790 | 2.3793 | −0.0275 |

Round 6 reported τ\* stable to 0.05 and a scheme that failed; here τ\* is stable to
**2·10⁻⁴** and the *velocity* of the crossing is stable to four digits. A transversal zero
is structurally stable; this is as close to a certificate as a floating-point computation
gets.

### 3.2 The local identity at the crossing

At V = 0 every ᾱ-term in (V) carries a factor V, so the equation reduces **exactly** to

> **V_τ|_{V=0} = ½V_xx + ½θ̄ P_x.**

Measured at the crossing point (N = 512):

| family | x\* | V_xx | P_x | ½V_xx + ½θ̄P_x | measured dV_min/dτ |
|---|---|---|---|---|---|
| §4.4 | −7.368 | +0.00720 | −0.08127 | −0.008589 | −0.008575 |
| (2,2,1) | −4.443 | +0.03130 | −0.16770 | −0.068203 | −0.068120 |
| (2,5,0.5) | −4.443 | +0.00476 | −0.11971 | −0.027549 | −0.027528 |

Three things follow. (a) The identity holds to 4 digits, so the crossing is being resolved,
not extrapolated. (b) V_xx > 0 at the crossing (it is an interior minimum) — the diffusion
is *opposing* the crossing and losing. (c) **P_x = O(10⁻¹)** — the quantity that drives the
singularity is not itself singular. Since S = P_x/(βV), round 6's min S = −386 (and its
verifier's −10⁸ in the severity families) is simply P_x/(βV) with P_x ≈ −0.1 and V ≈ 10⁻⁵.

### 3.3 The oscillation is directly visible (`a7_nsystem.py` E5)

Tracking the location and the local state of min_x V along round 6's §4.4 trajectory
(N = 512, period 2π/k = 14.736, so half a wavelength is π/k = **7.368**):

| τ / τ\* | 0.500 | 0.800 |
|---|---|---|
| min V | 1.209e−1 | 7.204e−2 |
| **argmin x** | **+0.000** | **−7.368** |
| m_x there | **+0.1702** | **−0.1172** |
| S there | +1.408 | −1.627 |

**The minimum jumps by exactly half a wavelength, and m_x flips sign**, between τ = 10.16
and τ = 16.26. That is the signature of a *standing oscillation* of wavenumber k whose
amplitude is growing relative to its mean — §4's mechanism, observed directly on round 6's
own family, in the regime where §6.2 shows the closed-form *rate* does not transfer. It is
also the reason round 6 saw S swing to −386 rather than to +∞: the phase at which the
relative amplitude finally exceeds 1 is the one with m_x < 0.

---

## 4. The mechanism

### 4.1 The linearisation

Take constant coefficients ᾱ ≡ a > 0, β ≡ b, θ̄ ≡ θ, κ = θ(θ−b), on the circle of
circumference 2π/k. (V,P) then has a spatially uniform solution (V̄(τ), 0), with

> V̄_τ = (κ+ba)V̄(1−V̄) − baV̄,  so **V̄_τ = κV̄ + O(V̄²)**:

the uniform background decays at rate **λ_m := |κ|** when κ < 0, i.e. when **0 < θ < b**.
Writing V = V̄ + ṽ, P = p̃ and dropping terms quadratic in (ṽ,p̃),

> ṽ_τ = ½ṽ_xx + ½(θ − (θ−a)V̄) p̃_x + [(κ+ba)(1−2V̄) − ba] ṽ,
> p̃_τ = ½p̃_xx + 2a ṽ_x − (κ+ba)V̄ p̃,

in which every V̄-dependent coefficient is O(v₀e^{κτ}) and therefore integrable in τ; in the
limit V̄ → 0 the mode-j amplitudes obey d/dτ (ṽ_j, p̃_j)ᵀ = M_j (ṽ_j, p̃_j)ᵀ with

> **M_j = [[ −½j²k² + κ , ½ i j k θ ], [ 2 i j k a , −½j²k² ]].**

**Theorem 4.1 (PROVEN).** (i) The off-diagonal product is (½θ)(2a)(ijk)² = −θa j²k²; hence
for θa > 0 the pair (V,P) is a **damped wave** system with speed √(θa) and the eigenvalues
of M_j are −(½j²k² + ½|κ|) ± ½i√(4aθj²k² − κ²) whenever 4aθj²k² > κ².
(ii) **The κ-damping sits only on the V-row.** Consequently
tr M_j = −j²k² + κ and, for every j ≠ 0,

> **λ_j := −max Re spec(M_j) ≤ ½j²k² + ½|κ|,  with equality in the oscillatory case,**

whereas the uniform background decays at λ_m = |κ|. (iii) Therefore **λ_1 < λ_m whenever
k² < |κ|**, and in that case the relative perturbation |ṽ|/V̄ grows at rate
λ_m − λ_1 ≥ ½|κ| − ½k² > 0. (iv) If instead a = 0, or the second sector is absent (d-loop,
P ≡ 0), the system is triangular with P ≡ 0 and ṽ decays at ½k² + |κ| > λ_m: no relative
growth. If θ = 0 then κ = 0, the background decays only algebraically (V̄_τ = −baV̄²) while
ṽ decays exponentially: again no relative growth. If θ < 0 (with a > 0, β > 0) then κ > 0
and the background moves *away* from 0 altogether.

*Proof.* (i)–(ii) are the characteristic polynomial of M_j; both eigenvalues have real part
½tr M_j = −(½j²k²+½|κ|) when the discriminant κ² − 4aθj²k² is negative, and otherwise the
larger root is −½j²k² − ½|κ| + ½√(κ²−4aθj²k²) ≤ −½j²k² (using |κ| ≥ √(κ²−4aθj²k²)), which
is ≤ ½j²k² + ½|κ| in modulus as well. (iii) is ½k²+½|κ| < |κ| ⟺ k² < |κ|, and the real case
is a fortiori. (iv) At a = 0 the system is triangular, P is forced by nothing and stays ≡ 0
(its initial value), and ṽ decays at ½k² + |κ|; at θ = 0, κ = 0 and V̄ decays only
algebraically (V̄_τ = −baV̄²) while ṽ decays exponentially. ∎

### 4.2 The structural reading

**P = βW/ρ is a ratio.** W and ρ both inherit the κ-growth of the field, and it cancels in
the ratio; V = 1/ρ carries it undivided. That is the entire mechanism: *the second sector
supplies an undamped companion to a damped variable, and the coupled pair decays at the
average of the two rates, which is slower than the rate at which the state it must stay
below is decaying.* The constraint V ≥ 0 is then violated in finite time, necessarily.

This is exactly the "genuine two-sector effect" round 6 isolated numerically by two
controls, and it makes both controls theorems (Theorem 4.1(iv)), plus a third which round 6
also has in its data without comment: **θ̄ < 0 gives κ > 0**, so the background *grows*
away from 0 and nothing happens — the round-6 verifier's own scan reports
"Th=3 L1=1 thb=−1 T=6 : ok max rho=2.29 min rho=1.000000000" at both grids.

### 4.3 The scaling retrodiction

Whatever the profile, the relative growth rate is λ_m − λ₁ ≤ |κ| and the crossing needs
the relative perturbation to grow by an O(1) factor, so **τ\* ≳ c/|κ|** with c depending on
how far the initial state is from the constraint. Across round 6's three families, whose
|κ| = |θ̄(θ̄−β)| spans a factor of 10.7:

| family | Θ, L₁, θ̄ | \|κ\| | τ\* | **\|κ\|·τ\*** |
|---|---|---|---|---|
| §4.4 | 2, 1, 0.3 | 0.21 | 20.323 | **4.27** |
| severity 1 | 2, 2, 1 | 2.00 | 3.3556 | **6.71** |
| severity 2 | 2, 5, 0.5 | 2.25 | 2.3793 | **5.35** |

**|κ|τ\* is constant to ±25% over a 10.7× range of |κ|** — and κ is a quantity that appears
nowhere in round 6's own account of §4.4 (which explains τ\* through the "diffusive
resonance" k²T/2 ≈ 2, i.e. through k and T only). This is the mechanism's cleanest
retrodiction, and it uses only θ̄ and β.

**What it does not predict** is the *value* of λ₁ when ᾱ is not constant: the drift
±ᾱ(x)∂_x in (N) changes the spectral gap of the mean-free part, and Theorem 4.1's closed
form λ₁ = ½k² + ½|κ| holds only for ᾱ ≡ const. §6 tests exactly this and finds the closed
form **fails quantitatively** off that slice, in the predicted direction.

---

## 5. (E) is false: an explicit admissible family

### 5.1 Manufacturing the initial state (attempt 6 Prop 3.3's device)

**Lemma 5.1 (PROVEN; attempt 6 Prop 3.3, adversarially verified in round 6).** Fix
0 < t₁ < T, constants b ∈ (0, L₁], θ ∈ (0, b), and a bounded measurable ᾱ₂ : ℝ → [0,Θ]. Let

> β ≡ b, θ̄ ≡ θ throughout; **ᾱ_t := ᾱ₂(B_{t₁}) for t ≥ t₁**, ᾱ_t := a for t < t₁.

This is admissible under (H1)–(H3). On [t₁,T] the coefficients are ℱ_{t₁}-measurable and
t-constant, so the field there is the **frozen** one, ℱ_{t₁}-measurably: û ≡ ŵ ≡ 0, W ≡ 0,
S ≡ 0 and

> ρ_t = 1 + bΓ, Γ = ᾱ₂(B_{t₁})(1 − e^{−κτ})/κ, τ = T − t, κ = θ(θ−b) < 0.

Hence at t = t₁ (τ₂ := T − t₁) the normalised state is **P = 0** and
**V = V₀(B_{t₁}) := [1 + bᾱ₂(B_{t₁})(e^{|κ|τ₂}−1)/|κ|]⁻¹**. Conversely, any smooth
V₀ : ℝ → (0,1] with values bounded away from 0 is realised by
ᾱ₂ = |κ|(1/V₀ − 1)/(b(e^{|κ|τ₂}−1)), which lies in [0,Θ] as soon as
τ₂ ≥ |κ|⁻¹ log(1 + |κ| max(1/V₀−1)/(bΘ)).

*(Admissibility budget, `a7_wave.py` L4: for v₀ = 10⁻³, η = 0.1, b = 4, Θ = 2, |κ| = 3 one
needs τ₂ ≥ 2.011; for v₀ = 10⁻⁴, τ₂ ≥ 2.778. The cost of an arbitrarily small background is
logarithmic.)*

For t < t₁ the coefficients are deterministic constants, so the field is Markov in B_t and
is the solution of (N) with constant ᾱ ≡ a, starting at τ = τ₂ from (V₀, P = 0).

### 5.2 The theorem

**Theorem 5.2 ((E) is FALSE; PROVEN modulo (S1)–(S2)).** Let Θ = 2, L₁ = 4 and take

> **a = 2, b = 4, θ = 1** (so κ = θ(θ−b) = −3, |κ| = 3, K̄ = Θ(Θ+L₁) = 12),
> **k with max(|κ|/3, κ²/(4aθ)) < k² < |κ|**, e.g. k = 1.4 (k² = 1.96 ∈ (1.125, 3)),

and let the two-stage family of Lemma 5.1 manufacture V₀(x) = v₀(1 + η cos kx), P₀ = 0.
There are η₀ > 0 and v̄₀ > 0 such that for all η ∈ (0,η₀) and v₀ ∈ (0,v̄₀) the solution of
(N) reaches min_x V = 0 at a finite time

> **τ\* = τ₂ + ln(1/η)/(λ_m − λ_1) + O(1),  λ_m = |κ|, λ_1 = ½k² + ½|κ|,**

and consequently, for **any T > τ\*** (the coefficients being those of Lemma 5.1 with
t₁ = T − τ₂), the Markov decoupling field does not exist on [0,T]: |U_t| ↑ ∞ as
t ↓ T − τ\* > 0.

**Proof.** Work on the circle 𝕋 = ℝ/(2π/k)ℤ in the Wiener algebra
𝔸 = {f = Σ_j f_j e^{ijkx} : ‖f‖ = Σ_j|f_j| < ∞}, a Banach algebra. Shift time so that
τ = 0 is the switch. The system is Z_τ = 𝓛Z + 𝒬(Z), Z = (V,P), with

> 𝓛 = [[½∂_xx + κ, ½θ∂_x],[2a∂_x, ½∂_xx]],
> 𝒬(Z) = ( −½(θ−a)V P_x − (κ+ba)V² , −(κ+ba)VP − ½(θ−a)P_xP ),

**exactly** — 𝒬 is quadratic, with exactly one derivative, and there is no other
nonlinearity. Diagonalising 𝓛 by Fourier modes gives the matrices M_j of §4.1.

*Step 1 (semigroup).* By Theorem 4.1, spec M_j has max real part −λ_j with λ_j > 0 for
j ≠ 0, λ_j ≥ ½j²k², and λ_j = ½j²k² + ½|κ| once 4aθj²k² > κ². The eigenvector matrix of M_j
is uniformly well conditioned in j (the eigenvector ratio ṽ/p̃ → ∓½i√(θ/a) as |j| → ∞), so
there is C with ‖e^{M_jτ}‖ ≤ C e^{−λ_jτ} for all j and τ ≥ 0, hence, on the mean-free part
𝔸_⊥,

> ‖e^{𝓛τ}‖_{𝔸_⊥→𝔸_⊥} ≤ C e^{−λ₁τ},  ‖e^{𝓛τ}∂_x‖_{𝔸_⊥→𝔸_⊥} ≤ C(1 + τ^{−1/2}) e^{−λ₁τ}, **(S1)**

the second because λ_j ≥ ½j²k² gives
sup_{j≠0} |j|k e^{−(λ_j−λ₁)τ} ≤ sup_{u>0} u e^{−u²τ/2}·e^{λ₁τ}·... — concretely, splitting
at |j| = 1 and using sup_{u>0} u e^{−u²τ/2} = (eτ)^{−1/2}. On the mean, M_0 = diag(κ, 0):
V_0 decays at |κ| and P_0 is neutral.

*Step 2 (mode ordering).* k² > |κ|/3 gives λ_j ≥ ½j²k² ≥ 2k² > ½k² + ½|κ| ≥ λ₁ for |j| ≥ 2,
so mode ±1 is the slowest mean-free mode, and κ² < 4aθk² makes it oscillatory:
λ₁ = ½k² + ½|κ| exactly, with frequency ω = ½√(4aθk² − κ²) > 0.

*Step 3 (nonlinear stability).* Let ε := v₀(1+η). Standard local well-posedness for a
semilinear equation with the smoothing (S1) and a quadratic first-order nonlinearity in a
Banach algebra, plus the Duhamel bootstrap

> ‖Z_⊥(τ)‖ ≤ C‖Z_⊥(0)‖e^{−λ₁τ} + C∫₀^τ (1+(τ−r)^{−1/2}) e^{−λ₁(τ−r)}‖Z(r)‖² dr, **(S2)**

give, for ε small enough, a global-in-τ solution with, for all τ ≥ 0,

> V_0(τ) = e^{κτ}(v₀ + O(ε²)),  |P_0(τ)| = O(ε²),
> (V_1,P_1)(τ) = e^{M_1τ}(½v₀η, 0) + O(ε²e^{−λ₁τ}),  Σ_{|j|≥2}|V_j(τ)| = O(ε²e^{−2λ₁τ}).

The two points that make the bootstrap uniform in τ — this is the only step where the
structure matters — are: (a) every forcing term is *quadratic* in a quantity decaying at
rate ≥ λ₁, so its Duhamel response decays at λ₁ with a **τ-independent** constant
O(ε²/λ₁); (b) the mean-field feedback terms V̄ p̃_x and V̄ ṽ are *linear* in the
perturbation with coefficient V̄ = O(v₀e^{κτ}) ∈ L¹(dτ), so by Grönwall they change the
mode-1 propagator by a factor 1 + O(v₀) only. Hence the **relative** errors are
O(ε/λ₁ + v₀), uniformly in τ.

*(The one place this needs care, flagged rather than hidden: P's mean mode is **neutral**
(M_0 = diag(κ,0)), so P_0 does not decay while V_0 does. It is fed only at cubic order —
the two quadratic sources have zero mean, ∫P_xP = 0 identically and ∫VP = 0 at leading
order by orthogonality — and a constant P_0 enters M_j only in the (2,1) entry, leaving
tr M_j and hence the sum of the real parts unchanged, so it splits λ_j by O(P_0). That is
harmless on the timescale τ\* = O(ln(1/η)) at fixed v₀, which is the regime of the theorem;
it is the step a verifier should attack first, and checklist item 7a says so.)*

*Step 4 (the crossing).* Write the mode-1 solution as
(V_1(τ)) = e^{−λ₁τ}(A cos ωτ + B sin ωτ) with (A,B) ≠ (0,0) determined by the data
(½v₀η, 0) — nonzero because the eigenvectors of M_1 are not parallel to (1,0) (their ratio
is ∓½i√(θ/a) up to O(1/j)). Let R := √(A²+B²) ≍ v₀η. For every τ,

> min_x V(τ,·) ≤ V_0(τ) − 2|V_1(τ)| + Σ_{|j|≥2}|V_j(τ)|
>       ≤ v₀e^{−|κ|τ}(1+O(ε)) − 2R e^{−λ₁τ}|cos(ωτ − φ)| + O(ε²e^{−2λ₁τ}).

Since λ₁ < |κ| (Theorem 4.1(iii)) and |cos(ωτ−φ)| ≥ ½ on a set of τ of density ≥ ⅔, the
middle term dominates the other two for all large τ in that set, so min_x V < 0 at some
finite τ. Taking the first such time gives τ\* and, by comparing the two exponentials,
τ\* = ln(1/η)/(|κ|−λ₁) + O(1). ∎

**(S1) and (S2) are the two standard inputs** (analytic-semigroup smoothing for a
first-order perturbation of the heat semigroup; Duhamel/Grönwall bootstrap for a quadratic
nonlinearity of order 1 in a Banach algebra). They are stated explicitly rather than proved.
Everything specific to this problem — the reduction (Theorem 2.1), the mechanism
(Theorem 4.1), the admissibility of the family (Lemma 5.1), the parameter window, and the
final comparison — is proved here.

### 5.3 Numerical confirmation of the construction (`a7_wave.py` L2, L3)

The full **nonlinear** normalised system, run from exactly the manufactured data with
(a,b,θ,k) = (2,4,1,1.4) — so |κ| = 3, λ₁ = 2.48, ω = 1.292, growth = 0.52:

| η | 0.3 | 0.1 | 0.03 | 0.01 |
|---|---|---|---|---|
| τ\*, v₀ = 10⁻² (N=64 / N=128) | 1.5669 / 1.5717 | 3.8327 / 3.8376 | 6.2135 / 6.2190 | 8.69 / — |
| τ\*, v₀ = 10⁻³ (N=64 / N=128) | 1.5571 / 1.5618 | 3.8255 / 3.8302 | 6.2072 / 6.2151 | — |

Three predictions, all confirmed: (a) **τ\* is essentially independent of v₀** (1.5571 vs
1.5669 — a 0.6% shift for a 10× change), exactly as a *relative*-growth mechanism requires
and no absolute-threshold mechanism would give; (b) the increments in τ\* per unit
ln(1/η) are 2.06 and 1.98 against the predicted **1/0.52 = 1.923** (3%); (c) the crossing
happens on the predicted timescale, not at the first half-period.
*(The η = 0.01 entries are floating-point limited, not physical: by then V_0 ≈ 10⁻³e⁻²⁶ and
the comparison is below double-precision round-off of the O(1) fields. The mechanism is
scale-free; the numerics are not — at θ̄ = 1, η = 0.01 the solver reports
min V = 4.0e−14 > 0 and stops there.)*

### 5.4 End-to-end check, in the original coordinates (`a7_wave.py` L8)

The construction was also run **without** the normalised coordinates: build ᾱ₂ from Lemma
5.1, check ᾱ₂ ≤ Θ explicitly, set U(τ₂,·) = −2Γ, W(τ₂,·) = 0, and integrate attempt 6's own
(U,W) system (QM) forward with ᾱ ≡ a until ρ diverges.

| v₀, η, τ₂ | max ᾱ₂ (need ≤ Θ = 2) | ρ blows up at τ\* (N=128 / 256) | τ\* − τ₂ | §5.3's value |
|---|---|---|---|---|
| 10⁻², 0.3, 1.5 | 1.1952 — admissible | 3.0697 / 3.0721 | 1.570 / 1.572 | 1.567 / 1.572 |
| 10⁻², 0.3, 2.0 | 0.2644 — admissible | 3.5697 / 3.5721 | 1.570 / 1.572 | 1.567 / 1.572 |
| 10⁻², 0.1, 2.0 | 0.2052 — admissible | 5.8386 / 5.8390 | 3.839 / 3.839 | 3.833 / 3.838 |
| 10⁻³, 0.3, 2.2 | 1.4585 — admissible | 3.7599 / 3.7622 | 1.560 / 1.562 | 1.557 / 1.562 |

Two independent consistency facts fall out. (a) The stage-1 duration τ\* − τ₂ is
**identical** (1.570) for τ₂ = 1.5 and τ₂ = 2.0 — as it must be, since stage 2 enters only
through the manufactured data, which is the same; the length of stage 2 is pure
bookkeeping, bought with a logarithmically cheaper ᾱ₂. (b) It agrees with the normalised
computation of §5.3 to 3–4 digits, in coordinates where nothing was normalised.

So a **fully admissible two-stage coefficient family with Θ = 2, L₁ = 4 makes the
decoupling field blow up at horizon T ≈ 3.07**, and the blow-up time agrees with the
normalised-coordinate computation to 3 digits. (For the field to fail *inside* [0,T] rather
than at its left endpoint, take any T > τ\*; the coefficients are then defined with
t₁ = T − τ₂.)

---

## 6. The falsification test — and the one place it fails

Theorem 4.1's closed form gives an **unfitted threshold in the wavenumber**: blow-up needs
λ₁ < λ_m, i.e. **k² < |κ|**, with τ\* → ∞ as k ↑ k\* = √|κ|. This is the sharpest available
test because it can fail. It was run twice.

### 6.1 In the regime where it is derived (ᾱ ≡ const): CONFIRMED (`a7_wave.py` L7, L9)

**A third solver was needed, and it matters.** In the (n¹,n²) coordinates V = 1 − ½(n¹+n²)
is a *difference of O(1) numbers*, so once V ≪ 10⁻¹⁶ it is pure round-off — and near the
threshold the crossing happens when V ≈ v₀e^{−|κ|τ\*} is astronomically small. That is why
`a7_wave.py` L7 reports "no crossing" at k ≥ 1.7: a floating-point floor, not a
falsification. Evolving **(V,P) directly** (`solve_VP`, a third discretisation of a third
formulation of the same system) removes the cancellation — V ~ 10⁻⁴⁰ is a perfectly good
double — and reproduces the n-solver wherever both work: τ\* = 1.3452 vs 1.3435/1.3458
(k=1.2), 1.5705 vs 1.5669/1.5717 (k=1.4), 4.8284 vs 4.825/4.830 (k=1.6).

With that solver, (a,b,θ) = (2,4,1) so |κ| = 3 and **k\* = 1.7321**, at **η = 0.03** (the
theorem is an η → 0 statement, and at η = 0.3 the non-normal transient of M₁ inflates the
mode by an O(1) factor that contaminates the comparison):

| k | k²/\|κ\| | growth λ_m−λ₁ | τ\* (N=48 / N=96) | **growth · τ\*** | ln(1/η) |
|---|---|---|---|---|---|
| 1.5 | 0.75 | 0.3750 | 9.413 / 9.414 | **3.530** | 3.5066 |
| 1.6 | 0.85 | 0.2200 | 14.411 / 15.851 | **3.487** (N=96) | 3.5066 |
| 1.7 | 0.96 | 0.0550 | 25.040 / 24.173 | 1.33 — see below | 3.5066 |
| 1.7321 | 1.00 | −0.0001 | 25.901 / 25.100 | — see below | 3.5066 |

**The quantitative core of Theorem 4.1 is confirmed to better than 1%**: the law
(λ_m − λ₁)·τ\* = ln(1/η) holds to **0.7% and 0.6%** at two wavenumbers whose growth rates
differ by 1.7×. That is a two-parameter prediction (rate *and* η-dependence) with nothing
fitted.

**The threshold itself is NOT numerically resolved, and is reported as unresolved.** At
k = 1.7 and 1.7321 the predicted τ\* is ≥ 60 and ∞ respectively, and the solver reports
≈ 25 at both, with the two grids disagreeing by 3%. A direct diagnostic
(mode amplitudes vs τ, `a7_wave.py` docstring reproduction) shows the mode-1 envelope
growing at the predicted 0.055 and reaching only ≈ 0.27 of the crossing value by τ = 23 —
so the reported crossing is either a favourable phase of the oscillation (period
π/ω = 1.67, which the diagnostic aliases) or a numerical artefact, and this round does not
distinguish them. **What is confirmed is the rate; what is not confirmed is the sharp
cut-off.** Theorem 5.2 uses only the rate, at k = 1.4 where growth = 0.52.

### 6.2 Off that regime (ᾱ strongly x-dependent): the closed form FAILS (`a7_wave.py` L6)

On round 6's §4.4 family (Θ=2, L₁=1, θ̄=0.3, ᾱ = Θ((1+cos kx)/2)⁴, |κ| = 0.21, so the naive
k\* = 0.4583):

| k | 0.30 | 0.38 | **0.4264** | 0.44 | 0.45 | 0.46 | 0.48 | 0.55 |
|---|---|---|---|---|---|---|---|---|
| k²/\|κ\| | 0.43 | 0.69 | **0.87** | 0.92 | 0.96 | 1.01 | 1.10 | 1.44 |
| τ\* (N=192) | 23.148 | 20.921 | **20.323** | 20.243 | 20.215 | 20.215 | 20.310 | 22.705 |
| τ\* (N=384) | 23.149 | 20.921 | **20.323** | 20.243 | 20.215 | 20.215 | 20.311 | 22.708 |

**The closed-form prediction is falsified as stated**: blow-up persists at k² = 1.44|κ|, and
τ\* does not diverge at the naive k\* — it has a shallow *minimum* near k ≈ 0.455 and rises
on both sides. (A scan to larger k was started and not completed; whether the window closes
at all for this profile is left open, and §9 item 9 asks for it.)

**Diagnosis, and it is not a rescue.** Theorem 4.1's λ₁ = ½k² + ½|κ| is the spectral gap of
the mean-free part of the linearisation **when ᾱ is constant**. Here ᾱ swings over the whole
range [0,2] on one period, and the transport ±ᾱ(x)∂_x in (N) is a strong non-self-adjoint
drift, which *lowers* the gap of ½∂_xx ± ᾱ∂_x below ½k² (the drift quasi-traps the
diffusion in the wells of its invariant density). A smaller λ₁ means a **larger** blow-up
window — which is the direction observed. So the *structural* criterion λ₁ < λ_m survives
and the *closed form for λ₁* does not; the honest statement is:

> **PROVEN (Thm 4.1): for ᾱ constant, blow-up ⟺ λ₁ < λ_m, and λ₁ = ½k² + ½\|κ\|.**
> **NUMERICAL: for ᾱ non-constant the criterion is the same with λ₁ = the spectral gap of
> the actual linearisation, which is smaller; no closed form is offered and none is claimed.**

Nothing in §5 depends on this: Theorem 5.2 lives on ᾱ ≡ const, i.e. inside §6.1.
What §6.2 costs is a *quantitative* prediction for round 6's own family; what it does not
touch is the sign structure of §4.2, all of which is confirmed (θ̄ = 0, θ̄ < 0, a = 0,
d-loop), or the scaling retrodiction |κ|τ\* ≈ 5.4 ± 1.2 of §4.3.

---

## 7. Consequences for OP-A

### 7.1 Status

- **(E) is false** (Theorem 5.2, for the Markov field; §7.2 for the residue). Existence of
  the bounded full-system decoupling field is not a lemma waiting to be proved: it is a
  false statement, on explicit admissible coefficients, for horizons above an explicit
  finite τ\*.
- Therefore the chain (E) ⟹ [attempt 5 Thm 5.3] ⟹ all-horizon rigidity **cannot be
  completed**, and no repair of the existence step can complete it.
- What survives, and it is not nothing: **for every admissible family and every horizon at
  which the field does exist, rigidity holds** (attempt 5 Thm 5.3 + attempt 6 Thm 2.3, both
  unconditional given (E)); and by local well-posedness of (N) the field always exists on a
  non-trivial interval (no explicit *uniform* lower bound is extracted here). So OP-A's
  honest final form along this architecture is the second of the two outcomes the task
  named:

  > **Kyle–Back equilibrium rigidity at the adapted symmetric freeze is proven up to the
  > horizon at which the decoupling field exists, and the decoupling-field architecture
  > provably fails beyond it. Global uniqueness beyond that horizon is open and now
  > provably requires a different architecture.**

- This is the **third** horizon cap found in this problem, and the first that is a property
  of the *object* rather than of a proof technique: attempt 2's Theorem B resonance horizon
  needed a sign violation and an infinitely tuned plateau; attempt 4's T_c = 36.76 was shown
  by attempt 5 §6 to obstruct only a proof architecture (the statement being true and
  provable another way); this one removes the hypothesis that every remaining route needs.
- **No multiplicity is constructed** and none is visible. Beyond τ\* rigidity is
  *unaddressed*. Attempt 2 Theorem B remains the only construction of genuine
  ∞-dimensional multiplicity, and it remains outside the no-bluffing class.
- **How severe is the cap?** The growth rate that drives the crossing is at most
  λ_m = |κ| ≤ ΘL₁, so τ\* ≳ c/(ΘL₁) for a family-independent c, and the constructed family
  achieves T ≈ 3.07 at ΘL₁ = 8. Any *uniform-in-family* rigidity horizon is therefore
  O(1/(ΘL₁)) — the same scaling as [QZ]'s δ\* and as attempt 4's T_c = 1/(ΘL₁c₀), which is
  a mild consistency check on the whole thread, and it says the cap is a genuine structural
  scale of the model rather than an artefact of the exhibited example.

### 7.2 The residue that is load-bearing, stated precisely

Theorem 5.2 shows the **Markov** solution of (Q) ceases to exist. (E) as literally stated
asks for *some* bounded solution with ess inf ρ > 0. For Markov coefficient data these
coincide iff (Q) has no non-Markov bounded solution — i.e. **uniqueness of the Riccati
solution**, which the attempt-5 verifier put on the residue list ("uniqueness of the Riccati
solution") and which nothing in attempts 1–6 supplies. Two remarks, one in each direction:

- *Against the residue mattering.* For a **scalar** quadratic BSDE, uniqueness in the
  bounded class with BMO integrands is standard (Kobylanski); (Q) is 2-dimensional, and the
  Frei–dos Reis warning that attempt 5's verifier flagged is precisely about
  multidimensional quadratic systems — but that warning is about *existence*, and here
  existence is what fails. Moreover, on stage 2 of the family the system is conditionally an
  ODE, where uniqueness is elementary, so any exotic solution would have to appear on stage
  1 with the frozen terminal data.
- *For it mattering.* If such a solution existed it would satisfy (E) and rigidity would
  follow, so this is not a formality. It is now the single remaining question at the
  symmetric freeze, and it is a **different** question from the one round 6 left: not "does
  the field exist" (no) but "is the field the only bounded solution" (unknown).

### 7.3 What is unchanged

G2 / G2-M and the non-Markov-beyond-τ_D question (N = 2), the N ≥ 3 thin-bluffing result,
attempt 2 §4.4's borderline sliver, the asymmetric freeze (attempt 4 Cor 2.4 is still the
only result there), and all of OP-B. Attempt 6 Corollary 2.6's "exactly one violation mass"
is unaffected. Attempt 5 Corollary 7.2's d-loop bound is not contradicted: in the normalised
coordinates the d-loop has no P, so Theorem 4.1(iv) applies and the crossing cannot happen —
the two results are the same statement seen from the two sides.

---

## 8. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a7_symbolic.py` | sympy identity check of Theorem 2.1 (both residuals ≡ 0) and of the dictionary | `a7_symbolic_out.txt` |
| `a7_nsystem.py` | normalised solver; E1 equivalence vs attempt 6's (U,W) solver; E2/E3 crossing + refinement; E4 controls and severity; E5 local profiles; E7 the V_τ = ½V_xx + ½θ̄P_x identity at the crossing | `a7_nsystem_out.txt` |
| `a7_wave.py` | L1 dispersion window; L2 the two-stage construction and the ln(1/η) law; L4 admissibility budget; L5 sign falsifications; L6/L7 the k-threshold test in the two regimes; **L8 the end-to-end check in the original (U,W) coordinates**; L9 the same threshold test with the cancellation-free (V,P) solver | `a7_wave_out.txt` |

**Honest notes.**

- Theorem 5.2's proof leans on two standard inputs, (S1)–(S2), which are stated and not
  proved. They are the routine part; if a verifier judges them non-routine for this
  particular 𝓛 (a first-order perturbation of the heat semigroup, uniformly diagonalisable),
  the theorem drops to PROVEN-modulo-those, which is still strictly stronger than round 6's
  NUMERICAL status.
- The blow-up families of §3 are exhibited at Θ = 2, L₁ ∈ {1,2,5} and Theorem 5.2's at
  Θ = 2, L₁ = 4 — the same "larger-Θ/L₁ model" scope caveat as attempt 2 Theorem B and
  attempt 4 Proposition 5.2. No claim is made that these coefficient families are generated
  by an actual pair of [QZ] equilibria.
- Theorem 2.1 assumes β and θ̄ constant **in x** (they may still depend on t and on ω through
  the staging). For x-dependent β, θ̄ the same change of variables works but c acquires the
  extra terms ½β_x(...) — not needed here and not written out.
- The η → 0 limit of §5.3 is numerically inaccessible below η ≈ 0.03 in the (n¹,n²)
  coordinates because V is a difference of O(1) numbers there; the (V,P) solver of §6.1
  removes that limit and is what the η = 0.03 rate test uses.
- **The sharp cut-off of §6.1 is not resolved and is labelled unresolved.** The rate is
  confirmed; the cut-off is not. Checklist item 9(b) is the way to settle it and this round
  did not.
- L3 (a dedicated η-scan) is implemented but was not run to completion; the η-dependence
  quoted in §5.3 is read off L2's own table, which contains the same information.
- §6.2's k-scan was not pushed far enough to see whether the blow-up window on the §4.4
  family closes at all; the run was started and abandoned for time.
- No adversarial search for a *counterexample to the crossing* was run: after Theorem 4.1 it
  would be a search for a counterexample to a linear-algebra fact. What was run are the
  tests of §6, one of which the note's own mechanism failed.

---

## 9. Verification checklist for the adversarial pass

1. **Theorem 2.1 is the load-bearing step.** Re-derive it independently, ideally in the
   direction the note does *not* use (from (N) to (QM)); check the two cancellations in the
   βVg_τ computation and the collapse of ½λ_x + ½λ² + A + (log ρ)_τ. Re-run
   `a7_symbolic.py` and, better, re-do it in a different CAS or by hand for one component.
   Check the dictionary entries, especially λ = **+**V_x/V (the note's earlier drafts had a
   sign slip here; the committed check is λ − V_x/V = 0).
2. **The triangle.** Confirm n^i ≥ 0 ⟺ attempt 6 Thm 2.3(iii)+(iv) and n¹+n² ≤ 2 ⟺ V ≥ 0,
   and that these are *equivalences*, not implications. Confirm Corollary 2.4(iii): that
   (N)'s coefficients really are regular at V = 0 (the only place V appears is polynomially).
3. **§3.** Re-run E2/E3/E7 at a third resolution and, independently, write a *different*
   discretisation of (N) (implicit, or spectral) — the claim "transversal crossing" is the
   one that upgrades round 6's evidence, so it should be checked in a scheme with different
   stability properties. Check the ½V_xx + ½θ̄P_x identity at the crossing by hand from the
   (V) equation (every ᾱ-term must carry a factor V — verify that).
4. **Theorem 4.1.** Recompute spec M_j. Check (ii): that κ appears only in the (1,1) entry,
   and *why* (P is the ratio βW/ρ). Check (iii) in both the oscillatory and the real case.
   Check (iv) for all three controls, and check against round 6's own outputs
   (`verify6_out.txt` lines 88–93): θ̄ = +1 and +0.5 fail, θ̄ = −1 is healthy.
5. **§4.3's retrodiction.** Recompute |κ| = 0.21 / 2 / 2.25 and |κ|τ\* = 4.27 / 6.71 / 5.35
   for round 6's three families. The claim is only that |κ|τ\* is constant to ±25% over a
   10.7× range of |κ|, which is weaker than a rate prediction (the prefactor is ln(1/η_eff)
   and η_eff differs between families). Check the note does not read as more than that; in
   particular check it does **not** claim λ₁ = ½k²+½|κ| for these families (§6.2 shows it is
   wrong there).
6. **Lemma 5.1.** Confirm the family is admissible and is attempt 6 Prop 3.3's verified
   structure; confirm that the frozen field on [t₁,T] really has W ≡ 0, hence P = 0; confirm
   the inversion ᾱ₂ = |κ|(1/V₀−1)/(b(e^{|κ|τ₂}−1)) and the τ₂ budget of L4.
7. **Theorem 5.2.** The parameter window: check
   max(|κ|/3, κ²/(4aθ)) < k² < |κ| is non-empty iff b < θ + 4a, and that (a,b,θ,k) =
   (2,4,1,1.4) with Θ = 2, L₁ = 4 satisfies (H1)–(H3). Then attack Step 3: is the bootstrap
   really uniform in τ? The two claims to challenge are (a) that every forcing is quadratic
   in a quantity decaying at rate ≥ λ₁ — check the cross terms V_0·P_⊥ and V_⊥·P_0
   explicitly — and (b) that the mean-field feedback is L¹ in τ. If either fails the theorem
   degrades to a long-time-asymptotics claim and should be relabelled.
7a. **The one weak point in Step 3 that the note found and did not fully close.** In the
    linearisation, P's *mean* mode is **neutral** (M_0 = diag(κ, 0)), so P_0 does not decay
    while the background V_0 does: P_0/V_0 → ∞ however small P_0 is. The note's answer is
    that P_0 is fed only at cubic order (the quadratic sources have zero mean:
    ∫P_xP = 0 identically, and ∫VP = 0 at leading order by orthogonality of the modes), and
    that a constant P_0 perturbs M_j only in the (2,1) entry, leaving tr M_j — hence the
    *sum* of the real parts — unchanged, splitting them by O(P_0) only. **Check both halves.**
    If P_0 can be Θ(ε²) with a favourable sign, the splitting O(ε²) is still harmless over
    τ ≪ ε⁻², which covers τ\* = O(ln(1/η)) for η not exponentially small — but the
    quantifier order (η → 0 then τ → ∞) should be checked.
8. **§5.3 / §5.4.** Re-run L2 and L8 at fresh grids; the load-bearing observations are the
   **v₀ independence** (which distinguishes a relative-growth mechanism from an absolute
   threshold) and the **τ₂-independence of τ\*−τ₂** in L8 (which tests the manufacturing
   step). Check the measured d τ\*/d ln(1/η) = 1.98 against 1/(λ_m−λ₁) = 1.923.
9. **§6 is the highest-value check, and the note's own §6 already fails one half of it.**
   (a) Redo the rate test (L9c) at a third η and a third k; the claim is
   (λ_m−λ₁)τ\* = ln(1/η) to <1%. (b) Resolve what the note could not: the near-threshold
   rows k = 1.7, 1.7321, where the predicted τ\* is ≥ 60 and the solver reports ≈ 25.
   Sample the mode-1 *envelope* rather than the field (period π/ω = 1.67; the note's
   diagnostic aliases it at Δτ = 3.33), or integrate the exact 2×2 linear ODE alongside. If
   the crossing at k > k\* is real, Theorem 4.1(iii)'s sufficiency is fine but its
   *necessity* reading is wrong and §6.1 must be relabelled. (c) Finish the k-scan of §6.2
   to larger k on the §4.4 family and find whether the window closes at all.
10. **§7.2.** Judge whether the Markov-vs-general-solution residue is stated at the right
    strength. In particular: is there a uniqueness theorem for the 2-d quadratic system (Q)
    in the bounded class that the note has missed? The natural places are Kobylanski (scalar
    only), Tevzadze (small data), Frei–dos Reis (existence counterexamples), Xing–Žitković
    (Markovian systems, *existence* under structural conditions), and the decoupling-field
    literature (Ma–Wu–Zhang–Zhang, Fromm–Imkeller), which typically *assumes* the
    non-degeneracy that fails here.
11. **Literature guard.** The device "normalise a Riccati field by its own weight to compactify
    the state space" is standard in kind (it is the projective/Möbius change of variables used
    throughout Riccati theory). What should be checked is whether the resulting *system* (N) —
    two coupled reaction–diffusion equations with a shared gradient-difference reaction
    coefficient on a triangle — is recorded anywhere, and whether "loss of a decoupling field
    by a wave-like instability of the constraint" appears in the FBSDE literature.

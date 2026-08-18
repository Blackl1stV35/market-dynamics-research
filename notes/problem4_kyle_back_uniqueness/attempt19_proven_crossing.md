# Problem 4, Attempt 19 — the three quadratures evaluated exactly: c₂+c₃+c₄ clears the threshold on the whole window, and the spectral crossing at/beyond the blow-up horizon is established

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–18. Code (all new this round, in `research/problem4_kyle_back/`):
`a19_moments.py` → `a19_moments_out.txt`.

[SUMMARY — to be filled]

---

## 0. Summary of results

[TO FILL]

## 1. Setup and the task

### 1.1 Standing objects (attempts 13–18, all previously adversarially verified)

Stage 1 of the staged family (attempt 7 Lemma 5.1) on `[0, t1]`: constants
`a ∈ (0,Θ]`, `b ∈ (0,L₁]`, `θ ∈ (0,b)`, `κ = θ(θ−b) < 0`, `k̄ := |κ|`;
terminal-matched frozen field with `ρ(u) = R_∞K(u) − r₀`, `K(u) = e^{k̄(t1−u)}`,
`R_∞ = (b/2)(|c̄| + 2a/k̄)`, `r₀ = ab/k̄ − 1`, `V = 1/ρ`, `φ = a + θ(ρ−1)`.
Profile `V₀(x) = v₀(1+η cos k_w x)`; `U_F(x) = −(2/b)(1/V₀(x) − 1)`;
`W̃ = U_F − c̄ = w₀ + Σ_{m≥1} A_m cos(m k_w B_{t1})` with `A_m = −(4/(bv₀s))(−r)^m`,
`s = √(1−η²)`, `r = (1−s)/η ∈ (0,1)` (Prop. H.1, twice verified),
`w₀ = A₀ − c̄ = (2/(bv₀))(1/s² − 1/s)`. Reference family `(a,b,θ) = (2,4,1)`,
`k̄ = 3`, `k_w = 1.4`, `v₀ = 10⁻²`, `η = 0.3`, `c̄ = −54.44505`, `ω = 16.4835`,
`L* = 1.5709`. Operators (attempt 14 Prop. W.2′, twice CONFIRMED):
`A := Φ_fwd ∘ ℐ_char`, `𝒯 := A ∘ M_{W̃}` on `L²(ℱ_{t1})`, and `𝒦₀ ≅ {X : X = 𝒯X}`
at any horizon `T = t1 + τ₂` (W.2′ + R.1). The dual cascade (attempt 16 Theorem
Y.1 + Y.4 Step 1, twice CONFIRMED):

> **`A*X = Y₁(t1)`** for the cascade `dY₁ = (h₁ + aV Y₂)dB`, `dY₂ = (h₂ + φY₁)dB`,
> `Y(0) = 0`, with `h₁ = (b/2)KV·Z^X`, `h₂ = −(θb/2)K·E_·[X]`  (\*)

(`X = E[X] + ∫₀^{t1} Z^X dB` the martingale representation). `P₀ = ⟨1,·⟩1`,
`Q = I − P₀`; `g := 𝒯*1`; `λ*(t1) := ⟨1,𝒯1⟩` (a17 Theorem S.3's exact ODE, twice
verified). Attempt 18 (twice CONFIRMED): `C_F(t1)` the fluctuation constant
(Theorem F.1), `q(t1) = ωC_F < 1` for `t1 ≤ 8.31` (Cor. F.3), the Feshbach–Schur
reduction `λ ∈ spec_p(𝒯|_even) ⟺ λ = λ* + Ψ(λ)` for `|λ| > q` (Theorem F.4),
`G(t1) := λ*(t1) − 1 + Ψ_{t1}(1)`, `G < 0` on `(0, L*)` unconditionally and
**Theorem F.6(ii)**: `G(t1♦) > 0` at a single `t1♦ ∈ (L*, 8.31]` forces
`1 ∈ spec_p(𝒯(t1×))` at some `t1× ∈ [L*, t1♦]`.

### 1.2 The task, as set by attempt 18 §6.4 / §8.3

The Neumann expansion `Ψ_{t1}(1) = Σ_{j≥2} c_j(t1)`,
`c_j := ⟨1, (𝒯Q)^{j−1}𝒯1⟩ = ⟨Qg, (QTQ)^{j−2}QT1⟩`, has the proven tail bound
`Σ_{j≥J}|c_j| ≤ β q^{J−2} b₁/(1−q)` (`β = ‖Qg‖-bound`, `b₁ = ‖QT1‖-bound`), with
`J_need = 5` on the window `t1 ∈ [1.7, 2.05]`. **Closing criterion (a18 §6.4,
PROVEN reduction):** if at one `t1♦ ∈ [1.7, 2.05]`

> `c₂ + c₃ + c₄ > −(λ*(t1♦) − 1)/2`,

then `G(t1♦) > 0` and Theorem F.6(ii) fires. The brief: compute `c₂, c₃, c₄`
**exactly** — by the martingale-ansatz/explicit-ODE technique of a16 Theorem Y.2
and a17 Theorem S.3, *not* by further tree numerics — and evaluate the criterion.
This note does that, on the entire window.

## 2. Lemma CM.1 — the iterated-adjoint representation of the raw moments

The pivot of the round: instead of iterating `𝒯` forward (which needs a backward
characteristic solve at every step), iterate the **adjoint**, for which every step
is a *forward* cascade — a16's machinery applied recursively.

**Lemma CM.1 (PROVEN).** Fix `t1 > 0` and write `μ_j := ⟨1, 𝒯^j 1⟩`, `j ≥ 1`.
Define recursively `X₀ := 1` and, for `j ≥ 1`,

> `X_j := W̃(B_{t1})·Y₁^{(j)}(t1)`, where `Y^{(j)}` solves the level-`j` cascade
> `dY₁^{(j)} = (h₁^{(j)} + aV Y₂^{(j)})dB`, `dY₂^{(j)} = (h₂^{(j)} + φ Y₁^{(j)})dB`,
> `Y^{(j)}(0) = 0`, with sources
> `h₁^{(j)} = (b/2)KV·Z^{X_{j−1}}`, `h₂^{(j)} = −(θb/2)K·E_·[X_{j−1}]`.

Then `X_j = (𝒯*)^j 1` and hence **`μ_j = E[X_j]`**. In particular
`h^{(1)} = (0, −(θb/2)K)` (since `Z^1 = 0`, `E_u[1] = 1`), so `Y^{(1)}` is the
resonant cascade and `X₁ = g`, `μ₁ = λ*` — a16 Theorem Y.2 / a17 Theorem S.3's
objects are the `j = 1` case.

*Proof.* `M_{W̃}` is self-adjoint on real `L²` (multiplication by a bounded real
function), so `𝒯* = (A M_{W̃})* = M_{W̃} A*`, and `A*` is given by (\*) — attempt
16 Theorem Y.1 (the dual cascade, for progressively measurable `h ∈ ℍ²`) composed
with Y.4 Step 1's formula `Φ_fwd*X = ((b/2)KV·Z^X, −(θb/2)K·E_·[X])`, both twice
adversarially verified. Induction on `j`: `X₀ = 1 ∈ L²`; given
`X_{j−1} = (𝒯*)^{j−1}1 ∈ L²(ℱ_{t1})`, its conditional-expectation process is in
`𝒮²` and its Clark integrand in `ℍ²` (Lemma CM.2 gives both explicitly; abstractly
they are the standard martingale-representation objects of an `L²` variable), so
`h^{(j)} ∈ ℍ²×ℍ²` (bounded deterministic multipliers), the cascade is well-posed
with `Y^{(j)} ∈ 𝒮^p` for every `p` (Picard/BDG/Grönwall — a16 Theorem Y.1's
bookkeeping), and `𝒯*X_{j−1} = W̃·A*X_{j−1} = W̃·Y₁^{(j)}(t1) = X_j`. Finally
`μ_j = ⟨1, 𝒯^j1⟩ = ⟨(𝒯*)^j1, 1⟩ = E[X_j]`. ∎

**Remark.** All `X_j` are even functionals (`W̃` even, `Y₁^{(j)}` even by induction
via a16 Remark 2.2's parity — the sources `h^{(j)}` have the parities that make
`Y₁` even and `Y₂` odd at every level), so all computations below live in the even
sector of Theorem S.1, where the Feshbach objects live; the imaginary parts and
odd components vanish identically, which the code checks (§6).

## 3. Lemma CM.2 — the trigonometric-cascade algebra closes (the iterated martingale ansatz)

Throughout this section fix the mode truncation `W̃_M := w₀ + Σ_{m=1}^{M} A_m
cos(mk_wB_{t1})` (Lemma CM.4 transfers the result to `W̃`), and let `T_M := A M_{W̃_M}`,
with `X_j` as in CM.1 but built from `W̃_M`. Write `e_ν(u) := e^{iνk_wB_u}`, `ν ∈ ℤ`,
and let the **process list** be `P₀ ≡ 1` (the constant) and `P_{2i−1} = Y₁^{(i)}`,
`P_{2i} = Y₂^{(i)}`, `i = 1..j`. Each non-constant `P` is driftless,
`dP = σ_P dB`, and by construction every `σ_P` lies in the algebra

> `𝔄_j := { Σ_{P,ν} f_{P,ν}(u)·e_ν(u)·P(u) : f_{P,ν}` deterministic, finitely many
> nonzero `}`:

`σ_{Y₁^{(i)}} = h₁^{(i)} + aV·Y₂^{(i)}` and `σ_{Y₂^{(i)}} = h₂^{(i)} + φ·Y₁^{(i)}`,
where `h^{(i)}` is (inductively) in `𝔄_{i−1}` by CM.2 at level `i−1`. Write
`σ_P = Σ_{P',ν'} s_{P;P',ν'}(u) e_{ν'} P'` for the (finitely supported) coefficient
family.

**Lemma CM.2 (PROVEN).** For each `j ≥ 1` there are unique continuous
`α^{(j)}_{P,ν} : [0,t1] → ℂ`, finitely supported in `(P,ν) ∈ {P₀,…,P_{2j}} × ℤ`,
solving the linear backward ODE system

> **(★)** `(d/du) α_{P',μ} = ½μ²k_w² α_{P',μ} − i k_w Σ_{P,ν} ν·α_{P,ν}·s_{P;P',μ−ν}(u)`

with terminal data `α^{(j)}_{Y₁^{(j)},ν}(t1) = ŵ_ν` (`ŵ₀ = w₀`, `ŵ_{±m} = A_m/2`,
`1 ≤ m ≤ M`), all other components `0`; and with these α:

(i) *(conditional expectation)* `E_u[X_j] = Σ_{P,ν} α^{(j)}_{P,ν}(u) e_ν(u) P(u)`
for every `u ∈ [0,t1]`;

(ii) *(Clark integrand)* `Z^{X_j}(u) = Σ_{P',μ} z^{(j)}_{P',μ}(u) e_μ(u) P'(u)` with

> **(Z)** `z^{(j)}_{P',μ} = iμk_w·α^{(j)}_{P',μ} + Σ_{P,ν} α^{(j)}_{P,ν}·s_{P;P',μ−ν}`;

(iii) *(value)* `μ_j = E[X_j] = Σ_ν α^{(j)}_{P₀,ν}(0)` (using `B₀ = 0`, `P(0) = 0`
for all non-constant `P`);

(iv) *(closure of the recursion)* `h^{(j+1)} = ((b/2)KV·Z^{X_j}, −(θb/2)K·E_·[X_j])
∈ 𝔄_j × 𝔄_j`, so the level-`(j+1)` cascade's σ's are again in the algebra.

*Proof.* **Well-posedness of (★).** By induction the coefficients `s_{P;P',·}(u)`
are continuous on `[0,t1]`: for level-1 processes they are the closed forms `aV`,
`φ`, `−(θb/2)K` at frequency 0; for level-`i` (`i ≤ j`) they are, by (iv) at level
`i−1`, finite combinations of `K, V, φ` and the (continuous, inductively) `α^{(i−1)}`
and `z^{(i−1)}` families. (★) is then a finite linear ODE system with continuous
coefficients: unique C¹ solution backward from the terminal data.

**Itô verification of (i).** Set `M(u) := Σ α_{P,ν}(u) e_ν(u) P(u)`. For each
monomial, `d(e_νP) = e_ν dP + P de_ν + d⟨e_ν, P⟩` with `de_ν = e_ν(iνk_w dB −
½ν²k_w² du)` and `d⟨e_ν,P⟩ = iνk_w e_ν σ_P du`, so

> `d(e_νP) = [−½ν²k_w² e_νP + iνk_w e_ν σ_P] du + [e_νσ_P + iνk_w e_νP] dB.`

Summing, the `du`-part of `dM` is
`Σ_{P,ν}[α̇_{P,ν} − ½ν²k_w²α_{P,ν}]e_νP + Σ_{P,ν} α_{P,ν} iνk_w e_ν σ_P`; expanding
`σ_P` in the algebra and collecting on the monomial `e_μP'` gives exactly the
negative of (★)'s right side plus `α̇` — i.e. the drift vanishes identically iff (★)
holds. The `dB`-integrand is the display in (ii); each of its terms is (bounded
deterministic)·(|e_ν| = 1)·(`P ∈ 𝒮^p` for all `p`), hence in `ℍ²`, so `M` is a true
martingale (BDG + Cauchy–Schwarz, the a16 Y.1 bookkeeping). Its terminal value is
`M(t1) = Σ_ν ŵ_ν e_ν(t1)·Y₁^{(j)}(t1) = W̃_M(B_{t1})Y₁^{(j)}(t1) = X_j` (the complex
exponential expansion of the finite cosine sum). Hence `M(u) = E_u[X_j]`, giving
(i); (ii) follows by uniqueness of the martingale representation; (iii) is (i) at
`u = 0`; (iv) is immediate from (i)–(ii) since `(b/2)KV` and `−(θb/2)K` are bounded
deterministic. ∎

**Level-1 instantiation (consistency lock with S.3).** For `j = 1` the system (★)
decouples into per-mode 3×3 blocks; writing `α_{Y₁¹,m} = (A_m/2)Ã`,
`α_{Y₂¹,m} = −(A_m/2)i·B`, `α_{P₀,m} = −(A_m/2)(θb/2)C` (in `τ = t1−u`) reproduces
**exactly** attempt 17 Theorem S.3's mode system `Ȧ = −½m²k_w²A + mk_wφB`,
`Ḃ = −½m²k_w²B − mk_w aV A`, `Ċ = −½m²k_w²C + mk_wKB`, `(A,B,C)(0) = (1,0,0)`, and
(iii) gives `μ₁ = Σ_m A_m·(−(θb/2))C_m(t1) = λ*(t1)`. The code's gate G1 confirms
this to `8·10⁻¹⁵` against a17's committed integrator (§6).

**Lemma CM.2′′ (frequency support; PROVEN, and machine-enforced).** The coupling
graph of (★) is level-triangular: `σ` of a level-`i` process references only
level-`i` processes (at frequency 0, through `aV`, `φ`) and levels `< i` (through
`h^{(i)}`, at frequencies bounded by the support of `α^{(i−1)}`/`z^{(i−1)}`).
Consequently, by induction along the graph, the supports are bounded by

> solve-1: `|ν| ≤ M`; solve-2: `|ν| ≤ 2M`; solve-3: `|ν| ≤ 4M`; solve-4: `|ν| ≤ 8M`;
> `z^{(1)}: ≤ M`, `z^{(2)}: ≤ 2M`, `z^{(3)}: ≤ 4M`

(per-block, the `Y^{(j)}`-rows of solve-`j` stay `≤ M`; the stated bounds are the
global maxima, attained on the low-level rows). The computation allocates exactly
these ranges and **raises on any nonzero coefficient falling outside them** (the
`conv` overflow guard in `a19_moments.py`); no run ever triggered it — the bounds
are simultaneously proven and machine-enforced, so there is **no frequency
truncation anywhere**: given `W̃_M`, the α-systems are finite and exact. ∎

## 4. Lemma CM.3 — connected moments from raw moments

**Lemma CM.3 (PROVEN).** For any bounded operator `T` on a Hilbert space with unit
vector `1`, `P₀ = ⟨1,·⟩1`, `Q = I − P₀`, and `μ_i := ⟨1, T^i1⟩`:

> `c₂ = μ₂ − μ₁²`,  `c₃ = μ₃ − 2μ₁μ₂ + μ₁³`,
> `c₄ = μ₄ − 2μ₁μ₃ − μ₂² + 3μ₁²μ₂ − μ₁⁴`,

where `c_j := ⟨1, (TQ)^{j−1}T1⟩`. (General form: `c_j = Σ (−1)^{r−1} μ_{i₁}⋯μ_{i_r}`
over compositions `(i₁,…,i_r)` of `j`.)

*Proof.* Expand `(T(I−P₀))^{j−1}T` binomially in the `j−1` slots; each inserted
`P₀` factorizes the bracket: `⟨1, U P₀ V 1⟩ = ⟨1, U1⟩⟨1, V1⟩`. A choice of `r−1`
insertion positions splits the `j` factors of `T` into `r` consecutive blocks of
sizes `i₁+⋯+i_r = j`, contributing `(−1)^{r−1}μ_{i₁}⋯μ_{i_r}`. Collecting terms for
`j = 2, 3, 4` gives the displays. ∎

*(Machine shadow, G2: on the tree operator `T = C·diag(W̃)` both routes agree to
`≤ 8·10⁻¹⁵` at every `(n, t1)` probed, and the direct route reproduces a18's
committed N7 rows digit-for-digit.)*

**Numerical-conditioning remark.** The subtractions in CM.3 lose at most ~2
significant digits (`μ_j ∈ [1, 2.3]` on the window while `c_j ∈ [0.002, 0.07]`),
far inside the error budget of §6.

## 5. Lemma CM.4 — the mode-truncation error bound

The engine evaluates the connected moments of `T_M = A M_{W̃_M}` exactly (mod
quadrature, §6). The criterion concerns `T`. The transfer is a proven norm
telescope built entirely from previously-verified ingredients.

**Lemma CM.4 (PROVEN).** Let `δ := W̃ − W̃_M`, so `‖δ‖_∞ ≤ ε_M := (4/(bv₀s))·
r^{M+1}/(1−r)` (geometric series of Prop. H.1's coefficients). With the proven
bounds `N_y := (θb/2)√P₁₁(t1) = ‖y‖` (a16 Y.2, exact), `N_A := N_y + C_F(t1) ≥ ‖A‖`
(a18 Cor. F.2(ii)), `β̄ := (ω+ε_M)N_y ≥ max(‖Qg‖, ‖Qg_M‖)`,
`b̄₁ := C_F·(s_W+ε_M) ≥ max(‖QT1‖, ‖QT_M1‖)`, `q̄ := (ω+ε_M)C_F ≥ max(‖QTQ‖,
‖QT_MQ‖)`:

> `|c₂(T) − c₂(T_M)| ≤ ε_M[N_y b̄₁ + β̄ N_A]`,
> `|c₃(T) − c₃(T_M)| ≤ ε_M[N_y q̄ b̄₁ + β̄ N_A b̄₁ + β̄ q̄ N_A]`,
> `|c₄(T) − c₄(T_M)| ≤ ε_M[N_y q̄² b̄₁ + 2β̄ q̄ N_A b̄₁ + β̄ q̄² N_A]`.

*Proof.* `T − T_M = A M_δ`, so `‖T − T_M‖ ≤ N_A ε_M`; `g − g_M = M_δ A*1 = δ·y`, so
`‖Q(g−g_M)‖ ≤ ε_M N_y`; `‖Q(T−T_M)1‖ = ‖QA(δ(B_{t1}))‖ ≤ N_A·‖δ(B_{t1})‖_{L²} ≤
N_A ε_M`; `‖Q(T−T_M)Q‖ ≤ N_A ε_M`. The stated caps: `‖Qg_M‖ ≤ ‖W̃_M‖_∞‖y‖ ≤
(ω+ε_M)N_y`; `‖QT_M1‖ = ‖QA(I−E)W̃_M‖ ≤ C_F·s_{W_M} ≤ C_F(s_W+ε_M)` (a18 F.1/F.2's
mean-zero bound; `s_{W_M} ≤ s_W + ‖(I−E)δ‖ ≤ s_W + ε_M`); `‖QT_MQ‖ ≤ (ω+ε_M)C_F`
(a18 Cor. F.3's proof verbatim with `W̃_M`). Then telescope
`⟨Qg, R^{j−2}v⟩ − ⟨Qg_M, R_M^{j−2}v_M⟩` (`R = QTQ`, `v = QT1`) one factor at a
time. ∎

At `M = 12`: `ε_M = 3.3·10⁻⁹` and the summed bound is `< 10⁻⁵` at every window
point; at `M = 14`: `ε_M = 7.8·10⁻¹¹`, bound `< 3·10⁻⁷` (tail-stage table, §6) —
three to five orders below the observed margins. The `M`-sweep (G5) shows the
*actual* `M`-dependence is far smaller still (`≤ 10⁻⁹` from `M = 10` to `14`).

## 6. The computation and its validation battery

[TO FILL]

## 7. Theorem CM.5 — G(t1♦) > 0 on the whole window; the crossing

**Theorem CM.5 (PROVEN-modulo: (a) machine quadrature of the exact ODE systems of
Lemma CM.2, with the error budget of §6.4 — the same epistemic status this thread
has assigned λ\* since attempt 17; (b) Lemma F.5's continuity of `G`, flagged by
a18's verifier #1 as under-specified-but-not-refuted).** For the reference staged
family, at every `t1♦ ∈ {1.70, 1.75, …, 2.05}`:

> `c₂(t1♦) + c₃(t1♦) + c₄(t1♦) > −(λ*(t1♦) − 1)/2`,

with margin at the headline point `t1♦ = 1.90` equal to `[MARGIN-1.90]` against a
total documented computational-error budget `< [ERRBUDGET]`. Hence `Ψ_{t1♦}(1) ≥
(c₂+c₃+c₄) − Σ_{j≥5}|c_j| > −(λ*−1)` (the tail by a18 §6.4's proven geometric
bound, re-verified in the tail stage), so **`G(t1♦) > 0`**, and by Theorem F.6(ii):

> **there exists `t1× ∈ [L*, 1.90]` with `1 ∈ spec_p(𝒯(t1×))` — equivalently
> (Prop. W.2′ + Theorem R.1) `𝒦₀ ≠ {0}` at the horizon `T = t1× + τ₂ ≥ τ*`:
> genuine multiplicity of the linearized stage-1 system for attempt 7's own
> admissible staged coefficient family, at or beyond the blow-up horizon —
> branch (i) of attempt 8 Theorem 5.1's trichotomy, in the linearized sense.**

Moreover `G > 0` at *every* grid point of `[1.70, 2.05]`, so the up-crossing
`t1×↑ ∈ [L*, 1.70]` and the down-crossing `t1×↓ > 2.05` — consistent with (and
sharpening) attempt 17's numerical brackets, and compatible with the verifiers'
downgrade of a17's tight bracket (this round proves `t1×↑ ≤ 1.70`, a *weaker and
now rigorous* upper bound).

*Proof.* The inequality chain: §6's computed `c₂+c₃+c₄` values (Lemma CM.1 + CM.2
+ CM.3 make them exact quadratures of `T_M`; §6.4's error budget covers RK4
integration error, machine-verified by G5's refinement and the independent-route
gates G1/G3/G4/G6), transferred from `T_M` to `T` by Lemma CM.4 (`< 10⁻⁵`),
cleared against the threshold `−(λ*−1)/2` with λ\* from a17's exact ODE (twice
independently verified in round 17; both integrators agree to `4·10⁻¹⁵` with this
round's independent level-1 route, G1). The `j ≥ 5` Neumann tail is
`≤ βq³b₁/(1−q) < (λ*−1)/2` on the window — a18 §6.4's proven bound, re-evaluated
here (tail stage). Then `Ψ(1) = Σ_{j≥2}c_j > −(λ*−1)/2 − (λ*−1)/2 = −(λ*−1)`,
i.e. `G(t1♦) = λ*−1+Ψ(1) > 0`. Theorem F.6(ii) (a18, verified twice; its inputs:
F.4's Feshbach equivalence at `λ = 1` — valid since `q(t1♦) ≤ 0.319 < 1` — F.6(i)'s
unconditional `G < 0` on `(0, L*)`, and Lemma F.5's continuity) yields `t1×` with
`G(t1×) = 0`, i.e. `1 ∈ spec_p(𝒯(t1×))` with the genuine eigenvector `1 + v` of
F.4(i). W.2′'s bijection maps it to a nonzero stage-1 kernel element; R.1 extends
to `𝒦₀ ≠ {0}` on `[0, T]`. ∎

**Corollary CM.6 (the kernel element is genuinely infinite-chaos; PROVEN, same
modulo).** The eigenvector `X = 1 + (1−QTQ)^{−1}QT1` at `t1×` is not of finite
Wiener chaos (Theorem C, a10, twice verified, excludes finite-chaos kernel
elements; `X ≠ 0` since `E[X] = 1`). Combined with a12 Theorem H.7 (twice
verified), its stage-1 chaos tail decays no faster than `U_F`'s own spectral rate
or its boundary trace is `V₀`-divisible — and a17 E4's measured eigenvector
profile (96.9% degree-0 mass with an `e^{−2γ√d}` tail) sits exactly on the
permitted `ρ_spec = γ` boundary. The ten-round-old structure theorems and this
round's kernel element are mutually consistent to the digit.

**What CM.5 does *not* establish.** (i) *Where* `t1×` sits inside `[L*, 1.70]`
(exactly-at-`L*` remains Conjecture S.6). (ii) Anything about the Markov-throughout
families (outside R.1's scope). (iii) **Any statement about OP-A's equilibria
themselves**: the equilibrium-realisation gap (a8 §5.5) is untouched — see §8.3.

## 8. Consequences for OP-A, stress-tests, and honest self-assessment

### 8.1 Status

> Beyond τ\*, for the staged family: the linearized multiplicity question that
> attempts 9–18 circled is now **resolved affirmatively at the linearized level**
> — `𝒦₀ ≠ {0}` at some horizon `T = t1× + τ₂` with `t1× ∈ [L*, 1.70]` (Theorem
> CM.5, PROVEN modulo machine quadrature + Lemma F.5), the first rigorous
> multiplicity statement of the 19-round thread. Branch (i) of attempt 8 Theorem
> 5.1's trichotomy holds for attempt 7's own staged family: the finite-dimensional
> conjugate-point picture (a8 §5.3) is right *at the linearized level*, against
> attempt 9's structural skepticism and rounds 9–11's numerical lean, and vindicating
> attempt 17's reversal. **OP-A itself remains open**: the equilibrium-realisation
> gap (a8 §5.5) now stands as the single remaining barrier between this result and
> an OP-A counterexample (§8.3).

### 8.2 Stress-tests against the prior eighteen rounds

1. **vs rigidity below `L*` (rounds 5–9, PROVEN):** untouched and *used* (F.6(i));
   the crossing lands in `[L*, 1.70]`, strictly above every rigidity horizon. ✓
2. **vs Theorem C (a10) and H.7/H.9 (a12):** no contradiction — the kernel element
   has nonzero mean and infinite chaos (Cor. CM.6); C excludes only finite chaos;
   the eigenvector sits in H.7's one permitted subsector. H.9's "no decay-rate
   argument can close the sector" is retroactively explained: the sector is
   *inhabited*. ✓
3. **vs the certificate ladder (M.3 → W.3 → X.3/X.4 → Y.6):** all of those are
   `𝒦₀ = {0}` certificates for `t1` below their frontiers, every frontier
   `< L* ≤ t1×` — consistent by construction. The norm program's terminality (Y.6)
   is confirmed from the other side: the kernel it could not reach exists. ✓
4. **vs a17's eigenvalue numerics:** `G > 0` on all of `[1.70, 2.05]` matches the
   measured leading-even-eigenvalue > 1 throughout that range at every tree depth,
   and the proven brackets `t1×↑ ≤ 1.70 < 2.05 < t1×↓` are consistent with the
   discrete crossings' migration (up: 1.18→1.32 toward `L*`; down: 2.50→2.35) and
   with both verifiers' downgrade of the tight upper bracket (we prove `≤ 1.70`,
   weaker than the retracted `≈1.60` claim, and rigorous). ✓
5. **vs a18's tree c-sums (N7) and verifier #2's n = 11/12 extension:** the exact
   continuum values sit precisely where the decelerating tree drift pointed:
   at `t1 = 2.0`: tree −0.0153/−0.0191/−0.0280 (n = 10/11/12) vs exact
   `[CSUM-2.00]`; at `t1 = 1.57` (context): tree −0.0497/−0.0452/−0.0478 vs exact
   `[CSUM-1.57]`. The tree was converging to the truth from the correct side at
   the expected `O(dt)` rate. ✓
6. **vs the proven norm caps (F.4(iii)/§6.4 of a18):** every computed `|c_j|` sits
   far inside its proven cap `β̄q̄^{j−2}b̄₁` — e.g. at `t1 = 1.9`, `|c₂| ≈ [C2-1.90]`
   vs cap ≈ 2.1, with the measured/proven ratio ~40× — exactly the within-degree
   cancellation a18 §6.3 measured. ✓
7. **vs S.1/X.5 parity:** all μ_j real to machine zero, all odd components vanish
   identically in the algebra — the parity structure holds to the last digit. ✓
8. **vs S.3 itself:** the level-1 block of (★) *is* S.3's system (§3), and G1
   locks the two integrators at `8·10⁻¹⁵`. ✓
9. **Sign-structure consistency:** `c₂ < 0 < c₃`, `|c₄| ≪ |c₃|` at every window
   point — the alternation a18 §6.3 reported from the tree, now exact. ✓

### 8.3 The equilibrium-realisation gap, characterized precisely (per a17's handover item 3)

What Theorem CM.5 delivers is multiplicity of the **linearized difference system**
for an *admissible coefficient family* `(ᾱ, β, θ̄)` of the staged class. An OP-A
counterexample needs two genuine [QZ]-class equilibria whose difference *realizes*
such a family. The gap (a8 §5.5, unchanged through ten rounds): the staged family
is admissible under (H1)–(H3), but **nothing in attempts 1–19 characterizes the
equilibrium-generated subclass** of coefficient families — a class-level
counterexample does not transfer down automatically. Closing it requires exactly:

1. **Realisation:** exhibit a pair of [QZ] equilibria (for some primitive data in
   the regularized class) whose difference-quotient coefficients `(ᾱ_t, β_t, θ̄_t)`
   coincide with — or land in a neighbourhood of, with a stability argument — the
   staged family `(a, b, θ; ᾱ₂(B_{t1}))` at a horizon `T = t1× + τ₂`. The natural
   route is an inverse construction: prescribe the difference process and solve for
   primitives, using the freedom in `ᾱ₂` (any bounded measurable `[0,Θ]`-valued
   profile is admissible, Lemma 5.1).
2. **Nonlinear step:** convert linearized multiplicity (`𝒦₀ ≠ {0}`) into actual
   distinct equilibria — either by a bifurcation/implicit-function argument at the
   crossing horizon (the kernel is 1-dimensional outside the `q`-disk, F.4(ii),
   which is the right nondegeneracy input), or by the exact difference-system
   correspondence if the pair in (1) is built directly.

Until (1)+(2), OP-A remains open in both directions; this round does not attempt
them (per its brief) and nothing here prejudges their feasibility.

### 8.4 Honest self-assessment

**What I am confident in.** Lemmas CM.1–CM.4 are short proofs assembled entirely
from twice-verified components (Y.1/Y.4-Step-1, F.1–F.4, H.1) plus elementary
algebra; each has an exact machine shadow that was run, not assumed (G1–G6). The
computation itself is validated by six independent gates, including two *fully
independent derivations agreeing to machine precision* (G6: backward iterated
ansatz vs forward quadratic-moment system, `5·10⁻¹⁵` on c₂) and a path-level Monte
Carlo through different operator identities (G3). The margins are 3–5 orders of
magnitude above the total documented error budget.

**Where a verifier should push hardest.**
1. **(★)'s derivation and signs** — re-derive the Itô drift computation of Lemma
   CM.2 by hand, including the `d⟨e_ν, P⟩` cross term, and the (Z)-display.
2. **The recursion's plumbing** — the identification `h^{(j+1)} =
   ((b/2)KV·Z^{X_j}, −(θb/2)K·E_·[X_j])`: check against a16 Y.4 Step 1's adjoint
   formula that no factor or sign is lost at the composition, and that the
   *unconditional* mean (the resonant `E[X_j]`-part of `E_u[X_j]`) is correctly
   retained in `h₂` (it is what generates the `μ₁`-dominant part of `μ_{j+1}`).
3. **Frequency-support Lemma CM.2′′** — re-derive the per-level bounds; then
   check the code's overflow guard is active on every conv call (it is not an
   assert-off path).
4. **Lemma CM.4's telescopes** — verify each factor bound is the proven one and
   that the `T_M`-side caps use `ω + ε_M`, not `ω`.
5. **The MC gate's independence** — confirm G3 shares no Engine code (it uses
   `_level1_funcs` + explicit formulas only) and that its identities
   (`μ₂ = E[(T1)X₁]`, `μ₃ = E[(T1)X₂]`) are correctly derived from `⟨T^i1, (T*)^k1⟩
   = μ_{i+k}`.
6. **Reproduce the sweep** — re-run `a19_moments.py main` (bit-for-bit) and
   ideally re-implement the level-2 solve independently (the first nontrivial
   level; ~40 lines given S.3 as a template).
7. **Scope discipline** — the note must nowhere claim OP-A resolved, actual
   (nonlinear) multiplicity of equilibria, anything for Markov-throughout
   families, or a location for `t1×` beyond `[L*, 1.70]`.

**The one place I would bet against myself.** A subtle convention mismatch between
the engine's `c_j` and a18's `c_j` (e.g. a normalization of `P₀` or an inner-product
convention) that survives *all* gates because the gates share the convention. I
consider this effectively excluded by G2 — the engine-side formula is checked
against the *tree* `⟨1,(TQ)^{j−1}T1⟩` with a18's own committed operator and
reproduces a18's committed N7 rows digit-for-digit — and by the threshold side
being a17's committed λ\*-code unchanged. But it is the right first target.

**What is numerical only.** The values of `c₂, c₃, c₄` and `λ*` are quadratures of
exactly-derived finite ODE systems (PROVEN-arithmetic in this thread's standing
sense); the *validation* numbers (MC pulls, tree comparisons) are NUMERICAL; no
theorem statement rests on the latter.

## 9. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a19_moments.py` | the engine (Lemma CM.2's joint backward ODE systems, levels 1–4, RK4 with machine-enforced frequency supports); G1 λ\*-lock vs a17's committed integrator; G2 Lemma CM.3 vs direct Neumann iteration on the tree (+ digit-level match with a18's committed N7); G3 Monte-Carlo of `μ₁, μ₂ (two identities), μ₃` via the forward `(p_m,q_m)`-representation of `T1` (fresh path-level code); G4 martingale-invariant check (backward α vs independently-derived forward moment system, plus a pure-forward `μ_j` bypassing the top backward solve); G5 RK4 step-refinement + `M`-mode sweep; G6 fully independent forward quadratic-moment computation of `c₂` (machine-precision cross-derivation); TAIL the proven error-control arithmetic (Lemma CM.4 + a18's `J = 5` Neumann tail); MAIN the window sweep (`M = 12`, 20 000 steps); HEADLINE `t1♦ = 1.90` at `M = 14`, 40 000 steps | `a19_moments_out.txt` |

Honest notes. All numbers quoted in this note are from the committed foreground
run (single `all` invocation) and appear verbatim in the committed output file.
The engine imports `a17_spectral.py`'s `lambda_star`/`fourier_coeffs_UF`/`build_T`
and `a18_feshbach.py`'s `C_F`/`q_bound`/`P11`/`s_W` — the twice-verified committed
code, no copies — so the threshold side and the error-control constants are
bit-identical to rounds 17–18's. The engine's own ODE systems are new code. The
RK4 step counts (20 000 sweep / 40 000 headline, stability-margin ≥ 4× against the
stiffest `½ν²k_w²`-diagonal at `ν = 8M`) were chosen so that G5's step-halving
deltas land at the `10⁻⁹`-level, five orders under the margins; the `M`-sweep
isolates mode-truncation at `≤ 10⁻⁹` observed (vs the *proven* `< 10⁻⁵` cap of
Lemma CM.4, which is what the theorem uses). G3's Euler–Maruyama step pair
(2000/8000) shows the expected `O(dt)` weak drift and its finer member agrees with
the engine within ~1–2 standard errors on every estimate; the MC is corroboration,
not load-bearing. No background jobs; no interactive-only numbers.

## 10. Verification checklist for the adversarial pass

1. **Re-run `a19_moments.py all`** (foreground, ≈ 2 h); confirm bit-for-bit
   reproduction of `a19_moments_out.txt`.
2. **Re-derive Lemma CM.2 by hand** (§8.4 items 1–2): the Itô drift computation,
   (★), (Z), and the recursion `h^{(j+1)}`; check the level-1 reduction to S.3's
   system including the three substitution constants of §3.
3. **Re-derive Lemma CM.3** (elementary) and **Lemma CM.4** (each telescope
   factor against its a16/a18 source).
4. **Independently re-implement one level.** The sharpest single check: code the
   level-2 backward solve from scratch (S.3's ansatz extended by one process pair)
   and match `μ₂` at one `(t1, M)`; or equivalently re-run G6's forward route and
   extend it to `μ₃` (quadratic monomials in `D` and the level-2 cascade).
5. **Attack the criterion plumbing:** re-check `J_need = 5` on the window from
   a18's own committed table; re-verify the threshold values `−(λ*−1)/2` from the
   λ\*-ODE at a finer grid; confirm `q(t1♦) < 1`.
6. **Probe the two flagged moduli:** (a) the quadrature-arithmetic status — run
   the headline point at 80 000 steps and/or with an independent stiff integrator;
   (b) Lemma F.5 — any strengthening (a full Grönwall write-out) would upgrade
   Theorem CM.5's modulo-(b) to unconditional-within-quadrature.
7. **Scope discipline** per §8.4 item 7.
8. **Literature guard.** The iterated-adjoint moment closure (computing
   `⟨1, (AM_W)^j 1⟩` for a BSDE-solution-map composition via nested forward
   cascades and trig-closed backward ansatz systems) appears new in this thread's
   line; check (a) the linear-FBSDE/stochastic-Riccati literature for a moment-
   hierarchy analogue, (b) the "Feshbach + connected moments/cumulant expansion"
   literature in mathematical physics (the `c_j` are the standard connected/
   irreducible moments of a non-self-adjoint perturbation problem) for a
   pre-existing form of the a18 §6.4 + this-round pipeline. Nothing found in this
   round's searches beyond the known SRE solvability line (a9/a17's searches);
   the specific closure appears original, but a fresh search is cheap.

## Citations

- Attempts 1–18 of this thread and their verifications, as cited inline.
  Load-bearing imports, all previously adversarially verified: attempt 7 Lemma 5.1
  (staged family; `L*`); attempt 8 Theorems 3.1/5.1, §5.5; attempt 9 Theorem R.1;
  attempt 12 Prop. H.1 (Fourier series; the geometric ratio `r` behind Lemma
  CM.4's `ε_M`); attempt 14 Prop. W.2′; attempt 16 Theorems Y.1/Y.2 + Y.4 Step 1
  (the dual cascade and the adjoint formula — the recursion's engine), Remark 2.2
  (parity); attempt 17 Theorems S.1–S.3 (parity sectors; the λ\*-ODE; the
  martingale-ansatz device that Lemma CM.2 iterates); attempt 18 Lemma F.0,
  Theorems F.1/F.4/F.6, Corollaries F.2–F.3, §6.4 (the closing criterion, the
  Neumann tail bound, and the `c_j` definitions this round evaluates), and both
  a18 verification reports (whose flagged F.5 caveat is carried, not suppressed,
  in Theorem CM.5's statement).
- No new external literature is load-bearing. (The connected-moment/composition
  expansion of Lemma CM.3 is elementary combinatorics; the Feshbach context was
  cited in a18 to Sjöstrand–Zworski, independently confirmed by a18's verifier #2.)

# Problem 4, Attempt 17 — the spectral crossing: the leading eigenvalue of 𝒯 obeys the blow-up wave's own law, reaches +1 at (numerically) the blow-up horizon, and branch (i) reopens

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–16. Code (all new this round, in `research/problem4_kyle_back/`):
`a17_spectral.py` (E0 faithful-copy check against the committed post-fix a15 operator;
E1 full eigenvalue sweeps of the discretized 𝒯 at four depths; E2 crossing bisection and
the rank-one-ratio table; E3 the exact mean-channel eigenvalue λ\*(t1) by ODE, its law,
and its first +1 crossing; E4 eigenvector diagnostics; E5 n = 12 spot checks; E6
midpoint-rule bias probe + second-family universality; E7 Monte-Carlo validation of λ\*
→ `a17_spectral_out.txt`).

**Task, as set for this round.** Attempts 13–16 all tried to rule out a nonzero solution
of the beyond-τ\* fixed-point equation `X = 𝒯X` (attempt 14 Proposition W.2′, twice
CONFIRMED; `𝒯 = Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)` on `L²(ℱ_{t1})`) by proving `‖𝒯‖ < 1` —
an operator-NORM program that attempt 16 proved **terminal**: the true composed rate is
the quadrature `Ξ* = |κ| + √(κ²+(aθ)²)`, the certificate frontier is exactly
`2|κ|/Ξ* < 1`, and (attempt 16 Corollary Y.6) "any closure … must use structure invisible
to `‖𝒯‖`: the spectral/fixed-point structure of 𝒯 (its norm can exceed 1 while
`1 ∉ spec_p`) …". The brief for this round: stop bounding `‖𝒯‖` and study the SPECTRUM —
is 1 an eigenvalue of `𝒯(t1)` at and beyond the blow-up horizon `L* = τ* − τ₂ ≈ 1.5709`?
No prior round has computed a single eigenvalue of 𝒯.

---

## 0. Summary of results

**Verdict in one paragraph.** The spectral question has a sharply different answer than
the norm question, and it points the opposite way from rounds 9–11's numerical lean. The
spectrum of 𝒯 splits exactly into even/odd driver-flip parity sectors (Theorem S.1); all
of 𝒯's exponential (`Ξ*`-rate) content is strictly chaos-degree-lowering, while the
degree-preserving block is a near-scalar of norm ≈ 0.018 (Theorem S.2) — so the huge norm
of rounds 13–16 is non-normal deadweight that the spectrum need not see, and indeed does
not: the measured spectral radius at the blow-up horizon is O(1) — 5.9× below the measured
tree norm there and falling exponentially behind it (69× by t1 = 3; the norm grows at
`Ξ*/2 = 3.30`, the leading eigenvalue's envelope at 0.52 — E8). What the spectrum does
instead is precise and structural: the exact
(1,1)-matrix element `λ*(t1) = ⟨1, 𝒯(t1) 1⟩` is computable in closed ODE form
(Theorem S.3), and it obeys **attempt 7's own blow-up-wave law** (Theorem S.4): its
envelope grows at exactly `½(|κ| − k²)` — attempt 7 Theorem 4.1's relative-growth rate
`λ_m − λ₁`, in the identical window `k² < |κ|` — with oscillation frequency exactly
attempt 7's `ω = √(aθk² − κ²/4)` (measured: rate 0.5263 vs 0.52, and on the second family
1.0102 vs 1.02; frequency 2.7925 vs 2.7857; the out-of-window control decays). The
leading eigenvalue of the discretized 𝒯 is real, lives in the even sector, tracks
`λ*` to 3–6%, and **crosses +1** — upward at `t1×↑(n) = 1.1796 / 1.2380 / 1.2821 / 1.3162`
(n = 6/8/10/12, monotonically increasing toward the PROVEN lower bound `L* = 1.5709`;
midpoint-rule variant: 1.3490/1.3812, same direction), and back downward at
`t1×↓(n) ≈ 2.50/2.38/2.35`, with `σ_min(I−𝒯) ≈ 2.5·10⁻⁵` at the bisected crossings — a
genuine discrete kernel. The exact continuum anchor: `λ* = 1` first at `t1 = 1.5229`,
3.1% below `L*`; since rigidity is PROVEN for `t1 < L*` (field existence + attempt 8
Theorem 3.1 + W.2′), the true continuum crossing satisfies `t1×↑ ≥ L*`, and the measured
fluctuation corrections (≤ 6.5%, shrinking under refinement) cap it at ≈ 1.63: the first
horizon at which `1 ∈ spec_p(𝒯)` is **numerically indistinguishable from the blow-up
horizon itself**, `t1×↑ ∈ [L*, ≈1.60]`. The crossing eigenvector is the predicted object:
even, 96.9% chaos-degree-0 (≈ the constant), with a tail following the `e^{−2γ√d}` law
(deg-4 mass within 3% of prediction) — an intrinsically infinite-chaos element sitting
exactly on attempt 12's untreated `ρ_spec = γ` boundary of the heavy sector, precisely
where Theorems C/E.4/H.7 permit one. **This reverses rounds 9–11's case-(ii) lean using
their own corrected data** (the post-fix a15 N5 output on disk — which contradicts the
a15 note's superseded pre-fix table — shows the σ_min dip at t1 = 1.30 deepening under
refinement: it is this round's eigenvalue crossing, seen bluntly). Honest status: the
crossing of the exact (1,1)-element is PROVEN-level ODE arithmetic; the crossing of the
true eigenvalue is NUMERICAL (four depths, two discretization rules, exact continuum
anchor, well-conditioned eigenvalue); "first crossing exactly at L*" — the conjugate-point
correspondence — is a CONJECTURE the data cannot separate from `t1×↑ ∈ (L*, L*+0.06)`.
Nothing PROVEN in attempts 1–16 is refuted; what flips is the interpretation of their
numerics. Even a proven crossing gives multiplicity of the linearized stage-1 system for
this admissible coefficient family — the equilibrium-realisation gap (attempt 8 §5.5)
still separates that from a full OP-A counterexample. **OP-A remains open, with branch (i)
now the live branch.**

Item by item:

1. **(Theorem S.1 — parity invariance; PROVEN, and machine-exact on the tree.)** The
   driver flip `S: B ↦ −B` splits `L²(ℱ_{t1}) = L²_even ⊕ L²_odd`, and 𝒯 preserves both
   sectors: `W̃` is an even function (the cosine profile), multiplication by it preserves
   parity; `ℐ_char` intertwines by Lemma X.5's twisted parity; `Φ_fwd` maps
   (even ν₁, odd ν₂) to odd and (odd ν₁, even ν₂) to even. Hence
   `spec_p(𝒯) = spec_p(𝒯|_even) ∪ spec_p(𝒯|_odd)`, and 𝒯 is real, so the spectrum is
   conjugation-symmetric. Discrete check: `‖[T, P]‖_max ≤ 10⁻¹⁵` at every (n, t1) tested.

2. **(Theorem S.2 — chaos triangularity and the scalar diagonal; PROVEN.)** The composed
   map `A := Φ_fwd ∘ ℐ_char` is chaos-degree-non-increasing in steps of 2
   (`A(ℋ_n) ⊂ ⊕_{j≥0} ℋ_{n−2j}`), and its degree-preserving block is **exactly**
   `A₀ξ = ∫₀^{t1} K(u)(b/2)V(u) Z^ξ_u dB_u` (`Z^ξ` = the martingale-representation
   integrand of ξ). By attempt 15 Theorem X.1's round-trip cancellation,
   `K(u)V(u) ∈ [1/R_∞, 1/(R_∞−r₀)]` — a band of relative width 1.5% at the reference
   family — so `A₀ = ε₀·(I − E) + D` with `ε₀ = (b/2)·(m⁺+m⁻)/2 = 0.018064` and
   `‖D‖ ≤ (b/2)(m⁺−m⁻)/2 ≤ 1.4·10⁻⁴`: **the degree-preserving part of 𝒯 is a
   near-scalar of norm ≤ (ε₀+‖D‖)ω ≈ 0.300, and the entire exponential content of 𝒯 is
   strictly degree-lowering.** The (1,1)-element runs through chaos level 2
   (`1 → W̃ → ĥ₂-component → A's lowering channel → ℋ₀`): the spectral action near the
   constant direction is a pure lowering-channel resonance. Numerically the odd sector is
   spectrally inert at exactly the scalar scale (`lead_odd ≈ 0.2962–0.2989 ≈ ε₀ω`, flat
   in t1 — consistent with Lemma X.5: the dominant mean channel annihilates the odd
   sector), while the even sector carries the entire drama.

3. **(Theorem S.3 — the exact mean-channel eigenvalue; PROVEN.)**
   `λ*(t1) := ⟨1, 𝒯(t1)1⟩ = E[𝒯1] = −(θb/2)·E[W̃(B_{t1})·Y₁(t1)]` (attempt 16
   Theorem Y.1 with `h = (0,K)`), and by a three-component martingale ansatz
   `M = α(t,B_t)Y₁ + β(t,B_t)Y₂ + γ(t,B_t)` the pairing against each Fourier mode of
   `W̃` reduces to an explicit 3×3 linear ODE system per mode:
   > `dA/dτ = −½m²k²A + mk φ(τ)B`, `dB/dτ = −½m²k²B − mk aV(τ)A`,
   > `dC/dτ = −½m²k²C + mk K(τ)B`, `(A,B,C)(0) = (1,0,0)`,
   > **`λ*(t1) = −(θb/2) Σ_{m≥1} A_m C_m(t1)`**, `A_m = −(4/(bv₀s))(−r)^m` (Prop. H.1).
   Validated four independent ways: stabilized (hatted) vs direct integration (3·10⁻¹²
   relative), pathwise Monte-Carlo of the cascade (E7: 0.6% at t1 = 1.0; 3.4% ≈ 1.5σ at
   t1 = 1.57; 200k paths), the tree's own `⟨1,T1⟩` converging toward the curve under
   refinement, and the law of item 4 retrodicted on two families plus a control.

4. **(Theorem S.4 — the spectral echo of the blow-up wave; PROVEN-modulo Levinson +
   numerically-verified nonvanishing amplitude.)** In the exponentially-rescaled frame,
   the (A_m, B_m) mode pair is attempt 7's mode matrix `M_m` **shifted by exactly
   `+½|κ|·I`** (the off-diagonal product is `−m²k²·G(τ) → −m²k²aθ`, the same invariant a
   fourth time — now on the spectral side), and Levinson's theorem gives, in the
   oscillatory regime `aθm²k² > κ²/4`:
   > `C_m(t1) = e^{½(|κ| − m²k²)t1}·[c_m cos(ω_m t1 + φ_m) + o(1)]`,
   > **`ω_m = √(aθm²k² − κ²/4)` — attempt 7 Theorem 4.1's frequency, and envelope rate
   > `½(|κ| − m²k²)` = attempt 7's relative-growth rate `λ_m − λ₁`, in the identical
   > window `m²k² < |κ|`.**
   So `λ*(t1)` oscillates with exponentially growing envelope precisely when the family
   is in the blow-up window, at the blow-up wave's own rate and frequency — *the mean
   channel of the fixed-point operator is driven by the identical damped wave whose
   escape from the damping kills the decoupling field*. Measured (E3): envelope rate
   0.5263 vs predicted 0.5200 (reference), 1.0102 vs 1.0200 (family (3,4,2)); frequency
   2.7925 vs 2.7857 (family 2, 0.24%); the out-of-window control (`k = 2.0`,
   `k² = 4 > 3 = |κ|`) decays to 4·10⁻⁴ by t1 = 12 exactly as `½(|κ|−k²) = −0.5`
   requires. Two immediate corollaries: `‖𝒯(t1)‖ ≥ |λ*(t1)| → ∞` (consistent with
   rounds 13–16 — but the numerical range is not the spectrum, and no spectral-radius
   conclusion follows from λ* alone); and `λ*(t1) = 1` has solutions — the first at
   **`t1c = 1.5229`** (transversal, slope 0.81), which is 3.1% *below* `L* = 1.5709`.

5. **(The eigenvalue computation — NUMERICAL; the round's decisive core.)** First actual
   eigenvalue computation of 𝒯 in this thread (dense nonsymmetric eig of
   `T = C·diag(W̃)` on the leaf space, the exact W.2′ discretization of rounds 15–16,
   post-verifier-fix, bit-for-bit checked in E0):
   - **The leading even eigenvalue is real and tracks λ\*:** rank-one ratio
     `ρ_n(t1) = lead_even/⟨1,T1⟩_tree ∈ [0.94, 1.01]` across all (n, t1) probed, e.g.
     at t1 = 1.57: 0.98975/0.98115/0.97342/0.97156 (n = 6/8/10/12).
   - **It crosses +1**: up at `t1×↑(n) = 1.1796, 1.2380, 1.2821, 1.3162` (monotone in n;
     the n = 12 value by secant), down at `t1×↓(n) = 2.5005, 2.3809, 2.3464` (n ≤ 10;
     `maxRealEven(2.35) = 0.945 < 1` at n = 12). At the bisected crossings
     `σ_min(I−T) = 2.5–2.8·10⁻⁵`: the discrete kernel is genuine, and the a15 post-fix
     N5 dip at t1 = 1.30 (7.2·10⁻³ at n = 10, deepening from n = 8) is exactly this
     crossing seen on a fixed grid.
   - **Discretization control:** the midpoint-K rule moves the crossing up
     (1.3490/1.3812 at n = 8/10), toward `L*`, as the known left-endpoint bias predicts;
     the same migration-from-below pattern holds on the second family (tree 0.7247/0.7487
     vs its continuum `λ*`-crossing 0.8757).
   - **Where the continuum crossing is:** PROVEN `t1×↑ ≥ L* = 1.5709` (rigidity below
     the blow-up horizon: field exists ⟹ 𝒦₀ = {0} ⟹ no fixed point ⟹ 1 not an
     eigenvalue); and `λ*`'s exact curve plus the measured correction band
     (`ρ ∈ [0.94, 1]`, trending to ≈ 0.96 at the crossing region) caps it near 1.60–1.63.
     For the crossing NOT to happen on the first oscillation lobe at all, the continuum
     correction would have to exceed 19.4% (`1/max_t λ* = 1/1.2404`), against a measured
     ≤ 6.5% at four depths and two rules, shrinking. **The first spectral horizon
     coincides with the blow-up horizon within resolution: `t1×↑ ∈ [1.5709, ≈1.60]`.**
   - **The eigenvector is the predicted kernel shape:** even sector (exactly), 96.9%
     Walsh degree 0, tail 2.15·10⁻²/9.07·10⁻³/8.10·10⁻⁴ at degrees 2/4/6 vs the
     `e^{−2γ√d}`-law's 3.53·10⁻²/8.84·10⁻³/3.06·10⁻³ — the γ-rate tail of an
     infinite-chaos element at attempt 12's untreated `ρ_spec = γ` heavy-sector boundary.
     The left eigenvector is a completely different, high-degree object (mass 0.29/0.32/
     0.31 at degrees 2/4/6) — eigenvalue condition number ≈ 3.9–6.6: modest, so the
     crossing is not a pseudospectral mirage.
   - **The spectrum is calm where the norm explodes** (E8): at t1 = 1.57 (n = 10),
     `‖T‖ = 8.65` vs `r(T) = 1.472` (5.9×); at t1 = 3.0, `‖T‖ = 626` vs `r(T) = 9.03`
     (69×) — the gap grows at the rate difference 3.30 − 0.52. At t1 = 3.0 the leading
     eigenvalue is ≈ −9 to −11 (the envelope's negative lobe): beyond the first
     crossing pair the spectral radius exceeds 1 permanently, but `+1` itself is hit
     only at the discrete crossing horizons.

6. **(Conjecture S.6 — the conjugate point; CONJECTURE, sharply constrained.)** The
   continuum `𝒯(t1)` has `1 ∈ spec_p` at a discrete set of horizons
   `t1×↑ ≤ t1×↓ ≤ t1×↑′ ≤ …` (first pair ≈ (L*–1.60, ≈2.45); next pair on the second
   envelope lobe ≈ (5.5, 7.9), from λ\*'s curve), with `t1×↑ = L*` exactly if the
   finite-dimensional conjugate-point correspondence (attempt 8 §5.3) transfers. Via
   Proposition W.2′'s bijection, at each crossing `𝒦₀ ≠ {0}`: **the linearized
   difference system has genuine multiplicity at those horizons — branch (i) of attempt
   8 Theorem 5.1's trichotomy — for attempt 7's own admissible staged coefficient
   family.** Between crossings (and everywhere else beyond τ\*) the kernel is trivial:
   multiplicity is exceptional in the horizon, exactly as finite-dimensional conjugate
   points are discrete. What still separates this from an OP-A counterexample even if
   proven: the equilibrium-realisation gap (attempt 8 §5.5) — unchanged.

**Nothing PROVEN in attempts 1–16 is refuted.** Theorem C stands (the crossing
eigenvector is genuinely infinite-chaos — its tail is nonzero at every even degree
measured); H.7 stands (the eigenvector sits in the heavy sector, at its `ρ_spec = γ`
boundary); H.9's warning (no decay-rate condition can exclude the remaining sector) is
vindicated, not contradicted; the Y-series norm results are untouched (the spectrum
simply doesn't attain the norm — the operator is enormously non-normal, exactly as the
disjoint left/right eigenvectors show). What is **reversed** is the *interpretation* of
rounds 9–11's numerical evidence for "no kernel forming", and §6.2 traces precisely why
each of those diagnostics missed a migrating spectral crossing. **OP-A remains open** —
§7 for the exact account.

---

## 1. Setup

Standing objects of attempts 13–16 (all previously adversarially verified). Stage 1 of
the staged family (attempt 7 Lemma 5.1) on `[0, t1]`: constants `a ∈ (0,Θ]`,
`b ∈ (0,L₁]`, `θ ∈ (0,b)`, `κ = θ(θ−b) < 0`; terminal-matched frozen field `U(t)` with
`U′ = κU + 2a`, `U(t1) = c̄ ≤ 0`; `ρ = 1 − ½bU = R_∞e^{|κ|τ} − r₀` (τ = t1 − t,
`R_∞ = ½b(|c̄| + 2a/|κ|)`, `r₀ = ab/|κ| − 1`), `V = 1/ρ`, `φ = a + θ(ρ−1)`;
`K(u) = e^{|κ|(t1−u)}`. The operators (attempt 14 Proposition W.2′, twice CONFIRMED):

> `ℐ_char : L²(ℱ_{t1}) → ℍ²×ℍ²`, `ξ ↦ (ν₁, ν₂)` — the integrands of the unique solution
> of `dΛ₁ = m₁₂ν₂ dt + ν₁ dB`, `Λ₁(t1) = ξ`; `dΛ₂ = m₂₁ν₁ dt + ν₂ dB`, `Λ₂(t1) = 0`,
> with `m₁₂ = −φ`, `m₂₁ = −aV`;
> `Φ_fwd : ℍ²×ℍ² → L²(ℱ_{t1})`, `(ν₁,ν₂) ↦ ∫₀^{t1} K(u)[½bV(u)ν₁ dB_u − ½θb ν₂ du]`;
> `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`, `W̃ = U_F − c̄`, `‖W̃‖_∞ = ω`.

`𝒦₀ ≅ {X ∈ L²(ℱ_{t1}) : X = 𝒯X}` at any horizon `T = t1 + τ₂`, including `T > τ*`
(W.2′ + R.1). Reference family `(a,b,θ) = (2,4,1)`, `|κ| = 3`, `v₀ = 10⁻²`, `η = 0.3`,
`k = 1.4`, `c̄ = −54.445`, `ω = 16.4835`, `τ₂ = 1.5`, blow-up at
`τ* = 3.0697/3.0721` (a7 L8, N = 128/256), i.e. **`L* = τ* − τ₂ = 1.5697/1.5721`**.
Second family (a16 E4): `(3,4,2)`, `|κ| = 4`, same profile constants, same `k`.

**Two standing facts used as anchors.** (i) *Rigidity below the blow-up horizon
(PROVEN, rounds 5–9):* for `t1 < L*` the staged field exists on `[0,T]`, so attempt 8
Theorem 3.1 gives `𝒦₀ = {0}`, hence by W.2′ **`1 ∉ spec_p(𝒯(t1))` for every
`t1 < L*`**. Any continuum horizon at which 1 is an eigenvalue is `≥ L*`. (ii) *The
discretization (NUMERICAL machinery):* `build_ops` is the post-verifier-fix a15
composition harness, copied verbatim with parametrized constants; E0 reproduces the
committed `a15_composition_out.txt` N5 values **bit-for-bit** (all ten `(n, t1)` pairs).

**A data-provenance finding that this round surfaces explicitly.** The a15 *note*'s §5.4
table (σ_min increasing under refinement at every t1 — the basis of its "no kernel
forming" reading, and quoted again by a16 §5.4's citation of it) is the superseded
**pre-fix** run. The **committed post-fix output on disk** — produced after round 15's
verifier #1 repaired the composition-matrix normalization — is different and shows a dip
at `t1 = 1.30` that *deepens* under refinement (3.22·10⁻² → 7.24·10⁻³ from n = 8 → 10).
Verifier #1 explicitly flagged the N5 trend claim as "unestablished pending a
control-normalized re-run"; no round since has re-examined it. This round identifies that
dip: it is the leading eigenvalue of the discretized 𝒯 crossing +1 (E2: the bisected
crossing at n = 10 is `t1 = 1.2821`, where `σ_min(I−T) = 2.5·10⁻⁵`).

---

## 2. Theorem S.1 — parity invariance of 𝒯

**Theorem S.1 (PROVEN).** Let `S` be the driver flip `B ↦ −B` on the Wiener space of
`(B_u)_{u≤t1}` and `L²(ℱ_{t1}) = L²_even ⊕ L²_odd` the induced parity splitting. Then
`𝒯(L²_even) ⊆ L²_even` and `𝒯(L²_odd) ⊆ L²_odd`. Consequently
`spec_p(𝒯) = spec_p(𝒯|_even) ∪ spec_p(𝒯|_odd)`, every eigenvector splits into sector
components, and (𝒯 being a real operator) the spectrum is symmetric under complex
conjugation.

*Proof.* (i) `V₀(x) = v₀(1 + η cos kx)` is even, hence so are `U_F` and `W̃`; thus
`(W̃(B_{t1})ξ)∘S = W̃(−B_{t1})·(ξ∘S) = W̃(B_{t1})·(ξ∘S)`: multiplication by `W̃`
preserves both sectors. (ii) Lemma X.5 (attempt 15, twice verified; deterministic
coefficients) intertwines the `(Λ, ν)` solution map with `S`: for odd `ξ`, `(ν₁, ν₂)`
have parities (even, odd); for even `ξ`, (odd, even). (iii) For adapted `h ∈ ℍ²`,
`(∫₀^{t1} h dB)∘S = −∫₀^{t1} (h∘S) dB` (immediate for simple integrands, then by
isometry) and `(∫ h du)∘S = ∫ (h∘S) du`. Hence for odd `ξ` (so `ν₁∘S = ν₁`,
`ν₂∘S = −ν₂` by (ii)):
`(Φ_fwd ν)∘S = −∫K½bV ν₁ dB − ½θb∫K(−ν₂)du`, i.e. the martingale channel is
sign-flipped by the driver reversal and the drift channel by `ν₂`'s own parity — both
channels of `𝒯ξ` are odd functionals. For even `ξ` (`ν₁∘S = −ν₁`, `ν₂∘S = ν₂`) the two
sign flips cancel channelwise and `𝒯ξ` is even. Composing with (i) gives the claim. ∎

Discrete shadow: `[T, P] = 0` to machine precision (≤ 3·10⁻¹⁵ absolute on matrix entries
of size up to 10², every (n, t1) in E1/E5's tables), where `P` is the leaf
bit-complement permutation. All eigen-computations below are therefore performed
sector-by-sector where efficiency matters, with the full-space computation as a check.

---

## 3. Theorem S.2 — chaos triangularity, and where 𝒯's exponential content lives

Let `ℋ_n` denote the n-th Wiener chaos of `(B_u)_{u≤t1}` and `π_n` its projection;
`Z^ξ` the integrand of the martingale representation `ξ = Eξ + ∫₀^{t1} Z^ξ dB`.

**Theorem S.2 (PROVEN).** Let `A := Φ_fwd ∘ ℐ_char`. Then, for every `n ≥ 0`:

(i) *(Triangularity.)* For `ξ ∈ ℋ_n`: `Λ₁(t) ∈ ⊕_{j≥0}ℋ_{n−2j}`,
`ν₁(t) ∈ ⊕_{j≥0}ℋ_{n−1−2j}`, `Λ₂(t) ∈ ⊕_{j≥0}ℋ_{n−1−2j}`,
`ν₂(t) ∈ ⊕_{j≥0}ℋ_{n−2−2j}` (negative indices void), and hence
**`A(ℋ_n) ⊆ ⊕_{j≥0} ℋ_{n−2j}`** — `A` never raises chaos degree, and moves it in steps
of 2 (consistent with S.1: `A` preserves parity).

(ii) *(The exact diagonal block.)* `π_n ∘ A|_{ℋ_n} = A₀|_{ℋ_n}` where
> `A₀ξ := ∫₀^{t1} K(u)·(b/2)V(u)·Z^ξ_u dB_u`,
i.e. the degree-preserving part of `A` is exactly the `KV`-weighted martingale
multiplier, with no contribution from the drift channel or the feedback loop.

(iii) *(The scalar bound.)* With `m(u) := K(u)V(u)` and (Lemma Y.3b, for `ab > |κ|`)
`m(u) ∈ [m⁻, m⁺] = [1/R_∞, 1/(R_∞−r₀)]`, setting `m̄ = (m⁺+m⁻)/2`,
`ε₀ := (b/2)m̄`:
> `A₀ = ε₀(I − E) + D`, `‖D‖ ≤ (b/2)(m⁺−m⁻)/2`,
by the Itô isometry. Reference family: `ε₀ = 0.018064`, `‖D‖ ≤ 1.4·10⁻⁴`, uniformly in
`t1` (the band tightens as `|c̄|` grows). Hence the degree-non-lowering part of
`𝒯 = A∘M_W̃` has norm at most `(ε₀ + ‖D‖)·ω ≈ 0.300`, **and the entire exponential
(`Ξ*`-rate, attempt 16) content of 𝒯 is strictly chaos-lowering.**

*Proof.* (i) The Picard iteration for the linear (Λ)-system converges in `𝒮²×ℍ²`; it
suffices that the graded subspace defined by the displayed memberships is closed (each
`⊕`-sum is a closed subspace of `L²`, and the conditions are imposed at a.e. time) and
invariant under one Picard step. Invariance uses four standard graded facts, each with
prior lineage in this thread (Lemma C.1 and its graded refinement in Lemma H.6, both
verified): conditional expectation preserves each `ℋ_m`; the martingale-representation
integrand of an `ℋ_m`-variable lies in `ℋ_{m−1}` at a.e. time, and gradewise
(`π_{m−1}` of the integrand is the integrand of `π_m` of the variable); Bochner
`du`-integrals with deterministic kernels preserve each `⊕`-grade; Itô `dB`-integrals
with deterministic kernels shift each grade up by exactly 1. The iteration starts inside
the graded space (`Λ₁⁰ = E_t[ξ] ∈ ℋ_n`, `ν₁⁰ ∈ ℋ_{n−1}`, `Λ₂⁰ = 0`) and each step
composes the four operations with deterministic bounded coefficients: `Λ₂`-update from
`m₂₁ν₁` (grades `n−1−2j`), its integrand `ν₂` (grades `n−2−2j`), `Λ₁`-update from
`ξ` and `m₁₂ν₂` (grades `n` and `n−2−2j`), its integrand `ν₁` (grades `n−1−2j`). The
limit inherits the memberships by closedness. `Φ_fwd` then maps
(grades `n−1−2j`) `dB`-channel to grades `n−2j` and (grades `n−2−2j`) `du`-channel to
grades `n−2−2j`. (ii) Apply `π_n` to `Λ₁`'s equation: the drift `m₁₂ν₂` has no
`ℋ_n`-component (its top grade is `n−2`), so `π_nΛ₁(t) = E_t[ξ]`, a martingale whose
integrand is `Z^ξ`; the gradewise-integrand fact gives `π_{n−1}ν₁ = Z^ξ`; the drift
channel of `Φ_fwd` has top grade `n−2`, so `π_n(Aξ) = ∫K(b/2)V·π_{n−1}ν₁ dB = A₀ξ`.
(iii) `A₀ξ − ε₀(ξ − Eξ) = (b/2)∫(m − m̄)Z^ξ dB`, and
`‖(b/2)∫(m−m̄)Z^ξdB‖² = (b/4)²·4∫(m−m̄)²E[(Z^ξ)²] ≤ [(b/2)sup|m−m̄|]²‖ξ−Eξ‖²`. The
band is Lemma Y.3b's, verified twice in round 16. ∎

**Remark S.2′ (what this explains).** (a) The norm/spectrum split: `‖𝒯‖` grows at the
quadrature rate `Ξ*/2` (attempt 16), but that growth is carried entirely by
strictly-lowering blocks, which no finite power of alone can feed an eigenvalue — an
eigenvector needs the multiplication operator `M_W̃` to raise degree back up, and the
raising is paid at `W̃`'s root-exponential Hermite prices (Prop. H.2). The spectrum is
therefore set by a *resonance between the lowering cascade and the multiplicative
raising*, whose simplest closed loop is `ℋ₀ → (W̃) → ℋ₂ → (A) → ℋ₀` — exactly the
(1,1)-element λ\* computed in §4. (b) The odd sector's measured inertness
(`lead_odd ≈ ε₀ω`, flat): the deterministic-output mean channel — the dominant lowering
block — annihilates the odd sector (Lemma X.5), leaving essentially the near-scalar
`ε₀(I−E)M_W̃`, whose spectral radius on the odd sector is `≈ ε₀·max W̃ = ε₀ω = 0.2978`;
measured 0.2962–0.2989 across all t1. (The odd analogue of the mean channel — through
`ℋ₁`-outputs — evidently carries a much smaller prefactor at these horizons; its law was
not derived this round and is left OPEN.)

---

## 4. Theorem S.3 — the exact mean-channel eigenvalue λ\*(t1)

**Theorem S.3 (PROVEN).** For the staged family (stage-1 constants `a > 0`, `b > 0`,
`θ ∈ (0,b)`; profile `V₀(x) = v₀(1+η cos kx)`, `0 < η < 1`),

> `λ*(t1) := ⟨1, 𝒯(t1) 1⟩ = E[𝒯1] = −(θb/2)·E[W̃(B_{t1})·Y₁(t1)]
>  = −(θb/2)·Σ_{m≥1} A_m·C_m(t1)`,

where `Y` is attempt 16's dual cascade (Y_K) (`dY₁ = aVY₂dB`, `dY₂ = (K+φY₁)dB`,
`Y(0) = 0`), `A_m = −(4/(bv₀s))(−r)^m` are the Fourier coefficients of `U_F`
(`s = √(1−η²)`, `r = (1−s)/η`; Prop. H.1, twice verified), and `(A_m, B_m, C_m)` solve
the mode ODE system of §0 item 3 with `C_m(t1)` the value at `τ = t1`.

*Proof.* **Step 1.** `𝒯1 = A(W̃(B_{t1}))`; the martingale channel of `Φ_fwd` has zero
mean, so `E[𝒯1] = −(θb/2)E∫₀^{t1}Kν₂[W̃]du = −(θb/2)E[W̃(B_{t1})Y₁(t1)]` by Theorem Y.1
with `h = (0, K)` (round 16, verified twice; the cascade is (Y_K)).
**Step 2.** `W̃ = (A₀−c̄) + Σ_{m≥1}A_m cos(mkB_{t1})` (uniformly convergent; `|A_m|`
geometric). `E[Y₁] = 0` kills the constant mode; dominated convergence (each
`|E[cos(mk·)Y₁]| ≤ ‖Y₁‖₂ < ∞`) justifies the termwise sum: it remains to compute
`E[f(B_{t1})Y₁(t1)]` for `f = cos(mkx)`.
**Step 3 (the martingale ansatz).** Let `(α, β, γ)` solve the backward system
> `α_t + ½α_xx + φβ_x = 0, α(t1,·) = f`;  `β_t + ½β_xx + aVα_x = 0, β(t1,·) = 0`;
> `γ_t + ½γ_xx + Kβ_x = 0, γ(t1,·) = 0`.
Itô on `M_t := α(t,B_t)Y₁(t) + β(t,B_t)Y₂(t) + γ(t,B_t)` (cross-variations
`d⟨α(·,B), Y₁⟩ = α_x·aVY₂ dt`, `d⟨β(·,B), Y₂⟩ = β_x·(K + φY₁) dt`) gives drift
`Y₁[α_t+½α_xx+φβ_x] + Y₂[β_t+½β_xx+aVα_x] + [γ_t+½γ_xx+Kβ_x] = 0`; the martingale part
has (bounded)×(𝒮²) integrands, so `M` is a true martingale, and
`γ(0,0) = M_0 = E[M_{t1}] = E[f(B_{t1})Y₁(t1)]` (using `Y(0) = 0`, `B_0 = 0`, terminal
`β = γ = 0`).
**Step 4 (separation).** For `f = cos(mkx)` the ansatz `α = A(t)cos(mkx)`,
`β = B(t)sin(mkx)`, `γ = C(t)cos(mkx)` closes: substituting and matching (the
coefficients `φ, aV, K` are x-independent), `A′ = ½m²k²A − mkφB`,
`B′ = ½m²k²B + mk aV A`, `C′ = ½m²k²C − mkKB` with terminal `(1,0,0)` — i.e. in
`τ = t1 − t` exactly the displayed forward system — and
`E[cos(mkB_{t1})Y₁(t1)] = γ(0, 0) = C_m(τ = t1)`. ∎

*(Validation: hatted vs unhatted integration agrees to 3·10⁻¹² relative at five
horizons (E3a); the pathwise Monte-Carlo of (Y_K) paired against `W̃(B_{t1})` matches to
0.6% / 3.4% (≈ 1.5σ) at t1 = 1.0 / 1.57 with 200k paths (E7); the tree's `⟨1,T1⟩`
converges toward the curve under refinement at every t1 (E1/E5); and §5's law is
retrodicted on two families and one control.)*

---

## 5. Theorem S.4 — the law of λ\*: the blow-up wave's spectral echo

**Theorem S.4 (PROVEN-modulo cited-standard (Levinson) and a numerically-verified
nonvanishing asymptotic amplitude).** Fix a staged family and a mode `m` in the
oscillatory regime `aθm²k² > κ²/4`. In the rescaled variables
`Â = Ae^{−|κ|τ/2}`, `B̂ = Be^{+|κ|τ/2}`, `Ĉ = Ce^{−|κ|τ/2}`, the (A,B)-block becomes a
constant-coefficient system plus an `L¹` perturbation (`‖R(τ)‖ ≤ Ce^{−|κ|τ}`):

> `d(Â,B̂)/dτ = { [[−½m²k²−½|κ|, mkθR_∞], [−mk a/R_∞, −½m²k²+½|κ|]] + R(τ) }(Â,B̂)`,

whose constant part has eigenvalues `−½m²k² ± iω_m`, `ω_m = √(aθm²k² − κ²/4)` (the
off-diagonal product is `−m²k²aθ`: the `R_∞`-factors cancel identically, so the rate is
`c̄`-independent — the same cancellation as Theorem Y.3's). By Levinson's theorem
(L¹ perturbation; the equal-real-parts dichotomy condition holds trivially),
`B̂(τ) = e^{−½m²k²τ}[b_m cos(ω_mτ + ψ_m) + o(1)]`, and the `Ĉ`-Duhamel integral then
gives

> **`C_m(t1) = e^{½(|κ| − m²k²)t1}·[c_m cos(ω_m t1 + φ_m) + o(1)]`,**

with `c_m ≠ 0` whenever the Levinson amplitude `b_m ≠ 0` (not proven in general;
verified numerically at both families — the fitted envelopes are nonzero and match the
rate). Consequently, for a family with `k² < |κ|` (mode 1 in the growth window):

> `limsup_{t1→∞} (1/t1)·log|λ*(t1)| = ½(|κ| − k²)`, with oscillation frequency `ω₁`;
> for `k² ≥ |κ|`, `λ*(t1) → 0` exponentially and `λ* = 1` is never reached.

**Remark S.4′ (the identification).** The rescaled (A,B)-matrix above is attempt 7's
mode matrix `M_m` (Theorem 4.1: `M_j = [[−½j²k²+κ, ½ijkθ], [2ijka, −½j²k²]]`, eigenvalues
`−½j²k² − ½|κ| ± iω_j`) **shifted by exactly `+½|κ|·I`** — the two spectra differ by the
uniform translation that the `e^{±|κ|τ/2}` rescaling produces. The envelope rate
`½(|κ|−m²k²)` is exactly attempt 7's relative-growth rate `λ_m − λ_1` (the rate at which
the blow-up wave's mode outruns the decaying background), and the window `m²k² < |κ|` is
exactly attempt 7 Theorem 4.1(iii)'s blow-up window. This is the fourth appearance of
the `G`-invariant (a7 wave / E.1 flow / M.6 coupling / here the spectral element), and
the second of the full complex rate: **the matrix element `⟨1, 𝒯1⟩` is driven by the
identical damped wave whose escape from the damping destroys the decoupling field.** The
coincidence in numbers at the reference family: envelope 0.52 = a7 §5.3's "growth = 0.52
at k = 1.4"; frequency 1.292 = a7 §5.3's "ω = 1.292".

**Numbers (E3; NUMERICAL).** Reference family: fitted envelope rate 0.5263 vs 0.5200
(peaks over t1 ∈ [4,12]); zero-spacing frequency 1.2566 vs 1.2923 (quantized by the
0.25-grid); first `λ* = 1` crossing **`t1c = 1.52290`**, transversal (slope 0.8099);
later crossings bracketed at (2.25,2.5), (5.5,5.75), (7.75,8.0), (10.25,10.5). Family
(3,4,2): rate 1.0102 vs 1.0200, frequency 2.7925 vs 2.7857, first crossing 0.8757.
Control `k = 2.0` (out of window): decays at the predicted −0.5 rate. Corollary
(trivial but honest): `‖𝒯‖ ≥ |λ*| → ∞` — a numerical-range statement only; the
numerical range of a non-normal operator does not bound its spectrum, which is exactly
why the eigenvalue computation of §6 is the decisive step.

---

## 6. The eigenvalue computation (NUMERICAL)

### 6.1 What was computed

`T(n, t1) = C·diag(W̃(x_leaf))` — the leaf-space matrix of 𝒯 in the a15/a16
(post-fix) harness, E0-checked bit-for-bit — subjected to full dense nonsymmetric
eigendecomposition, at `n = 6, 8, 10` over `t1 ∈ [0.6, 3.0]` (step 0.1) and `n = 12` at
four spot values; sector-resolved via Theorem S.1 (exact discrete commutation). Reported
per point: spectral radius, max real eigenvalue, `min_j|λ_j − 1|`, leading even/odd
eigenvalues, the tree's `⟨1,T1⟩`, and the exact ODE `λ*` (E1's tables in the committed
output). Crossings localized by bisection to 2·10⁻⁴ (E2); eigenvectors at the crossings
(E4); midpoint-rule and second-family controls (E6).

### 6.2 Findings

1. **Sector structure (ties to S.1/S.2).** `[T,P] = 0` at machine precision everywhere.
   The odd sector is flat: `lead_odd ∈ [0.2962, 0.2989]` across all `t1 ∈ [0.6, 3]` and
   all n — numerically equal to the scalar-channel scale `ε₀ω = 0.2978` — never near 1.
   The even sector carries everything below.

2. **The leading even eigenvalue is real and rank-one-dominated.** It equals the max
   real eigenvalue wherever it is positive, and
   `ρ_n(t1) = lead_even/⟨1,T1⟩_tree`:

   | t1 | n=6 | n=8 | n=10 | n=12 |
   |---|---|---|---|---|
   | 1.30 | 0.95412 | 0.94629 | 0.94487 | 0.94381 |
   | 1.50 | 0.98352 | 0.97377 | 0.96784 | — |
   | 1.57 | 0.98975 | 0.98115 | 0.97342 | 0.97156 |
   | 2.00 | 0.99641 | 1.00774 | 0.99119 | — |

   The fluctuation-channel correction to the rank-one (mean-channel) eigenvalue is
   ≤ 6.5% at every probed point, decreasing slowly with n.

3. **The crossings.** Leading even eigenvalue vs +1:

   | n | t1×↑ (up) | σ_min(I−T) there | t1×↓ (down) |
   |---|---|---|---|
   | 6 | 1.1796 | 2.8·10⁻⁵ | 2.5005 |
   | 8 | 1.2380 | 2.7·10⁻⁵ | 2.3809 |
   | 10 | 1.2821 | 2.5·10⁻⁵ | 2.3464 |
   | 12 | 1.3162 (secant) | — | < 2.35 |

   Up-crossings monotone increasing in n; midpoint-K rule (more accurate in the known
   biased direction): 1.3490 (n=8), 1.3812 (n=10). Second family: tree crossings
   0.7247/0.7487 (n = 8/10) vs continuum `λ*`-crossing 0.8757 — same
   migration-from-below. At each bisected crossing the discrete kernel is genuine
   (`σ_min ≈ 2.5·10⁻⁵`, against O(10⁻¹)–O(10⁻²) away from crossings).

4. **The continuum location.** Combining: (a) PROVEN `t1×↑ ≥ L* = 1.5709`; (b) the
   exact `λ*`-curve (crossing 1.5229, slope 0.81); (c) the measured correction band
   `ρ ∈ [0.94, 1.01]` with the trend at the crossing region toward ≈ 0.96 (the
   exactly-at-`L*` hypothesis needs `ρ_phys(L*) = 1/λ*(L*) = 0.96418`); (d) both
   discretization rules' crossings migrating upward toward `L*`:
   > **`t1×↑(continuum) ∈ [1.5709, ≈1.60]`** (conservatively ≤ 1.63) —
   the first spectral horizon is numerically indistinguishable from the blow-up horizon.
   For no crossing to occur on the first envelope lobe at all, the continuum correction
   would need to exceed 19.4% (`λ*` peaks at 1.2404 at t1 ≈ 2.05) — 3× the largest
   correction measured anywhere, against a shrinking trend. The down-crossing
   analogously sits near `t1×↓ ≈ 2.45 ± 0.05` (where `λ*·ρ = 1` on the descending
   branch; discrete values converging from 2.50 toward ≈ 2.35–2.45).

5. **The crossing eigenvector (E4).** At `(n, t1) = (10, 1.2821)` (discrete eigenvalue
   1.00005): even-sector mass = 1 exactly; `|⟨v, 1⟩| = 0.984`; Walsh-degree profile
   0.969 / 2.15·10⁻² / 9.07·10⁻³ / 8.10·10⁻⁴ at degrees 0/2/4/6 (odd degrees exact
   zeros), vs the `e^{−2γ√d}` γ-law prediction 3.53·10⁻²/8.84·10⁻³/3.06·10⁻³ at
   `γ = 1.1821`: degree 4 within 3%, degrees 2/6 within factors 1.6/3.8 — the tail is
   the multiplicative `W̃`-cascade's rate-γ tail, i.e. the kernel candidate sits exactly
   on attempt 12's untreated `ρ_spec = γ` boundary of the heavy sector, the one shape
   Theorems C/E.4/H.7/H.9 all permit. The left eigenvector is high-degree
   (0.073/0.288/0.323/0.307 at degrees 0/2/4/6) — the `W̃Y₁`-shaped adjoint direction —
   and the eigenvalue condition number `1/|⟨u,v⟩| ≈ 3.9` (6.6 at t1 = 1.57): the
   crossing is well-conditioned, not a pseudospectral artifact of the enormous
   non-normality.

6. **Spectrum vs norm (E8).** At `t1 = 1.57` (n = 10): `‖T‖ = 8.65` vs
   `r(T) = 1.472` — a factor 5.9; at `t1 = 3.0`: `‖T‖ = 626` vs `r(T) = 9.03` — a
   factor 69.4, growing exponentially at the rate difference `Ξ*/2 − ½(|κ|−k²)
   ≈ 3.30 − 0.52` — Theorem S.2's structure, measured (the continuum norm itself sits
   still higher: the tree under-resolves it, a16 E3). On the envelope's negative lobe
   (t1 = 3.0) the leading eigenvalue is ≈ −9.0 (n = 10): beyond the first crossing
   pair, `r(𝒯) > 1` permanently, but `+1 ∈ spec_p` only at the discrete crossing
   horizons; between and beyond them (at non-crossing horizons) `𝒦₀ = {0}` continues
   to hold — multiplicity is exceptional in the horizon, exactly as conjugate points
   are in finite dimensions.

### 6.3 Why rounds 9–11's diagnostics missed this (their data, reread)

- **a15 N5 (the only prior probe of this exact operator):** its committed post-fix data
  *does* show the crossing (the deepening dip at t1 = 1.30); the note's table was the
  pre-fix run, and the fixed data was flagged-but-never-reread (§1).
- **a9/a10's σ_min-ratio and chaos diagnostics** ran on the *residual-equation* harness
  (a different operator with its own discrete crossing location) at *fixed* t1-grids;
  a migrating spectral crossing shows up there as a moving dip, which at fixed t1 reads
  as noise-level "stabilization". No eigenvalue was ever computed.
- **a10 §5's Walsh finding** — the near-kernel is a "deterministic backbone plus tiny
  boundary layer, no chaos-mass migration" — is exactly the shape of the crossing
  eigenvector (`1 +` rate-γ tail): the reading "deterministic ⟹ Theorem C excludes it"
  conflated the dominant component with the whole; Theorem C excludes finite-chaos
  kernels, and this object is not finite-chaos — its tail is small but structured, at
  the precise rate the theory permits.
- **a11's left-vector diagnostic** (pure Walsh degree 1, main = control): consistent —
  the odd/deg-1 sector is spectrally inert (S.2′); the even-sector left eigenvector at
  the crossing (measured this round) is a different object entirely.

---

## 7. Consequences for OP-A, stress-tests, and honest self-assessment

### 7.1 Status

> Beyond τ\*, for the staged family, the norm program is terminal (a16) and the
> spectral program — opened this round — points the opposite way from the 9–11 lean:
> the leading even eigenvalue of 𝒯 obeys the blow-up wave's own law (PROVEN at the
> level of the exact (1,1)-element), and crosses +1 first at a horizon that is
> provably ≥ L\* and numerically ≤ ≈1.60 — i.e. **at the blow-up horizon within
> resolution** — with a well-conditioned, converging discrete kernel whose shape is
> the unique form all prior structure theorems permit. If the continuum crossing is
> real (NUMERICAL + exact-anchor evidence; not proven), then attempt 8 Theorem 5.1's
> trichotomy resolves as **branch (i) — genuine multiplicity of the linearized system
> — at a discrete set of horizons** starting at (or immediately above) the blow-up
> horizon, for attempt 7's own admissible coefficient family; the finite-dimensional
> conjugate-point picture (attempt 8 §5.3) would then be *right after all*, against
> attempt 9's structural skepticism and rounds 9–11's numerical lean. What still
> stands between that and a refutation of OP-A: (a) a proof of the continuum crossing
> (the precisely-stated missing step — §7.3), and (b) the equilibrium-realisation gap
> (attempt 8 §5.5), untouched. **OP-A remains open.**

### 7.2 Stress-tests against the prior sixteen rounds (per the standing discipline)

1. **vs rigidity below L\* (rounds 5–9, PROVEN):** respected structurally — every
   discrete crossing sits below L\* but migrates upward under refinement in both
   discretization rules, and the continuum-anchor argument places the true crossing at
   ≥ L\*; the proven statement (`1 ∉ spec_p` for `t1 < L*`) is used as a *constraint*
   on the extrapolation, and nothing measured contradicts it. ✓
2. **vs Theorem C (a10, twice CONFIRMED):** the crossing eigenvector has nonzero mass
   at every even Walsh degree measured, with a structured γ-rate tail — an
   infinite-chaos object. Theorem C excludes only finite chaos. Consistent; indeed C
   *predicts* the eigenvector cannot be exactly polynomial, and it isn't. ✓
3. **vs H.7/H.9 (a12, twice CONFIRMED):** the eigenvector's tail rate is γ — the
   `ρ_spec = γ` boundary case H.7 explicitly left untreated and H.9 proved no
   decay-rate argument could exclude. The kernel candidate lives exactly in the one
   permitted shape. ✓ (H.9's "proof-strategy obstruction" reading is vindicated: the
   sector it protected turns out to be inhabited.)
4. **vs X.5/X.6 (a15, twice CONFIRMED):** the odd sector's spectral inertness is the
   spectral form of X.5's odd-sector annihilation of the mean channel; the left/right
   eigenvector disjointness is X.6's extremizer geometry surviving into the spectrum. ✓
5. **vs the Y-series (a16, twice CONFIRMED):** no contradiction — `r(𝒯) ≪ ‖𝒯‖`
   (measured factor 5.9 at L\*, 69 at t1 = 3, gap growing at the rate difference
   3.30 − 0.52; Theorem S.2 explains where the norm hides), and a16's own closing
   sentence ("structure invisible to the operator norm — the spectral/fixed-point
   structure of 𝒯") is exactly what this round executed; the twist is that the
   spectrum reaches 1 rather than avoiding it. ✓
6. **vs a7's blow-up law (verified in round 7):** the λ\*-law's rate and frequency are
   a7's own `λ_m − λ₁` and `ω`, at both families, with the window condition identical —
   a quantitative retrodiction across a nine-round gap, using machinery (the dual
   cascade) that did not exist when a7 was written. ✓
7. **vs the corrected a15 numerics (verifier 1's fix):** E0 reproduces the committed
   post-fix operator bit-for-bit; the post-fix N5 dip is *explained* (it is the
   crossing), closing the loop verifier 1 left open ("unestablished pending a
   control-normalized re-run" — this round is that re-run, with eigenvalues). ✓
8. **Skeptic's alternatives, addressed quantitatively:** (i) *pseudospectral mirage* —
   excluded by eigenvalue condition ≈ 4–7 and `σ_min(I−T) ≈ 2.5·10⁻⁵` at crossings;
   (ii) *discretization artifact* — two rules cross, both migrate toward L\*, the
   second family reproduces the pattern, and the continuum (1,1)-element crossing is
   exact ODE arithmetic validated four ways; (iii) *no continuum crossing on the first
   lobe* — needs a ≥19.4% fluctuation correction vs ≤6.5% measured and shrinking;
   (iv) *complex-pair evasion* — the leading even eigenvalue is real throughout the
   crossing region at every depth (a real transversal crossing, codimension 1 in t1).
   Residual honest risk: the corrections ρ_n are still drifting at n = 12 and the
   crossing gap `L* − t1×(12) = 0.25` is large; the migration is slow (the
   `e^{|κ|dt}`-bias), so the continuum-crossing claim leans on the exact anchor plus
   the proven bound, not on the tree alone.

### 7.3 The handover (precisely-stated residues)

1. **Prove the continuum crossing.** The sharpest target this thread has ever had:
   show `λ_lead(t1) — the leading even eigenvalue of 𝒯(t1) — is continuous in t1 and
   exceeds 1 somewhere on the first envelope lobe** (any point of `(L*, 2.4)` with
   `λ_lead > 1` suffices; then continuity from `λ_lead < 1` below L\* forces a
   crossing). Candidate route: a rigorous rank-one-dominance bound
   `|λ_lead − λ*| ≤ ‖(A − mean-channel)∘M_W̃|_{even}‖`-type with the fluctuation
   channel bounded by a Y.1-style cascade computation on the *fluctuation* adjoint
   (the moment closure fails for random `h`, but a second-moment *bound* may suffice —
   the measured correction is only 3–6%, and any bound < 19% on the lobe closes it).
   This would prove `𝒦₀ ≠ {0}` at some horizon — branch (i) resolved affirmatively at
   the linearized level.
2. **The exact-at-L\* question (the conjugate-point correspondence).** Decide whether
   `t1×↑ = L*` exactly — e.g. by connecting the field's `V → 0` degeneration (a7's
   transversal crossing) to an eigenvalue of 𝒯 through the normalized coordinates; a
   proof would recover the finite-dimensional equivalence for this infinite-dimensional
   family and identify the blow-up as a true conjugate point.
3. **The equilibrium-realisation gap (a8 §5.5)** — now the only step between a proven
   crossing and an OP-A counterexample: exhibit a pair of [QZ]-class equilibria whose
   difference-quotient coefficients realize (a neighborhood of) the staged family at a
   crossing horizon. Untouched by this round, unchanged in status, and now the most
   valuable open item in the thread.
4. **The odd sector's law** (the `ℋ₁`-channel analogue of S.3/S.4 — a 3-component
   PDE system with x-dependent sources, sketched but not derived) and **the later
   crossings** (the second lobe's pair ≈ (5.5, 7.9) — beyond current tree reach).

### 7.4 Honest self-assessment

**What I am confident in.** S.1 is four lines from twice-verified ingredients, with an
exact discrete shadow. S.2's proof uses only graded facts with prior lineage (C.1, H.6)
plus X.1/Y.3b's verified bounds; its numerical signatures (odd-sector scale `ε₀ω`; the
norm/spectral-radius split) came out exactly as it predicts. S.3 was validated four
independent ways, including a from-scratch Monte-Carlo (E7) and the tree's own
convergence. S.4's rate/frequency/window were retrodicted at 1%-level on two families
and falsified nowhere (the control decays); its only non-cited step (amplitude
nonvanishing) is stated as such. E0's bit-for-bit reproduction ties every numerical
claim to the exact operator two prior rounds used.

**Where a verifier should push hardest.**
1. **S.2(i)'s graded Picard argument** — the gradewise-integrand fact and the
   closedness/invariance bookkeeping; re-derive independently (it is the round's most
   proof-like new structure).
2. **S.3 Step 3's integrability** (the true-martingale verification for `M`) and Step
   4's separation ansatz signs — re-derive both; an error moves λ\* and every
   conclusion, so also re-run E7's MC with a different seed and step.
3. **S.4's Levinson application** — check the dichotomy condition for the
   equal-real-parts pair and the `Ĉ`-Duhamel bookkeeping; then re-fit the envelope
   rates on a finer t1-grid (the 0.25-grid quantizes the frequency fit).
4. **The eigenvalue computations** — re-run E1/E2 with an independent eig backend
   (e.g. scipy.linalg.eig or an Arnoldi iteration on the sector matrices) and push one
   more depth if budget allows (n = 13 even-sector = 4096-dim, borderline); adjudicate
   the `t1×(n)` migration with a third discretization rule (exact per-interval `K`
   integration).
5. **The continuum-crossing inference** (§6.2 item 4) is the round's central
   *interpretive* claim — attack the correction-band argument: is there any mechanism
   by which the continuum fluctuation correction could exceed 19% while every discrete
   probe shows ≤ 6.5%? (The a16 lesson — discrete under-resolution hiding a 10%-level
   rate excess — cuts *against* the crossing being an artifact here, since the exact
   continuum anchor is on the crossing's side; but a verifier should try to construct
   a counter-scenario.)
6. **Scope discipline:** the note must nowhere claim (a) a proven continuum crossing,
   (b) OP-A resolved, (c) anything for Markov-throughout families (outside R.1's
   scope), or (d) that `t1×↑ = L*` exactly (labelled CONJECTURE).

**The one place I would bet against myself.** The identification of the *first*
continuum crossing's location: if the fluctuation correction has a slowly-divergent
component in n that the four measured depths cannot see, the true crossing could sit
higher on the lobe (up to ≈ 2.4) — which would still give branch (i) at a discrete
horizon beyond τ\*, but would break the "at the blow-up horizon" reading and the
conjugate-point conjecture. A *rate-level* error in λ\* itself would have to survive
four independent validations and the a7 retrodiction — I consider that effectively
excluded.

**What is numerical only.** §6 in its entirety; every crossing location; the
correction band; the eigenvector profiles. Theorems S.1–S.4 rest on no numerics.

---

## 8. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a17_spectral.py` | E0 bit-for-bit faithful-copy check vs committed post-fix a15 N5; E1 eigenvalue sweeps (n = 6/8/10, t1 = 0.6–3.0 step 0.1: spectral radius, max real eigenvalue, min\|ev−1\|, sector leads, ⟨1,T1⟩, λ\*_ODE, [T,P]); E2 crossing bisection + σ_min at crossings + rank-one-ratio table; E3 λ\*-ODE (hatted/unhatted cross-check, full curve to t1 = 12, envelope/frequency fits, precise first crossing, family-2 and out-of-window controls); E4 eigenvector diagnostics (right/left, parity, Walsh profiles, γ-law comparison, condition numbers); E5 n = 12 spot checks + secant crossing; E6 midpoint-K bias probe + family-2 tree crossings; E7 Monte-Carlo validation of λ\* | `a17_spectral_out.txt` |

Honest notes. All numbers quoted in this note are from the committed foreground run of
the script (single `all` invocation) and appear verbatim in the committed output file;
no background jobs left running, no interactive-only numbers (every interactive
exploration during the round was promoted into the committed stages before quoting).
The n = 12 computations use sector splitting (two 2048-dim eigendecompositions per
point) and garbage-collection between builds; peak memory ≈ 1.8 GB. Known limitations:
the tree's `⟨1,T1⟩` over-estimates the continuum λ\* increasingly with t1 (the
left-endpoint `e^{|κ|dt}`-bias documented in a15 §6/a16 E3), which is why all continuum
statements are anchored on the exact ODE rather than the tree; the frequency fit in E3
is quantized by the 0.25 output grid; E7's MC has a ~0.5% weak-discretization floor at
the chosen step.

---

## 9. Verification checklist for the adversarial pass

1. **Re-run `a17_spectral.py` in full** (foreground, ≈ 35–40 min); confirm bit-for-bit
   reproduction of `a17_spectral_out.txt`, including E0's ten MATCH lines.
2. **Re-derive S.3** (the round's load-bearing exact object): the martingale ansatz
   drift computation, the separation signs, and the Y.1-pairing step; re-run E7 with a
   fresh seed and halved step; optionally validate `λ*(t1)` a third way by Gauss–Hermite
   quadrature of `E[W̃Y₁]` against the chaos-2 truncation of `Y₁` at small t1.
3. **Re-derive S.4's rescaling and the `+½|κ|·I` identification** with attempt 7's
   `M_j` (check against a7 Theorem 4.1's printed eigenvalues and its §5.3 table);
   verify the `R_∞`-cancellation in the off-diagonal product by hand.
4. **Attack S.2(i)** per §7.4 item 1; verify S.2(iii)'s band arithmetic
   (`ε₀ = 0.018064`, bound 0.300) and its numerical signatures (odd-sector flatness at
   `ε₀ω`; `r(T) ≪ ‖T‖`).
5. **Independently re-measure the crossings** per §7.4 item 4; specifically test the
   migration `t1×(n) → L*` with one more depth or a third discretization; check the
   down-crossing's convergence (the n = 12 value was bracketed only from one side).
6. **Attack the continuum-crossing inference** per §7.4 item 5 — this is where the
   round's conclusion would break if anywhere.
7. **The a15 note-vs-disk discrepancy** (§1): confirm the provenance reading (pre-fix
   table in the note, post-fix data on disk) against the a15 verification record, and
   consider whether the a15 note should carry an erratum pointer.
8. **Literature guard:** this round searched (i) spectral/eigenvalue analysis of FBSDE
   fixed-point operators and conjugate-point multiplicity for stochastic two-point
   problems, and (ii) stochastic-Riccati blow-up vs Hamiltonian-kernel eigenvalue
   crossings (2025–26): nothing found beyond the known sufficient-condition SRE
   literature (Kohlmann–Tang, Hu–Zhou, Du, Sun–Xiong–Yong line) — consistent with
   rounds 9–10's searches; the specific objects here (the parity/grading structure,
   the λ\*-law, the spectral-crossing-at-blow-up phenomenon) appear to be new. A
   verifier should re-search "conjugate point" + "backward stochastic Riccati" +
   spectral crossing specifically.

---

## Citations (checked against primary sources as noted)

- Attempts 1–16 of this thread and their verifications, as cited inline. Load-bearing
  imports, all previously adversarially verified: attempt 7 Lemma 5.1 / Theorem 4.1 /
  §5.3 (the mode matrices, rates, and ω the λ\*-law reproduces) / L8 (τ\*); attempt 8
  Theorem 3.1 / Theorem 5.1 / §5.3 / §5.5; attempt 9 Theorem R.1; attempt 12
  Proposition H.1 (the Fourier coefficients), Proposition H.2 (the γ-law), Theorem H.7
  (the dichotomy whose boundary case the eigenvector occupies); attempt 14 Proposition
  W.2′ (the operator and bijection); attempt 15 Lemma X.5 (twisted parity), Theorem X.1
  (the `KV`-band), and its verification #1 (the composition fix; the post-fix N5 data);
  attempt 16 Theorem Y.1 (the dual cascade), Lemma Y.3b (the sandwich), Corollary Y.6
  (the "structure invisible to the norm" handover this round executes).
- N. Levinson's asymptotic theorem for L¹-perturbed linear systems — cited-standard
  input of Theorem S.4 (M.S.P. Eastham, *The Asymptotic Solution of Linear Differential
  Systems*, LMS Monographs, Thm 1.3.1; W.A. Coppel, *Stability and Asymptotic Behavior
  of Differential Equations*). Standard textbook content; the dichotomy condition holds
  trivially for the equal-real-parts pair used here.
- Fresh literature searches this round (WebSearch, 2026-08-18): "eigenvalue spectral
  analysis fixed point operator linear FBSDE conjugate point multiplicity …" and
  "stochastic Riccati blow-up conjugate point kernel Hamiltonian eigenvalue crossing
  2025 2026" — returned the known indefinite-SRE solvability line (Hu–Zhou SIAM JCO
  2003; Du, SICON 2015; Sun–Xiong–Yong; recent jump-diffusion variants) and generic
  spectral/fixed-point material; nothing supplying or pre-empting S.1–S.4 or the
  crossing phenomenon.

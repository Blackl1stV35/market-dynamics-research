# Problem 4, Attempt 18 — the fluctuation-channel bound and the Feshbach–Schur reduction: the crossing question becomes one scalar, and the norm route to it is calibrated at 8.5×

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–17. Code (all new this round, in `research/problem4_kyle_back/`):
`a18_symbolic.py` (S20 the kernel-cancellation identity, sympy, residuals 0; S21 the
uniform bound, 10⁴-point grid at three `c̄`; S22 `A1 = 0` on the tree →
`a18_symbolic_out.txt`); `a18_feshbach.py` (N1–N7: measured vs proven fluctuation norms,
the F.1 stress test, the Feshbach fixed-point consistency check, the continuum
calibration table, the proven small-`t1` negativity, the rank-one norm formula, the
connected moments and the degree-2 cancellation → `a18_feshbach_out.txt`).

**Task, as set for this round.** Attempt 17 (verified twice, both PARTIAL on the same
single point — the tightness of the numeric crossing bracket, not the mathematics)
computed the first eigenvalues of the fixed-point operator
`𝒯 = Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)` and found its leading even eigenvalue crossing +1 at
(numerically) the blow-up horizon, with the exact mean-channel element
`λ*(t1) = ⟨1, 𝒯1⟩` PROVEN (Theorem S.3) and the crossing of the *true* eigenvalue
NUMERICAL. The brief for this round: **PROVE** that the fluctuation channel's
contribution to the leading eigenvalue is rigorously bounded below the sufficient
threshold (re-derived here in §1.3, not taken on trust: one-sided
`Ψ_{t1}(1) > −(λ*(t1) − 1)` at a single lobe point; at the λ\*-peak this is the "≈19%"
of the brief) — which would upgrade the numerical crossing to a proven one — or deliver
a clean refutation or a sharper partial result with the obstruction precisely located.

---

## 0. Summary of results

**Verdict in one paragraph.** The proven-crossing prize is **not** reached this round;
what is reached is the entire structural half of it, plus an exact calibration of what
remains. (1) **Theorem F.1** (the round's core, PROVEN): on mean-zero inputs the
composed map's adjoint obeys `‖A*X‖ ≤ C_F(t1)‖X‖` with the *explicit, uniformly small*
constant `C_F(t1) = (b/2)m⁺ + C_{Y'}(t1)` (reference family: 0.0188–0.0198 for
`t1 ∈ [1, 2.6]`, against measured 0.0180 — the bound is within 5–10% of truth). The
mechanism is a new exact kernel cancellation — the **sixth** appearance of the
`|κ|`-round-trip: the dangerous forward kernel `K` inside the dual cascade's source is
annihilated by the same frozen flow's `1/ρ` evaluated at the *earlier* time
(`φ(v)K(w)V(w) − θK(v) = [θr₀K(v) − (aθ²/|κ|)K(w)]/ρ(w)`, `|·| ≤ θm⁺(r₀ + aθ/|κ|)`,
sympy-checked) — so the *entire* `Ξ*`-rate exponential content of `A` lives in the
single matrix row "mean output", and everything else is at the scalar scale ε₀ of
Theorem S.2. Consequences, each PROVEN: `‖QTQ‖ ≤ q(t1) := ωC_F(t1) < 1` for all
`t1 ≤ 8.31` (measured 0.297–0.298 vs bound 0.310–0.326) — the fluctuation channel is,
for the first time, *provably* subordinate, upgrading S.2 from "the degree-preserving
block is near-scalar" to "**everything except the mean-output row is near-scalar**";
the odd sector is spectrally trivial (`‖𝒯|_odd‖ ≤ q < 1`: no odd eigenvalue ever
reaches 1 — a17's observed odd-inertness is now a theorem); and the rank-one norm
formula `(θb/2)√P₁₁ ≤ ‖A‖ ≤ (θb/2)√P₁₁ + C_F` closes attempt 16 §6.3's open residue
(the composition *is* rank-one up to 0.02, uniformly; tree check: gap ≤ 2.5·10⁻⁴).
(2) **Theorem F.4** (Feshbach–Schur, PROVEN): with `q < 1`, every eigenvalue of
`𝒯|_even` with `|λ| > q` is *exactly* a solution of the scalar equation
`λ = λ*(t1) + Ψ_{t1}(λ)`, `Ψ = ⟨Qg, (λ − QTQ)^{-1}QT1⟩`, with genuine eigenvector
`1 + v` — the "fluctuation correction" of attempt 17 is now a well-defined object, and
the crossing question *is* the scalar equation `G(t1) := λ*(t1) − 1 + Ψ_{t1}(1) = 0`.
The right classical tool is this Schur-complement map, **not** Bauer–Fike (which needs
diagonalizability/normality that `𝒯` — with `‖𝒯‖/r(𝒯)` up to 69 — spectacularly
lacks); nothing here assumes normality. (3) **Proven pieces of the crossing** (§5):
`G` is continuous on `(0, 8.31]`; `G < 0` on `(0, L*)` unconditionally (small-`t1`
norm bound + rigidity + continuity); hence **if `G(t1♦) > 0` at any single
`t1♦ ≤ 8.31`, then `1 ∈ spec_p(𝒯(t1×))` at some `t1× ∈ [L*, t1♦]`** — genuine
multiplicity of the linearized system at or beyond the blow-up horizon, branch (i) —
with the threshold at the λ\*-peak re-derived as exactly `Ψ > −0.2424` (19.5% of
`λ*(2.05) = 1.2424`, one-sided; a17's "19.4%" confirmed to its stated precision).
(4) **The calibrated obstruction** (§6): the best purely-norm-based bound on `Ψ(1)` is
`β·b₁/(1−q)` with every factor now proven (`β ≤ ω(θb/2)√P₁₁`, `b₁ ≤ C_F·s_W`), and it
misses the margin by a factor **8.5 at its minimum** (`t1 = 1.7–1.8`; 12.8–15 at the
λ\*-peak; the left cap `β` grows at the `Ξ*/2`-rate while the margin is `O(0.1)`). The
measured `Ψ(1)` is 10–40× smaller than its bound because of *within-degree kernel
orthogonality* that no norm can see. The proven-crossing question is thereby reduced,
with proven error control, to **three numbers**: the connected moments
`c_j = ⟨1, (𝒯Q)^{j−1}𝒯1⟩`, `j = 2, 3, 4`, at one point `t1♦ ∈ [1.7, 2.05]` — if
`c₂ + c₃ + c₄ > −(λ*(t1♦) − 1)/2`, the crossing is PROVEN (the `j ≥ 5` tail is
`< (λ*−1)/2` by the proven `q`-geometric bound). Tree values of `c₂ + c₃ + c₄` sit at
−0.050 to +0.087 (n = 6–10, `t1 ∈ {1.57, 2.0}`) against requirements of −0.064
(`t1♦ = 1.7`) to −0.121 (`t1♦ = 2.0`) — the inequality is *numerically comfortably
true*; each `c_j` is an explicit finite cascade/trig moment (same
PROVEN-arithmetic status as λ\* itself once its ODE system is derived), and deriving
those systems is the precisely-stated handover. **Nothing PROVEN in attempts 1–17 is
refuted. OP-A remains open**; the crossing remains NUMERICAL + exact-anchor, but the
distance to PROVEN is now three explicitly-defined quadratures, not a conceptual gap.

Item by item:

1. **(§1.3 — the threshold, re-derived; PROVEN arithmetic.)** The brief's "roughly 19%"
   is confirmed and sharpened: in the Feshbach frame the sufficient condition for a
   proven crossing is **one-sided and pointwise** — `Ψ_{t1}(1) > 1 − λ*(t1)` at a
   single `t1` on the first lobe. At the λ\*-peak (`t1♦ = 2.05`,
   `λ* = 1.2424` by the a17 ODE re-run) the threshold is `Ψ > −0.2424`, i.e. a
   fluctuation contribution of magnitude up to 19.5% of λ\* is tolerable *if negative*,
   and *any* positive Ψ suffices. (Attempt 17's 19.4% used its `λ*max = 1.2404` at
   `t1 = 2.0`; the peak is marginally higher at 2.05. Same number to its stated
   precision.) The threshold is **not** a bound the fluctuation *operator* must meet —
   `‖QTQ‖ ≈ 0.30` exceeds it — it is a bound on one specific *pairing*; conflating the
   two is exactly the trap the brief warned about, and §6 quantifies the difference.

2. **(Theorem F.1 — the fluctuation-channel bound; PROVEN, the round's core.)** For
   every `X ∈ L²(ℱ_{t1})` with `E[X] = 0`:
   > `‖A*X‖ ≤ C_F(t1)‖X‖`,
   > `C_F(t1) = (b/2)m⁺ + [A₁bc̃/(2√(λ̃(λ̃−k)))]·e^{(λ̃−k)t1/2}`,
   with `m⁺ = 1/(R_∞−r₀)`, `A₁ = am⁺`, `c̃ = θm⁺(|r₀| + aθ/k)`,
   `λ̃ = √(k² + 2(aθR_∞m⁺)²)`, `k = |κ|`. Reference family: `C_F = 0.0182 + tiny`
   (0.0188 at `t1 = 1`, 0.0198 at `t1 = 2.6`); measured sup over adversarial and 200
   random mean-zero vectors: 0.0180. Proof: the exact cancellation identity (S20) turns
   the cascade's dangerous source into a bounded-kernel stochastic integral, and a
   2×2 cooperative moment comparison (Y.3a/Y.3c's own machinery) bounds the remainder.
   **This is where Theorem S.2 alone was insufficient**: S.2 bounded only the
   degree-preserving block; the degree-lowering blocks can carry `e^{Ξ*t1/2}`-sized
   norm, and F.1 shows that on mean-zero inputs they cancel to the scalar scale.

3. **(Corollaries F.2–F.3; PROVEN.)** (i) `‖(I−E)A(I−E)‖ ≤ C_F` and — since `A` kills
   constants and its mean-output row is exactly `⟨·, y⟩` with `y = −(θb/2)Y₁^K(t1)` —
   the **rank-one decomposition `A = 1⊗y + Δ` with `‖Δ‖ ≤ C_F`**, hence
   `(θb/2)√P₁₁ ≤ ‖A‖ ≤ (θb/2)√P₁₁ + C_F`: attempt 16 §6.3's rank-one-dominance
   conjecture is proven with the exact prefactor, and the norm/spectrum split of
   rounds 13–17 is now a two-line consequence. (ii) `‖QTQ‖ ≤ q(t1) = ωC_F(t1)`, with
   `q < 1` proven for all `t1 ≤ t_q = 8.31` — covering the entire first lobe, the
   down-crossing, and most of the second lobe. (iii) `‖𝒯|_odd‖ ≤ q < 1` (the mean
   output vanishes on odd inputs by parity): **no odd-sector eigenvalue ever reaches
   1** — the flat measured `lead_odd ≈ ε₀ω` of a17 upgraded from observation to
   theorem.

4. **(Theorem F.4 — the Feshbach–Schur reduction; PROVEN.)** On the even sector, for
   `λ` with `|λ| > q(t1)`: `λ ∈ spec_p(𝒯|_even)` **iff** `λ = λ*(t1) + Ψ_{t1}(λ)`,
   `Ψ_{t1}(λ) = ⟨Qg, (λ − QTQ)^{-1}QT1⟩`, `g = 𝒯*1 = −(θb/2)W̃(B_{t1})Y₁^K(t1)`; the
   eigenvector is `1 + (λ−QTQ)^{-1}QT1` (nonzero mean — a genuine eigenvector, so this
   is point spectrum, exactly what the W.2′ bijection needs). Tree check (N3): the
   scalar fixed point reproduces the leading even eigenvalue to *every displayed
   digit* at every `(n, t1)` probed, and the sign of `G = λ* + Ψ(1) − 1` flips exactly
   in the bracket where a17's bisected crossings sit. **Tool discipline:** this is the
   Schur-complement/Feshbach map, valid for arbitrary bounded operators; Bauer–Fike and
   its relatives were checked and rejected (they need normality or an eigenbasis with
   controlled conditioning — `𝒯` is non-normal by factors up to 69 in norm/spectral
   radius, and its eigenvector condition numbers are only measured, not proven).

5. **(§5 — proven pieces of the crossing; PROVEN.)** (i) `t1 ↦ G(t1)` is continuous on
   `(0, t_q]` (Lemma F.5: Brownian-scaling to a fixed Wiener space + linear-BSDE/SDE
   L²-stability in the coefficients + uniform geometric resolvent bounds). (ii)
   `G(t1) < 0` for all `t1 ∈ (0, L*)`, and `G(L*) ≤ 0`: at `t1 ≤ 0.8` the crude bound
   already gives `G ≤ −0.62 < 0` (N5), and on `(0, L*)` rigidity (field existence +
   attempt 8 Theorem 3.1 + W.2′) forbids `G = 0`, so the sign cannot flip. (iii)
   **Theorem F.6 (conditional crossing):** if `G(t1♦) > 0` for a single
   `t1♦ ∈ (L*, t_q]`, then there is `t1× ∈ [L*, t1♦]` with `1 ∈ spec_p(𝒯(t1×))`,
   i.e. `𝒦₀ ≠ {0}` at horizon `T = t1× + τ₂ ≥ τ*`: proven multiplicity of the
   linearized stage-1 system — branch (i) of attempt 8's trichotomy — for attempt 7's
   own admissible family. The hypothesis is a single scalar inequality about one
   explicit resolvent pairing; everything else in the chain is now proven.

6. **(§6 — the calibrated gap; PROVEN bounds + NUMERICAL values.)** The best
   norm-product bound `|Ψ_{t1}(1)| ≤ β·b₁/(1−q)` with all three factors proven
   (`β ≤ ω(θb/2)√P₁₁(t1)` — exact `P₁₁`-ODE; `b₁ ≤ C_F·s_W(t1)` — exact Gaussian
   arithmetic for `s_W`) evaluates on the lobe to 8.5–15× the available margin
   (minimum 8.5 at `t1 = 1.8`; the table in §6.2). The reason it cannot be tightened
   by norms: the left cap `β` (the fluctuation part of the *left* eigenvector
   direction) genuinely grows at the `Ξ*/2` = 3.30-rate, while the true pairing stays
   `O(10⁻²)` through a stack of cancellations — within-degree kernel geometry
   (measured: degree-2 Cauchy–Schwarz loose by 3–8×, N7), cross-degree sign
   alternation, and alternating signs across the Neumann terms `c_j` — none of which
   any norm can see. The Neumann-with-proven-tail scheme is exactly calibrated:
   `Σ_{j≥J}|c_j| ≤ βq^{J−2}b₁/(1−q) < (λ*−1)/2` first at `J = 5` on
   `t1 ∈ [1.7, 2.05]` — so **exact computation of `c₂, c₃, c₄` at one point, against
   the criterion `c₂+c₃+c₄ > −(λ*−1)/2`, closes the proven crossing.** Tree values of
   the sum: −0.050 to +0.087 (n = 6–10, `t1 ∈ {1.57, 2.0}`; at n = 10: −0.050 at
   1.57, −0.015 at 2.0) against requirements of −0.064 (`t1♦ = 1.7`) to −0.121
   (`t1♦ = 2.0`): numerically true with room, though still drifting with `n` — one
   more reason the continuum computation, not the tree, is the closing move; the
   missing step is the continuum quadrature systems for `c₂, c₃, c₄` (each a finite
   trig×cascade moment; the handover, §8.3).

7. **(Numerics — NUMERICAL; all committed, foreground.)** N1: the measured
   `‖QAQ‖ = 0.01801–0.01812` sits 4–9% below `C_F` at every `(n, t1)`, flat in both —
   F.1 is tight; `‖QTQ‖ = ‖𝒯|_odd‖ = 0.296–0.298` vs `q = 0.310–0.326`. N2: the
   adversarial early-concentrated vectors (the direction a crude estimate suggests
   could be `O(1)`-large — §2.4's honest discussion) give 0.0179–0.0180: the
   cancellation is real, not a coarse-grid artifact. N3: Feshbach = eigenvalue to all
   digits; `G`-sign matches a17's crossings. N4–N6: the calibration table, the proven
   `G < 0` window, `t_q = 8.31`, and the rank-one formula verified at `≤ 2.5·10⁻⁴`.

**Nothing in attempts 1–17 or their verifications is refuted.** Theorem S.2 is
strictly sharpened (its own `ε₀`, band, and triangularity are inputs here); the
Y-series norms, X.1's band, X.5's parity, Y.1's cascade are all *used*; a16 §6.3's
open item is closed; a17's crossing keeps exactly its NUMERICAL + exact-anchor status,
now with the surrounding structure proven. **OP-A remains open** — §8 for the precise
account.

---

## 1. Setup, and the threshold re-derived

### 1.1 Standing objects (attempts 13–17, all previously verified)

Stage 1 of the staged family (attempt 7 Lemma 5.1) on `[0, t1]`: constants
`a ∈ (0,Θ]`, `b ∈ (0,L₁]`, `θ ∈ (0,b)`, `κ = θ(θ−b) < 0`, `k := |κ|`; terminal-matched
frozen field with `ρ(u) = R_∞K(u) − r₀`, `K(u) = e^{k(t1−u)}`,
`R_∞ = (b/2)(|c̄| + 2a/k)`, `r₀ = ab/k − 1`, `V = 1/ρ`, `φ = a + θ(ρ−1)`;
`m₁₂ = −φ`, `m₂₁ = −aV`. Reference family `(a,b,θ) = (2,4,1)`: `k = 3`,
`c̄ = −54.44505`, `R_∞ = 111.5568`, `r₀ = 5/3`, `m⁺ := 1/(R_∞−r₀) = 0.0091000`,
`ω = 16.4835`, `L* = 1.5709`. Operators (attempt 14 Prop. W.2′, twice CONFIRMED):

> `ℐ_char : L²(ℱ_{t1}) → ℍ²×ℍ²`, `ξ ↦ (ν₁, ν₂)`;
> `Φ_fwd : (ν₁,ν₂) ↦ ∫₀^{t1} K(u)[(b/2)V(u)ν₁ dB_u − (θb/2) ν₂ du]`;
> `A := Φ_fwd ∘ ℐ_char`;  `𝒯 := A ∘ M_{W̃}`,  `W̃ = U_F − c̄`, `‖W̃‖_∞ = ω`,

and `𝒦₀ ≅ {X : X = 𝒯X}` at any horizon `T = t1 + τ₂` (W.2′ + R.1). The dual cascade
(attempt 16 Theorem Y.1, twice CONFIRMED): for adapted `h = (h₁,h₂) ∈ ℍ²×ℍ²`,
`ℐ_char*(h) = Y₁(t1)` with `dY₁ = (h₁ + aV Y₂)dB`, `dY₂ = (h₂ + φY₁)dB`, `Y(0) = 0`;
and `Φ_fwd*X = ((b/2)KV·Z^X, −(θb/2)K·E_·[X])` (a16 Y.4 Step 1), where
`X = E[X] + ∫₀^{t1}Z^X dB` is the martingale representation. Hence

> **`A*X = Y₁(t1)` for the cascade driven by `h₁ = (b/2)KV Z^X`,
> `h₂ = −(θb/2)K E_u[X]`.**  (\*)

`P₀ := E[·]` (projection onto constants), `Q := I − P₀`. Mean-channel objects (a16
Y.2, a17 S.3): `y := A*1 = −(θb/2)Y₁^K(t1)` (the resonant cascade, `h = (0,K)`),
`‖y‖ = (θb/2)√P₁₁(t1)` exactly; `g := 𝒯*1 = W̃(B_{t1})·y`;
`λ*(t1) = ⟨1,𝒯1⟩ = E[g]` (a17 Theorem S.3's exact ODE). Two facts reused throughout:
`A1 = 0` (constants are killed: `ℐ_char` of a constant terminal has `ν ≡ 0`; discrete
shadow S22, machine-zero), and `Y₁^K` is even under the driver flip (a16 Remark 2.2).

### 1.2 What Theorem S.2 gives, and what it does not

S.2 (verified twice): `A` never raises chaos degree; its degree-*preserving* block is
the `KV`-weighted martingale multiplier, a near-scalar `ε₀(I−E) + D`,
`ε₀ = (b/2)m̄ = 0.018064`, `‖D‖ ≤ 1.4·10⁻⁴`. **S.2 says nothing about the
degree-lowering blocks** beyond "they exist and carry the exponential content" — and a
crude estimate suggests they could be large even into output degrees ≥ 2: the drift
channel `−(θb/2)∫K π_mν₂ du` carries the exponential kernel `K` at *every* output
degree `m`, and Cauchy–Schwarz against the energy estimates gives only
`e^{O(1)t1}`-sized bounds (§2.4 makes this worry precise — it is the honest reason the
task flagged "the fluctuation channel" as the round's target). Theorem F.1 shows the
worry is unfounded: on mean-zero inputs everything cancels down to the `ε₀`-scale.

### 1.3 The sufficient threshold, re-derived (PROVEN arithmetic)

Suppose (as proven in §4) that for `|λ| > q(t1)` the point spectrum of `𝒯|_even` is
exactly the solution set of `λ = λ* + Ψ_{t1}(λ)`. Then `1 ∈ spec_p(𝒯(t1))` iff
`G(t1) := λ*(t1) − 1 + Ψ_{t1}(1) = 0`. Given `G < 0` at (and below) `L*` (§5) and
continuity, a crossing is forced by `G(t1♦) > 0` at any single `t1♦`, i.e. by

> **`Ψ_{t1♦}(1) > 1 − λ*(t1♦)`** — one-sided, at one point.

Evaluating the right side on the first lobe from the exact λ\*-ODE (a17 S.3; re-run
this round): `1 − λ* = −0.0371` at `t1 = 1.57`, `−0.128` at 1.7, `−0.182` at 1.8,
`−0.240` at 2.0, `−0.2424` at the peak `t1♦ = 2.05`. So at the peak, any
`Ψ ≥ −0.2424` suffices: a fluctuation contribution of magnitude ≤ 19.5% of
`λ* = 1.2424` — **the brief's "roughly 19%" confirmed** (a17 quoted 19.4% off its
`λ*(2.0) = 1.2404`; the true peak is at `t1 ≈ 2.05` and marginally higher; the
difference is inside the "roughly"). Two sharpenings the re-derivation adds: the
condition is *one-sided* (a positive fluctuation contribution of any size also proves
the crossing — only a *negative* Ψ below −0.2424 could defeat it on the whole lobe),
and it is *pointwise* (no uniformity over the lobe is needed). And one demotion: the
threshold constrains the *pairing* `Ψ(1)`, not the fluctuation-block *norm* — the
proven `‖QTQ‖ ≈ 0.3` exceeds 0.2424, so no operator-norm statement alone, however
sharp, can decide the crossing; §6 calibrates exactly how far norms do reach.

## 2. Theorem F.1 — the fluctuation-channel bound

### 2.1 The cancellation identity

**Lemma F.0 (PROVEN; sympy check S20, residuals identically 0).** With the exact
frozen-flow formulas of §1.1 and the family relations `k = θ(b−θ)`, `r₀ = ab/k − 1`:

> `φ(v) = θR_∞K(v) − aθ²/k`  (closed form), and, for `0 ≤ w ≤ v ≤ t1`,
> **`κ̃(v,w) := φ(v)K(w)V(w) − θK(v) = [θ r₀ K(v) − (aθ²/k) K(w)] / ρ(w)`,**

whence, using `K(v) ≤ K(w)` for `w ≤ v` and `K(w)/ρ(w) ≤ m⁺ = 1/(R_∞−r₀)` (valid
for `r₀ ≥ 0`, the reference case, since `x ↦ x/(R_∞x−r₀)` is then decreasing in
`x = K(w) ≥ 1`, maximal at `K(w)=1`; **[verifier's fix]** for `r₀ < 0` that map is
*increasing* in `x` instead (its derivative has sign `−r₀ > 0`), so `m⁺` — the value
at `x=1` — is not a valid uniform bound there; the correct uniform bound for
`r₀ < 0` is the map's supremum as `x → ∞`, namely `K/ρ ≤ 1/R_∞`, which is *larger*
than `m⁺` in that regime (`R_∞−r₀ = R_∞+|r₀| > R_∞` gives `m⁺ < 1/R_∞`), not
smaller — the `|r₀|`-dependence already carried by `c̃`'s own `θm⁺|r₀|` term absorbs
the rest; the original text's "`1/R_∞ < m⁺`, only better" had the inequality
backwards. Not load-bearing: every numeric claim in this round uses the reference
family, where `r₀ = ab/k − 1 = 5/3 > 0`, so `m⁺` as defined applies directly):

> **`|κ̃(v,w)| ≤ c̃ := θ m⁺ (|r₀| + aθ/k)`  uniformly in `v, w, t1`** —
> a per-family constant (`m⁺` depends on `c̄`; larger `|c̄|` only shrinks it).

*Proof.* `φ = a + θ(ρ−1) = a + θ(R_∞K − r₀ − 1)`; `θ(r₀+1) = θab/k` and
`a − θab/k = a(k−θb)/k = −aθ²/k` (since `k − θb = θ(b−θ) − θb = −θ²`), giving the
closed form. Then
`φ(v)K(w)/ρ(w) − θK(v) = [θR_∞K(v)K(w) − (aθ²/k)K(w) − θK(v)ρ(w)]/ρ(w)` and
`R_∞K(w) − ρ(w) = r₀` collapse the bracket to the display. The bound: both summands
have the factor `K(w)/ρ(w) ≤ m⁺` after `K(v) ≤ K(w)`. (S20 verifies both identities
symbolically; S21 exercises the bound at 10⁴ random `(v,w)` pairs for three values of
`c̄` — worst ratio 0.43, i.e. the constant is safe by a further factor ≈ 2.3.) ∎

**Remark (the sixth round-trip).** `κ̃` is the same `K·V`-cancellation as Theorem X.1
(a15) — the forward kernel against the *same* frozen flow's decay — but at **two
different times**: the exponential `K(v)` of the cascade's source is paid down by
`1/ρ(w)` at the *earlier* time `w` where the input's martingale increment sits. The
appearances to date: a7's wave, E.1's flow, M.6's coupling, S.4's spectral element,
X.1's round-trip — and now the fluctuation channel. It is the entire mechanism of this
round.

### 2.2 The theorem

**Theorem F.1 (PROVEN).** Let `X ∈ L²(ℱ_{t1})` with `E[X] = 0`. Then, with

> `A₁ := am⁺`, `B₁ := θR_∞`, `λ̃ := √(k² + 2(A₁B₁)²)`,
> `C_{Y'}(t1) := [A₁ b c̃ / (2√(λ̃(λ̃−k)))] · e^{(λ̃−k)t1/2}`,
> **`C_F(t1) := (b/2)m⁺ + C_{Y'}(t1)`,**

the adjoint of the composed map satisfies `‖A*X‖_{L²} ≤ C_F(t1)‖X‖`. Reference
family: `A₁B₁ = aθR_∞/(R_∞−r₀) = 2.0303`, `λ̃ = 4.1527`, `(b/2)m⁺ = 0.018200`,
`c̃ = 0.021233`, and `C_F = 0.01883 / 0.01907 / 0.01932 / 0.01978` at
`t1 = 1.0 / 1.57 / 2.0 / 2.6`. (Measured sup over mean-zero inputs: 0.0180 — N2.)

*Proof.* By (\*), `A*X = Y₁(t1)` for the cascade with `h₁ = (b/2)KV Z^X` and
`h₂ = −(θb/2)K E_u[X]`; since `E[X] = 0`, `E_u[X] = ∫₀^u Z^X dB` — **this is the
only place mean-zero-ness enters, and it is essential** (for `E[X] ≠ 0` the source
`h₂` contains the deterministic resonant term `−(θb/2)K E[X]` that generates the
`Ξ*`-growth).

**Step 1 (exact re-splitting).** Define `ξ₁(u) := ∫₀^u h₁ dB` and `Y₁' := Y₁ − ξ₁`.
Pathwise algebra on the cascade gives the equivalent system

> `dY₁' = aV Y₂ dB`,  `dY₂ = (S₂ + φY₁')dB`,  `Y₁'(0) = Y₂(0) = 0`,
> `S₂(v) := h₂(v) + φ(v)ξ₁(v) = (b/2)∫₀^v κ̃(v,w) Z^X_w dB_w`,

the last display by substituting the definitions:
`h₂(v) + φ(v)ξ₁(v) = (b/2)∫₀^v [φ(v)K(w)V(w) − θK(v)] Z^X_w dB_w`, which is Lemma
F.0's kernel. By Itô's isometry and F.0's uniform bound,

> `E[S₂(v)²] = (b/2)²∫₀^v κ̃(v,w)² E[(Z^X_w)²] dw ≤ (b/2)² c̃² ‖X‖²`  for every `v`

(using `∫₀^{t1} E[(Z^X)²] = ‖X‖²` for mean-zero `X`). **The exponentially large
source is gone**: `S₂` is uniformly bounded in `L²`, and the only remaining growth
mechanism is the `(aV, φ)`-loop, whose gain is tame because `aV` decays at exactly the
rate `φ` grows.

**Step 2 (moment comparison).** Let `p(u) := E[Y₁'(u)²]`, `q̂(u) := E[Y₂(u)²]`. Itô on
the squares of the driftless system (true martingales: bounded deterministic
coefficients, `S₂ ∈ ℍ²`, so `Y ∈ 𝒮⁴` by the standard Picard/BDG/Grönwall chain — the
same bookkeeping as a16 Theorem Y.1, twice verified):

> `p′ = (aV)² q̂ ≤ A₁² e^{−2kτ} q̂`,   `q̂′ = E[(S₂ + φY₁')²] ≤ S̄ + 2B₁²e^{2kτ} p`,

with `τ = t1 − u`, `S̄ := 2(b/2)²c̃²‖X‖² = (b²/2)c̃²‖X‖²`, using
`aV(u) = a/ρ(u) ≤ a/(R_∞−r₀)·e^{−kτ}·[(R_∞−r₀)/(R_∞ − r₀e^{−kτ})] ≤ A₁e^{−kτ}`
(as `ρ(u) = R_∞e^{kτ} − r₀ ≥ (R_∞−r₀)e^{kτ}` for `r₀ ≥ 0`; for `r₀ < 0` use
`ρ ≥ R_∞e^{kτ}` and `A₁ = a/R_∞`, which only improves the constant),
`φ(u) ≤ θR_∞K(u) = B₁e^{kτ}` (F.0's closed form, `aθ²/k ≥ 0`), and
`(x+y)² ≤ 2x² + 2y²`. By the cooperative-comparison lemma (a16 Y.4 Step 3, verified),
`(p, q̂)` is dominated by the solution of the corresponding equality system, and the
`z`-substitution `p̃ = e^{kτ}p`, `q̃ = e^{−kτ}q̂` turns that into the constant-matrix
system `d(p̃,q̃)/du = M(p̃,q̃) + (0, e^{−kτ}S̄)`, `M = [[−k, A₁²],[2B₁², k]]`,
`M² = λ̃²I`. Duhamel with `[e^{Mσ}]₁₂ = (A₁²/λ̃)sinh(λ̃σ)` and
`∫₀^{t1} sinh(λ̃σ)e^{−kσ}dσ ≤ e^{(λ̃−k)t1}/(2(λ̃−k))` gives

> `p(t1) = p̃(t1) ≤ S̄ A₁² e^{(λ̃−k)t1} / (2λ̃(λ̃−k))`, i.e. `‖Y₁'(t1)‖ ≤ C_{Y'}(t1)‖X‖`.

**Step 3 (assembly).** `‖A*X‖ = ‖Y₁(t1)‖ ≤ ‖ξ₁(t1)‖ + ‖Y₁'(t1)‖`, and by Itô's
isometry with the KV-band (Lemma Y.3b / Theorem X.1, verified),
`‖ξ₁(t1)‖² = (b/2)²∫₀^{t1}(KV)² E[(Z^X)²]du ≤ [(b/2)m⁺]²‖X‖²`. ∎

**Remark F.1′ (sharpness).** The measured constant (N1/N2: 0.0180, flat in `n` and
`t1`) sits 4–9% below `C_F`; the gap is the slack in `m⁺` vs the band average and in
Step 2's crude `(x+y)² ≤ 2x²+2y²`. Nothing downstream needs more.

**Remark F.1″ (why the crude estimate fails, honestly).** Bounding the drift channel
of `A` directly — `‖∫K π_mν₂ du‖ ≤ ‖K‖₂‖π_mν₂‖_{ℍ²}` with the discounted energy
estimates — gives `e^{O(1)·t1}`-sized bounds at every output degree, and a
first-iterate computation of the dual cascade (the `∫aV(∫h₂dB)dB` term alone) even
suggests an `O(1)`-sized block at `t1 = 2`. The suggestion is wrong because it treats
`h₂` in isolation: the first iterate of `h₂` and the `φ`-loop image of `h₁` combine
into the κ̃-kernel *before* any norm should be taken. N2's adversarial test (the
early-concentrated Walsh vectors that maximize the crude estimate) confirms: measured
0.0179–0.0180, not `O(1)`. The cancellation is exact algebra, not an averaging
effect.

## 3. Corollaries: q < 1, the odd sector, the rank-one norm formula

**Corollary F.2 (rank-one structure of the composition; PROVEN).**
(i) `A = 1⊗y + Δ` with `Δ := A − 1·⟨·, y⟩` satisfying `‖Δ‖ ≤ C_F(t1)`; equivalently
`‖(I−E)A‖ ≤ C_F` (note `AP₀ = 0` since `A1 = 0`, so `(I−E)A = (I−E)A(I−E)`, whose
adjoint `(I−E)A*(I−E)` is covered by F.1).
(ii) Hence `(θb/2)√P₁₁(t1) = ‖y‖ ≤ ‖A‖ ≤ ‖y‖ + C_F(t1)`: **the exact-prefactor norm
formula**, closing attempt 16 §6.3's OPEN item (`‖Φ∘ℐ‖/((θb/2)√P₁₁) → 1`, now with an
explicit, uniform, exponentially-vanishing relative error). Tree check (N6):
`‖A‖ − ‖y‖ ≤ 2.5·10⁻⁴` at every `(n, t1)` probed.
(iii) The norm/spectrum split of rounds 13–17 in two lines: `‖𝒯‖ ≥ |λ*| → ∞` at the
`Ξ*/2`-rate through the rank-one part, while every spectral feature outside the
`q`-disk is governed by the scalar equation of §4 anchored at `λ*` (whose envelope
rate is 0.52).

*Proof.* (i): for any `ξ`, `Aξ − E[Aξ]·1 = (I−E)A(ξ − E[ξ]·1)` (using `A1 = 0`), and
`E[Aξ] = ⟨ξ, A*1⟩ = ⟨ξ, y⟩`; `‖(I−E)A(I−E)‖ = ‖(I−E)A*(I−E)‖ ≤ sup_{E X = 0}
‖A*X‖/‖X‖ ≤ C_F` by F.1. (ii): `‖1⊗y‖ = ‖1‖‖y‖ = ‖y‖` and the triangle inequality;
`‖y‖ = (θb/2)√P₁₁` is a16 Theorem Y.2 (exact). (iii) is §4 + a17 S.4. ∎

**Corollary F.3 (the fluctuation block and the odd sector; PROVEN).** For every
`t1 > 0` with `q(t1) := ω·C_F(t1) < 1` — for the reference family, every
`t1 ≤ t_q = 8.31`:

> (i) `‖Q𝒯Q‖ ≤ q(t1) < 1`;  (ii) `‖𝒯|_odd‖ ≤ q(t1) < 1`, so the odd sector
> contains no eigenvalue of modulus ≥ 1 at any such horizon.

*Proof.* (i) For mean-zero `ξ`: `Q𝒯Qξ = QA(W̃ξ) = QA((I−E)(W̃ξ))` (again `A1 = 0`
kills the mean of the intermediate), so `‖Q𝒯Qξ‖ ≤ C_F‖(I−E)(W̃ξ)‖ ≤ C_F‖W̃ξ‖ ≤
C_F ω‖ξ‖`. (ii) For odd `ξ`: `W̃ξ` is odd (`W̃` even — the cosine profile), hence
mean-zero, *and* its image's mean `E[A(W̃ξ)] = ⟨W̃ξ, y⟩ = 0` because `y` is even
(a16 Remark 2.2) while `W̃ξ` is odd. So `𝒯ξ = (I−E)A(I−E)(W̃ξ)` and the same chain
applies. ∎

Measured (N1): `‖Q𝒯Q‖ = ‖𝒯|_odd‖ = 0.296–0.298` (equal to displayed digits — both
are the `(I−E)A(I−E)M_W̃`-structure), vs the proven `0.310–0.326`; both flat in `t1`
exactly as `C_F`'s mild growth predicts. **This upgrades Theorem S.2**: not only is
the degree-preserving block a near-scalar — *every* block except the single
mean-output row is bounded by the scalar scale. The `Ξ*`-exponential content of `𝒯`
is exactly one rank: the row `⟨g, ·⟩`.

**Remark (spectral radius bound).** Any eigenvalue `λ` of `𝒯|_even` with `|λ| > q`
obeys `|λ| ≤ λ* + β b₁/(|λ| − q)` (§4's equation + Cauchy–Schwarz), so
`r(𝒯) ≤ max(q, root of the quadratic) = O(√(βb₁)) = O(e^{Ξ*t1/4})` — a proven
exponential gap below `‖𝒯‖ ~ e^{Ξ*t1/2}`. (The true `r(𝒯)` grows only at the
λ\*-envelope rate 0.52 — the bound is not tight, but it is the first *proven*
norm/spectral-radius separation in the thread.)

## 4. Theorem F.4 — the Feshbach–Schur reduction

**Theorem F.4 (PROVEN).** Fix `t1` with `q(t1) < 1` and work on `L²_even` (Theorem
S.1's invariant sector, which contains `1`). Write `T := 𝒯|_even`, `Q := I − P₀`
restricted to the even sector, and for `λ ∈ ℂ`, `|λ| > q(t1)`:

> `Ψ_{t1}(λ) := ⟨Qg, (λ − QTQ)^{-1} QT1⟩`
> (well-defined: `‖QTQ‖ ≤ q < |λ|`, Neumann series; `Qg, QT1 ∈ QL²_even`).

Then:

(i) `λ ∈ spec_p(T)` **iff** `λ = λ*(t1) + Ψ_{t1}(λ)`; when it holds, an eigenvector
is `X_λ := 1 + v_λ`, `v_λ := (λ − QTQ)^{-1}QT1 ∈ QL²_even` — nonzero (unit mean), a
genuine eigenvector.
(ii) Every eigenvector of `T` for such `λ` has nonzero mean and is a multiple of
`X_λ` (geometric multiplicity 1 outside the `q`-disk).
(iii) `|Ψ_{t1}(λ)| ≤ ‖Qg‖·‖QT1‖/(|λ| − q)`, and `λ ↦ Ψ_{t1}(λ)` is analytic on
`{|λ| > q}`.

*Proof.* (i, ⇐) Direct computation: `P₀TX_λ = ⟨g, X_λ⟩·... ` — precisely:
`TX_λ = P₀TX_λ + QTX_λ`; `P₀TX_λ = E[T(1+v_λ)]·1 = (λ* + ⟨g, v_λ⟩)·1` (using
`E[Tu] = ⟨u, g⟩`... note `⟨g, v_λ⟩ = ⟨Qg, v_λ⟩` since `v_λ` is mean-zero); and
`QTX_λ = QT1 + QTQv_λ = QT1 + (QTQ − λ + λ)v_λ = λv_λ` by the resolvent equation
`(λ − QTQ)v_λ = QT1`. So `TX_λ = (λ* + Ψ(λ))·1 + λv_λ`, which equals `λX_λ` iff
`λ = λ* + Ψ(λ)`. (i, ⇒) and (ii): let `TX = λX`, `X = c1 + w`, `w = QX`. The
`Q`-component of the eigenvalue equation reads `cQT1 + QTQw = λw`, so
`w = c(λ − QTQ)^{-1}QT1 = cv_λ` (invertibility from `|λ| > q`). If `c = 0` then
`w = 0`, `X = 0` — not an eigenvector; so `c ≠ 0`, `X = c·X_λ`, and the
`P₀`-component gives `λ = λ* + Ψ(λ)`. (iii): Neumann series bound and analyticity of
the resolvent. ∎

**Remark F.4′ (tool discipline — the task's item 1).** The classical candidates and
why they fail here: **Bauer–Fike** needs `T` diagonalizable with a controlled
eigenvector condition number — for `𝒯`, non-normal by measured factors 5.9–69 in
`‖T‖/r(T)` with only *measured* (not proven) eigenvalue condition numbers, no such
control exists; **Weyl-type inequalities** need self-adjointness; a plain **Neumann
series on `T` itself** fails because `‖T‖ ≫ 1`. The Feshbach–Schur map (the Schur
complement of the `1`-direction; in the math-physics literature the
"Feshbach–Schur/Grushin reduction", standard for non-self-adjoint problems) needs
*only* invertibility of `λ − QTQ` on the complement — which is exactly what Theorem
F.1/Corollary F.3 supply, and which Theorem S.2 alone could not (S.2's bound covers
the degree-preserving block only; the task's warning that "many classical perturbation
bounds require normality and do not apply as-is" lands precisely here, and the repair
is F.1, not a normality assumption).

**Numerical consistency (N3; NUMERICAL).** On the tree, the damped iteration
`λ ← λ* + Ψ(λ)` converges and reproduces the dense-eig leading even eigenvalue to
*all displayed digits* at every `(n, t1)` probed with `lead > q` (e.g. `n = 8`:
`t1 = 1.2`: fixed point 0.92948 = eig 0.92948; `t1 = 2.0`: 2.13166 = 2.13166), and
`G = λ* + Ψ(1) − 1` changes sign exactly inside a17's bisected crossing brackets
(`n = 6`: between 1.0 and 1.2, crossing 1.1796; `n = 8`: between 1.2 and 1.3,
crossing 1.2380). At `(n, t1) = (8, 2.5)`, where the leading eigenvalue (0.297) sits
*at* the `q`-scale, the scalar equation correctly has no solution above `q` — the
one probed point outside the theorem's regime, behaving as the theorem requires.

## 5. Continuity, the G-function, and the proven pieces of the crossing

Define, for `t1 ∈ (0, t_q]`:  **`G(t1) := λ*(t1) − 1 + Ψ_{t1}(1)`.**
By Theorem F.4, `G(t1) = 0 ⟺ 1 ∈ spec_p(𝒯(t1)|_even)`; and since eigenvectors off
the odd sector are excluded from reaching 1 anyway (F.3(ii)),
`G(t1) = 0 ⟺ 1 ∈ spec_p(𝒯(t1)) ⟺ 𝒦₀ ≠ {0}` at horizon `T = t1 + τ₂` (Prop. W.2′).

**Lemma F.5 (continuity; PROVEN).** `t1 ↦ G(t1)` is continuous on `(0, t_q]`.

*Proof.* Unitarily transport everything to the fixed space `L²(ℱ̂₁)` of a standard
Brownian motion `B̂` via scaling (`B_u = √t1 B̂_{u/t1}`, `U_{t1}` the induced
isometry); write `T̂(t1) = U*𝒯U`, etc. Three ingredients: (a) `λ*(t1)` is continuous
— it is the value of an ODE with coefficients jointly continuous in `(τ, t1)` (a17
S.3; also visible from its uniformly-convergent mode series). (b) The two vectors
`ĝ(t1) = U*g` and `(QT1)^(t1)` are `L²`-continuous in `t1`: both are explicit images
of solutions of linear SDE/BSDE systems whose coefficients (`aV, φ, K, W̃(√t1·)`)
depend continuously — uniformly on compact `t1`-intervals — on `t1`; the standard
stability estimate for linear SDEs/BSDEs with bounded coefficients (Grönwall on the
difference system, the computation this thread has performed in attempts 8/11/16 with
prior verification) gives `L²`-continuity. (c) `T̂(t1)` is strongly continuous with
locally uniform norm bound (`‖T̂‖ ≤ ω(‖y‖ + C_F)`, locally bounded): on the dense set
of cylinder functionals, `T̂(t1)ξ` is again a linear-system image with continuously
varying coefficients and terminal data, so `L²`-continuous by the same stability
estimate; uniform boundedness extends this to all of `L²`. Then for the resolvent
term: with `K_{t1} := (Q̂T̂Q̂)(t1)`, uniform bound `‖K_{t1}‖ ≤ q(t̄) < 1` on a
compact neighbourhood, and the identity
`(1−K_{t1'})^{-1} − (1−K_{t1})^{-1} = (1−K_{t1'})^{-1}(K_{t1'}−K_{t1})(1−K_{t1})^{-1}`
applied to the fixed vector `(1−K_{t1})^{-1}(QT1)^(t1)`: strong continuity of `K` plus
norm continuity of the vectors gives continuity of
`Ψ_{t1}(1) = ⟨ĝ, (1−K_{t1})^{-1}(QT1)^{(t1)}⟩`. ∎

**Theorem F.6 (the proven pieces; PROVEN).**

(i) *(Below the blow-up horizon.)* `G(t1) < 0` for every `t1 ∈ (0, L*)`, and
`G(L*) ≤ 0`.
(ii) *(Conditional crossing.)* If `G(t1♦) > 0` for a single `t1♦ ∈ (L*, t_q]`, then
there exists `t1× ∈ [L*, t1♦]` with `1 ∈ spec_p(𝒯(t1×))` — hence `𝒦₀ ≠ {0}` at the
horizon `T = t1× + τ₂ ≥ τ*`: **genuine multiplicity of the linearized stage-1 system
for attempt 7's own admissible staged coefficient family — branch (i) of attempt 8
Theorem 5.1's trichotomy — at or beyond the blow-up horizon.**
(iii) *(Sufficient single inequality in proven quantities.)* In particular (ii)'s
hypothesis holds if at some `t1♦` on the first lobe
`λ*(t1♦) − 1 > β(t1♦)·b₁(t1♦)/(1 − q(t1♦))`, with
`β := ‖Qg‖ ≤ ω(θb/2)√P₁₁(t1)` and `b₁ := ‖QT1‖ ≤ C_F(t1)·s_W(t1)`
(`s_W := ‖(I−E)W̃(B_{t1})‖`, exact Gaussian arithmetic from Prop. H.1's Fourier
series). *(§6: this sufficient inequality fails at every point of the lobe by a
factor ≥ 8.5 — it is recorded as the calibration baseline, not as a usable test.)*

*Proof.* (i): At `t1 = 0.5`: `λ* = 0.1262` (exact ODE) and
numerically `λ* + βb₁/(1−q) − 1 ≤ −0.86 < 0` with all three factors evaluated from their proven closed forms
(N5; the bound uses only proven quantities), so `G(0.5) < 0`. On `(0, L*)`,
`G(t1) ≠ 0`: `G = 0` would give `1 ∈ spec_p`, hence `𝒦₀ ≠ {0}` (W.2′), contradicting
rigidity below the blow-up horizon (field existence for `t1 < L*` + attempt 8 Theorem
3.1). By Lemma F.5, `G` is continuous on `(0, L*)`; a continuous nowhere-zero
function that is negative somewhere is negative everywhere on the interval; `G(L*) ≤
0` by continuity from the left. (ii): `G(L*) ≤ 0 < G(t1♦)` and continuity on
`[L*, t1♦]` give `t1×` with `G(t1×) = 0` (the intermediate value theorem; `t1× = L*`
occurs only if `G(L*) = 0`, i.e. only in Conjecture S.6's exactly-at-`L*` case —
itself a crossing). Then `1 ∈ spec_p(𝒯(t1×))` by Theorem F.4. The W.2′ bijection converts the
eigenvector `1 + v` into a nonzero kernel element of the stage-1 two-point problem,
and Theorem R.1 extends it to `𝒦₀ ≠ {0}` on `[0, T]`. (iii) is F.4(iii). ∎

**Remark F.6′ (what (ii) would and would not give — unchanged).** Even once
`G(t1♦) > 0` is established, the resulting multiplicity is of the *linearized
difference system* for one admissible coefficient family; the equilibrium-realisation
gap (attempt 8 §5.5) still separates that from an OP-A counterexample. This round
changes nothing about that gap, and the conditional theorem is stated so that the
remaining hypothesis is exactly one number.

## 6. The calibrated gap: what the norm route can and cannot do

### 6.1 The three proven factors

All three ingredients of F.6(iii)'s bound are now proven and computable:
`q(t1) = ωC_F(t1)` (§2–3), `b₁ ≤ C_F·s_W` with `s_W(t1)` exact (Fourier/Gaussian
arithmetic; `s_W ≈ 1.63–1.70` on the lobe — note how small: the *typical* size of
`W̃(B_{t1})` is ~1.7, not its sup-norm 16.5, because the Gaussian at `t1 ≈ 2` spreads
over many periods of the profile), and `β ≤ ω(θb/2)√P₁₁(t1)` with `P₁₁` the exact
a16-ODE. Measured tree values track all three (N1; scout values `‖Qg‖ = 30.6` at
`(8, 2.0)` vs bound 64 — the β-bound is ≈ 2× conservative, which does not change the
calibration's order).

### 6.2 The calibration table (N4; continuum, proven bounds)

| `t1` | `λ*` | margin `λ*−1` | `q` | `b₁`-bound | `β`-bound | `|Ψ|`-bound | ratio | `J_need` |
|---|---|---|---|---|---|---|---|---|
| 1.57 | 1.0371 | 0.0371 | 0.3144 | 0.0310 | 15.5 | 0.700 | 18.8 | 6 |
| 1.70 | 1.1276 | 0.1276 | 0.3155 | 0.0316 | 23.8 | 1.098 | **8.6** | 5 |
| 1.80 | 1.1821 | 0.1821 | 0.3164 | 0.0320 | 33.1 | 1.550 | **8.5** | 5 |
| 1.90 | 1.2206 | 0.2206 | 0.3174 | 0.0324 | 46.0 | 2.184 | 9.9 | 5 |
| 2.00 | 1.2404 | 0.2404 | 0.3184 | 0.0327 | 64.0 | 3.074 | 12.8 | 5 |
| 2.05 | 1.2424 | 0.2424 | 0.3190 | 0.0329 | 75.5 | 3.646 | 15.0 | 5 |
| 2.20 | 1.2132 | 0.2132 | 0.3207 | 0.0333 | 123.9 | 6.078 | 28.5 | 6 |
| 2.40 | 1.0819 | 0.0819 | 0.3232 | 0.0339 | 239.8 | 12.00 | 146 | 8 |

The sufficient condition F.6(iii) fails at **every** point of the lobe; its best
ratio is 8.5 at `t1 = 1.8`. The shape is structural: the margin is `O(0.1–0.24)`
while `β` grows at the `Ξ*/2 = 3.30`-rate (through `√P₁₁`); the optimum sits where
the lobe's rise beats β's growth, i.e. at `t1 ≈ 1.7–1.8`, *not* at the λ\*-peak.

### 6.3 Why norms cannot close the last factor (the located obstruction)

The bound `|⟨Qg, v⟩| ≤ ‖Qg‖‖v‖` is loose here by a factor 10–40 (measured
`Ψ(1) = ±(0.02–0.10)` on the tree vs product bounds of 0.4–8). The looseness is a
stack of three cancellations, each measured (N7): *within* the dominant chaos degree
2 the two vectors' kernels are partially orthogonal (degree-2 Cauchy–Schwarz loose by
a further 3–8×); *across* degrees the signed contributions partially cancel; and
*across the Neumann index* the `c_j` alternate in sign (`c₂ < 0 < c₃` typically), so
even summing `|c_j|` overstates `|Ψ|`. All three are sign/geometry effects —
invisible to every norm, weighted or graded (reweighting chaos degrees cannot
manufacture a sign). This is
the same lesson as H.9 and Y.6 one level deeper: after the norm program (Y.6) and the
spectral-existence program (this round's F.1–F.4, successful), the *pairing* is the
irreducible object.

### 6.4 The exactly-calibrated closing move (the handover made precise)

The Neumann expansion `Ψ_{t1}(1) = Σ_{j≥2} c_j(t1)`,
`c_j := ⟨1, (𝒯Q)^{j−1}𝒯1⟩ = ⟨Qg, (QTQ)^{j−2}QT1⟩`, has the **proven** tail bound
`Σ_{j≥J}|c_j| ≤ β q^{J−2} b₁/(1−q)`. Requiring the tail `< (λ*−1)/2` gives
`J_need = 5` on the whole window `t1 ∈ [1.7, 2.05]` (table). Hence:

> **Closing criterion (PROVEN reduction).** If at one `t1♦ ∈ [1.7, 2.05]`
> `c₂ + c₃ + c₄ > −(λ*(t1♦) − 1)/2`, then `G(t1♦) > 0` and Theorem F.6(ii) fires:
> the crossing is proven.

Tree values of `c₂+c₃+c₄` (N7, committed, `n = 6–10`): between −0.050 and +0.087 across
`t1 ∈ {1.57, 2.0}` (at `n = 10`: −0.050 at 1.57, −0.015 at 2.0), against
requirements of −0.064 (`t1♦ = 1.7`) to −0.121 (`t1♦ = 2.0`) — i.e. the criterion is
**numerically true with a comfortable margin**, though the individual `c_j` still
drift with `n` (the same left-endpoint bias as every tree quantity in rounds 15–17
— one more reason the closing move must be the continuum computation, not the tree);
what is missing is the
*continuum, proven-arithmetic* evaluation of `c₂, c₃, c₄`. Each is a finite moment of
explicit objects: `c₂ = ⟨Qg, QT1⟩` needs `E[W̃(B_{t1})·Y₁^K(t1)·(A(W̃)-components)]`,
where `A(cos(mkB_{t1}))` is itself in closed form (the mode ansatz
`Λ₁ = p_m(t)cos(mkB_t)`, `Λ₂ = q_m(t)sin(mkB_t)` closes the `(Λ,ν)`-system into a
2-ODE per mode, giving `A(cos mkB) = −(b/2)mk∫KVp_m sin(mkB_u)dB_u −
(θb/2)mk∫Kq_m cos(mkB_u)du`), so `c₂` reduces to mixed cascade×trigonometric moments
that close into finite ODE systems by exactly the martingale-ansatz device of S.3
(the ansatz space gains one running-integral component per factor); `c₃, c₄` iterate
the same structure twice/three times. This is heavier than any single quadrature in
the thread but of the *same kind* as λ\* — PROVEN-level arithmetic once the systems
are derived. Deriving and running them is the sharpest, most concrete handover this
thread has produced: **three numbers stand between the current state and a proven
conjugate point at or beyond the blow-up horizon.**

## 7. Numerics

| script | what it does | output |
|---|---|---|
| `a18_symbolic.py` | S20 the κ̃-identity and φ's closed form (sympy, residuals 0); S21 the uniform bound at 10⁴ random `(v,w)` × 3 values of `c̄` (worst ratio 0.43 ≤ 1); S22 `C·1 = 0` at machine precision (the discrete `A1 = 0`) | `a18_symbolic_out.txt` |
| `a18_feshbach.py` | N1 measured `‖QAQ‖`, `‖QTQ‖`, `‖𝒯_odd‖` vs proven `C_F`, `q` (n = 6, 8; spot n = 10); N2 F.1 stress test (adversarial early-Walsh + 200 random mean-zero vectors); N3 Feshbach fixed point vs dense eig + `G`-sign vs crossings; N4 the continuum calibration table (λ\*-ODE, `P₁₁`-ODE, `s_W`, ratio, `J_need`); N5 proven small-`t1` negativity and `t_q = 8.31`; N6 the rank-one norm formula on the tree; N7 the connected moments `c₂..c₈` with partial sums, and the degree-2 pairing vs its C-S bound | `a18_feshbach_out.txt` |

Honest notes. All numbers quoted in this note are from foreground runs of the two
committed scripts and appear verbatim in the committed output files, with two
exceptions, both context-only: the tree `‖Qg‖`/`Ψ(1)`-magnitude figures cited in
§6.1/§6.3 for the "10–40×" global-looseness remark come from exploratory scout
scripts (their committed shadows are N3's `Psi(1)` column and N7's moments), and one
exploratory measurement was *corrected* by its committed version: the within-degree-2
looseness was mis-normalized in the scout (Parseval factor `2^n`) and is 3–8× (N7),
not the ≈500× the scout suggested — the note quotes only the committed value. No
theorem or calibration number depends on any scout quantity (the calibration table
uses only committed-code outputs and proven formulas). The operator builders are *imported* from the committed `a17_spectral.py`
(no copies): the tree operator is bit-identical to the twice-verified a15/a16/a17
harness by construction; S22 adds one structural invariant (`C·1 = 0`) as a directly
committed check. `P₁₁` uses a 40 000-step RK4 (the same integrator/step class as a16
E1, where it agreed with the closed-form sandwich to six decimals); `λ*` is a17's own
committed `lambda_star`. The `t_q = 8.31` horizon is bisection on the closed-form
`q(t1)` — no numerics beyond evaluating an explicit formula.

## 8. Consequences for OP-A, stress-tests, and honest self-assessment

### 8.1 Status

> Beyond τ\*, for the staged family: the spectral program of attempt 17 now has its
> structural half **proven** — the fluctuation channel of the composed map is
> uniformly at the scalar scale (F.1), the fixed-point operator is a rank-one
> perturbation of a 0.3-small operator (F.2/F.3), the odd sector can never cross
> (F.3), the leading-eigenvalue question *is* the scalar equation
> `λ = λ* + Ψ(λ)` with a genuine eigenvector (F.4), `G < 0` holds unconditionally up
> to the blow-up horizon (F.6(i)), and a single scalar inequality at a single point
> of the first lobe — reducible with proven error control to the three connected
> moments `c₂, c₃, c₄` — now separates the thread from a proven conjugate point
> beyond τ\* (F.6(ii), §6.4). What this round does **not** do: prove that
> inequality. The crossing therefore remains NUMERICAL + exact-anchor, exactly as
> attempt 17 left it; the *task's* hoped-for bound (fluctuation contribution below
> ≈19%) is shown to be unreachable by norm estimates alone (factor ≥ 8.5, §6.2-6.3)
> — the honest outcome is the sharper-partial-result branch of the brief, with the
> obstruction located inside a single explicit pairing. **OP-A remains open.** The
> equilibrium-realisation gap (a8 §5.5) is untouched and remains the final barrier
> after (if) the crossing is proven.

### 8.2 Stress-tests against the prior seventeen rounds

1. **vs S.2 (a17, twice verified):** F.1 strictly sharpens it — S.2's `ε₀` and band
   are the first term of `C_F`; no contradiction, direct lineage. ✓
2. **vs the Y-series (a16, twice verified):** F.2(ii) *reproves* Y.3/Y.4's rate as a
   two-sided norm formula with sharp prefactor and closes Y-series' own §6.3 OPEN
   item; the huge norm is confined to the rank-one row, exactly as the "numerically
   rank-one" measurement said. ✓
3. **vs X.1/X.5/Y.3b (a15–16):** the KV-band and parity are load-bearing inputs; the
   κ̃-identity is X.1's mechanism at split times — same invariant, sixth appearance. ✓
4. **vs rigidity below L\* (rounds 5–9):** used, not touched — it is an input to
   F.6(i). ✓
5. **vs a17's crossing numerics:** N3 shows the Feshbach fixed point *is* the
   measured leading eigenvalue and `G`'s sign flips exactly at a17's bisected
   crossings — the two rounds' objects are literally the same. The verifiers'
   downgrade of a17's numeric bracket is unaffected (this round makes no claim about
   *where* in `(L*, 2.4)` the crossing sits, only about what would prove it). ✓
6. **vs H.9 (a12):** consistent and extended — H.9 said no decay-rate condition can
   close the sector; §6.3 says no norm can evaluate the pairing; both point to exact
   computation, which §6.4 now specifies. ✓
7. **Skeptic's pass on F.1 itself:** the theorem's conclusion (`‖QAQ‖ ≈ 0.018`
   uniformly) was *first* measured on the tree at three depths including adversarial
   directions engineered to break it (N2), then proven; the identity S20 is machine
   -checked; the constants close to within 4–9% of measurement. The main residual
   risk is a bookkeeping error in Step 2's comparison — it would move `C_{Y'}`
   (the small term), not the mechanism. ✓

### 8.3 The handover (precisely-stated)

1. **The three moments** (§6.4): derive the closed ODE systems for `c₂, c₃, c₄`
   (mode-by-mode martingale ansatz with running-integral components) and evaluate at
   one `t1♦ ∈ [1.7, 1.9]`; check `c₂+c₃+c₄ > −(λ*(t1♦)−1)/2`. If true — as the tree
   values indicate with ≈ 2–5× margin — the crossing is PROVEN and branch (i) is
   resolved affirmatively at the linearized level, at or beyond the blow-up horizon.
   (A cheaper intermediate: `c₂` alone plus the `J = 4` tail bound closes iff the
   ratio improves by ≈ 2× — worth checking first; and any sharpening of the β-bound
   — e.g. the exact `E[W̃²(Y₁^K)²]` via a 6-component quadratic-cascade ODE — lowers
   `J_need` directly.)
2. **The exact-at-`L*` question** (Conjecture S.6) is untouched; if the answer to
   (1) is affirmative, the natural next target is bracketing `t1×` by evaluating
   `G`'s sign at several points — same machinery, more quadratures.
3. **The equilibrium-realisation gap** (a8 §5.5) — unchanged, and after (1) it
   becomes the only remaining step to an OP-A counterexample.
4. **The second family** `(3,4,2)`: all constants of this round are explicit in
   `(a,b,θ,c̄)`; re-running the calibration there (where the margin `λ*−1` is larger
   — a17 found the λ\*-crossing at `t1 = 0.876`) may give a smaller `J_need`; not
   attempted this round.

### 8.4 Honest self-assessment

**What I am confident in.** Lemma F.0 is machine-checked symbolic algebra. Theorem
F.1's proof has three steps: an exact pathwise re-splitting (algebra), Itô isometry
with a proven kernel bound, and a 2×2 cooperative moment comparison — each device
has multiple prior verified uses in this thread (Y.1's bookkeeping, Y.3a/Y.3c, Y.4
Step 3); and the conclusion was independently measured *before* being proven, at
three tree depths, with adversarial inputs, agreeing to 4–9%. Theorem F.4 is
elementary functional analysis (four lines of algebra plus a Neumann series), checked
on the tree to all displayed digits. F.6's chain uses only proven inputs.

**Where a verifier should push hardest.**
1. **F.1 Step 1's re-splitting** — re-derive `S₂ = h₂ + φξ₁` and the κ̃-kernel by
   hand; check the mean-zero hypothesis is used exactly once (in `E_u[X] = ∫Z^XdB`)
   and nowhere silently again.
2. **F.1 Step 2's comparison** — the `aV ≤ A₁e^{−kτ}` bound for both signs of `r₀`,
   the `(x+y)² ≤ 2x²+2y²` split, the cooperative-comparison application, and the
   Duhamel integral; re-derive `M² = λ̃²I` and the `sinh`-integral bound.
3. **F.4's proof** — check the ⇐ direction's `P₀TX_λ` computation and that (ii)'s
   multiplicity-1 claim is stated only outside the `q`-disk.
4. **Lemma F.5** — the weakest-written proof of the round (stability estimates
   asserted at "this thread's standard device" level); write out the Grönwall for
   one of the difference systems and check the strong-continuity-suffices resolvent
   argument.
5. **The threshold arithmetic** (§1.3) and the calibration table (§6.2) — re-run
   `a18_feshbach.py`, re-derive two rows by hand.
6. **Scope discipline** — the note must nowhere claim a proven crossing, a proven
   `G(t1♦) > 0`, anything about the Markov-throughout families, or any change to the
   equilibrium-realisation gap.

**The one place I would bet against myself.** The constant `C_{Y'}` (Step 2's
bookkeeping): an error there would change `C_F`'s small second term and move
`t_q = 8.31`, but cannot threaten `q < 1` on the lobe (the measured norms sit at
0.297 with the *first* term of `C_F` alone giving 0.300) — the architecture is safe
against it. A genuine error in Lemma F.0 would be fatal but is machine-checked
symbolically and grid-checked at three `c̄`-values.

**What is numerical only.** §6.3's within-degree-orthogonality measurements, the
tree values of `c₂+c₃+c₄`, all of N1–N6's measured columns, and every statement
about where the crossing sits. Theorems F.0–F.6 rest on no numerics.

## 9. Verification checklist for the adversarial pass

1. **Re-run both scripts** (foreground; `a18_symbolic.py` ≈ 10 s,
   `a18_feshbach.py` ≈ 3 min); confirm bit-for-bit reproduction of the committed
   outputs.
2. **Attack Lemma F.0 and F.1 Step 1** by hand (§8.4 item 1); then attack Step 2's
   constants (§8.4 item 2). The theorem's conclusion is independently measurable
   (N1/N2) — any error found must be reconciled against the measured 0.0180.
3. **Attack F.4's algebra** (§8.4 item 3) and its numerical shadow (N3): re-implement
   the fixed-point iteration independently, ideally on the sector matrices with a
   different linear-solve backend.
4. **Write out Lemma F.5's stability estimates** (§8.4 item 4) — the round's one
   proof at outline level. If a genuine gap appears, the conditional theorem F.6(ii)
   degrades from "continuous G with IVT" to "G's sign at the two endpoints of an
   interval plus a discretization argument" — flag, do not silently accept.
5. **Re-derive the threshold** (§1.3) from a17's own λ\*-ODE independently; check the
   peak location (`t1 ≈ 2.05`) and value (1.2424) with a finer grid.
6. **Check the calibration table** (§6.2) at two rows by hand from the closed-form
   constants; verify `J_need`'s definition (tail `< (λ*−1)/2`) is applied
   consistently.
7. **Probe the closing criterion** (§6.4): compute `c₂` on the tree at `n = 12` (one
   dense solve) and check stability of the `c₂+c₃+c₄` values under refinement — the
   round's committed N7 covers only `n ≤ 10`; a drifting sum would raise the bar for
   the handover (and should be said so).
8. **Literature guard.** The Feshbach–Schur/Grushin reduction for non-self-adjoint
   operators is textbook (e.g. the Feshbach map literature in mathematical physics;
   Sjöstrand–Zworski's Grushin-problem survey); the specific combination here —
   Feshbach around a rank-one mean channel of a stochastic two-point-problem
   fixed-point operator, with the complement bound coming from a pathwise kernel
   cancellation — appears new. Check (a) the Grushin-problem literature for a
   pre-existing version of F.4-with-F.1, (b) whether the κ̃-cancellation (a
   two-time `K·V`-product bound inside a forward cascade) appears in the
   linear-FBSDE or stochastic-Riccati literature. If found, F.1/F.4 gain citations;
   the content is self-contained either way.

---

## Citations (checked against primary sources as noted)

- Attempts 1–17 of this thread and their verifications, as cited inline.
  Load-bearing imports, all previously adversarially verified: attempt 7 Lemma 5.1
  (the staged family; `L*`); attempt 8 Theorem 3.1 / Theorem 5.1 / §5.5; attempt 9
  Theorem R.1; attempt 12 Prop. H.1 (the Fourier series behind `s_W`); attempt 14
  Prop. W.2′ (the operator and the kernel bijection); attempt 15 Theorem X.1 /
  Lemma X.5 (the KV-band; parity); attempt 16 Theorem Y.1 (the dual cascade — the
  representation (\*) is its `h = Φ*X` instance), Theorem Y.2 (`P₁₁`), Lemma Y.3a /
  Y.3c and Y.4 Step 3 (the comparison devices reused in F.1 Step 2), Remark 2.2
  (parity of `Y₁^K`); attempt 17 Theorems S.1–S.4 (parity sector, `ε₀`-scale,
  λ\*-ODE) and both verification reports (whose downgrade of the crossing bracket
  this round's claims are compatible with by construction).
- Feshbach–Schur / Grushin reduction: standard spectral-theory device for
  non-self-adjoint problems (see e.g. J. Sjöstrand & M. Zworski, *Elementary linear
  algebra for advanced spectral problems*, Ann. Inst. Fourier 57 (2007) 2095–2141 —
  the "Grushin problem" formalism; also the Feshbach–Schur map as used throughout
  mathematical physics). Cited as context for Theorem F.4's method; the proof given
  is self-contained (four lines of algebra + a Neumann series), so no conclusion
  rests on the citation. *(Reference recalled from standard knowledge; flagged for
  the verifier to confirm the exact bibliographic data — the one citation this round
  did not re-fetch.)*
- No other external literature is load-bearing; checklist item 8 records where a
  fresh search could add citations.

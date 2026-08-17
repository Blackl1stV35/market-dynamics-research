# Problem 4, Attempt 15 — the |κ|-round-trip: the composition provably cancels one |κ|-cost, the ½-cap is retired, and the extremizers are quantifiably disjoint

**Date:** 2026-08-18. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in attempts 1–14.
Code (all new this round, in `research/problem4_kyle_back/`): `a15_symbolic.py` (S17–S19:
the channel-weight identities, the forward/backward cancellation bounds on the exact frozen
flow, the discount/exact-integration identities → `a15_symbolic_out.txt`);
`a15_composition.py` (N1–N5: tree discretizations of `ℐ_char`, `Φ_fwd`, and the
composition; measured operator norms and growth rates; extremizer-alignment, parity, and
chaos diagnostics; the Theorem X.2 validity check; the new certificate arithmetic; a
`σ_min(I − 𝒯)` sweep in the W.2′ operator form → `a15_composition_out.txt`).

**Task, as set for this round (attempt 14 §7.3(1), read directly).** Attempt 14 reduced the
beyond-τ\* kernel question for the staged family to the fixed-point equation `X = 𝒯X`,
`𝒯 = Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)` (Proposition W.2′, twice CONFIRMED), and proved the
certificate `‖𝒯‖ ≤ ω·(8 C_e E_g)^{1/2}` with squared-norm rate `Ξ_char = Ḡ + 4|κ|`
(Theorem W.3), sharp in its hyperbolic factor `e^{∫G}` (Theorem W.4) and hence frontier-
capped strictly below ½ of any staged family's blow-up horizon (Corollary W.5). Its §7.3
poses the residue precisely: the two `|κ|`-costs — the forward flow's `e^{2|κ|t1}` (Lemma
M.3c's kernel) and the weight rotation's `e^{2|κ|t1}` (Lemma W.3b) — "are *the same frozen
Riccati flow's* growth, entering once forward and once backward. Whether the composition
cancels part of it (the norms multiply; the operators might not attain their norms on the
same elements — the extremizer of `ℐ_char` is `ℰ(∫√G dB)`-shaped, while `Φ_fwd`'s norm is
attained on integrands concentrated where `e^{−κ(t1−u)}` is largest) is now a well-posed,
purely quantitative question about one explicit operator. Any improvement there raises the
½-cap."

---

## 0. Summary of results

**Verdict in one paragraph.** The disjoint-norms question has a genuine positive answer,
and it is proven, not merely measured: **the composition cancels exactly one of the two
`|κ|`-costs**. The mechanism is the conjectured one, made exact — the frozen flow enters
`Φ_fwd` through the weights `V = 1/ρ` (martingale channel) and enters the `ν₂`-channel
norm through `w = φρ/a`, and both decay at exactly the rate the forward kernel
`K(u) = e^{|κ|(t1−u)}` grows: `K·V ≤ max(1, |κ|/(ab))` and `K²/w ≤ C₂²` **uniformly in
`u, t1, c̄`** (Theorem X.1). A time-resolved (discounted) sharpening of attempt 14's
completed-square estimate (Theorem X.2: `∫₀^{t1} e^{−∫_u^{t1}g} E[I₊²+I₋²] du ≤
4(1+∫G)E[ξ²]` — no exponential at all on the left) then composes with the forward map
channel-by-channel: in the martingale channel the `V²`-weight annihilates the forward cost
and only the rotation survives; in the drift channel the `1/w`-weight annihilates the
rotation cost and only the forward cost survives; **no channel ever pays both**. Result
(Theorem X.3): `‖Φ_fwd ∘ ℐ_char‖² ≤ C_comp (1+∫G) e^{∫G + 2|κ|t1}` — squared-norm rate
**`Ξ_comp = Ḡ + 2|κ|`** versus W.3's `Ḡ + 4|κ|`. The certificate frontier fraction becomes
`2|κ|/(Ḡ + 2|κ|)` — **0.600 closed-form / 0.750 exact-numeric at the reference family,
strictly above ½: attempt 14's ½-cap is retired** (it was a property of the product-of-
norms certificate family, not of the certificate-based program). The extremizer-overlap
question itself gets a sharp structural answer: `Φ_fwd`'s norm is carried entirely by the
deterministic drift-channel direction `(0, K/‖K‖)` (Theorem X.6), and that direction is
**exactly orthogonal to `ℐ_char`'s image of the entire odd sector** of `L²(ℱ_{t1})` (Lemma
X.5, the twisted-parity lemma — an exact symmetry, machine-verified to `10⁻¹⁹⁻²⁰`) and
`aV(t1)`-suppressed on the even sector. Numerically the true composed rate measures
`≈ 3.2 ≈ |κ|` (against the proven `4.0` and the certified product `7.0`), i.e. the true
cancellation is even stronger than what is proven here; whether the true rate is exactly
`|κ|` (which would push the certificate frontier to the blow-up horizon itself in the
`Ḡ/|κ| → 0` sense) is the new, sharper open question. No multiplicity is constructed, no
full non-existence proof is reached: **OP-A remains open.**

Item by item:

1. **(Theorem X.1 — the round-trip cancellation is real and uniform; PROVEN, grid-checked
   S18.)** For the terminal-matched frozen flow with `c̄ ≤ 0`, `κ < 0`, everywhere on
   `[0, t1]`, uniformly in `t1` and `c̄`:
   > `K(u)·V(u) ≤ max(1, |κ|/(ab))`  and  `K(u)²/w(u) ≤ a·max(1,|κ|/(ab))·(1/a + |κ|/(θab))`,
   with `K(u) = e^{|κ|(t1−u)}`. The forward kernel's growth is *pointwise* cancelled by
   the same flow's `1/ρ` (resp. `1/w`) decay — the "same frozen Riccati flow entering once
   forward and once backward" of attempt 14's handover, as an exact inequality rather than
   a hope. (Reference family: both bounds are `≤ 1` and `≤ 7/4`; the measured suprema on
   a dense grid over `t1 ∈ [0.5, 6]`, `c̄ ∈ [0, −500]` are `1.000000` in both cases —
   attained at `u = t1`, decaying toward `u = 0`.)

2. **(Theorem X.2 — the discounted characteristic energy estimate; PROVEN.)** For any
   solution of the Riemann pair (R±) with terminal `(ξ, ξ)` (attempt 14 Theorem W.1's
   class), with `g = G + |w′/w|` and discount `Ψ(u) := e^{−∫_u^{t1} g}`:
   > `∫₀^{t1} Ψ(u) · E[I₊(u)² + I₋(u)²] du ≤ 4(1 + ∫₀^{t1}G du) · E[ξ²].`
   This is the time-resolved form of Lemma W.3a — same completed square, same Grönwall,
   but keeping *where* the backward energy sits instead of integrating it against the
   worst constant. The constant is polynomial; all exponential content is in the discount,
   available for cancellation against forward weights. (Validated numerically on random
   terminal data: max LHS/RHS = 0.025 over 20 draws, N3.)

3. **(Theorem X.3 + Corollary X.4 — the composed-operator bound and the new certificate;
   PROVEN. The round's core.)**
   > `‖Φ_fwd ∘ ℐ_char‖² ≤ C_comp · (1 + ∫₀^{t1}G du) · exp(∫₀^{t1}G du + 2|κ| t1)`,
   > `C_comp := b²(max(a,θ)/a + θ²/(2|κ|))`,
   and hence `𝒦₀ = {0}` (any horizon, via R.1/W.2′) whenever
   `ω² C_comp (1+∫G) e^{∫G + 2|κ|t1} < 1`. Squared-norm rate **`Ξ_comp = Ḡ + 2|κ|`**
   (closed form; exact-numeric `∫G/t1 + 2|κ| ≈ aθ + 2|κ| = 8.00` at the reference family)
   versus `Ξ_char = Ḡ + 4|κ| = 16` (W.3), `40` (M.3-tight), `74` (M.3). The proof's
   structure *is* the answer to the disjointness question: channel (a) (martingale,
   `ν₁`) carries the weight `K²V²·e^{∫_u^{t1}g} = K²G e^{∫_u^{t1}G}/(a² w(t1))` — the
   identity `V²w = G/a²` (S17a) makes the rotation factor `w(u)` cancel the `V²` decay,
   leaving forward-cost-only after X.1; channel (b) (drift, `ν₂`) carries
   `K²e^{∫_u^{t1}G}/w(t1)` — the `1/w(u)` in `wν₂² ≤ ½(I₊²+I₋²)` cancels the rotation
   factor identically, leaving forward-cost-only. **Each channel pays exactly one
   `e^{2|κ|t1}`; the product-of-norms certificate paid both.** Certified numbers
   (reference family, N4): certified `t1` at `ω = 0.02`: **0.522** (≈ 5000×`δ₀`; W.3:
   0.261, M.3: 0.0737); small-`t1` `ω`-ceiling `1/√C_comp = 0.232` (W.3: 0.125, M.3:
   0.306); the beyond-τ\* reference point fails by 9.8 orders of magnitude, as
   Proposition M.5's logic requires.

4. **(Corollary X.5 — the ½-cap is retired; part (i) PROVEN, part (ii) PROVEN-modulo
   M.5(ii) as always.)** The new frontier fraction is
   > `2|κ| / (Ḡ + 2|κ|)` — reference family **0.600 closed-form, 0.750 exact-numeric** —
   `> ½` whenever `Ḡ < 2|κ|`, and `< 1` for every admissible family (`Ḡ > 0`),
   approaching 1 as `Ḡ/|κ| → 0`. Attempt 14's `< ½` cap was a property of the
   `C_e × E_g` product certificate, not of the certificate program: one round after being
   stated, it is passed by a strictly better certificate. The new universal cap is `< 1`,
   and the entire remaining gap is the **last** `e^{2|κ|t1}` — the one factor that
   channel (a) and channel (b) each still pay in their own way.

5. **(Theorem X.6 + Lemma X.5 — the extremizer geometry; PROVEN.)** The task's item 2
   (overlap of extremizers) has an exact answer:
   - **`Φ_fwd`'s extremal element is deterministic and drift-channel:**
     `½θb‖K‖₂ ≤ ‖Φ_fwd‖ ≤ (¼b²C₁² + ¼θ²b²‖K‖₂²)^{1/2}`, `‖K‖₂² = (e^{2|κ|t1}−1)/(2|κ|)`
     — the martingale channel is *uniformly bounded* (by X.1's `KV ≤ C₁`; this alone
     strictly sharpens Lemma M.3c, which paid `e^{2|κ|t1}` in both channels), so the
     whole exponential norm of `Φ_fwd` is attained, up to an `O(1)` factor, on the
     deterministic input `ν* = (0, K/‖K‖₂)` (Theorem X.6).
   - **`ℐ_char` cannot reach that direction from half of its domain — exactly** (Lemma
     X.5, twisted parity): under the driver flip `S: B ↦ −B` (deterministic coefficients),
     the solution map intertwines as `Λ₁∘S = −Λ₁`, `Λ₂∘S = +Λ₂`, `ν₁∘S = +ν₁`,
     `ν₂∘S = −ν₂` for odd `ξ` (all four parities flipped for even `ξ`). Hence for **every
     `ξ` in the odd sector, `E[ν₂(u)] ≡ 0`**: `ℐ_char[odd]` is *exactly orthogonal* to
     every deterministic `ν₂`-profile, in particular to `Φ_fwd`'s extremal direction
     (machine check N2c: `10⁻¹⁹`–`10⁻²⁰` on random odd data; likewise `E[ν₁] ≡ 0` on the
     even sector, `10⁻¹⁷`). On the even sector the deterministic `ν₂`-component is not
     zero but is fed *only* through the coupling `m₂₁ = −aV` — one more `1/ρ`-suppression
     (`aV(t1) = 1.82·10⁻²` at the reference family; measured `E[ν₂]`-components
     `10⁻³`–`10⁻⁴` against `O(1)` field scale).
   - Numerically (N2/N2b): the measured top singular vectors of the two operators are
     orthogonal to machine precision (`|⟨·,·⟩| = 2.9·10⁻¹⁶`); `Φ_fwd`'s top input equals
     the deterministic-`K` profile to `1.0000`; `ℐ_char`'s top output has overlap
     `5.3·10⁻¹⁸` with it.

6. **(Numerics — NUMERICAL; the measured truth is stronger than the theorem.)** Weighted
   tree discretizations of both operators (n = 8, 10, spot-checked at 11; N1/N1b):
   measured growth rates over `t1 ∈ [1.5, 3]` at n = 10: `r_I = 2.67` (`‖ℐ_char‖`;
   certified ≤ 4), `r_F = 3.12` (`‖Φ_fwd‖`; theory `|κ| = 3` + a known upward
   discretization bias, see §6), `r_comp = 3.27` (`‖Φ_fwd∘ℐ_char‖`; proven bound 4.00,
   certified product 7.00) — **interference deficit `r_I + r_F − r_comp = 2.52`**, i.e.
   the composition grows at essentially `Φ_fwd`'s rate alone and `ℐ_char`'s growth is
   almost entirely invisible to it; `‖product‖/‖composition‖` reaches `4·10⁵` by
   `t1 = 3`. The composition's top singular vector: input Walsh degrees 2 + 4 (73% + 25%),
   output 99.9% degree 0; the chaos-1-restricted composed norm is 3% of the full norm.
   All three rates are stable n = 8 → 10 → 11 to ±0.07. A `σ_min(I − 𝒯)` sweep in the
   W.2′ operator form with the true `U_F` weight (N5) — a new, better-normalized version
   of the rounds-9–13 diagnostic — finds `σ_min` *increasing* under refinement at every
   `t1` through and beyond `L* = 1.57` (e.g. `0.145 → 0.196` at `L*`, `0.015 → 0.036` at
   `t1 = 2.0`): consistent with, and independently corroborating, the standing "no kernel
   forming" reading of branch (i).

7. **(Literature — checked.)** Fresh searches for joint-extremizer/interference bounds
   for composed operators (operator-norm attainment of compositions; composed
   Girsanov/exponential-tilt operators on Wiener space) found the standard
   submultiplicativity discussion and norm-attaining composition-operator literature on
   Segal–Bargmann-type spaces, and (again) Liang–Lionnet–Qian arXiv:1011.3228 as the
   nearest BSDE-side prior art — nothing containing the channel-split cancellation, the
   twisted-parity obstruction, or any composed-tilt interference bound. Details in §7.

**Nothing in attempts 1–14 or their verifications is refuted.** Theorem X.3 strictly
improves Theorem W.3 by a change of method (W.3's statement remains correct); Corollary
W.5's ½-cap remains true *of the W.3 certificate* and is superseded as a program-level
barrier; Theorem W.4's sharpness of `e^{∫G}` is untouched (the `∫G`-part of `Ξ_comp` is
still there — what is removed is one `|κ|`-cost, about which W.4 claimed nothing).
**OP-A remains open** — §7 for the precise account.

---

## 1. Setup

Standing objects as in attempts 13–14 (stage 1 of the staged family, constants
`a ∈ (0,Θ]`, `b ∈ (0,L₁]`, `θ ∈ (0,b)`, `κ = θ(θ−b) < 0`; terminal-matched frozen field
`U^{c̄}` with `c̄ ≤ 0`; verification pair `(Λ₁, Λ₂)`, integrands `(ν₁, ν₂)`; coupling
`m₁₂ = −φ`, `m₂₁ = −aV`, `φ = a + θ(ρ−1)`, `ρ = 1 − ½bU^{c̄} ≥ 1`, `V = 1/ρ`; invariant
`G = aφV ∈ [a·min(a,θ), Ḡ]`, `Ḡ = a·max(a,θ)`; balanced weight `w = φρ/a ≥ 1`,
`μ = √w`; Riemann invariants `R± = Λ₁ ± μΛ₂`, `I± = ν₁ ± μν₂`, rotation `γ = w′/(4w)`,
`g := G + |w′/w|`; boundary weight `W = c̄ + W̃`, `‖W̃‖_∞ = ω`). Reference family
throughout: `(a,b,θ) = (2,4,1)`, `|κ| = 3`, `v₀ = 10⁻²`, `η = 0.3`, `k = 1.4`,
`c̄ = −54.445`, `ω = 16.484`, `τ₂ = 1.5`, `L* = τ* − τ₂ ≈ 1.57`.

The two operators (attempt 14 Proposition W.2′, twice CONFIRMED):

> `ℐ_char : L²(ℱ_{t1}) → ℍ² × ℍ²`, `ξ ↦ (ν₁, ν₂)` (backward solution of the (R±) pair
> with terminal `(ξ, ξ)`, mapped back through `ν₁ = (I₊+I₋)/2`, `ν₂ = (I₊−I₋)/(2μ)`);
> `Φ_fwd : ℍ² × ℍ² → L²(ℱ_{t1})`, `(ν₁,ν₂) ↦ e(t1) = ∫₀^{t1} K(u)[½bV(u)ν₁ dB_u − ½θb ν₂ du]`,
> `K(u) := e^{−κ(t1−u)} = e^{|κ|(t1−u)}`;  `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`.

`𝒦₀ ≅ {fixed points of 𝒯}` at any horizon (W.2′ + R.1). All integrability bookkeeping
below is attempt 13 Lemma M.0's (twice verified), used identically.

---

## 2. Theorem X.1 — the round-trip cancellation, exact and uniform

**Theorem X.1 (PROVEN; S18).** For every `t1 > 0`, `c̄ ≤ 0`, and `u ∈ [0, t1]`:

> **(i)** `K(u)V(u) ≤ C₁ := max(1, |κ|/(ab))`;
> **(ii)** `K(u)²/w(u) ≤ C₂² := a·C₁·(1/a + |κ|/(θab))`.

*Proof.* Write `τ := t1 − u`, `x := e^{|κ|τ} ≥ 1`. The exact frozen flow gives
`|U|(τ) = x|c̄| + (2a/|κ|)(x−1)`, so `ρ = 1 + ½b|U| ≥ 1 + (ab/|κ|)(x−1)` (drop the
`|c̄|`-term, which only helps). (i): `KV = x/ρ ≤ x/(1 + (ab/|κ|)(x−1)) =: f(x)`; `f` is
monotone with `f(1) = 1`, `f(∞) = |κ|/(ab)`, hence `f ≤ max(1, |κ|/(ab))`. (ii):
`K²/w = a x²/(φρ) = a·(x/ρ)·(x/φ)`. The first factor is `≤ C₁` by (i). For the second,
`φ = a + θ(ρ−1) ≥ max(a, θ(ab/|κ|)(x−1))`, so with `c := θab/|κ|`:
`x/φ ≤ x/max(a, c(x−1))`, which equals `x/a ≤ (1 + a/c)/a` for `x ≤ 1 + a/c` and
`x/(c(x−1)) ≤ (1+a/c)/(c·(a/c)) = (1+a/c)/a` for `x ≥ 1 + a/c`; in both cases
`x/φ ≤ 1/a + 1/c = 1/a + |κ|/(θab)`. ∎

**Remark.** Increasing `|c̄|` increases `ρ` and `φ`, so both bounds only improve — the
uniformity in `c̄` is genuine. Grid check (S18): suprema over
`t1 ∈ {0.5, 1.57, 3, 6} × c̄ ∈ {0, −0.5, −5, −54.445, −500}` are `1.000000` for both
(attained at `u = t1`, where `K = 1`), against the bounds `1` and `7/4` at the reference
constants. This is the precise content of attempt 14 §7.3's "same frozen Riccati flow"
observation: the forward kernel and the field's own decay are inverse exponentials of the
*same* `∫κ`, and their product is `O(1)`.

---

## 3. Theorem X.2 — the discounted characteristic energy estimate

**Theorem X.2 (PROVEN).** Let `(R±, I±)` solve the Riemann pair on `[0, t1]` with
terminal `(ξ, ξ)`, in the class of Lemma W.3a (inherited from M.0). Set
`Ψ(u) := e^{−∫_u^{t1} g}`, `g = G + |w′/w|`. Then

> `∫₀^{t1} Ψ(u)·E[I₊(u)² + I₋(u)²] du ≤ 4(1 + ∫₀^{t1} G du)·E[ξ²].`

*Proof.* Lemma W.3a's summed completed-square identity (twice CONFIRMED in round 14's
verifications, re-used verbatim), in differential form: with
`F(t) := E[R₊² + R₋²](t)` and `Q(t) :=` the density
`E[(I₊−√G R₊)² + (I₋+√G R₋)²](t)`, all terms are absolutely continuous in `t` and, a.e.,

> `Q(t) = F′(t) + G(t)F(t) − 2γ(t)E[(R₊−R₋)²](t) ≤ F′(t) + g(t)F(t)`

(using `−2γ(R₊−R₋)² ≤ 2|γ|·2(R₊²+R₋²)` and `4|γ| = |w′/w|`, exactly as in W.3a). Multiply
by `Ψ ≥ 0` and integrate over `[0,t1]`; since `Ψ′ = gΨ` (S19a),
`∫ΨF′ = Ψ(t1)F(t1) − Ψ(0)F(0) − ∫gΨF`, so the `gΨF` terms cancel *identically* and

> `∫₀^{t1} ΨQ du ≤ Ψ(t1)F(t1) − Ψ(0)F(0) ≤ 2E[ξ²]`

(`Ψ(t1) = 1`, `F(t1) = 2E[ξ²]`). For the integrands: `I₊² ≤ 2(I₊−√GR₊)² + 2GR₊²` and its
mirror give `E[I₊²+I₋²] ≤ 2Q + 2GF`; and `Ψ(u)F(u) ≤ 2E[ξ²]` by W.3a's own Grönwall
(`F(u) ≤ 2E[ξ²]e^{∫_u^{t1}g} = 2E[ξ²]/Ψ(u)`). Hence
`∫ΨE[I₊²+I₋²] ≤ 2·2E[ξ²] + 2∫G·(ΨF) ≤ 4E[ξ²] + 4E[ξ²]∫G`. ∎

**Remark.** Integrating `Ψ⁻¹` against this estimate recovers Lemma W.3a's
`E∫|I|² ≤ 8E[ξ²]E_g` up to constants — X.2 is the same energy content, resolved in time.
The point is that the *discount is now available to be spent against forward weights*
instead of being spent all at once at `u = 0`. Numerical validity check (N3): 20 random
terminal draws at `(n, t1) = (10, 1.57)`, max LHS/RHS `= 0.025`.

---

## 4. Theorem X.3 — the composed bound; the certificate; the retired ½-cap

**Theorem X.3 (PROVEN).** For every `t1 > 0` and `c̄ ≤ 0`:

> `‖Φ_fwd ∘ ℐ_char‖²_{L²→L²} ≤ C_comp·(1 + ∫₀^{t1}G du)·exp(∫₀^{t1}G du + 2|κ|t1)`,
> **`C_comp := b²( max(a,θ)/a + θ²/(2|κ|) )`.**

*Proof.* Let `ξ ∈ L²(ℱ_{t1})`, `(ν₁,ν₂) = ℐ_char[ξ]`, `e(t1) = Φ_fwd[ν]`. Split
`(x−y)² ≤ 2x² + 2y²`:

> `E[e(t1)²] ≤ ½b²∫₀^{t1}K²V²·E[ν₁²] du + ½θ²b²·E[(∫₀^{t1}K|ν₂| du)²]`   (\*)

(Itô isometry on the martingale part — with the `V` *inside* the operator, exactly as
`Φ_fwd` is defined).

**Channel (a) (martingale, `ν₁`) — pays rotation only.** `ν₁² ≤ ½(I₊²+I₋²)` (S17c). Insert
the discount: `∫K²V²E[ν₁²] ≤ ½·sup_u{K²V²/Ψ}·∫ΨE[I₊²+I₋²] ≤
½·sup_u{K²V²e^{∫_u^{t1}g}}·4(1+∫G)E[ξ²]` by X.2. Now the two identities
`e^{∫_u^{t1}g} = e^{∫_u^{t1}G}·w(u)/w(t1)` (`w` monotone — W.3b, re-verified S19d) and
**`V²w = G/a²`** (S17a) give

> `K²V²e^{∫_u^{t1}g} = K²(u)·G(u)·e^{∫_u^{t1}G} / (a²·w(t1)) ≤ e^{2|κ|t1}·Ḡ·e^{∫₀^{t1}G}/a²`

(`w(t1) ≥ 1`): the `V²`-decay has annihilated the *rotation factor's* `w(u)` exactly, and
what is paid is the forward `K²` times the tilt — one `|κ|`-cost, not two. Hence
channel (a) `≤ 2(Ḡ/a²)(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`.

**Channel (b) (drift, `ν₂`) — pays forward only.** Pathwise Cauchy–Schwarz with the
weight `wΨ`: `(∫K|ν₂|du)² ≤ (∫ K²/(wΨ) du)·(∫ wΨν₂² du)`. The second factor:
`wν₂² ≤ ½(I₊²+I₋²)` (S17d), so `E∫wΨν₂² ≤ 2(1+∫G)E[ξ²]` by X.2. The first factor:

> `K²/(wΨ) = K²·e^{∫_u^{t1}G}·(w(u)/w(t1))/w(u) = K²·e^{∫_u^{t1}G}/w(t1)`

— **the rotation factor cancels identically** — so
`∫K²/(wΨ) du ≤ e^{∫₀^{t1}G}·(e^{2|κ|t1}−1)/(2|κ|) ≤ e^{∫G+2|κ|t1}/(2|κ|)`. Hence
channel (b) `≤ (2/(2|κ|))(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`.

Assembling (\*): `E[e(t1)²] ≤ (1+∫G)e^{∫G+2|κ|t1}[b²Ḡ/a² + θ²b²/(2|κ|)]E[ξ²]`, and
`Ḡ/a² = max(a,θ)/a`. ∎

**Corollary X.4 (the certificate; PROVEN).** If
`ω²·C_comp·(1+∫₀^{t1}G)·e^{∫₀^{t1}G + 2|κ|t1} < 1` then the only (H4)-solution of the
stage-1 problem with `e₀ = 0` and the `W`-boundary is zero, hence (Theorem R.1)
`𝒦₀ = {0}` for the corresponding staged family at any horizon, including `T > τ*`.

*Proof.* `E[ξ²] = E[W̃²e(t1)²] ≤ ω²E[e(t1)²] ≤ ω²·(X.3 bound)·E[ξ²] < E[ξ²]` unless
`ξ = 0`; then `ν ≡ 0` (W.2-uniqueness), `e ≡ 0`, `Λ ≡ 0` exactly as in Theorem W.3's
endgame. ∎

**Corollary X.5 (the frontier; (i) PROVEN, (ii) PROVEN-modulo M.5(ii)'s constants,
inherited verbatim).** (i) The certificate's squared-norm rate is
`Ξ_comp = Ḡ + 2|κ|` (closed form), so its frontier fraction along the blow-up scaling
`ln(1/ω) = |κ|L + O(1)` is

> **`2|κ|/(Ḡ + 2|κ|)` — reference family `6/10 = 0.600`; with the measured
> `∫G/t1 ≈ aθ`, `6/8.00 = 0.750`** —

`> ½ ⟺ Ḡ < 2|κ|` (true at the reference family), and `< 1` always (`Ḡ > 0`), with
supremum 1 approached only as `Ḡ/|κ| → 0`. (ii) The certificate still never reaches the
blow-up horizon of any staged family in Theorem 5.2's proven window: `Ξ_comp/2 > |κ|`
strictly. **Attempt 14's ½-cap (Corollary W.5) is thereby retired as a program-level
barrier**: it was exactly the cost of paying both `|κ|`-factors, and the composition
provably pays only one. The remaining barrier is that last factor: any further progress
must show that the surviving `e^{2|κ|t1}` (channel-(a)'s rotation-via-tilt or
channel-(b)'s forward kernel) is also partially cancelled — §5's geometry and §6's
numerics say it is, but this round could not prove it.

Certificate numbers (N4, reference family): certified `t1` at `ω = 0.02`: **0.522**
(W.3 exact-`E_g`: 0.261; M.3: 0.0737) — `≈ 5.0·10³ × δ₀`; at `ω = 0.2`: 0.0293 (M.3:
0.0115; W.3: nothing); `ω`-ceiling `1/√C_comp = 0.232`; beyond-τ\* reference point
(`t1 = 1.57`, `ω = 16.484`): `log₁₀ LHS = 9.78` — fails, as it must.

---

## 5. The extremizer geometry: Theorem X.6 and the twisted-parity lemma

### 5.1 Theorem X.6 — Φ_fwd's norm is deterministic-drift-channel

**Theorem X.6 (PROVEN).** With `‖K‖₂² := ∫₀^{t1}K² du = (e^{2|κ|t1}−1)/(2|κ|)`:

> `½θb·‖K‖₂ ≤ ‖Φ_fwd‖ ≤ (¼b²C₁² + ¼θ²b²‖K‖₂²)^{1/2}`,

the lower bound attained on the deterministic drift-channel element `ν* = (0, K/‖K‖₂)`
(for which `Φ_fwd[ν*]` is the deterministic constant `−½θb‖K‖₂`).

*Proof.* Upper: `‖Φν‖ ≤ ½b(∫(KV)²Eν₁²)^{1/2} + ½θb(E(∫K|ν₂|)²)^{1/2} ≤
½bC₁‖ν₁‖ + ½θb‖K‖₂‖ν₂‖` (X.1(i); pathwise Cauchy–Schwarz in time), and Cauchy–Schwarz on
the pair. Lower: direct evaluation. ∎

So the martingale channel of `Φ_fwd` is **uniformly bounded in `t1`** — the entire
exponential content of `‖Φ_fwd‖` sits in one explicit direction: deterministic, pure-`ν₂`,
`K`-profiled, i.e. concentrated where the forward kernel is largest (early `u`). (This
already sharpens Lemma M.3c structurally: M.3c's `C_e = ½b²e^{2|κ|t1}max(1,θ²t1)` paid the
forward cost in both channels because it bounded `V ≤ 1` and `K ≤ e^{|κ|t1}` separately —
X.1 shows the martingale channel never pays it at all.) Numerically (N2b): the tree
operator's top input singular vector equals the deterministic-`K` `ν₂`-profile to
`1.0000`.

### 5.2 Lemma X.5 — twisted parity: half of `ℐ_char`'s domain cannot see that direction

**Lemma X.5 (PROVEN; machine check N2c).** Let `S` be the driver flip (`B ↦ −B`; on the
tree, the global path-sign flip). Decompose `L²(ℱ_{t1}) = L²_{even} ⊕ L²_{odd}` under
`ξ ↦ ξ∘S`. The coefficients being deterministic, the map
`(Λ̃₁, Λ̃₂, ν̃₁, ν̃₂) := (−Λ₁∘S, +Λ₂∘S, +ν₁∘S, −ν₂∘S)` sends solutions of the
`(Λ, ν)`-system with terminal `(ξ, 0)` to solutions with terminal `(−ξ∘S, 0)`. Hence by
uniqueness:

> for `ξ` **odd**: `Λ₁` odd, `Λ₂` even, `ν₁` even, **`ν₂` odd — so `E[ν₂(u)] ≡ 0`**;
> for `ξ` **even**: all four parities flip — so `E[ν₁(u)] ≡ 0`.

*Proof.* `dΛ̃₁ = −(m₁₂ν₂∘S dt + ν₁∘S d(B∘S)) = m₁₂(−ν₂∘S)dt + (ν₁∘S)dB = m₁₂ν̃₂ dt +
ν̃₁ dB` (using `d(B∘S) = −dB`), and `dΛ̃₂ = m₂₁ν₁∘S dt + ν₂∘S d(B∘S) = m₂₁ν̃₁ dt +
ν̃₂ dB`; terminals `(−ξ∘S, 0)`. For odd `ξ`, `−ξ∘S = ξ`, so by uniqueness (Pardoux–Peng
class, as in W.2) `Λ̃ = Λ`, `ν̃ = ν`, which is exactly the displayed parity table; the
even case likewise with `ξ̃ = −ξ`. The mean of an odd variable vanishes. ∎

**Corollary (the overlap answer, exact part).** `⟨ℐ_char[ξ], ν*⟩ = 0` for **every** odd
`ξ` and every deterministic `ν₂`-profile `ν*` — `Φ_fwd`'s extremal direction (X.6) is
orthogonal to `ℐ_char`'s image of half its domain, *exactly*. Machine check (N2c):
`ℓ_det(odd ξ) ~ 10⁻¹⁹⁻²⁰`, and `max_k|E[ν₂]| ~ 10⁻¹⁹` on odd data,
`max_k|E[ν₁]| ~ 10⁻¹⁷` on even data — all exact zeros; on even data
`ℓ_det ~ 10⁻²⁻³` — nonzero, as the lemma allows.

**The even-sector suppression (exact mechanism, quantitative claim NUMERICAL).** On the
even sector the deterministic `ν₂`-channel is open but feeds only through `Λ₂`, whose
*only* source is `m₂₁ν₁ = −aVν₁`: every unit of deterministic `ν₂` costs a factor
`aV ≤ aV(t1) = a/(1−½bc̄)` (`= 1.82·10⁻²` at the reference family) — one more appearance
of the `1/ρ` round-trip suppression, this time inside `ℐ_char` itself. Measured
(N2c): even-sector `E[ν₂]`-components sit 2–3 orders below the field scale, matching
`aV(t1)` times an `O(1)`–`O(10)` amplification.

### 5.3 What the composition actually does (NUMERICAL), and the honest sharpness state

Measured rates (N1, n = 10, fit over `t1 ∈ [1.5, 3]`; stable to ±0.07 across
n = 8, 10, 11):

| quantity | measured rate | certified/proven bound |
|---|---|---|
| `‖ℐ_char‖` | 2.67 | `(∫G/t1 + 2\|κ\|)/2 = 4.00` (W.3a) |
| `‖Φ_fwd‖` | 3.12 | `\|κ\| = 3` + discretization bias (§6) |
| `‖Φ_fwd∘ℐ_char‖` | **3.27** | **4.00 (Theorem X.3)**; product of certified: 7.00 |
| deficit `r_I + r_F − r_comp` | **2.52** | ≥ 3.00 − 0 (proven: ≥ one `\|κ\|` saved) |

Reading. (i) The proven Theorem X.3 captures the channel-level cancellation exactly (one
`|κ|`-cost saved: 7 → 4); the measured composition is *stronger still* (`≈ 3.2 ≈ |κ|`),
i.e. the composition grows at essentially `Φ_fwd`'s rate alone, with `ℐ_char`'s
tilt-amplification almost entirely orthogonal to what `Φ_fwd` amplifies — the geometric
disjointness of §5.1–5.2 in action. (ii) The measured composition's top vector (N2):
input concentrated in Walsh degrees 2+4 (even sector — as Lemma X.5 requires for the
deterministic output channel to be reachable), output 99.9% deterministic; the chaos-1
restriction carries only 3% of the norm. (iii) `‖ℐ_char‖`'s own measured rate 2.67 sits
strictly between the pure-tilt value `(∫G/t1)/2 ≈ 1` and the certified 4 — the rotation
cost inside `ℐ_char` alone is real but partially slack; the composition then discards
most of what is real. **Whether the true composed rate is exactly `|κ|` (the certificate
frontier would then approach the blow-up horizon itself as prefactors permit) or
`|κ| + δ` with `δ > 0` is OPEN — the new sharp residue** (the ±0.1-level numerical
excess over `|κ| = 3` is within the known discretization bias, §6, and cannot decide
`δ`). What is *proven* is `δ ≤ (Ḡ − 0)/2 + 0` from X.3, i.e. `r_comp ≤ (Ḡ+2|κ|)/2`; what
is measured says the truth is close to the bottom of that range.

### 5.4 σ_min(I − 𝒯) in the operator form (NUMERICAL; N5)

As a by-product, the W.2′ operator form was discretized directly (this executes attempt
14's checklist item 7 in substance): `σ_min(I − 𝒯)` with the true `U_F` weight, in the
probability-weighted norm, at `t1 ∈ [1.0, 2.0]` spanning `L* = 1.57` (i.e.
`T ∈ [2.5, 3.5]` spanning `τ* ≈ 3.07`):

| `t1` | 1.00 | 1.30 | 1.57 | 1.80 | 2.00 |
|---|---|---|---|---|---|
| n = 8 | 0.729 | 0.419 | 0.145 | 0.042 | 0.0146 |
| n = 10 | 0.774 | 0.482 | 0.196 | 0.076 | 0.0359 |

`σ_min` **increases under refinement at every tested `t1`**, including at and beyond the
blow-up horizon — `1 ∈ spec_p(𝒯)` shows no sign of forming. This is a new, cleaner-
normalized independent probe pointing the same way as rounds 9–11's ratio/chaos
diagnostics (no branch-(i) kernel forming for this family), and is reported as
corroboration, not proof.

---

## 6. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a15_symbolic.py` | S17 channel-weight identities (sympy); S18 the X.1 cancellation bounds on the exact frozen flow (dense grid, 20 `(t1, c̄)` combinations); S19 discount/exact-integration identities + `w`-monotonicity | `a15_symbolic_out.txt` (ALL CHECKS PASSED) |
| `a15_composition.py` | weighted tree discretizations of `ℐ_char`, `Φ_fwd`, composition; N1/N1b norm sweeps and rate fits (n = 8, 10, 11); N2/N2b/N2c alignment, parity, and chaos diagnostics; N3 X.2 validity check; N4 certificate arithmetic and comparison table; N5 `σ_min(I−𝒯)` sweep | `a15_composition_out.txt` |

**Honest notes.**

- All numbers quoted in this note were produced by direct foreground runs of the two
  committed scripts and appear verbatim in the committed output files. No background
  jobs; no interactively-produced-then-quoted numbers (the two exploratory probes run
  during development — the range-orthogonality and parity-functional tests — were
  promoted into the committed script as N2c before being quoted).
- **Known upward discretization bias in the measured rates.** The tree forward map uses
  left-endpoint values of `K(u)` per step; since `K` varies by `e^{2|κ|dt}` per step
  (`= e^{1.8}` at `n = 10, t1 = 3`), the discrete `‖K‖₂²` overshoots the continuum by a
  factor `≈ 2.16` there (`√· ≈ 1.47`), which reconciles the measured
  `‖Φ_fwd‖ = 9716` with the continuum band `[6616, 6618]` of Theorem X.6 and explains
  the measured `r_F = 3.12 > |κ| = 3`. The same bias inflates `r_comp` by a comparable
  `≲ 0.1`. Rate *differences* (the deficit) are less affected; no conclusion in this
  note depends on the second decimal of any measured rate.
- The X.2 validity check (N3) uses random terminal data, which is far from extremal —
  the 0.025 headroom is a validity statement, not a sharpness statement.
- N5's `σ_min` values are not comparable in magnitude to attempt 9's (different
  operator normalization — a9's harness measured the residual-equation operator, this
  round measures `I − 𝒯` in the weighted norm); the informative content is the n-trend
  and the absence of a forming singularity, which agree with rounds 9–13.
- The `0.750` exact-numeric frontier uses the measured `∫G/t1 ≈ 2.00` along the
  reference trajectory (S18 info line; a14 N1 found the same 2.01); it is a property of
  this family's trajectory — the theorem is the closed-form `0.600` and the universal
  `> ½ ⟺ Ḡ < 2|κ|`, `< 1` always.

---

## 7. Consequences for OP-A, and honest self-assessment

### 7.1 Status

> Beyond τ\*, for the staged family, the open region is unchanged in kind (attempt 12's
> two subsectors), but the certificate program's calibration moved twice in one round:
> the answer to attempt 14 §7.3's disjoint-norms question is **"partially disjoint —
> provably"**: the composition `Φ_fwd ∘ ℐ_char` cancels exactly one of the two
> `|κ|`-costs (Theorem X.3 — each channel pays one `e^{2|κ|t1}`, never both, because the
> same frozen flow's `1/ρ` and `1/w` decays pointwise cancel the forward kernel:
> Theorem X.1), so the certified frontier fraction rises from `0.375/0.428` to
> **`0.600/0.750`**, and attempt 14's ½-cap is retired as a program barrier
> (Corollary X.5). The extremizers do not merely fail to coincide — `Φ_fwd`'s
> exponential direction (deterministic drift-channel, Theorem X.6) is *exactly*
> orthogonal to `ℐ_char`'s image of the entire odd sector (Lemma X.5, an exact twisted-
> parity symmetry) and `aV(t1)`-suppressed on the even sector; numerically the
> composition grows at essentially `Φ_fwd`'s rate alone (deficit 2.52 of a possible
> 3.00+). What is *not* achieved: the last `e^{2|κ|t1}` is not cancelled (proven bound
> `Ξ_comp = Ḡ + 2|κ|`), so the certificate still cannot reach any blow-up horizon —
> frontier `< 1` universally — and no multiplicity, and no non-existence beyond the
> certificate's reach, is established. **OP-A remains open.**

### 7.2 What moved

- **New (the round's core):** Theorems X.1–X.3 + Corollary X.4/X.5 — the first
  composed-operator (interference) certificate in this thread; rate
  `Ξ: 74 → 40 → 16 → 10` (closed form; per-`t1` exact `14.01 → 8.00`); frontier
  `0.081 → 0.150 → 0.375 → 0.600` (exact-numeric `0.428 → 0.750`); certified `t1` at
  `ω = 0.02`: `0.074 → 0.136 → 0.261 → 0.522`. The ½-cap of Corollary W.5 is retired
  one round after it was proven — it was a property of the product-of-norms certificate,
  not of the program.
- **New:** Theorem X.6 (structure of `Φ_fwd`'s norm — martingale channel uniformly
  bounded, all exponential content in one explicit deterministic direction) and Lemma
  X.5 (the twisted-parity intertwining — an exact symmetry of the linearized system not
  previously observed in 14 rounds; its `E[ν₂] ≡ 0`-on-odd /`E[ν₁] ≡ 0`-on-even
  consequence is what makes the extremizer disjointness *exact* on half the space).
- **New (numerical):** the measured norm-rates of the three operators and the
  interference deficit 2.52; the composition's top-vector chaos/parity structure; the
  `σ_min(I−𝒯)` refinement-trend probe at and beyond τ\* (consistent with rounds 9–13's
  "no kernel forming").
- **Sharpened residue:** attempt 14 §7.3(1) is answered; its successor is strictly
  sharper: *is the true composed rate exactly `|κ|`* (measured `3.27` with known upward
  bias vs proven ceiling `4.00`)? Equivalently: can the surviving `e^{2|κ|t1}` be
  partially cancelled by exploiting Lemma X.5's parity obstruction and the
  `aV`-suppression *inside* an estimate (both are currently used only as diagnostics)?
  If yes to the full extent, the certificate frontier approaches the blow-up horizon
  itself and the beyond-τ\* kernel question for near-threshold staged families would
  close affirmatively (no kernel); this round could not do it, and does not claim it.
- **Unchanged:** both H.7 subsectors OPEN; the equilibrium-realisation gap (attempt 8
  §5.5); `(Q3)`; attempt 2 §4.4's borderline sliver; the Markov-throughout blow-up
  families (outside R.1's scope, hence outside everything here); OP-B.

### 7.3 Honest self-assessment

**What I am confident in.** X.1 is four lines of monotone calculus on the exact closed
form, grid-checked at 20 parameter combinations. X.2 is Lemma W.3a's own (twice-verified)
identity chain with one new, elementary move (the discount `Ψ` with `Ψ′ = gΨ`, making
the Grönwall term cancel identically instead of being integrated crudely); its constant
was validated numerically. X.3's two channel estimates each use one identity (S17a's
`V²w = G/a²`; the literal cancellation `w(u)/w(u)`) plus X.2 — every step is displayed.
X.6 is Itô isometry + Cauchy–Schwarz + a direct evaluation. Lemma X.5's proof is a
two-line uniqueness argument whose discrete shadow was verified to `10⁻¹⁹⁻²⁰` on random
data *before* the continuum proof was written (the numerics found it; the proof
explains it).

**Where a verifier should push hardest.**
1. **X.3's channel (b) Cauchy–Schwarz**: the weight `wΨ` must be the same in both
   factors and the `w(u)`-cancellation in `K²/(wΨ)` is the load-bearing line — re-derive
   it and confirm `w(t1) ≥ 1` (needs `c̄ ≤ 0`, `θ ≥ 0`) is where the standing signs
   enter.
2. **X.2's differential form**: absolute continuity of `F` and the a.e. identity
   `Q = F′ + GF − 2γE(R₊−R₋)²` — this is W.3a's integral identity differentiated;
   confirm no boundary term is lost and that `Ψ(0)F(0) ≥ 0` is dropped with the right
   sign.
3. **Lemma X.5's discrete/continuum match**: the tree convention (children interleaved,
   `[0::2]` down / `[1::2]` up; flip = bitwise complement) against the continuum flip —
   the machine zeros make an implementation error unlikely, but the conventions
   deserve one independent trace.
4. **The measured rates**: rerun N1 with a midpoint (or exact per-interval) `K`-rule to
   reduce the documented left-endpoint bias, and check whether `r_comp` moves toward
   `|κ| = 3` (prediction: yes, by `≈ 0.05–0.1`) — this bears on the new residue, not on
   any proven claim.
5. **Scope discipline**: confirm the note nowhere claims the certificate reaches a
   blow-up family (X.5(ii) forbids it), nowhere claims the measured `r_comp ≈ 3.2` as a
   theorem, and nowhere extends anything to the Markov-throughout families.

**The one place I would bet against myself.** The constant `C_comp` (a factor-2-level
audit of the channel split could shave or cost a factor `≤ 2` — moving the `ω`-ceiling,
not the rate; the rate `Ξ_comp = Ḡ + 2|κ|` is pinned by two independent identities and
the N1 measurements sit strictly below it). A rate-level error would have to survive
S17–S19's machine checks *and* the measured `r_comp = 3.27 < 4.00` consistency — I
consider that effectively excluded.

**What is numerical only.** §5.3–5.4 and §6 in their entirety; the `0.750` exact-numeric
frontier; the deficit 2.52; the `σ_min` trends. No theorem rests on numerics.

---

## 8. Verification checklist for the adversarial pass

1. Re-run both scripts (foreground, ≈ 3 min total); confirm bit-for-bit reproduction.
   Re-derive X.1 by hand (the monotone function `f(x) = x/(1 + (ab/|κ|)(x−1))` and the
   `φ`-split); re-derive S17a (`V²w = G/a²`) from `w = φρ/a`, `G = aφV`.
2. Attack X.2 per §7.3 item 2; attack X.3 per item 1. Then check the assembly constants
   (`½b²·2(Ḡ/a²)` and `½θ²b²·(2/(2|κ|))` into `C_comp`).
3. Re-derive Lemma X.5 and check the intertwining signs by substituting the four
   components explicitly (the `(−,+,+,−)` pattern is forced; try `(+,−,−,+)` — it must
   fail on the terminal condition).
4. Independently re-measure the three operator norms with a different discretization
   (midpoint `K`-rule, or a PDE/Feynman–Kac solve as round 14's verifier #1 built for
   the (R±) system) and re-fit the rates; adjudicate the `r_comp → |κ|?` question one
   resolution level further.
5. Probe X.6's upper bound against the measured `‖Φ_fwd‖` *after* correcting the
   left-endpoint bias (the continuum band `[6616, 6618]` at `t1 = 3` should then be
   respected; §6 documents the reconciliation at the current bias).
6. Check Corollary X.5's claim structure: `> ½ ⟺ Ḡ < 2|κ|` and the honest statement
   that this retires W.5's cap *as a program barrier* while W.5 itself remains true of
   the W.3 certificate.
7. Literature guard: (a) confirm the searches of §0 item 7 (joint extremizers of
   composed operators; composed Girsanov tilts) found nothing pre-empting — the specific
   things to look for are an interference/angle-improved submultiplicativity bound for
   composed integral operators on Wiener space, and any parity-graded obstruction to
   norm attainment of BSDE solution maps; (b) the twisted-parity lemma is elementary —
   check whether it appears in the linear-FBSDE literature (Yong's mixed
   initial-terminal papers are again the natural place).

---

## Citations (checked against primary sources as noted)

- Attempts 1–14 of this thread and their verifications, as cited inline. Load-bearing
  imports, all previously adversarially verified: attempt 9 Theorem R.1; attempt 13
  Lemma M.0 / Lemma M.3b / Lemma M.3c / the S9 identities; attempt 14 Theorem W.1
  (Riemann invariants), Theorem W.2 (well-posedness of the (R±) pair, Pardoux–Peng
  class), Proposition W.2′ (the operator form; both verifications), Lemma W.3a (the
  completed-square identity chain, whose differential form X.2 uses), Lemma W.3b
  (`w`-monotonicity and the log-ratio), Corollary W.5 and §7.3 (the question this round
  answers).
- É. Pardoux, S. Peng, Systems & Control Letters 14 (1990) — cited-standard
  well-posedness for the linear BSDE systems (as in attempt 14; the estimates used are
  re-proved self-contained).
- G. Liang, A. Lionnet, Z. Qian, arXiv:1011.3228 — re-confirmed this round as the
  nearest BSDE-side prior art for measure-change methods; contains neither the
  channel-split cancellation nor any composed-tilt interference bound.
- Fresh searches this round (WebSearch, 2026-08-18): "operator norm of composition vs
  product of norms / joint extremizer" (norm-attaining composition operators on
  Segal–Bargmann spaces, arXiv:2402.15482, is the closest hit — different setting, no
  interference bound); "composed Girsanov exponential tilt operator norm FBSDE" (returns
  the standard Girsanov-for-BSDE line, incl. arXiv:1011.3228). Nothing found that
  supplies or pre-empts X.1–X.6.

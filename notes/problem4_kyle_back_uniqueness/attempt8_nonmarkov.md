# Problem 4, Attempt 8 — non-Markov solutions: uniqueness of the Riccati field, and where the non-Markov question actually lives

**Date:** 2026-08-06. **Status:** attempt (pre-verification). Labels PROVEN /
PROVEN-modulo (cited-standard or explicitly flagged hypothesis) / NUMERICAL / OPEN, as in
attempts 1–7. Code (all new this round, in `research/problem4_kyle_back/`):
`a8_symbolic.py` (sympy verification of Lemmas 2.1 and 2.2, the two lemmas that compose
into Theorem 2.4, at both freeze points → `a8_symbolic_out.txt`), `a8_uniqueness.py`
(non-recombining path-dependent tree: Lemma 2.1/2.2 convergence, the discrete second root,
the branch-flip multiplicity hunt, Theorem 4.2's growth constants and horizon, the Picard
map → `a8_uniqueness_out.txt`).

**Task, as handed over by attempt 7 and its adversarial verification.** Decide whether a
genuinely non-Markov (path-dependent) object can break, or rescue, the architecture.
Attempt 7 §7.2 and its verifier both named the same load-bearing residue:

> **(R)** *uniqueness of the Riccati solution* — for Markov coefficient data, is the
> Markov decoupling field the only bounded solution of (Q) with ess inf ρ > 0?

and the verifier sharpened it with [QZ]'s own abstract ("the unique equilibrium may not be
Markovian, indicating that the PDE approach cannot work in this case").

---

## 0. Summary of results

**Direction pursued: (a), and it closes.** The round's headline is a four-line theorem
that has been available since attempt 6 and that nobody assembled, because its two
ingredients were introduced in different rounds for unrelated purposes.

1. **(Theorem 2.4 — the admissible Riccati solution is UNIQUE; PROVEN, no Markov
   hypothesis anywhere.)** Compose **attempt 6 Lemma 2.2** (a Riccati field *manufactures*
   a solution of the linear system (F)+(B±) with a strictly positive forward flow
   `e^{t,x}`) with **attempt 5 Theorem 5.3's verification computation** (for *any*
   solution of (F)+(B±) and *any* admissible field, `Λ := (δ_Y − Ue, σ_Y − We)` solves a
   linear BSDE with bounded coefficients and zero terminal value, hence `Λ ≡ 0`). Feeding
   field #2's manufactured solution into field #1's verification identity gives
   `(U′ − U)e′ ≡ 0` with `e′ > 0`, i.e. `U ≡ U′`, `W ≡ W′`, `û ≡ û′`, `ŵ ≡ ŵ′`. Attempt 5
   applied its verification only at `e_0 = 0`; attempt 6 built its generation lemma only to
   feed a Girsanov representation. The composition is the missing uniqueness proof.
   Scope: the bounded class `(U,W,û,ŵ) ∈ L^∞`, `ess inf ρ > 0`, which is exactly (E)'s own
   class. **No sign hypothesis (H3) is used.**

2. **(Corollary 2.6 — (E) is FALSE outright, not merely for Markov fields; PROVEN.)**
   Attempt 7 Theorem 5.2 exhibits admissible coefficients (Θ = 2, L₁ = 4) whose *Markov*
   field ceases to exist beyond τ\* ≈ 3.07. Theorem 2.4 upgrades that to: **no bounded
   solution of (Q) with ess inf ρ > 0 exists on [0,T] at all**, Markov or not — a bounded
   non-Markov solution would agree with the Markov field on every terminal window where the
   latter exists, and would therefore have to be unbounded. So round 7's single load-bearing
   residue **(R) is closed, in the direction that confirms and strengthens round 7's
   negative result**: the decoupling-field architecture cannot be rescued past τ\* by
   leaving the Markov class.

3. **(Corollary 2.7 — the ASYMMETRIC freeze; PROVEN.)** Carrying the extra
   `b₀ e dB` term of attempt 2 §3 Remark 4 through the derivation gives a modified Riccati
   system (Q^{b₀}) with `D = (û + b₀U)V`, `S = (λ + b₀)W + ŵ`, `λ = ½βD`, and
   `u = AU + ᾱ(2−S) − (λ+b₀)û`, `w = AW − ᾱD − (λ+b₀)ŵ`. Symbolically
   (`a8_symbolic.py`) the generation lemma and the verification identity **both hold
   verbatim**, and — the surprise — with the b₀-corrected definitions of
   `ν₁ = ρd − e(û+b₀U)` and `μ = s − Se` the drift matrix **M is literally the same
   matrix as at the symmetric freeze: b₀ cancels out of it completely.** Hence Theorem 2.4,
   attempt 5 Theorem 5.3 and attempt 6 Theorem 2.3 all transfer to the asymmetric freeze
   unchanged. That removes "the asymmetric freeze" from the residue list, where it has sat
   since attempt 2.

4. **(§3 — the task's premise, corrected; PROVEN, and not new.)** The brief for this round
   states that every uniqueness theorem so far "assumes the candidate competing equilibrium
   also has a Markov decoupling field". **That is not so.** Attempt 5 Theorem 5.3
   quantifies over *every* solution of (F)+(B±) in the class (H4) — progressively
   measurable, ℍ², nothing more. I re-derived its computation by hand and symbolically
   (`a8_symbolic.py` L2, both freezes, four residuals identically 0): no adaptedness,
   determinism or Markov property of the *competitor* is used anywhere. So the literal
   question the brief asks — *could a second, path-dependent equilibrium exist at a horizon
   where the Markov field exists?* — was already answered **NO** in rounds 5–6. What is
   genuinely open is a different, third question, isolated in §3.3.

5. **(Theorem 4.2 — a family-uniform existence horizon; PROVEN.)** For every admissible
   *adapted* coefficient family (no Markov, no (H3)) the 2-d quadratic system (Q) has a
   solution with `‖(U,W)‖_{𝒮^∞} ≤ r` and `‖(û,ŵ)‖_{BMO} ≤ R` on every interval of length
   `δ ≤ δ₀(Θ, L₁)`, with `r = 2C₁δ`, `R = √2 r`, and `δ₀` the explicit minimum of five
   conditions in the growth constants `C₁ = 4Θ + 2Θ²/L₁`, `C₂ = 5Θ`, `C₃ = 3L₁/2`,
   `L_Y = max(2K̄, 8ΘL₁, 3L₁²)`. Proof: a Banach fixed point in `𝒮^∞ × BMO` — self-map and
   contraction both written out in full, no cited theorem. Combined with Theorem 2.4 this
   gives, for the first time in this thread, an **unconditional** statement: every
   admissible family has a well-defined *maximal* existence horizon
   `τ\*(family) ∈ [δ₀, ∞]`, and rigidity holds at every `T < τ\*`. This closes the specific
   gap the round-7 verifier's DOWNGRADE (3) flagged ("no explicit *uniform* lower bound is
   extracted here … `τ\* ≳ c/(ΘL₁)` … is proven nowhere"). Honest scoping: for `Θ ≤ L₁`,
   `δ₀ ≥ 1/(2400(Θ+L₁)²)`, and at Θ = L₁ = 1 this is `4.2·10⁻⁴` against [QZ]'s own
   `δ\* ≈ 5.2·10⁻³`. **δ₀ does not beat [QZ]'s uniqueness horizon and is not claimed to.**
   What it supplies that [QZ] does not is a horizon on which a bounded *decoupling field*
   provably exists — the hypothesis every result in attempts 5–7 needs and none of them
   verified.

6. **(§5 — direction (b): no counterexample is constructible from here, and the only
   remaining opening is located precisely.)** At any `T < τ\*(family)` multiplicity is now
   *provably* impossible against arbitrary path-dependent competitors. So a counterexample
   must live at `T ≥ τ\*`. **Theorem 5.1 (PROVEN, elementary)** is the resulting dichotomy:
   if the field fails on `[t,T]` then *either* the homogeneous problem has a nonzero
   solution (multiplicity — OP-A false for that family) *or* the inhomogeneous problem
   `e_t = x ≠ 0` is unsolvable in the class (which says nothing about equilibrium
   uniqueness). Attempt 7 proves the field fails; it does not say which branch. §5.3 shows
   the finite-dimensional analogue of this dichotomy always resolves the *first* way
   (blow-up of a Riccati decoupling matrix at a conjugate point *is* a nontrivial kernel of
   the two-point boundary value problem), which makes this the sharpest counterexample
   target the thread has ever had — and §5.4 gives the one piece of structural evidence
   pointing the *other* way (the measured mechanism is an *explosion* of the forward flow
   Φ, `A → −∞`, not a degeneracy of it). **This is not settled here and is flagged as the
   round's hand-over.**

7. **(§6 — direction (c): what [QZ]'s "may not be Markovian" caveat costs.)** Precisely
   one thing, and it is not what it looks like. The caveat does *not* touch the rigidity
   engine (item 4). It bites at exactly one place: if the competitor is path-dependent then
   the chord-slope coefficient family `(ᾱ, β, θ̄)` is path-dependent, so attempt 7's
   blow-up analysis — which is a PDE statement about the system (N) — does not apply to it,
   and the horizon `τ\*(family)` is not computable by any tool in this thread. Theorem 4.2
   is exactly the instrument that neutralises the caveat on `[0, δ₀]`, because it needs no
   PDE. Above δ₀ the caveat is live and is a genuine gap.

**Nothing in attempts 1–7 is refuted.** One framing correction (item 4) and one hypothesis
removal (item 3). Attempt 7's headline is confirmed and strengthened by item 2.

---

## 1. Setup

### 1.1 The system and hypotheses

Attempt 4 §1.1 / attempt 5 §1.1 / attempt 6 §1.1 / attempt 7 §1.1, at the N = 2 freeze, in
`e := v·ΔX`, `d := ΔZ¹ − ΔZ²`, `s := ΔZ¹ + ΔZ²`, `δ_Y := ΔY¹ − ΔY²`, `σ_Y := ΔY¹ + ΔY²`:

> **(F)**  de = (b₀e + ½β d) dB − (κ e + ½θ̄β s) dt,  e₀ = 0
> **(B−)** dδ_Y = −ᾱ(s − 2e) dt + d dB,  δ_Y(T) = 0
> **(B+)** dσ_Y = −ᾱ d dt + s dB,  σ_Y(T) = 0,  κ := θ̄(θ̄ − β).

`b₀ ≡ 0` is the **symmetric freeze** (attempts 2–7). `b₀` bounded progressively measurable
is the **asymmetric freeze** (attempt 2 §3 Remark 4, attempt 4 Corollary 2.4). Everything
below is stated for general `b₀` and specialises at `b₀ = 0`.

**(H1)** ᾱ, β, θ̄ (and b₀) progressively measurable on 𝔽^B, |ᾱ| ≤ Θ, β ∈ [0, L₁],
|θ̄| ≤ Θ, |b₀| ≤ B₀; hence |κ| ≤ K̄ := Θ(Θ + L₁). **(H2)** β ≥ 0. **(H3)** ᾱ ≥ 0
(no-bluffing). **(H4)** d, s ∈ ℍ²; e, δ_Y, σ_Y continuous adapted with e ∈ 𝒮².

**Nothing in this round assumes ᾱ, β, θ̄ are deterministic, Markov, or anything beyond
(H1).** (H3) is used **only** where explicitly said (it is not used in §2, §4, or §5).

### 1.2 The Riccati system

Decoupling ansatz δ_Y = U e, σ_Y = W e, dU = u dt + û dB, dW = w dt + ŵ dB,
U_T = W_T = 0. Matching the Itô decompositions (re-derived in §2.1) gives

> ρ := 1 − ½βU, V := 1/ρ, **D := (û + b₀U)V**, λ := ½βD,
> **S := (λ + b₀)W + ŵ**, A := κ + ½θ̄βS,
> **(Q^{b₀})** u = A U + ᾱ(2 − S) − (λ + b₀) û,  w = A W − ᾱ D − (λ + b₀) ŵ.

At b₀ = 0 this is attempt 5/6/7's (Q) verbatim (`D = ûV`, `S = λW + ŵ`,
`w = AW − ᾱûV − λŵ`).

**Definition 1.1 (admissible Riccati solution).** A quadruple (U, W, û, ŵ), progressively
measurable, with U, W continuous, **(U, W, û, ŵ) ∈ L^∞**, solving (Q^{b₀}) on [t₀, T] with
U_T = W_T = 0 and **ρ₀ := ess inf |ρ| > 0**.

Two remarks on the class. (i) It is exactly the class in which attempt 5 Theorem 5.3
operates and exactly the class in which (E) is posed (attempt 7 §1: "(U, W, û, ŵ) bounded
and ess inf ρ > 0"). (ii) I have written `ess inf |ρ| > 0`, not `ess inf ρ > 0`: **the sign
of ρ is irrelevant to every argument in §2 and §3** — what they need is that V = 1/ρ be
bounded. Under (H1)–(H3), attempt 6 Theorem 2.3 gives ρ ≥ 1 anyway, so the two definitions
coincide there; dropping the sign matters in §5, where the object of interest is a ρ that
has passed through ∞.

### 1.3 Three different "non-Markov" questions

They are routinely conflated and the thread's residue lists have not separated them. They
are:

- **(Q1)** *Could the competing equilibrium be path-dependent?* — i.e. is the rigidity
  conclusion restricted to Markov solutions of (F)+(B±)?
- **(Q2)** *Could the Riccati/decoupling solution be path-dependent?* — i.e. for Markov
  coefficient data, is the Markov field the only admissible solution of (Q)? (= round 7's
  residue (R).)
- **(Q3)** *What happens when the coefficient family itself is path-dependent?* — i.e. the
  chord-slope data `(ᾱ, β, θ̄)` built from a Markov and a non-Markov equilibrium.

§2 answers **(Q2): NO**. §3 records that **(Q1)** was answered **NO** in round 5 and was
never a gap. §5–§6 show that **(Q3)** is the one that is actually open, and locate it
exactly.

---

## 2. The Riccati solution is unique

### 2.1 Lemma A: a field manufactures a system solution

**Lemma 2.1 (PROVEN; attempt 6 Lemma 2.2, extended to b₀ ≠ 0).** Let (U, W, û, ŵ) be an
admissible Riccati solution on [t, T] and let x ∈ ℝ. Let e = e^{t,x} solve

> de = e[(b₀ + ½βD) dB − A dr],  e_t = x,

so that, D, A being bounded,

> **e^{t,x}_r = x · exp( ∫_t^r (b₀+½βD) dB − ∫_t^r [A + ½(b₀+½βD)²] dr' ) ,
> hence sign(e_r) ≡ sign(x) and e^{t,x} ∈ 𝒮^p for every p < ∞.**

Put δ_Y := Ue, σ_Y := We, d := De, s := Se. Then (e, δ_Y, σ_Y, d, s) solves
(F)+(B−)+(B+) on [t,T] with e_t = x, δ_Y(T) = σ_Y(T) = 0, and lies in the class (H4).

*Proof.* Itô's product rule, with `d⟨U,e⟩ = û(b₀+½βD)e dr`, `d⟨W,e⟩ = ŵ(b₀+½βD)e dr`.

*(F):* `(b₀e + ½βd) = e(b₀ + ½βD)` ✓; `−(κe + ½θ̄βs) = −e(κ + ½θ̄βS) = −eA` ✓.

*(B−):* `d(Ue) = e[(−AU + u + (λ+b₀)û) dr + (U(b₀+½βD) + û) dB]`.
Drift: `−AU + u + (λ+b₀)û = ᾱ(2−S)` by (Q^{b₀}), and `eᾱ(2−S) = −ᾱ(s − 2e)` ✓.
Integrand: `U(b₀+λ) + û = (b₀U + û) + λU = (b₀U+û)(1 + ½βUV) = (b₀U+û)(ρ + ½βU)V
= (b₀U+û)V = D` (using ρ + ½βU = 1), so the integrand is `De = d` ✓.

*(B+):* `d(We) = e[(−AW + w + (λ+b₀)ŵ) dr + (W(b₀+½βD) + ŵ) dB]`.
Drift `−AW + w + (λ+b₀)ŵ = −ᾱD` by (Q^{b₀}), giving `−ᾱDe = −ᾱd` ✓.
Integrand `W(b₀+λ) + ŵ = S` by definition, giving `Se = s` ✓.

Terminal values vanish because U_T = W_T = 0. Class (H4): D, S ∈ L^∞ and e ∈ 𝒮^p give
d, s ∈ ℍ² and e ∈ 𝒮². ∎

**Machine check.** `a8_symbolic.py` L1: the six residuals (drift and integrand of each of
(F), (B−), (B+)) are **identically 0** in the free symbols (U, W, û, ŵ, e, ᾱ, β, θ̄, b₀),
at b₀ = 0 and at b₀ free.

### 2.2 Lemma B: the verification identity, for an arbitrary system solution

**Lemma 2.2 (PROVEN; attempt 5 Theorem 5.3's computation, extended to b₀ ≠ 0).** Let
(U, W, û, ŵ) be an admissible Riccati solution on [t, T] and let (e, δ_Y, σ_Y, d, s) be
**any** solution of (F)+(B−)+(B+) on [t, T] in the class (H4) with δ_Y(T) = σ_Y(T) = 0.
Put

> **Λ₁ := δ_Y − U e, Λ₂ := σ_Y − W e,
> ν₁ := ρ d − e(û + b₀U), μ := s − S e, ν₂ := μ − ½βVW ν₁.**

Then Λ = (Λ₁, Λ₂) and ν = (ν₁, ν₂) satisfy Λ_T = 0 and

> **dΛ = M ν dr + ν dB,**  with, explicitly (V = 1/ρ),
> **M₁₁ = (β/4ρ)(U W β θ̄ − 2W ᾱ − 2û),  M₁₂ = ½Uβθ̄ − ᾱ,**
> **M₂₁ = ¼θ̄β²VW² − (ᾱ + ½βŵ)V,  M₂₂ = ½Wβθ̄,**

and **M does not contain b₀ at all**: the asymmetric freeze changes the *definitions* of
D, S, ν₁ and nothing else.

*Proof.* Itô's product rule on Ue and We against (F), then substitution of (Q^{b₀}). At
b₀ = 0 the computation is attempt 5 Theorem 5.3's, and I re-derived it by hand:
`integrand(Λ₁) = d − ½βUd − eû = ρd − eû = ν₁`;
`drift(Λ₁) = −ᾱ(s−2e) + U(κe + ½θ̄βs) − eu − ½βdû = (½θ̄βU − ᾱ)μ − λν₁` after the three
regroupings `½θ̄βU(s−Se)`, `ᾱ(Se − s) = −ᾱμ`, `λûe − λρd = −λν₁`; and symmetrically
`integrand(Λ₂) = s − ½βWd − eŵ = ν₂`,
`drift(Λ₂) = ½θ̄βWμ − (ᾱ + ½βŵ)Vν₁`. Substituting `μ = ν₂ + ½βVWν₁` gives M. ∎

**Machine check.** `a8_symbolic.py` L2 parametrises an arbitrary system solution by the
free symbols (e, ν₁, μ) — an invertible change of unknowns from (e, d, s) — and checks the
four claims: `integrand(Λ₁) − ν₁ ≡ 0`, `integrand(Λ₂) − ν₂ ≡ 0`, and, **the load-bearing
one**, `∂/∂e drift(Λ_i) ≡ 0` for i = 1, 2, i.e. *both drifts are linear in (ν₁, ν₂) with no
residual dependence on the forward variable*. All four residuals are identically 0, at
b₀ = 0 and at b₀ free, and the reconstruction `drift = Mν` is exact.

**Corollary 2.3 (PROVEN).** Under the hypotheses of Lemma 2.2, **Λ ≡ 0 and ν ≡ 0**.

*Proof.* M is bounded: its entries are polynomials in ᾱ, β, θ̄, U, W, û, ŵ, V, all of which
are in L^∞ (V by ess inf|ρ| > 0). Λ ∈ 𝒮² and ν ∈ ℍ² by (H1), (H4) and boundedness of
U, W, S, V. Itô on |Λ|² between τ and T with Λ_T = 0:

  𝔼_τ∫_τ^T|ν|² = −|Λ_τ|² + 2𝔼_τ∫_τ^T Λ·Mν ≤ 2‖M‖_∞ 𝔼_τ∫|Λ||ν|
   ≤ 2‖M‖²_∞𝔼_τ∫|Λ|² + ½𝔼_τ∫|ν|²,

(the local martingale ∫Λ·ν dB is a true martingale: Λ ∈ 𝒮², ν ∈ ℍ², BDG). Hence
𝔼|Λ_τ|² ≤ 2‖M‖²_∞ 𝔼∫_τ^T|Λ|², and backward Grönwall on τ ↦ 𝔼|Λ_τ|² (finite and
integrable) gives Λ ≡ 0, then ν ≡ 0 from the display. ∎

*(This is attempt 5 Theorem 5.3's "linear BSDE uniqueness gives Λ ≡ 0" written out; the
point of writing it out is that the argument is entirely elementary and cites nothing.)*

### 2.3 Theorem: uniqueness

**Theorem 2.4 (PROVEN).** Assume (H1)–(H2) — **not** (H3). Let (U, W, û, ŵ) and
(U′, W′, û′, ŵ′) be two admissible Riccati solutions of (Q^{b₀}) on [t₀, T] in the sense of
Definition 1.1. Then

> **U ≡ U′, W ≡ W′ on [t₀,T] (up to indistinguishability), and û ≡ û′, ŵ ≡ ŵ′
> dt⊗dℙ-a.e.**

*Proof.* Fix t ∈ [t₀, T]. Apply **Lemma 2.1** to the *primed* solution with x = 1: this
produces (e′, δ′_Y, σ′_Y, d′, s′), a solution of (F)+(B−)+(B+) on [t, T] in the class (H4)
with e′_t = 1, `δ′_Y(T) = σ′_Y(T) = 0`, and **e′_r > 0 for every r** (Lemma 2.1's
exponential formula). Apply **Lemma 2.2 and Corollary 2.3** to that solution with the
*unprimed* field as verification field. The hypotheses hold: the unprimed field is
admissible, and the primed solution is in (H4). Hence

  Λ₁ = δ′_Y − U e′ ≡ 0 and Λ₂ = σ′_Y − W e′ ≡ 0.

But `δ′_Y = U′e′` and `σ′_Y = W′e′` by construction, so `(U′ − U)e′ ≡ 0` and
`(W′ − W)e′ ≡ 0` on [t,T]. Since e′ > 0 everywhere, `U ≡ U′` and `W ≡ W′` on [t,T]; taking
t = t₀ gives it on all of [t₀,T]. Two continuous semimartingales that are
indistinguishable have the same martingale parts, so û = û′ and ŵ = ŵ′ dt⊗dℙ-a.e. ∎

**Remark 2.5 (why seven rounds did not see this).** The two ingredients were built for
unrelated purposes and never met. Attempt 5's verification computation was introduced to
prove *rigidity* and was therefore always run at `e_0 = 0`, where its conclusion is
`e ≡ 0`. Attempt 6's generation lemma was introduced to feed the per-type Girsanov
representation (its `x = 1` normalisation exists only so that `U_t = δ_Y(t)`), and its
output was immediately consumed by Lemma 2.1 of that round. Nobody ran the *verification*
of one field against the *generation* of another. The composition costs four lines and
needs no new estimate. Attempt 5 Remark 3.2 explicitly says "uniqueness is expected but is
*not* claimed here … Kobylanski's uniqueness hypotheses (∂_y f bounded) fail"; the route
above avoids quadratic-BSDE uniqueness theory altogether, because it never compares the two
solutions *as BSDE solutions* — it compares them through a third object, the linear system.

**Remark 2.5′ (novelty, stated conservatively).** *The argument is standard in kind.*
"Verify one decoupling field against the flow generated by another" is how uniqueness of
decoupling fields is proved in the FBSDE literature (Ma–Wu–Zhang–Zhang; Fromm–Imkeller),
where uniqueness of the field on its maximal interval is part of the general theory. What is
specific here is that the general theorems are formulated for FBSDEs satisfying a
Lipschitz/non-degeneracy condition on the coupling, whereas the object here is a *quadratic*
Riccati BSDE whose weight ρ is unbounded above and whose driver has a `z²`-term with an
unbounded `∂_y`-derivative — which is exactly why attempt 5 Remark 3.2 declined to claim
uniqueness and why the round-7 verifier's checklist item 10 asked whether "there is a
uniqueness theorem for the 2-d quadratic system (Q) in the bounded class that the note has
missed" and listed only *existence* results (Kobylanski, Tevzadze, Frei–dos Reis,
Xing–Žitković). The contribution is therefore the observation that this system, despite the
quadratic driver, is in the scope of the elementary linear-verification route — **not** a new
technique. A verifier should test whether a citation covers Theorem 2.4 outright; if one
does, the theorem's *label* changes to "cited-standard, newly applied", but its consequence
(Corollary 2.6) does not.

**Corollary 2.6 ((E) is FALSE outright; PROVEN, modulo attempt 7 Theorem 5.2).** Let the
coefficients be attempt 7 Theorem 5.2's admissible two-stage family (Θ = 2, L₁ = 4,
ᾱ ∈ [0,2], θ̄ ≡ 1, β ≡ 4) and let T > τ\* ≈ 3.07. Then **(Q) has no admissible solution on
[0,T]**, Markov or not.

*Proof.* Suppose (U′, W′, û′, ŵ′) were one. Its restriction to [t, T] is admissible on
[t,T] for every t. For every t with T − t < τ\* the Markov field exists on [t,T], is
bounded, and has ρ ≥ 1 (attempt 6 Theorem 2.3), so it is admissible there. Theorem 2.4
forces U′ = U^{Markov} on [t, T] for every such t, hence on (T − τ\*, T]. Attempt 7
Theorem 5.2 says `sup_x |U^{Markov}(τ, ·)| ↑ ∞` as τ ↑ τ\*, so U′ is unbounded on
(T−τ\*, T] ⊂ [0,T], contradicting Definition 1.1. ∎

*(The same argument turns any Markov-field blow-up into a genuine non-existence statement.
It is the exact converse of what one might have hoped for: the non-Markov class does not
rescue the architecture, it inherits its failure.)*

**Corollary 2.7 (the asymmetric freeze; PROVEN).** Theorem 2.4, attempt 5 Theorem 5.3 and
attempt 6 Theorem 2.3 hold verbatim at the asymmetric freeze, with (Q) replaced by
(Q^{b₀}) and the b₀-corrected D, S, ν₁.

*Proof.* Lemma 2.1 and Lemma 2.2 are proved above for general b₀ (and machine-checked);
Corollary 2.3 only uses boundedness of M, which is b₀-independent. For attempt 6 Theorem
2.3, its two inputs are Lemma 2.0/2.1 of that round — which concern (B±) only and are
untouched by b₀ — and the generation lemma, which is Lemma 2.1 above. The forward flow is
still a strictly positive exponential, which is all Theorem 2.3 uses. ∎

*(Attempt 4 Corollary 2.4 had closed only the "positivity half" of the asymmetric-freeze
residue, for the linear weight h, via an ℰ(∫b₀dB) measure change. The above closes the
whole of it at the level of the quadratic weight ρ, and does so with no measure change:
b₀ simply drops out of M.)*

**Remark 2.8 (the "other sheet" is excluded; PROVEN).** Attempt 7 Corollary 2.4(iii)
observes that the normalised system (N) continues smoothly through the face {V = 0}, so
past the blow-up there is a continuation with `V < 0`, i.e. `ρ < 0`. That continuation is
**not** an admissible Riccati solution: `V < 0` gives `U = −2(1−V)/(βV) > 0`, whereas
attempt 6 Theorem 2.3 forces `U ≤ 0` for every solution in its class — and that theorem's
hypotheses need only `|V| ∈ L^∞` (its Lemma 2.2 uses `ess inf ρ > 0` solely to make the
flow's exponent finite, which `ess inf|ρ| > 0` already does). So under (H1)–(H3):

> **no admissible solution of (Q) has ρ ≤ 0** — attempt 6 Corollary 2.5's empty interval
> `(0,1)` extends to the whole of `(−∞, 1)`.

Combined with Theorem 2.4 this closes off the natural "pass through ∞ and come back"
rescue: the branch that exists past τ\* in the normalised coordinates is not a Riccati
solution in the sense any theorem of this thread can use.

### 2.4 What Theorem 2.4 does not cover

**The BMO class.** Definition 1.1 asks for û, ŵ ∈ L^∞. Attempt 5 Corollary 5.2 works in
the larger class û, ŵ ∈ BMO. There, Lemma 2.1's flow e′ is `ℰ(∫(b₀+½βD)dB)·exp(−∫A)`;
the second factor has moments of every order for free (John–Nirenberg applied to
`exp(c√T(∫S²)^{1/2}) ≤ exp(γ∫S²)·exp(c²T/4γ)`), but the first only satisfies a
reverse-Hölder inequality `R_{p}` for exponents p in a range that shrinks as ‖D‖_{BMO}
grows, so `e′ ∈ 𝒮²` is not free. **Theorem 2.4 in the BMO class therefore carries exactly
the same (H4′)-type residue attempt 5's Theorem 4.1 carried, and is not claimed here.**
The bounded class is the one (E), attempt 5 Theorem 5.3 and attempt 6's (H5)–(H6) all live
in, and it contains the Markov field (parabolic gradient estimates — attempt 7's verifier,
precision flag (c)), so nothing in the chain is affected.

**Uniqueness of *what*.** Theorem 2.4 says two admissible solutions coincide. It says
nothing about existence (that is §4 and attempt 7), and it does not say a solution must be
Markov when the data are — it says that if a Markov one exists then it is the only one, and
if none exists then none exists in any class.

---

## 3. Rigidity was already non-Markov in the competitor

### 3.1 The statement, re-verified

**Theorem 3.1 (attempt 5 Theorem 5.3, restated; PROVEN, re-derived here).** Assume (H1).
If (Q^{b₀}) has an admissible solution on [0,T] (Definition 1.1) then the only solution of
(F)+(B−)+(B+) on [0,T] in the class (H4) is the zero one.

*Proof.* Corollary 2.3 gives Λ ≡ 0 and ν ≡ 0 for *any* (H4)-solution. `ν₁ ≡ 0` says
`d = De`, `ν₂ ≡ 0` together with `μ = ν₂ + ½βVWν₁` says `s = Se`. Substituting into (F),
`de = e[(b₀ + ½βD)dB − A dr]` with `e_0 = 0` — a homogeneous linear SDE with bounded
coefficients — so e ≡ 0, hence d = s = 0 and δ_Y = Ue ≡ 0, σ_Y = We ≡ 0. ∎

**No hypothesis on the competitor beyond (H4).** In particular the competitor may be an
arbitrary path-dependent process; it need not be Markov, need not have a decoupling field
of its own, need not be a "second equilibrium" of any special form. The Markov structure
enters this thread in exactly one place — attempt 7's PDE analysis of *existence* — and
never in *rigidity*.

*(Verified twice here: by hand in §2.2, and symbolically in `a8_symbolic.py` L2, where the
system solution is carried as free symbols throughout.)*

### 3.2 Numerical corroboration on genuinely path-dependent data

`a8_uniqueness.py` E1/E2 runs a **non-recombining** binomial tree (2^n paths, so every
coefficient family is a functional of the *whole* path — here of `(B_t, ∫_0^t B_s ds)`,
which is not a function of `(t, B_t)`), Θ = 1.5, L₁ = 2, T = 1:

| n | dt | res (F) | res (B−) | res (B+) | ‖Λ‖ same field | ‖Λ‖ indep. scheme | ‖Λ‖ ctrl (30 % pert.) | min ρ |
|---|---|---|---|---|---|---|---|---|
| 8 | 0.1250 | 1.3e−16 | 3.7e−2 | 7.8e−3 | 0 | 9.1e−2 | 1.51e−1 | 1.005152 |
| 10 | 0.1000 | 1.3e−16 | 2.9e−2 | 6.9e−3 | 0 | 7.1e−2 | 1.53e−1 | 1.004877 |
| 12 | 0.0833 | 2.7e−16 | 2.7e−2 | 5.7e−3 | 0 | 5.8e−2 | 1.52e−1 | 1.004531 |
| 14 | 0.0714 | 2.0e−16 | 2.4e−2 | 5.4e−3 | 0 | 4.9e−2 | 1.51e−1 | 1.002016 |
| 16 | 0.0625 | 2.7e−16 | 2.1e−2 | 5.1e−3 | 0 | 4.3e−2 | 1.50e−1 | 1.002152 |

Reading: (a) **Lemma 2.1** — the manufactured quintuple satisfies (F) exactly by
construction and (B±) to O(Δ), falling; (b) **Lemma 2.2/Corollary 2.3** — Λ vanishes
identically when the verification field is the generating one, and falls like Δ when the
*same* field is verified against a solution built by an independent (explicit vs implicit)
discretisation; (c) the **control** — verifying against a field computed from
30 %-perturbed coefficients leaves ‖Λ‖ at 1.5·10⁻¹ and *not falling*, so the test
discriminates; (d) **min ρ ≥ 1 on path-dependent data**, i.e. attempt 6 Theorem 2.3
confirmed in a laboratory that is not the Markov/PDE one it was tested in.

### 3.3 So where is the gap?

Take a Markov equilibrium and a hypothetical path-dependent competitor. The chord-slope
coefficients `ᾱ_t(ω), β_t(ω), θ̄_t(ω)` built from the *pair* (attempt 1 §3, attempt 4
Lemma 1.2) are then **path-dependent**. Theorem 3.1 still applies — but only if an
admissible field exists *for that family*. Attempt 7 decides existence only for Markov
families (and for the ℱ_{t₁}-staged families of its Theorem 5.2), via the PDE system (N),
which has no analogue off the Markov class. That is (Q3), and it is the whole of the
remaining non-Markov content:

> **(Q3)** For a *path-dependent* admissible coefficient family, on what horizon does an
> admissible Riccati solution exist?

§4 answers it on `[0, δ₀(Θ,L₁)]` for every family; above δ₀ it is open, and no tool in
attempts 1–7 addresses it.

---

## 4. A family-uniform existence horizon

### 4.1 Growth constants

Write (Q^{0}) in standard form `dY = −f(t,Y,Z)dt + Z dB`, `Y_T = 0`, with `Y = (U,W)^⊤`,
`Z = (û,ŵ)^⊤`, `f = −(u,w)^⊤`. Fix `r ≤ 1/L₁` and let
`𝔻_r := {|U| ≤ r, |W| ≤ r}`; there `|½βU| ≤ ½`, so **ρ ∈ [½, 3/2] and V ∈ [⅔, 2]**, and f
is smooth.

**Lemma 4.1 (PROVEN; the estimates are elementary, and stress-tested numerically).** On
𝔻_r, with `|f| := |u| + |w|`, `|z| := (û²+ŵ²)^{1/2}`, `|y| := max(|U|,|W|)`:

> **|f(t,y,z)| ≤ C₁ + C₂|z| + C₃|z|²,  C₁ := 4Θ + 2Θ²/L₁, C₂ := 5Θ, C₃ := (3/2)L₁;**
> **|f(t,y,z) − f(t,y′,z)| ≤ L_Y(1 + |z| + |z|²)|y − y′|,  L_Y := max(2K̄, 8ΘL₁, 3L₁²);**
> **|f(t,y,z) − f(t,y,z′)| ≤ (C₂ + C₃(|z|+|z′|))|z − z′|.**

*Proof.* `|λ| ≤ ½β|û|V ≤ L₁|û|`; `|S| ≤ L₁r|û| + |ŵ| ≤ |û| + |ŵ|` (using L₁r ≤ 1);
`|A| ≤ K̄ + ½ΘL₁|S|`. Then
`|u| ≤ |A|r + Θ(2+|S|) + L₁|û|²` and `|w| ≤ |A|r + 2Θ|û| + L₁|û||ŵ|`; collecting and using
`|û|+|ŵ| ≤ √2|z|`, `2K̄r ≤ 2K̄/L₁ = 2Θ + 2Θ²/L₁` gives the first line with the stated
constants (the |z|-coefficient is `√2ΘL₁r + (√2+2)Θ ≤ (2√2+2)Θ ≤ 5Θ`). The second line is
the same bookkeeping applied to `∂_UV = ½βV² ≤ 2L₁`, `∂_Uλ ≤ L₁²|û|`, `∂_US ≤ L₁|û|`,
`∂_UA ≤ ½ΘL₁²|û|`, `∂_WS = λ`, giving
`|∂_yf| ≤ 2K̄ + 8ΘL₁|z| + 3L₁²|z|²`. The third is the statement that f is a quadratic
polynomial in z with linear coefficient bounded by C₂ and quadratic part bounded by
C₃|z|². ∎

**Numerical stress test (`a8_uniqueness.py` E5).** 4·10⁵ uniform draws of
(U, W, û, ŵ, ᾱ, β, θ̄) on 𝔻_r × {|z| ∈ [10⁻², 10^{1.2}]} × (H1), for eight (Θ, L₁):
`max |f| / (C₁+C₂|z|+C₃|z|²) ≤ 0.823` and
`max |∂_yf| / (L_Y(1+|z|+|z|²)) ≤ 0.366` in every row. The constants are valid and about
20 % loose.

### 4.2 The theorem

**Theorem 4.2 (PROVEN).** Assume (H1)–(H2) — **not** (H3), no Markov hypothesis. Put

> **δ₀(Θ, L₁) := min{ 1/(2C₁L₁), 1/(96C₂²), 1/(64C₁C₃), 1/(16L_Y), 1/(8C₁²) }.**

Then for every δ ≤ δ₀ and every interval [T−δ, T], (Q) has a solution with

> **‖(U,W)‖_{𝒮^∞} ≤ r := 2C₁δ ≤ 1/L₁,  ‖(û,ŵ)‖_{BMO} ≤ R := √2 r,  ρ ∈ [½, 3/2],**

and it is the unique solution in that ball.

*Proof.* Let `𝔹 := {(Y,Z) : ‖Y‖_{𝒮^∞} ≤ r, ‖Z‖_{BMO} ≤ R}`, a closed ball of the Banach
space `𝒮^∞ × BMO` with norm `‖(Y,Z)‖ := ‖Y‖_{𝒮^∞} + ‖Z‖_{BMO}`. Define
`Γ(Y,Z) := (Ỹ, Z̃)` by `M_t := 𝔼_t[∫_{T−δ}^T f(v,Y_v,Z_v)dv] = M_{T−δ} + ∫Z̃ dB` and
`Ỹ_t := 𝔼_t[∫_t^T f(v,Y_v,Z_v)dv]`, so `dỸ = −f(·,Y,Z)dt + Z̃ dB`, `Ỹ_T = 0`.

*Step 1 (Γ is well defined).* On 𝔹, `Y` takes values in 𝔻_r, so Lemma 4.1 applies. For any
stopping time τ,

  `𝔼_τ∫_τ^T|f(v,Y,Z)|dv ≤ C₁δ + C₂𝔼_τ∫|Z| + C₃𝔼_τ∫|Z|²
        ≤ C₁δ + C₂δ^{1/2}R + C₃R² =: K`,   (4.1)

using Cauchy–Schwarz `𝔼_τ∫|Z| ≤ (𝔼_τ∫1)^{1/2}(𝔼_τ∫|Z|²)^{1/2} ≤ δ^{1/2}‖Z‖_{BMO}` and the
definition of the BMO norm. So `∫|f| ∈ L^∞`-conditionally, M is a bounded martingale,
`Z̃ ∈ ℍ²`, and `‖Ỹ‖_{𝒮^∞} ≤ K`.

*Step 2 (BMO bound).* Itô on |Ỹ|² between τ and T, `Ỹ_T = 0`:
`𝔼_τ∫_τ^T|Z̃|² = −|Ỹ_τ|² + 2𝔼_τ∫_τ^T Ỹ·f ≤ 2‖Ỹ‖_{𝒮^∞}K ≤ 2K²`, so
`‖Z̃‖_{BMO} ≤ √2 K`. (The local martingale `∫Ỹ·Z̃dB` is a true martingale: Ỹ bounded,
Z̃ ∈ ℍ².)

*Step 3 (self-map).* With `r = 2C₁δ` and `R = √2 r`,
`K = C₁δ + 2√2 C₁C₂δ^{3/2} + 8C₃C₁²δ² = C₁δ[1 + 2√2C₂δ^{1/2} + 8C₃C₁δ]`, so `K ≤ r = 2C₁δ`
as soon as `2√2C₂δ^{1/2} + 8C₃C₁δ ≤ 1`, for which `δ ≤ 1/(32C₂²)` and `δ ≤ 1/(16C₁C₃)`
suffice — both implied by δ₀. Then `‖Ỹ‖_∞ ≤ K ≤ r` and `‖Z̃‖_{BMO} ≤ √2K ≤ √2r = R`, so
Γ maps 𝔹 into 𝔹. Also `r ≤ 1/L₁` by `δ ≤ 1/(2C₁L₁)`.

*Step 4 (contraction).* For (Y,Z), (Y′,Z′) ∈ 𝔹, Lemma 4.1 and the same two devices give

  `K_Δ := ‖𝔼_τ∫_τ^T|f(Y,Z) − f(Y′,Z′)|‖_∞
      ≤ L_Y(δ + δ^{1/2}R + R²)‖Y−Y′‖_{𝒮^∞} + (C₂δ^{1/2} + 2C₃R)‖Z−Z′‖_{BMO}`

(the cross term uses the BMO Cauchy–Schwarz `𝔼_τ∫|Z||Z−Z′| ≤ ‖Z‖_{BMO}‖Z−Z′‖_{BMO}`).
Steps 1–2 applied to the difference give `‖Ỹ−Ỹ′‖_{𝒮^∞} ≤ K_Δ` and
`‖Z̃−Z̃′‖_{BMO} ≤ √2K_Δ`, hence
`‖Γ(Y,Z) − Γ(Y′,Z′)‖ ≤ (1+√2)K_Δ`. With `R = 2√2C₁δ`, the conditions
`δ ≤ 1/(8C₁²)` and `δ ≤ 1/(96C₂²)` give `δ + δ^{1/2}R + R² ≤ 3δ` and
`(1+√2)C₂δ^{1/2} ≤ ¼`; `δ ≤ 1/(64C₁C₃)` gives `(1+√2)2C₃R ≤ ¼`; and `δ ≤ 1/(16L_Y)` gives
`(1+√2)·3L_Yδ ≤ ½`. The two brackets multiply *different* components of the norm, so

  `‖Γ(Y,Z) − Γ(Y′,Z′)‖ ≤ ½‖Y−Y′‖_{𝒮^∞} + (¼+¼)‖Z−Z′‖_{BMO} ≤ ½ ‖(Y,Z) − (Y′,Z′)‖.`

*Step 5.* Banach's fixed point theorem on the closed ball 𝔹 gives a unique fixed point
there; a fixed point satisfies `Y_t = 𝔼_t[∫_t^T f(v,Y,Z)dv]`, i.e. `dY = −f dt + Z dB`,
`Y_T = 0`, which is (Q). `ρ = 1 − ½βU ∈ [½, 3/2]` since `|U| ≤ r ≤ 1/L₁`. ∎

**Remark 4.3 (the scaling, and the honest comparison).** For Θ ≤ L₁ every denominator in
δ₀ is at most `2400(Θ+L₁)²`, so **δ₀ ≥ 1/(2400(Θ+L₁)²)**; the binding condition in the
whole table computed is `1/(96C₂²) = 1/(2400Θ²)`. The scaling `1/(Θ+L₁)²` is the same
family of scales as [QZ]'s δ\*, attempt 2 Theorem B's resonance horizon `1/(ΘL₁)`, attempt
4's `T_c = 1/(ΘL₁c₀)` and attempt 7's τ\*. Numerically:

| Θ | L₁ | C₁ | C₂ | C₃ | L_Y | δ₀ |
|---|---|---|---|---|---|---|
| 1 | 1 | 6.0 | 5 | 1.5 | 8 | 4.17e−4 |
| 2 | 1 | 16.0 | 10 | 1.5 | 16 | 1.04e−4 |
| 1 | 2 | 5.0 | 5 | 3.0 | 16 | 4.17e−4 |
| 2 | 4 | 10.0 | 10 | 6.0 | 64 | 1.04e−4 |
| 3 | 3 | 18.0 | 15 | 4.5 | 72 | 4.63e−5 |
| 8 | 8 | 48.0 | 40 | 12.0 | 512 | 6.51e−6 |

At Θ = L₁ = 1 (the [QZ] Example 4.6 data) this is `4.2·10⁻⁴` against [QZ]'s own
`δ\* ≈ 5.2·10⁻³` (attempt 1's erratum). **δ₀ does not improve [QZ]'s uniqueness horizon.**
Its content is different: it is a horizon on which a bounded *decoupling field* provably
exists for every admissible adapted family, which is the hypothesis attempts 5–7 all assume
and none establishes, and which [QZ] do not provide (indeed their own remark says the
equilibrium may not admit one in the PDE sense). The constants are not optimised; the
Picard iteration in fact converges out to `T/δ₀ ~ 10⁴` (`a8_uniqueness.py` E6), so δ₀ is
conservative by roughly four orders of magnitude.

**Corollary 4.4 (PROVEN).** For every admissible adapted family there is a well-defined
**maximal existence horizon** `τ\*(family) := sup{τ : (Q) has an admissible solution on
[T−τ,T]} ∈ [δ₀, ∞]`, the corresponding solution is unique (Theorem 2.4), and rigidity of
(F)+(B±) holds at every horizon `T < τ\*(family)` (Theorem 3.1). In particular

> **rigidity holds unconditionally at every horizon T ≤ δ₀(Θ, L₁), against arbitrary
> path-dependent competitors, without the no-bluffing hypothesis (H3),**

*modulo one integrability point*: Theorem 3.1's Corollary 2.3 needs `M ∈ L^∞`, hence
`û, ŵ ∈ L^∞`, whereas Theorem 4.2 delivers only `û, ŵ ∈ BMO` with
`‖Z‖_{BMO} ≤ R = 2√2C₁δ₀` (of order 10⁻³). In the BMO class the energy estimate of
Corollary 2.3 needs the John–Nirenberg step attempt 5 Remark 4.2 and its verifier flagged
as "not obvious … wants `𝔼[exp(2∫λ²)] < ∞`, which John–Nirenberg supplies only for
`‖λ‖²_{BMO} < 1/4` — i.e. exactly a smallness". **At `T ≤ δ₀` that smallness is available
by construction** (`‖λ‖_{BMO} ≤ L₁R ≈ 10⁻³ ≪ ½`), so the step goes through, at the cost of
the mild hypothesis `d, s ∈ ℍ^p` for *some* p > 2 — and, unlike attempt 5's (H4′), the
admissible p-range does **not** shrink with T, because R is small. This is the precise
sense in which the short horizon repairs attempt 5's residue rather than inheriting it.
*(Labelled PROVEN-modulo that one step, which is written out nowhere in this thread; the
Markov subcase is unconditional, since there parabolic gradient estimates give
û, ŵ ∈ L^∞.)*

---

## 5. Direction (b): where a counterexample could still live

### 5.1 It cannot live below τ\*

Theorem 3.1 + Corollary 4.4: at any `T < τ\*(family)` there is no second solution of the
difference system, path-dependent or not. So **any construction of a genuine second
equilibrium must produce a coefficient family whose own τ\* is ≤ T** — and, by
Corollary 4.4, `τ\* ≥ δ₀ > 0` always, so the construction must operate at horizons bounded
below.

### 5.2 The dichotomy

**Theorem 5.1 (PROVEN; elementary but not previously recorded).** Fix an admissible family
and t < T. Define
`𝒦_t := {(H4)-solutions of (F)+(B±) on [t,T] with e_t = 0}` and, for x ∈ ℝ,
`𝒮_t(x) := {(H4)-solutions with e_t = x}`. Then:

  (i) each `𝒮_t(x)` is either empty or an affine space over the linear space `𝒦_t`;
  (ii) if an admissible field exists on [t,T] then `𝒦_t = {0}` and `𝒮_t(x) ≠ ∅` for every
    x (Corollary 2.3 and Lemma 2.1 respectively);
  (iii) conversely, if `𝒦_t = {0}` and `𝒮_t(x) ≠ ∅` for every x, then `x ↦ δ_Y(t)` and
    `x ↦ σ_Y(t)` are linear, defining `U_t, W_t`; whether that pair is an *admissible*
    field is then a regularity question (boundedness in (t,ω), ess inf|ρ| > 0).

Hence **failure of the field on [t,T] implies: either `𝒦_t ≠ {0}` — a genuine multiplicity
— or `𝒮_t(x) = ∅` for some x ≠ 0 — a failure of *solvability of the inhomogeneous
problem*, which is a statement about the auxiliary flow and carries no information about
equilibrium uniqueness** (the equilibrium problem is `e_0 = 0`, i.e. `𝒦_0`), or the
regularity failure in (iii).

*Proof.* (i) is linearity of the system in (e, δ_Y, σ_Y, d, s). (ii) is Corollary 2.3
(applied on [t,T] with terminal data 0) and Lemma 2.1. (iii) is linearity again. ∎

**So attempt 7's Theorem 5.2 is not neutral.** It proves the field fails; Theorem 5.1 says
that forces one of three specific alternatives, exactly one of which (`𝒦_t ≠ {0}`) refutes
OP-A for that family. Attempt 7 §7.1's "beyond τ\* rigidity is *unaddressed*, not false" is
correct, but it understates how narrow the remaining possibilities are.

### 5.3 The finite-dimensional analogue says "multiplicity"

Strip the noise and the infinite dimensions: consider a linear two-point boundary value
problem `ė = a e + b p`, `ṗ = −c e − a^⊤ p`, `e(t) = x`, `p(T) = 0`, with
`p ∈ ℝ²` the analogue of `(δ_Y, σ_Y)`. Writing the fundamental solution in blocks,
`p(t) = −Φ₂₂(T,t)^{-1}Φ₂₁(T,t)e(t) =: U_t e(t)`. Then

> **U_t blows up ⟺ Φ₂₂(T,t) is singular ⟺ there is a nonzero solution with e(t) = 0 and
> p(T) = 0,**

i.e. in the ODE case the blow-up of the decoupling matrix *is*, exactly and always, a
nontrivial kernel of the homogeneous problem — a conjugate point. Attempt 7 Corollary
2.4(iii) already observed the structurally correct half of this: the blow-up is not a PDE
singularity, the normalised system (N) "runs straight through" the face {V = 0}, which is
precisely the projective/Grassmannian description of a Lagrangian plane passing through the
vertical. **If that transfers, OP-A is false at `T = τ\*(family)` for attempt 7's own
family, and attempt 7's theorem is a multiplicity theorem in disguise.** This is the
sharpest counterexample target the thread has produced, and it is new to this round.

**It does not transfer for free.** The ODE equivalence uses that the solution operator is a
finite matrix, so non-surjectivity ⟺ non-injectivity (Fredholm index 0). Here the analogue
is `I − 𝐓` on `ℍ²×ℍ²`, and `𝐓` is not compact: the map `d ↦ ∫½β d dB` is an isometry
`ℍ² → 𝒮²`, not smoothing, and the composite is neither causal nor anti-causal (e is built
forward from (d,s); (d,s) are read off backward from (e,s)), so it is not a Volterra
operator either. No index-0 statement is available, and therefore no implication in either
direction. **Labelled OPEN.**

### 5.4 One piece of evidence pointing the other way

Attempt 6 Theorem 2.3 represents *any* admissible solution as `U_t = −(G¹_t + G²_t)` with
`G^i_t = 𝔼^{ℚ_i}_t[∫_t^T ᾱ_v Φ^t_v dv]` and `Φ^t_v = e^{t,1}_v > 0`. So `|U| ↑ ∞` means the
**Green mass of the forward flow diverges**. Attempt 7 §3.2/§4 identifies the mechanism
exactly: `S → −∞` drives `A = κ + ½θ̄βS → −∞`, so `Φ = exp(… − ∫A …) ↑ ∞`. The forward
flow *explodes*; it does not degenerate. A conjugate point in the ODE picture is the
opposite — the "vertical" direction, `e → 0` with `p` finite. That asymmetry is a reason to
expect the *second* branch of Theorem 5.1 (`𝒮_t(x) = ∅`: no solution with `e_t = x ≠ 0`,
because the flow it would have to follow is not integrable) rather than the first. **This
is a heuristic reading of a measured mechanism, not an argument**; the two pictures are
related by a projective inversion and the correspondence is exactly what is unresolved.

### 5.5 The other structural obstruction to a counterexample

Even a positive answer at the level of the *difference system* would not by itself refute
OP-A, for the reason the round-7 verifier isolated as DOWNGRADE (4): the coefficient
families exhibited are admissible under (H1)–(H3) but are **not shown to be generated by a
pair of [QZ] equilibria**, and nothing in attempts 1–8 characterises the equilibrium-
generated subclass. A class-level *theorem* transfers down to that subclass automatically;
a class-level *counterexample* does not. So a full refutation of OP-A needs both halves:
`𝒦_t ≠ {0}` for some family, *and* that family realised by two equilibria.

---

## 6. Direction (c): what [QZ]'s non-Markov caveat actually costs

[QZ]'s abstract: their unique small-time equilibrium "may not be Markovian, indicating that
the PDE approach cannot work in this case". Tracing that through this thread's architecture:

| step | does it need the equilibrium to be Markov? |
|---|---|
| chord-slope reduction to (F)+(B±) (attempt 1 §3, attempt 4 Lem 1.2) | **No** — pointwise convexity, (H1)–(H3) transfer verbatim |
| ρ ≥ 1 for any admissible field (attempt 6 Thm 2.3) | **No** — exogenous per-type Girsanov kernels, (H4) only |
| rigidity given a field (attempt 5 Thm 5.3 = Thm 3.1) | **No** — arbitrary (H4) competitor |
| uniqueness of the field (Thm 2.4) | **No** |
| existence of the field on [0, δ₀] (Thm 4.2) | **No** |
| existence/blow-up of the field beyond δ₀ (attempt 7 Thm 2.1, 4.1, 5.2) | **YES** — (N) is a PDE, valid for Markov ᾱ and for ℱ_{t₁}-staged families only |

So the caveat costs **exactly one row**, and it is the row that decides
`τ\*(family)`. Concretely:

- On `[0, δ₀(Θ,L₁)]` the caveat is **inert**: Theorem 4.2 is a BSDE fixed point and never
  meets a PDE, so uniqueness there holds against non-Markov equilibria with no extra
  hypothesis (Corollary 4.4).
- Above δ₀ the caveat is **live**: if the competitor is path-dependent, the family is
  path-dependent, and this thread has no way to decide whether a field exists for it.
  This is (Q3) of §1.3, and it is the honest residual form of the question the round was
  set.
- The property that would make the caveat harmless in general is: *a family-uniform lower
  bound on `τ\*` that does not degrade off the Markov class*. §4 gives one — δ₀ — but a
  small one. Attempt 7 shows no uniform bound better than `O(1/(Θ+L₁))` can exist
  (its optimised two-stage device reaches `T ≈ 0.27` at Θ = L₁ = 8, and its Theorem 5.2
  family — note — is *itself* path-dependent on stage 2, being ℱ_{t₁}-measurable, so the
  blow-up phenomenon is **not** confined to Markov families; only its *analysis* is).

That last parenthesis is worth stating separately, because it cuts against the natural
hope: **attempt 7's counterexample family is already non-Markov** (stage 2 has
`ᾱ_t = ᾱ₂(B_{t₁})`, which is not a function of `(t, B_t)`). Leaving the Markov class does
not by itself avoid the blow-up; it only removes the tool that detects it.

---

## 7. Consequences for OP-A

### 7.1 Status after this round

> **Rigidity at the N = 2 freeze — symmetric *and* asymmetric — holds at every horizon at
> which an admissible Riccati solution exists, against arbitrary path-dependent
> competitors, and the admissible Riccati solution is unique whenever it exists. It exists
> unconditionally on `[0, δ₀(Θ,L₁)]` with `δ₀ ≥ 1/(2400(Θ+L₁)²)` for Θ ≤ L₁. On explicit
> admissible coefficients (Θ = 2, L₁ = 4) it provably fails to exist beyond `T ≈ 3.07`, and
> after this round that failure is a failure in *every* solution class, not only the Markov
> one. Beyond the family's own maximal horizon `τ\*(family)`, rigidity remains UNADDRESSED
> — but Theorem 5.1 narrows "unaddressed" to a three-way dichotomy, exactly one branch of
> which refutes OP-A.**

**No multiplicity is constructed and none is visible.** Attempt 2 Theorem B remains the only
construction of genuine ∞-dimensional multiplicity and remains outside the no-bluffing
class.

### 7.2 What moved

- **Closed:** round 7's load-bearing residue (R) — uniqueness of the Riccati solution
  (Theorem 2.4), in the class in which it was posed, with no Markov and no sign hypothesis.
- **Closed:** the *asymmetric freeze*, on the residue list since attempt 2 (Corollary 2.7).
- **Closed:** the round-7 verifier's DOWNGRADE (3) — an explicit family-uniform lower bound
  on the existence horizon (Theorem 4.2).
- **Strengthened:** attempt 7 Theorem 5.2, from "no Markov field" to "no field"
  (Corollary 2.6).
- **Corrected (framing, not a theorem):** "uniqueness is only among Markov solutions" —
  false for the competitor since round 5 (§3), true only for the *existence* analysis
  (§6).
- **New target:** Theorem 5.1's dichotomy and the conjugate-point reading of τ\* (§5.3).

### 7.3 Unchanged

G2 / G2-M and the non-Markov-beyond-τ_D question (N = 2); the N ≥ 3 thin-bluffing result;
attempt 2 §4.4's borderline sliver; the characterisation of the equilibrium-generated
coefficient subclass (§5.5); and all of OP-B. Nothing in attempts 1–7 is refuted.

---

## 8. Numerics: index and honest notes

| script | what it does | output |
|---|---|---|
| `a8_symbolic.py` | sympy: Lemma 2.1 (six residuals ≡ 0), Lemma 2.2 (four residuals ≡ 0, including `∂_e drift(Λ_i) ≡ 0`), the matrix M — at b₀ = 0 **and** b₀ free | `a8_symbolic_out.txt` |
| `a8_uniqueness.py` | non-recombining path-dependent tree: E1/E2 Lemma A/B convergence + discriminating control; E3 the discrete second root; E4 branch-flip multiplicity hunt; E5 Lemma 4.1's constants + δ₀ table; E6 the Picard map | `a8_uniqueness_out.txt` |

**E3 — the discrete second root (`a8_uniqueness.py`).** On the d-loop the node equation is
an exact quadratic in U, so both roots are available in closed form. Over the whole tree:

| n | dt | min ρ (principal) | max ρ (principal) | max \|ρ (alternative)\| | ÷ dt |
|---|---|---|---|---|---|
| 6 | 0.1667 | 1.0104682 | 1.8669 | 9.59e−3 | 0.058 |
| 8 | 0.1250 | 1.0051516 | 1.8564 | 9.43e−3 | 0.075 |
| 10 | 0.1000 | 1.0048775 | 1.8504 | 9.98e−3 | 0.100 |
| 12 | 0.0833 | 1.0045314 | 1.8515 | 9.24e−3 | 0.111 |
| 14 | 0.0714 | 1.0020162 | 1.8595 | 8.97e−3 | 0.126 |

The alternative root sits at `|ρ| ≈ 10⁻²` uniformly and is the discrete shadow of `ρ = 0`
(the exact root product/sum give `U_alt = 2/β + O(dt)`, i.e. `ρ_alt = O(dt)`) — the unique
inadmissible direction, exactly as Theorem 2.4 requires. In the full 2-d system multi-start
Newton finds 1–3 roots per node, the non-principal ones always at `|ρ| ≤ 0.04`.

**E4 — the branch-flip hunt.** Flipping *m* nodes of the d-loop recursion to the exact
alternative root and propagating: for every (n, m) tested (n = 8…14, m = 1, 5, 25, five
trials each) the flipped field reaches `min|ρ| ≤ 2.5·10⁻⁴` and then the node quadratic
loses its real roots altogether, so the flipped branch **does not extend to a full discrete
field**. `admissible 0/5` in all twelve rows. This is the discrete form of Theorem 2.4: the
only other solution branch is `ρ = 0`, which is not merely inadmissible but obstructs its
own continuation.

**Honest notes.**

- The E1/E2 convergence rates are O(Δ) (the schemes are O(Δ) consistent); the load-bearing
  observations are the *ratio* between the "indep" column (falling) and the "control"
  column (flat), not the absolute values.
- The 2-d root enumeration in E3(b) is a multi-start Newton search and is **not**
  exhaustive; it is corroboration, not a proof that the node system has exactly two roots.
  The d-loop table is exhaustive (closed-form quadratic).
- E5's stress test verifies Lemma 4.1's inequalities by sampling, which is corroboration of
  a hand computation, not a substitute for it.
- E6 shows the Picard iteration still contracting at `T/δ₀ ≈ 10⁴` and diverging at
  `10⁵`; that is evidence that δ₀ is very conservative, and is **not** a claim about the
  true horizon (the tree has n = 12 fixed, so large T means large Δ).
- No experiment in this round bears on §5's dichotomy. Deciding it numerically needs the
  smallest singular value of `I − 𝐓` on the *path-dependent* space (the forward variable e
  is path-dependent even for Markov coefficients, so a recombining lattice cannot carry the
  operator), which is `2(2^n − 1)`-dimensional; this was scoped and not attempted.

---

## 9. Verification checklist for the adversarial pass

1. **Theorem 2.4 is the load-bearing step, and it is short — attack it directly.** The
   three things to check are: (a) Lemma 2.1 really produces a solution of *all three*
   equations with `e′ > 0` and in class (H4) — in particular that `e′ ∈ 𝒮²` needs only
   `D, A ∈ L^∞`, which needs `û, ŵ ∈ L^∞` and `ess inf|ρ| > 0`; (b) Lemma 2.2 really holds
   for an *arbitrary* (H4)-solution, i.e. that no step uses `e_0 = 0` — re-derive
   `drift(Λ₁)` by hand and check the three regroupings; (c) the terminal condition
   `Λ_T = 0` uses `U_T = U′_T = 0`, which is part of Definition 1.1. Then check that the
   conclusion `(U′−U)e′ ≡ 0` really gives `U ≡ U′` — it does **only** because `e′` never
   vanishes, which is the whole role of the exponential formula.
2. **Is the class right?** Definition 1.1 asks `(U,W,û,ŵ) ∈ L^∞`. Check that this is
   exactly (E)'s class as attempt 7 §1 states it, and that the Markov field is in it
   (parabolic gradient estimates). Then check §2.4's claim that the BMO extension genuinely
   costs a reverse-Hölder hypothesis — the natural attack is to try to prove `e′ ∈ 𝒮²`
   from `D ∈ BMO` alone and see where it fails.
3. **Corollary 2.6.** Check the restriction argument: an admissible solution on [0,T]
   restricts to an admissible solution on [t,T] (terminal conditions unchanged). Check that
   attempt 7 Theorem 5.2 really gives `sup_x|U| ↑ ∞` and not merely `ρ ↑ ∞` at one point
   (they are the same: `|U| = 2(ρ−1)/β`). **The one hypothesis to test is that attempt 7's
   Markov field is in Definition 1.1's class for τ < τ\***: it needs `û = U_x` and
   `ŵ = W_x` bounded *uniformly in x*, which is automatic on attempt 7's periodic domain
   (§4.1 works "on the circle of circumference 2π/k" and §5's families are periodic) but is
   not automatic on ℝ. If a verifier finds a family in attempt 7's scope that is not
   periodic and has unbounded field gradients, Corollary 2.6 must be restricted to the
   periodic families — which still covers attempt 7 Theorem 5.2's own example.
4. **Corollary 2.7 (asymmetric freeze).** Re-derive (Q^{b₀}) independently from
   `δ_Y = Ue` with `integrand(e) = b₀e + ½βd`; the non-obvious step is
   `ρ d = e(û + b₀U)`, i.e. `D = (û+b₀U)V`. Then confirm the surprise: that M contains no
   b₀. Re-run `a8_symbolic.py`, and better, redo one entry by hand. The premise — that the
   asymmetric freeze only adds `b₀ e dB` to (F) and leaves (B±) untouched — was checked
   against attempt 2 §3 Remark 4 ("the e-equation acquires a nonzero dB-coefficient of e
   itself (b₀ ≠ 0)") and attempt 4 Cor 2.4, but **it was not re-derived from the underlying
   [QZ] system in this round**, and it is the one place Corollary 2.7 could fail.
5. **§3's premise correction.** Verify by reading attempt 5 Theorem 5.3 and its proof that
   the competitor class really is (H4) with nothing else. Then judge whether the brief's
   framing was wrong or whether it meant (Q3); §1.3's three-way split is the round's answer
   and should be checked for exhaustiveness.
6. **Theorem 4.2.** The estimates to challenge are (4.1)'s middle term (Cauchy–Schwarz
   against `𝔼_τ∫1 ≤ δ`), Step 2's Itô identity (sign: `𝔼_τ∫|Z̃|² = −|Ỹ_τ|² + 2𝔼_τ∫Ỹ·f`,
   the `−|Ỹ_τ|²` is what makes the constant 2 rather than 3), and Step 4's cross term. Then
   check the arithmetic of Step 3/Step 4 against δ₀'s five conditions, and Lemma 4.1's
   constants by hand (the numeric stress test only shows they are not violated on the
   sampled set). Check that `𝔹` is closed in `𝒮^∞ × BMO` and that the fixed point's Y is
   continuous.
7. **Corollary 4.4 is the weakest link in §4 and is labelled so.** The BMO-class version of
   Corollary 2.3 is *asserted* to follow from small `‖Z‖_{BMO}` and is not written out. Try
   to write it out; if it needs more than `d,s ∈ ℍ^{2+ε}`, downgrade the corollary and say
   so. Also check the claim that the admissible p-range does not shrink with T.
8. **Theorem 5.1.** Check (i) (linearity), (ii) (both halves — Corollary 2.3 for `𝒦_t`,
   Lemma 2.1 for `𝒮_t(x)`), and especially (iii), where the regularity gap is real and is
   the reason the dichotomy is three-way rather than two-way.
9. **§5.3 is the highest-value item for the *next* round, not for verification.** What
   should be checked here is only that the note does **not** claim the ODE equivalence
   transfers. It does not; it says explicitly that no Fredholm-index statement is
   available. If a verifier can supply one (or refute the possibility), that decides
   OP-A at τ\* for attempt 7's family.
10. **§6's table.** Re-read each cited result and confirm the Markov/non-Markov column. The
    one to check hardest is attempt 6 Theorem 2.3, whose (H5)–(H6) are about the *flow*,
    not about Markov structure. Also verify §6's last claim — that attempt 7 Theorem 5.2's
    family is itself path-dependent on stage 2 — against attempt 7 Lemma 5.1.
11. **Literature guard.** The composition in Theorem 2.4 (verification identity of one
    decoupling field against the flow generated by another) is the standard uniqueness
    argument for decoupling fields of FBSDEs — see Ma–Wu–Zhang–Zhang and Fromm–Imkeller,
    where uniqueness of the decoupling field on its maximal interval is part of the general
    theory. **What should be checked is whether Theorem 2.4 is simply an instance of that
    general theory**, in which case the contribution is the observation that this system is
    in its scope (the general theorems typically assume a non-degeneracy or Lipschitz
    condition that the quadratic weight ρ does not obviously satisfy), not the argument.
    Similarly Theorem 4.2 is a Tevzadze-type small-data fixed point; it is written out in
    full here rather than cited, but it is standard in kind, and the only thing that is
    specific to this problem is Lemma 4.1's constants.

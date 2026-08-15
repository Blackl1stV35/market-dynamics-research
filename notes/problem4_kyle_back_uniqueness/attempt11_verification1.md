# Problem 4, Attempt 11 — Adversarial Verification #1

**Date:** 2026-08-16. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt11_adjoint_mirror.md`
(commit `0966abc`), on branch `attempts/problem4-adjoint-mirror` (based on
`attempts/problem4-chaos-duality`). **Verdict: CONFIRMED** — Theorem E.1, Lemma E.2,
Theorem E.3 and the headline Theorem E.4 all hold as stated; independently re-derived from
the cited source definitions (not the note's paraphrase), independently re-implemented in a
fresh script for the symbolic core, and both committed numerics scripts reproduce
bit-for-bit. One piece, Proposition E.1′'s skeleton-growth lemma, is accepted at the
"PROVEN-modulo cited-standard" level the note itself claims — I did not re-derive its
ε-level estimates line by line — but I confirm, independently, that this is genuinely not
load-bearing for the headline result (Theorem E.4 depends only on Lemma E.2 + Theorem E.3,
not on E.1′). **Nothing REFUTED. OP-A remains open**, exactly as attempt 11 itself
concludes.

I am verifier #1 of 2, working independently. This is a single, non-parallel session — no
evidence of a second verifier's concurrent edits was found in this working tree at any point
(`git status` clean at the point I started, unlike the shared-clone situation attempt 10
verifier #2 flagged).

---

## 0. What was read, in full, before opening attempt 11

`attempt1.md`, `attempt2_symmetric_sector.md` (Theorem A, Theorem B) in this branch's working
tree; `attempt7_blowup.md` and `attempt8_nonmarkov.md` via `git show
attempts/problem4-blowup:...` / `attempts/problem4-nonmarkov:...` (confirmed, as attempt 9's
and attempt 10's verifiers also found, that these are not reachable from this branch's
history — `git merge-base --is-ancestor attempts/problem4-nonmarkov HEAD` → NO); then, in
this branch's own tree, `attempt9_conjugate_point.md` + `attempt9_verification.md`,
`attempt10_chaos_duality.md` + `attempt10_verification1.md` + `attempt10_verification2.md`
(all present on this branch, unlike the round-3–8 files). This gave the full chain load-borne
by attempt 11: attempt 2 Theorem A (frozen deterministic-coefficient rigidity) → attempt 6
Theorem 2.3 (ρ ≥ 1) → attempt 7 Lemma 5.1 / Theorem 4.1 / Theorem 5.2 (the staged blow-up
family, τ\*≈3.07, and *why* θ̄>0 is required for it) → attempt 8 Definition 1.1 / Lemma 2.1 /
Theorem 3.1 / Corollary 2.6 (admissible-field class, generation, rigidity, no-field-in-any-
class beyond τ\*) → attempt 9 Theorem R.1 (CONFIRMED, the staged-family reduction) → attempt
10 Theorem C / Lemmas C.1–C.3 / Theorems D.2, D.5, D.6, D.8 (CONFIRMED twice: finite-chaos
primal rigidity, the adjoint system, the involution, adjoint rigidity below τ\*) → attempt 10
verification #2 §6 (the obstruction attempt 11 resolves: the field-generated adjoint
comparison flow on stage 2 is hyperbolic, hence unbounded, hence outside Theorem D.8's class).

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over `notes/problem4_kyle_back_uniqueness/`
and `research/problem4_kyle_back/{a9_kernel_test.py,a10_*.py,a11_*.py}`: **clean** — the only
hits are other verification notes' own sentences *describing* this exact check.

---

## 1. Numerics — full independent reproduction

Ran both committed scripts fresh, unmodified, foreground, to completion:

| script | wall time | result |
|---|---|---|
| `a11_adjoint_mirror.py` | 2m54s | **bit-for-bit identical** to `a11_adjoint_mirror_out.txt` (S4/S5/S6 all PASSED; N1's hyperbolicity/moment/sup-growth/skeleton numbers match to every printed digit; N2's Walsh table matches to every printed digit — only the parenthetical per-line timing differs, as expected) |
| `a11_left_diag.py` | 1m03s | **bit-for-bit identical** to `a11_left_diag_out.txt` (byte-for-byte diff, no differences at all, including timings) |

Every numerical claim in the note traces to real, committed, runnable code, confirmed by
direct re-execution rather than by reading and trusting the scripts.

---

## 2. Independent re-derivation of the symbolic core (S4–S6 / Lemma E.2 / Theorem E.1)

I did **not** rely on re-running `a11_adjoint_mirror.py` as my check of its own algebra —
I wrote a second, independent sympy script from scratch
(`v1/indep_check.py`, reproduced below in essence), typing the primal Riccati system (Q), the
involution, Proposition D.5's formulas, and the (A1)/(A2) integrands directly from the *note's
own displayed formulas* (cross-checked against attempt 8 Definition 1.1/(Q) and attempt 10
Theorem D.6/Prop D.5, not copied from `a11_adjoint_mirror.py`), with different variable names
and a differently-ordered computation. Results:

- **S4 (adjoint generation identity, general field).** Itô on `p := m₁q₁ + m₂q₂` with
  `dm_i = μ_i dt + m̂_i dB` (the negated (Q)-drifts) and `dq_i = I_i dB` (the (A1)/(A2)
  integrands as *defined*, not assumed) gives drift and integrand residuals against
  `κp − 2ᾱq₁` and `P` respectively that are **identically 0** — matches the note's Lemma E.2
  exactly, independently confirmed.
- **S5 (stage-2 specialisation).** Substituting `W = û = ŵ = 0` collapses the (A1)/(A2)
  integrands to `(α/ρ)q₂` and `(α + ½θ̄βm₁)q₁` exactly, and substituting `m₁ = 2(ρ−1)/β = 2g/β`
  (`g := ρ−1`) gives `c₂ = α + θg` exactly — matches Lemma E.0.
- **S6 (sign identity).** `c₁c₂ = α(α+θg)/(1+g)` exactly, for free nonnegative symbols
  `(α, θ, g)` — matches Theorem E.1's factorisation. This is a triviality once the formula is
  in hand (a ratio of a sum of products of nonnegative terms), but the note is right that
  the *content* is the derivation of the closed form, not the sign check itself.

All three independently reproduced, with a second, independently-typed implementation, exact
match to the note's claims.

---

## 3. Theorem E.1 — re-derived by hand from the cited theorems, not the note's restatement

The three claimed forcing ingredients, checked against their **actual** sources (not attempt
11's paraphrase):

1. **`ᾱ₂ ≥ 0` (no-bluffing, H3).** Read directly from attempt 7 §1.1 / Lemma 5.1: `ᾱ₂ : ℝ →
   [0,Θ]` is part of the staged family's own hypothesis. Not a separate theorem — a
   definitional constraint on the class being quantified over. Confirmed correctly cited.
2. **`θ̄ > 0`.** Read directly from attempt 7 Lemma 5.1: "constants `b ∈ (0, L₁]`, `θ ∈ (0, b)`"
   — `θ > 0` **is** the family's own hypothesis, not derived. The note's stronger claim —
   that this is *forced* on any staged family for which the beyond-τ\* question is live, via
   attempt 7 Theorem 4.1(iv) — is separately checked: I read Theorem 4.1(iv) in full from the
   fetched `attempt7_blowup.md` (`git show attempts/problem4-blowup:...`), and it states
   exactly what the note claims: at `a=0` or with the second sector absent, no relative growth;
   at `θ=0` (`κ=0`), the background decays only algebraically while the perturbation decays
   exponentially — no relative growth; at `θ<0` (`a>0, β>0`), `κ>0` and the background moves
   *away* from 0 — no blow-up mechanism at all. So every one of the three non-blow-up cases
   requires `θ̄ ≤ 0` (or `a=0`, orthogonal to the sign question). **Confirmed accurately
   quoted, not overstated.**
3. **`ρ ≥ 1`.** Attempt 6 Theorem 2.3, re-derived directly for this field by attempt 9's own
   closed form `ρ(τ) = 1 + bΓ(τ)`, `Γ(τ) = ᾱ₂(1−e^{−κτ})/κ ≥ 0` for `ᾱ₂ ≥ 0` (either sign of
   `κ`) — this exact admissibility computation was independently re-verified on a
   `2001×2001` grid in `attempt9_verification.md` (`min ρ = 1.0` exactly), which I re-read and
   confirm supports the claim as used here.

Given the closed form from S5/S6, `c₁c₂ ≥ 0` follows *termwise* — not from any additional
structure — so "no tuning inside the staged-blow-up class produces an elliptic comparison
flow" is exactly what the algebra delivers, and the note's own caveat (θ<0 families *can* be
elliptic, but have no blow-up mechanism, hence are out of scope for the adjoint-mirror
question) is consistent with attempt 7 Theorem 4.1(iv) as read directly. **Theorem E.1:
CONFIRMED**, no gap.

---

## 4. Citations for Proposition E.1′ — verified against primary sources

Independently searched (not trusted from the note):

- **D. W. Stroock, S. R. S. Varadhan**, *On the support of diffusion processes with
  applications to the strong maximum principle*, Proc. Sixth Berkeley Symp. Math. Statist.
  Prob., vol. III (1972), 333–359. **Confirmed real**: title, authors, venue, and page range
  all match (Project Euclid / Berkeley digital-collections records). The paper is exactly the
  origin of the "support of an SDE's law = closure of Cameron–Martin skeleton solutions"
  theorem the note invokes; usage (adjoining time as a state component for time-dependent
  coefficients, stopping at a large-ball exit time for the linear-growth coefficients) is the
  standard device, not a misapplication.
- **A. Millet, M. Sanz-Solé**, *A simple proof of the support theorem for diffusion
  processes*, Séminaire de Probabilités XXVIII (1994), 36–48. **Confirmed real**: title,
  authors, volume, year, and page range all match (Numdam / Springer LNM 1583 records).
  Correctly cited as an alternative/simplified proof of the same theorem.

Both citations check out exactly as characterized. **Confirmed, no citation issue.**

---

## 5. Proposition E.1′ / Corollary E.1″ — accepted at the note's own claimed level, not fully re-derived

I did **not** re-derive the skeleton-growth lemma's `λ^{−1/2}`-window perturbation estimate
line-by-line (the note's own §8 item 3 flags this as the place to push hardest). What I did
check:

- The *setup* is a standard, correctly-posed instance of using the Stroock–Varadhan support
  theorem to show an SDE with genuinely hyperbolic (real, uniformly-bounded-below eigenvalue)
  time-dependent linear coefficients has `L^∞`-unbounded support: this is the right tool for
  the right job, and the reduction (Itô–Stratonovich correction, `Θ² = c₁c₂I` for this
  particular off-diagonal `Θ`) is correct arithmetic (`Θ² = [[c₁c₂,0],[0,c₁c₂]]`, verified by
  hand).
- The numerical corroboration (N1(d): skeleton reachable norm `19.5 → 4.96·10⁴` as
  `λ: 1 → 8`) is bit-for-bit reproduced (§1 above) and is qualitatively consistent with
  unbounded growth in the forcing parameter, though I note it is not a precision test of the
  claimed `e^{μ(t1)√λ}` rate specifically (the four data points are not close enough to a
  clean `log|φ| ∝ √λ` line to distinguish that exact rate from a related one) — this is a
  minor point since the *numerics* are explicitly labelled corroborating, not load-bearing.
- **Crucially, independently confirmed:** Proposition E.1′ is used **only** inside Corollary
  E.1″ (the "completed dead end for the bounded class" claim) and is **not** an input to
  Lemma E.2, Theorem E.3, or Theorem E.4. I traced Theorem E.4's proof (§7 below) and
  confirmed it depends only on Theorem R.1, Lemma C.1–C.3 (attempt 10), Lemma E.2, and
  Theorem E.3 — never on E.1′. So even a residual doubt about the skeleton-growth lemma's
  ε-bookkeeping cannot touch the round's headline result.

**Verdict on E.1′: accepted at PROVEN-modulo-cited-standard, as labelled** — the citation is
real and correctly used, the setup is right, and the one part I did not re-derive in full
epsilon-detail is explicitly non-load-bearing for everything else in the note. A hostile
re-derivation of the window-perturbation estimate remains a legitimate item for a future pass,
exactly as the note's own §8 item 3 already flags.

---

## 6. Theorem E.3 — the moments-class rigidity proof, re-derived by hand

This is the note's own self-flagged weakest point ("the exponent bookkeeping... the *shape*
of the argument is safe... but the constants discipline deserves a hostile re-derivation").
I traced Step 1's six martingale-integrand terms one at a time against the stated classes
(`q₁,q₂,p ∈ 𝒮⁴`, `𝔼[(∫P²)²]<∞`, generated primal components `e′,δ′,σ′,d′,s′` all in `𝒮^m` for
every `m`):

- `p·½βd′`: `p ∈ 𝒮⁴`, `d′ = De′` with `D` bounded and `e′ ∈ 𝒮^m` ∀m ⟹ `d′ ∈ 𝒮^m` ∀m;
  Cauchy–Schwarz on `𝔼∫(pd′)² ≤ (𝔼 sup p⁴)^{1/2}(𝔼 sup d′⁴)^{1/2}(T-t) < ∞`. OK.
- `e′P`: `𝔼∫(e′P)² ≤ 𝔼[sup e′² ∫P²] ≤ (𝔼 sup e′⁴)^{1/2}(𝔼(∫P²)²)^{1/2}` — this is exactly the
  `𝔼[(∫P²)²]<∞` clause of `𝒜₄`, used for precisely what it was built for. OK, and this is the
  one place the class definition's slightly unusual "`H^{2,4}`" moment (a squared time-integral
  of `P²`, not a pointwise fourth moment of `P`) is actually consumed — I confirmed no other
  step needs a different integrability of `P`.
- `q₁d′`: symmetric to the first term, `q₁ ∈ 𝒮⁴`, `d′ ∈ 𝒮^m` ∀m. OK.
- `δ′(ᾱq₂ − ½βP)`: splits into `δ′ᾱq₂` (bounded × 𝒮⁴ × 𝒮⁴, Cauchy–Schwarz as the note
  displays) and `δ′P` (𝒮⁴ × the `(∫P²)²`-controlled term, same pattern as `e′P`). OK.
- `q₂s′`, `σ′(½θ̄βp + ᾱq₁)`: symmetric to the two terms above by the `1↔2` relabelling. OK.

Every term closes with **exactly** the four moments the class `𝒜₄` supplies — no term
silently needs an eighth moment or a pointwise bound on `P`. Steps 2 (identification by
continuity), 3 (semimartingale-integrand matching — a pathwise fact needing no integrability,
correctly flagged as such), and 4 (Grönwall closure, using `q ∈ 𝒮⁴` to make `2q·Θ̃q ∈ ℍ²` via
`𝔼∫|q|⁴<∞`) are all standard once Step 1 is in hand, and I re-derived each independently and
found no gap. **Theorem E.3: CONFIRMED.**

---

## 7. Theorem E.4 — the six-step composition, checked for circularity and hidden dependencies

Traced end to end against the definitions (not the note's own summary of itself):

1. `q₁(t1) ∈ 𝒞_{N+1}` — direct one-degree Lemma C.1(i) shift of the driftless (A1) on
   stage 1 (no drift-elimination needed, simpler than the primal `e`'s variation-of-constants
   step). Correct, and — checking the note's own self-flagged concern (§8 item 5) — this uses
   **only** the *given* chaos hypothesis on `(q₂, P)`, never `q₂`'s own SDE (which would
   reintroduce `q₁, p` and break the argument); confirmed no circularity.
2. `p(t1) ∈ 𝒞_{N+1}` — variation of constants on (A3) with constant `κ` (stage-1 coefficients
   are the deterministic constants `a,b,θ`), same Lemma C.1 pattern used for `δ_Y(t1)` in
   Theorem C. Uses `q₁(t1)` (Step 1) and `P` (hypothesis) only. Correct.
3. **The boundary relation.** Lemma E.2 (specialised by Lemma E.0) generates a comparison
   `𝒜₄[t1,T]`-solution from `y := (q₁,q₂)(t1)`; the *given* solution's restriction to `[t1,T]`
   is also in `𝒜₄[t1,T]` (trivially — a restriction of a finite `𝒮⁴`/`(∫P²)²`-norm process to
   a subinterval has no larger norm); their difference has `q`-difference`(t1)=0`,
   `p`-difference`(T)=0`, so Theorem E.3 on `[t1,T]` (with R.1's stage-2 field, whose
   admissibility was independently confirmed in round 9 — not re-established here, and I
   confirm this is not circular: R.1's admissibility argument never invokes Theorem E.3 or
   anything from this round) forces them equal. Reading off `r=t1`:
   `p(t1) = m₁(t1)q₁(t1) = g(B_{t1})·q₁(t1)`. Correct, no circularity.
4. **Multiplicative kill.** `X := q₁(t1) ∈ 𝒞_{N+1}`, `gX = p(t1) ∈ 𝒞_{N+1}`, `g = −U_F(B_{t1})`
   bounded/continuous/periodic/non-constant (negation preserves all four properties from
   attempt 10's `U_F`). Lemmas C.2/C.3 apply verbatim (already twice adversarially confirmed
   in round 10, re-checked here only for the substitution, which is mechanical). `q₁(t1)=0`,
   hence `p(t1)=0`.
5. **Stage 1 dies**, via **Theorem E.3** (not attempt 2's primal Theorem A — correctly, since
   this is now an adjoint-class object) on `[0,t1]` with the deterministic frozen stage-1
   field (attempt 7 §2.2's closed form, admissible by the same compactness argument as
   always), `q(0)=0` (given), `p(t1)=0` (Step 4): forces `(q,p,P)≡0` on `[0,t1]`, in
   particular `q₂(t1)=0` too — closing exactly the gap the chaos argument alone leaves open
   (the hypothesis is placed on `(q₂,P)`, not `q₁`, so `q₂(t1)`'s vanishing needs this step,
   not Step 4).
6. **Stage 2 dies**, Theorem E.3 on `[t1,T]` with `q(t1)=0` (Step 5), `p_T=0` (given).

No step reuses a conclusion before it is established; no step needs a chaos property of the
given solution on stage 2 (confirmed — matching the note's own checklist item 3's
prediction). **Theorem E.4: CONFIRMED**, the composition goes through exactly as claimed.

---

## 8. What this does and does not change

Confirmed, independently: Theorem E.4 rests on Theorem R.1 (round-9 CONFIRMED) + Lemma
C.1–C.3 (round-10 CONFIRMED, re-applied here) + Lemma E.2 + Theorem E.3 (this round,
CONFIRMED above) — and **not** on Proposition E.1′, which is used exclusively for the
separate "completed dead end for the bounded class" claim (Corollary E.1″). So the headline
result stands independent of the one piece I did not push to full ε-level rigor.

I also re-checked the note's own summary claim that "nothing in attempts 1–10 or their
verifications is refuted" — correct; attempt 11 strictly extends the chain, and I found no
place where it silently reopens or contradicts a prior CONFIRMED result.

**Residual open items, unchanged from attempt 10's own accounting:** the infinite-chaos
sector beyond τ\*(family) remains open on both sides of the duality pairing (Theorem C /
Theorem E.4 exclude only the finite-chaos sector); attempt 8 §5.5's equilibrium-realisation
gap; `(Q3)` (path-dependent coefficient families); attempt 2 §4.4's borderline sliver; OP-B;
and, new to this round's honest accounting, the "what a Fredholm/index statement would need"
question (§6.3 of attempt 11) — still untouched, exactly as attempt 11 itself says. **OP-A
remains open.**

---

## 9. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a11_adjoint_mirror.py`, `a11_left_diag.py` | fresh re-run, diffed against committed `*_out.txt` | bit-for-bit identical, both |
| S4/S5/S6 (Lemma E.2, Lemma E.0, Theorem E.1) | independent from-scratch sympy script, differently typed/ordered | exact match, no discrepancy |
| Theorem E.1's three forcing ingredients | re-read directly from attempt 7 Lemma 5.1 / Theorem 4.1(iv) via `git show attempts/problem4-blowup:...`, and attempt 9's admissibility grid check | all three accurately cited, not overstated |
| Stroock–Varadhan 1972, Millet–Sanz-Solé 1994 | WebSearch, primary bibliographic records (Project Euclid, Numdam) | both real, correctly characterized and used |
| Theorem E.3 Step 1's six integrand bounds | hand re-derivation against the `𝒜₄` class definition | all six close with exactly the stated moments, no hidden eighth moment |
| Theorem E.4's 6-step composition | hand trace against cited definitions, circularity check at each step | no circularity, no gap |
| TODO/PLACEHOLDER/FIXME/NotImplemented grep | note + all `a9/a10/a11_*.py` | clean, no matches |

---

## 10. Overall verdict

**CONFIRMED.** Theorem E.1 is independently re-derived and its three forcing ingredients are
accurately traced to their actual sources (not overstated). Lemma E.2's (A3)-identity is
independently reproduced by a second, differently-written script. Theorem E.3's moment
bookkeeping — the note's own self-flagged weakest point — was checked term-by-term and closes
exactly, with no hidden integrability gap. Theorem E.4's six-step composition was traced for
circularity and found sound. Both numerical scripts reproduce bit-for-bit. The two citations
(Stroock–Varadhan 1972, Millet–Sanz-Solé 1994) are real and correctly used. The one piece
accepted rather than independently re-derived in full — Proposition E.1′'s skeleton-growth
window estimate — is explicitly non-load-bearing for the headline theorem, a fact I confirmed
independently by tracing Theorem E.4's actual dependency chain.

**Nothing REFUTED.** The adjoint mirror of Theorem C holds: for the staged family, at every
horizon including `T > τ\*`, every `𝒜₄`-adjoint solution with `q(0)=0`, `p_T=0` whose
`(q₂,P)` has finite chaos on stage 1 vanishes — closing, symmetrically with attempt 10's
Theorem C on the primal side, the finite-chaos sector on both sides of the duality pairing.
**OP-A remains open**, exactly where attempt 11 leaves it: a counterexample at this freeze
must now be an intrinsically infinite-chaos object on *both* the primal kernel and the
adjoint kernel, with no finite-dimensional shadow, no analogue in attempt 2's Theorem B (which
needs perverse signs this family never has), and no numerical trace on either side across
rounds 9–11.

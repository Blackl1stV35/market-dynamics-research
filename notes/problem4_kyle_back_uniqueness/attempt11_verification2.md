# Problem 4, Attempt 11 — Adversarial Verification #2

**Date:** 2026-08-16. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt11_adjoint_mirror.md`
on this branch (`attempts/problem4-adjoint-mirror`). **Verdict: CONFIRMED.** Theorems E.1,
E.1′, Lemma E.2, Theorem E.3, Theorem E.4 and Corollary E.5 all hold as stated; no gap, sign
error, or exponent-bookkeeping failure was found on direct, independent attack. **Nothing
REFUTED. OP-A remains open**, exactly as attempt 11 itself concludes. One small, honestly-
labelled partial observation is offered (§7) as the round's item-6 "further leverage" — it is
not a theorem and does not change OP-A's status.

**Independence note.** `git status` was clean when this pass began (no uncommitted files, no
`attempt11_verification1.md`), and all analysis below — including every re-derivation, the
independent code, and the verdict — was completed before verifier #1's commit
(`3491a06`, "Attempt 11 adversarial verification #1: CONFIRMED...") became visible in this
working tree partway through the session, in exactly the shared-clone pattern
`attempt10_verification2.md` §0 already documented for round 10. Per that precedent: I did
**not** open `attempt11_verification1.md`'s full content, to preserve independence of
conclusions; the only unavoidable exposure was a one-line summary via `SYNTHESIS.md`'s own
diff (verifier #1 also reached CONFIRMED, checking overlapping ground — Theorem E.1's
sources, the generation identity, Theorem E.3's moment bookkeeping, Theorem E.4's
composition, both citations, both numerics scripts). Since `ROADMAP.md`/`SYNTHESIS.md`
already carry verifier #1's pointer, I left both files untouched (matching
`attempt10_verification2.md`'s own choice in the identical situation) and record only this
note file plus the independent verification script below.

---

## 0. Housekeeping

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over `attempt11_adjoint_mirror.md`,
`a11_adjoint_mirror.py`, `a11_left_diag.py`: **clean, no matches.**

**Numerics reproduced bit-for-bit, foreground, unmodified.**

| script | wall time | result |
|---|---|---|
| `a11_adjoint_mirror.py` | 3m36s | S4/S5/S6 all PASSED; N1/N2 tables identical to `a11_adjoint_mirror_out.txt` in every reported digit (only the trailing per-line elapsed-seconds annotation differs, which is expected — it is a timer, not a result) |
| `a11_left_diag.py` | 25s | **byte-for-byte identical** to `a11_left_diag_out.txt` |

Every numerical claim in the note traces to real, committed, runnable code, confirmed by
direct re-execution rather than by reading and trusting the scripts.

---

## 1. Item 1 — is Theorem E.1's "forcing" argument new reasoning or a relabeling?

Re-derived both cited inputs from their own original notes, not attempt 11's paraphrase.

**Attempt 6 Theorem 2.3 (`ρ ≥ 1`), re-read from `git show
attempts/problem4-gap-g1prime2:notes/problem4_kyle_back_uniqueness/attempt6_gap_g1prime2.md`.**
The theorem is a Feynman–Kac representation: under (H1)–(H3) (no-bluffing `ᾱ ≥ 0`, `β ≥ 0`)
plus flow-integrability (H5)–(H6, automatic for bounded fields), `U_t = −(G¹_t+G²_t) ≤ 0`
with `G^i_t = 𝔼^{ℚ_i}_t[∫ᾱΦdv] ≥ 0` (`Φ > 0` the decoupled forward flow of attempt 6's own
Lemma 2.2), hence `ρ = 1−½βU ≥ 1`. Confirmed as stated; the proof composes attempt 8's
generation lemma (there, Lemma 2.2) with a sign argument that uses only `ᾱ ≥ 0` and `Φ > 0`.
This is a real, independently-standing theorem about the **primal** weight `ρ`, proved with
no reference to any staged family or blow-up mechanism.

**Attempt 7 Theorem 4.1(iv), re-read from `git show
attempts/problem4-blowup:notes/problem4_kyle_back_uniqueness/attempt7_blowup.md`.** This is a
linear-stability theorem about the normalised system `(V,P)` around a spatially uniform
state: eigenvalues of the mode-`j` generator `M_j` have `λ_j ≤ ½j²k² + ½|κ|`, background
decays at `λ_m = |κ|`, and blow-up needs `λ_1 < λ_m`. Part (iv) shows this needs `κ < 0`
(equivalently `θ̄ ∈ (0,β)`, i.e. `θ̄ > 0` given `β > 0`): at `a = 0` or `θ̄ = 0` there is no
relative growth, and at `θ̄ < 0` the background moves away from `0` (confirmed against the
round-6 verifier's own numerical control, quoted in attempt 7 §4.2: `θ̄=−1` gives
`max ρ = 2.29`, healthy). This is a statement about the **primal PDE's blow-up mechanism**,
proved by linearising around a uniform state — a completely different object from either
`ρ ≥ 1` or the adjoint generation matrix.

**Is E.1 a relabeling of either?** No. I re-derived `c₁, c₂` by hand from Lemma E.2's general
formulas (not from the note's S5 output) at the frozen stage-2 specialisation
(`W = m̂₁ = m̂₂ = 0`, so `A₁ = 0`, `A₂ = ᾱm₁`): `P = ᾱm₁q₂/ρ`, and using `ρ = 1+½βm₁` (so
`1 − ½βm₁/ρ = 1/ρ`), `I₁ = ᾱq₂/ρ = c₁q₂` with `c₁ = ᾱ/ρ`; and, with `p = m₁q₁`,
`I₂ = (ᾱ + ½θ̄βm₁)q₁ = c₂q₁`; substituting `m₁ = 2(ρ−1)/β` (attempt 7's own closed form,
negated) gives `c₂ = ᾱ + θ̄(ρ−1)` exactly — matching S5's machine-checked output and
verifier 2's numerically-found formula. Neither `c₁` nor `c₂`, nor the object they are
eigenvalues of (the **adjoint** stage-2 generation matrix `Θ`), appears in attempt 6 or
attempt 7 at all — attempt 6 has no adjoint system, and attempt 7's Theorem 4.1 is about a
different linearisation (the primal PDE around a spatially uniform state, not the adjoint
generation matrix at a single frozen field). **E.1 is genuine new composition**: it takes
three independently-proved facts (`ᾱ₂ ≥ 0` from H3, `θ̄ > 0` from Lemma 5.1's own
definition — not derived from attempt 7 Theorem 4.1(iv), which is cited only as
*motivation* for why every family in the relevant class has this sign, and is correctly not
load-bearing for the proof itself — and `ρ ≥ 1` from attempt 6 Theorem 2.3) and combines
them, via elementary algebra, into a **new fact about a new object** (hyperbolicity of the
adjoint comparison flow) that was not derivable, and was not derived, in either source round.
**Verdict: genuinely novel (if algebraically simple) reasoning, correctly and precisely
attributed — not a relabeling.**

One scope point worth recording precisely, since the note itself is not fully explicit about
it: the "every staged family... has `θ̄ > 0`" remark is informal color (attempt 7 Theorem
4.1 only rules out one specific *linear* mechanism, at a spatially uniform background — it
does not, and does not claim to, prove that no staged family with `θ̄ ≤ 0` could ever blow up
by some other, nonlinear route). Theorem E.1's actual proof does not need this global claim;
it uses only Lemma 5.1's own hypothesis `θ ∈ (0,b)`, which is a **definition**, not a
derived fact. This is exactly how the note's own §1.1 setup frames it (`θ ∈ (0,b)` listed as
part of "the staged family"), so there is no gap — but a reader could otherwise mistake the
remark for a load-bearing citation. Flagged, not fixed (it is prose framing, not the
theorem's hypothesis list).

---

## 2. Item 2 — the moments-class repair: does the `𝒜₄` exponent bookkeeping actually close?

This was checked term-by-term, independently, tracking every power, rather than trusting the
note's own hedge ("If anything here is wrong it is most likely the exponent bookkeeping...").

**Setup re-checked.** `𝒜₄`: `q₁,q₂,p ∈ 𝒮⁴` (`𝔼 sup|·|⁴ < ∞`), `𝔼[(∫_t^T P² du)²] < ∞`. The
comparison/generated primal solution `(e′,δ′,σ′,d′,s′)` of attempt 8 Lemma 2.1 has **all**
moments (`e′ ∈ 𝒮^m` for every `m`, being a stochastic exponential with bounded kernel;
`δ′=Ue′`, `σ′=We′`, `d′=De′`, `s′=Se′` with `U,W,D,S` bounded, so they inherit all moments
too).

**The six cross-terms of the pairing's martingale integrand `𝔐`, checked one at a time:**

1. `p·½βd′`: `𝔼∫(pd′)² ≤ (𝔼 sup p⁴)^{1/2}(𝔼(∫(d′)²)²)^{1/2}`. Second factor:
   `(∫(d′)²)² ≤ ‖D‖⁴_∞(T−t)² sup(e′)⁴`, finite expectation since `e′` has a 4th moment.
   **Needs exactly `p ∈ 𝒮⁴`.**
2. `e′P`: `𝔼∫(e′P)² ≤ (𝔼 sup(e′)⁴)^{1/2}(𝔼(∫P²)²)^{1/2}`. **Needs exactly
   `𝔼(∫P²)² < ∞`** — this is precisely `𝒜₄`'s own `P`-hypothesis, used at exactly the
   moment order it is stated at (no `𝔼(∫P²)³` or higher ever appears).
3. `q₁d′`: same shape as (1), **needs exactly `q₁ ∈ 𝒮⁴`.**
4. `δ′(ᾱq₂ − ½βP)`: splits into `δ′ᾱq₂` (bounded `ᾱ` times a product of two all/4th-moment
   objects — `𝔼∫(δ′q₂)² ≤ (T−t)(𝔼 sup δ′⁴)^{1/2}(𝔼 sup q₂⁴)^{1/2}`, **needs `q₂ ∈ 𝒮⁴`**) and
   `δ′P` (same shape as (2), **needs `𝔼(∫P²)²<∞`**, `δ′` contributing an all-moments factor).
5. `q₂s′`: symmetric to (3).
6. `σ′(½θ̄βp + ᾱq₁)`: symmetric to (4), with `p` and `q₁` in place of `q₂`.

**Result of the independent check: every one of the six terms is finite using *exactly* a
4th moment on the adjoint side (`q₁,q₂,p ∈ 𝒮⁴`) paired against an all-moments primal factor,
and the lone `P`-appearing terms use *exactly* `𝔼(∫P²)² < ∞` — no term anywhere silently
needs a higher moment (e.g. an 8th moment, or `𝔼(∫P²)³`).** `𝒜₄` as defined is precisely
tight for Step 1's martingale verification; it is not under-strength.

**Step 4 (Grönwall closure), re-checked.** The local martingale in Itô on `|q|²` has
integrand `2q·Θ̃q`; `𝔼∫|2q·Θ̃q|² ≤ 4‖Θ̃‖²_∞ 𝔼∫|q|⁴ ≤ 4‖Θ̃‖²_∞(T−t)𝔼 sup|q|⁴ < ∞` — again
**exactly** `q ∈ 𝒮⁴`, nothing more. `Θ̃` is bounded because the *primal field* `(U,W,û,ŵ)`
is required bounded by admissibility (Definition 1.1, attempt 8) — a hypothesis of Theorem
E.3 that is unchanged from Theorem D.8, not something E.3 also relaxes; confirmed this is
what the note intends (it relaxes only the **adjoint competitor's** class).

**Conclusion on item 2: the exponent bookkeeping closes exactly at `𝒜₄`; it does not need
`𝒜₈`, and no term is under-supported.** This is a stronger finding than the note's own
hedge (which pre-emptively conceded a possible off-by-one-moment error "changing no
conclusion") — on independent re-derivation, there is no off-by-one to find. `Theorem E.3
holds as stated, at the stated class.`

**Lemma E.2's own moment propagation, also re-checked.** The driftless linear SDE
`dq = Θq dB` with bounded progressive `Θ` and `y ∈ L⁴(ℱ_t)`: standard BDG + Grönwall gives
`𝔼 sup|q|⁴ ≤ C(‖Θ‖_∞,T)𝔼|y|⁴ < ∞` (the constant is bounded because there is **no drift** —
the SDE is genuinely driftless, so no extra dt-term needs its own moment bound). `p = m₁q₁+
m₂q₂` with `m₁,m₂` bounded inherits `𝒮⁴`; `P=(A₁q₁+A₂q₂)V` with `A₁,A₂,V` bounded (`V`
bounded because admissibility gives `ess inf ρ > 0`, and for this specific staged field
`ρ ≥ 1` gives `V ≤ 1` too) gives `𝔼(∫P²du)² ≤ C(T−t)² 𝔼[(sup q₁² + sup q₂²)²] < ∞` by the
same Cauchy–Schwarz split — confirms the generated solution genuinely lands inside `𝒜₄`
(indeed all `𝒮^m`), as claimed.

**Verdict on item 2: no exponent-bookkeeping failure. `𝒜₄` is the right class, exactly as
claimed — this is a genuine, correctly-executed repair, not a hidden gap papered over by an
honest-sounding hedge.**

---

## 3. Item 3 — Corollary E.5's trichotomy synthesis: genuine joint statement, or a gap?

Checked directly whether Corollary E.5 requires Theorem C and Theorem E.4 to *interact*, or
whether it is a straightforward conjunction.

Re-reading the corollary's own text: it states branch (i)'s exclusion (Theorem C alone) and
branch (ii)'s exclusion (Theorem E.4 alone) as **two independent implications**, then draws
only the conjunctive conclusion "any finite-chaos-representable resolution... in either
direction... is provably impossible." No step anywhere combines a primal-side chaos bound
with an adjoint-side chaos bound to derive a fact that needs *both* theorems jointly (e.g.
there is no claim like "primal kernel finite-chaos `⟹` adjoint kernel also finite-chaos," nor
any attempted use of the duality pairing `S = pe+q₁δ_Y+q₂σ_Y` to transport a chaos bound from
one side to the other). It is, precisely, "**IF** branch (i) holds, its witness is
infinite-chaos (Thm C)" **AND** "**IF** branch (ii)'s certificate exists, it is infinite-chaos
(Thm E.4)" — a conjunction of two disjoint conditionals, not a new joint inference. This is
logically airtight *given* Theorem C and Theorem E.4 individually (both independently
confirmed above and in round 10's two verifications), and the note is careful not to oversell
it: §6.3 states explicitly that "both kernels empty (in a sector) still cannot be converted
into invertible (in that sector)" — i.e., the corollary does **not** claim to resolve attempt
8 Theorem 5.1's dichotomy (branch (iii), and the "neither kernel" possibility, are both left
exactly as open as before). **Verdict: no logical gap. Corollary E.5 is a correct,
appropriately-modest conjunction, not an overreach.**

One precision check worth recording: Corollary D.3's certificate needs `q(0)=0, p_T=0,
p₀≠0` at `t=0` on `[0,T]`, and Theorem E.4's hypotheses are stated at exactly `q₁(0)=q₂(0)=0,
p_T=0` on `[0,T]` — the objects match exactly (confirmed by direct comparison of the two
statements), so Corollary E.5's identification of "any bounded Corollary-D.3 certificate" as
an instance of Theorem E.4's hypothesis class is correct, not merely suggestive.

---

## 4. Item 4 — independent re-derivation of E.1′ and the skeleton-growth lemma; citation check

**Citations independently fetched (WebSearch), not taken on trust:**
- D. W. Stroock, S. R. S. Varadhan, *On the support of diffusion processes with applications
  to the strong maximum principle*, Proc. Sixth Berkeley Symp. Math. Statist. Prob., vol. III
  (1972), pp. 333–359 — **confirmed**: title, authors, venue, year, and page range all match
  exactly (Project Euclid / Berkeley digital-collections records).
- A. Millet, M. Sanz-Solé, *A simple proof of the support theorem for diffusion processes*,
  Séminaire de Probabilités XXVIII, Lecture Notes in Math. 1583 (1994), pp. 36–48 —
  **confirmed**: title, authors, venue, volume, year, page range all match exactly (Numdam /
  Springer records).

Both are genuine, standard references for exactly the object invoked (the topological
support of a diffusion's law is the closure of the Cameron–Martin/`H¹`-skeleton solutions) —
not a mismatched or inflated citation.

**Independent re-derivation of the argument's shape.** The comparison flow
`dq = Θ(r)q dB`, `c₁,c₂ > 0` (E.1, strict whenever `ᾱ₂>0`, which holds everywhere for a
manufactured blow-up profile since `V₀<1`), is a genuinely degenerate 2-d diffusion (rank-1
diffusion matrix `ΘΘᵀ`, one driving Brownian motion for two state components) — the support
theorem does not require non-degeneracy, so this is a legitimate application. The Stratonovich
correction `dq = Θq∘dB − ½ΘΘᵀq dr` used in the note is the standard Itô–Stratonovich drift
adjustment for `Θ` state-dependent... here `Θ` is a *function of time only* (not of `q`), so
the correction is in fact **zero** from `Θ` itself and comes entirely from `Θ`'s linear action
on `q` (Itô and Stratonovich coincide when the diffusion coefficient, `Θ(r)q`, is *linear* in
the state and `Θ` depends only on `r`; the Itô–Stratonovich correction term for a linear
coefficient `Θ(r)q` is `½ Θ(r)Θ(r)ᵀ q`), and here `ΘΘᵀ = c₁c₂ I` since `Θ` is antidiagonal
with zero diagonal — re-derived directly and confirms the note's `−½c₁c₂q` term, not
merely assumed). The skeleton-growth argument (pick the control along an eigen-direction,
work on a shrinking window `λ^{-1/2}`, bound the accumulated `Θ`-drift perturbation) is a
standard "large but finite `H¹`-energy control reaches an arbitrarily large skeleton" device;
re-tracing the exponent bookkeeping (`λ·δ(ε)·ε` with `ε=λ^{-1/2}` giving a λ-independent
excess exponent `LC`) confirms the claimed cancellation is not accidental: the window length
was chosen *precisely* so that the perturbation's own growth (`O(λ·window²)`) stays `O(1)`
while the signal's growth (`O(λ·window)`) is `O(√λ) → ∞`. This is the right scaling and the
argument is sound. **No smallness constraint on the control's energy is required by the
support theorem** (the topological support is the closure over *all* `H¹` controls, not just
small ones) — confirmed this is used correctly and is not a hidden overreach.

**Verdict: E.1′ (PROVEN-modulo Stroock–Varadhan) is correctly proved and correctly cited.**
The one place I would flag for a future, more skeptical pass (not a finding of error, a
genuine residual): the note's own §8 already flags this as the item most worth re-deriving,
and while I re-traced the exponent bookkeeping and found it consistent, I did not
independently verify it by direct numerical simulation of the skeleton ODE against the
claimed asymptotic formula (the note's own N1(d) table — `19.5 → 4.96·10⁴` over
`λ=1→8` — was reproduced bit-for-bit in §0 above, which is corroboration of the *arithmetic*,
not an independent check of the *asymptotic law*). This is a minor residual, not a downgrade:
E.1′ is explicitly not load-bearing for the round's core results (E.2–E.4 do not use it; only
the "bounded class is provably a dead end" reading, Corollary E.1″, does).

---

## 5. Item 5 — running committed numerics + independent code for the left-singular-vector claim

All committed scripts re-run and reproduced bit-for-bit (§0). In addition, **independent code**
was written from scratch — `research/problem4_kyle_back/verify11_a11.py` (committed alongside
this note, output `verify11_out.txt`) — using two deliberately different implementation
choices from `a10_chaos_walsh.py`/`a11_adjoint_mirror.py`'s own machinery:

- the Walsh-Hadamard transform is computed via an **explicit Kronecker-product orthonormal
  matrix** (`⊗ᵏ[[1,1],[1,-1]]/√2ᵏ`) and a plain matrix–vector multiply, rather than the
  committed in-place butterfly transform (`fwht`) — a structurally different computation
  that cannot share a bug with the recursive implementation;
- the SVD is computed via `scipy.linalg.svd` (LAPACK `gesdd`, invoked independently) rather
  than `numpy.linalg.svd`.

**Result (full output in `verify11_out.txt`):** `σ_min` values match the committed note's
table to every reported digit (e.g. `n=10, L=L*, main`: `3.331474e-06`, matching attempt
9/10/11's `3.331e-06`). The left singular vector's Walsh-degree profile independently
confirms the claim: mass at degree 1 is **96.8%–98.4%** across all eight `(L,n,family)`
combinations, mass at degree ≤ 3 is **≥ 0.9994** in every case, and the **main and control
families agree to 4+ significant figures** on every reported statistic (e.g. at `L=L*, n=8`:
mean degree `1.0649` in both; degree-1 mass `0.968071` vs `0.968059`). This is an independent
confirmation, via genuinely different code, of the note's N2 claim ("essentially pure Walsh
degree 1... identical between the main family and the control").

---

## 6. Spot-checks on the remaining machinery

- **Lemma E.2's (A3) identity (S4).** Re-derived by hand at the frozen sub-case (matches the
  note's own hand-check) and additionally spot-checked at a **second** sub-case not in the
  note's own hand-derivation, `W = 0, û ≠ 0` (i.e. `m₂=0, m̂₁≠0`): `A₁ = m̂₁`, `A₂ = ᾱm₁`,
  giving `P = (m̂₁q₁+ᾱm₁q₂)/ρ`; substituting into the drift/integrand identities and
  simplifying by hand reproduces `κp−2ᾱq₁` and `P` respectively, matching S4's
  all-jet-variables machine check (which subsumes this case) — no discrepancy.
- **Involution sign-forcing.** Re-derived independently (not merely re-running the note's own
  check): with `(m₁,m₂)=(−U,−W)` the identity `ρ* − ½βm₁ = 1` (needed for the `I₁` collapse
  in §1 above) holds because `ρ* = 1+½βm₁ = 1−½βU = ρ`; flipping either sign
  (`m₁=+U` or `m₂=+W` alone) breaks this identity algebraically, confirming the sign
  pattern is forced, not a convention — consistent with attempt 10 verification #2's own
  independent check of the same fact at the level of (Q*) itself.
- **Theorem E.4's Step 3–4 seam** (checklist item 3): confirmed the given solution needs no
  chaos property on stage 2 — Step 3 only invokes Theorem E.3 (a rigidity statement, not a
  chaos statement) on `[t1,T]`, and Steps 5–6 apply Theorem E.3 again on each stage with
  *forced* (not hypothesised) boundary values from Steps 1–4; the chaos hypothesis is used
  exactly once, at Step 4, exactly as Theorem C's analogous step uses it exactly once.

No error, gap, or unjustified step was found in any of these spot-checks.

---

## 7. Item 6 — further leverage on the infinite-chaos sector (a partial, honestly-labelled observation)

**Not a theorem.** Attempt 10's own Remark R4 already flags the natural next step: "a
quantitative version (e.g. for `X` with exponentially decaying chaos tails, via growth of
Hermite coefficients of `1/V₀`) may be reachable... scoped and not attempted." I looked for a
concrete analytic handle that would make this tractable, without attempting the full proof.

**The observation.** The multiplier `g = U_F(x) = −2(1/V₀(x)−1)/b` (primal side) and its
adjoint-side twin `−U_F` are not merely bounded, continuous and periodic — since
`V₀(x) = v₀(1+η cos kx)` never vanishes on the real line for `η<1` (`V₀ ≥ v₀(1−η) > 0`), and
`cos` is entire, `1/V₀` is **real-analytic** on all of `ℝ`, with singularities only at the
complex zeros of `V₀`, which sit at a positive distance `δ(η,k) > 0` from the real axis
(`V₀(z)=0` iff `cos(kz) = −1/η`, and since `|1/η|>1` this has no real solution but does have
solutions off the real axis, at `Im(z) ≥ δ` for an explicit `δ` depending on `η`). A classical
fact (a periodic function analytic in a strip of half-width `δ` around `ℝ`) is that its
Fourier — hence also its Hermite-in-`B_{t1}` — coefficients decay **geometrically**,
`|g_k| ≲ e^{−kδ}`, not merely `→ 0`. This is the natural quantitative handle Remark R4
gestures at: Lemma C.3's *qualitative* argument (a rational function `Q/F` has *some* limit
at `+∞`, contradicting `g`'s non-convergence) would need to be replaced by a *quantitative*
statement bounding how much of `gX`'s mass a finite-degree truncation of `g` can push back
into low chaos degree — and the geometric coefficient decay of `1/V₀` is exactly the kind of
estimate such an argument would consume (it bounds how well `g` can be *approximated* by a
low-degree polynomial in the relevant `L²(Gaussian)` norm, which is the right notion of "how
close to finite-chaos-preserving" a given non-polynomial multiplier is).

**What this is not.** I have not attempted to carry this through to an actual quantitative
version of Lemma C.3, Theorem C, or Theorem E.4 — doing so would require controlling how the
geometric-decay estimate on `g` interacts with an assumed *tail-decay rate* on `X`'s own chaos
expansion (a two-sided estimate, likely a genuine Malliavin-calculus argument, not the
few-line contradiction Lemma C.3 currently is), and I judge that a full attempt is out of
scope for a verification pass. This is offered exactly as the task invites: "a partial,
honestly-labeled new observation," not a claim of new leverage on OP-A. **It does not change
the verdict, and does not narrow OP-A's open status.**

---

## 8. Overall verdict

**CONFIRMED.** Every load-bearing claim in `attempt11_adjoint_mirror.md` was independently
re-derived from source (not from the note's own restatement) and holds:

- **Theorem E.1** — genuine, correctly-attributed new composition of attempt 6 Theorem 2.3
  and attempt 7 Lemma 5.1's own hypotheses (attempt 7 Theorem 4.1(iv) used only as
  non-load-bearing motivation); not a relabeling (§1).
- **Proposition E.1′** — correctly proved modulo the cited (and independently verified)
  Stroock–Varadhan / Millet–Sanz-Solé support theorem; the skeleton-growth lemma's scaling
  argument re-traced and found sound (§4).
- **Lemma E.2** — the (A3) generation identity re-checked by hand at a second sub-case beyond
  the note's own, and the moment propagation for the driftless linear SDE re-derived
  independently (§2, §6).
- **Theorem E.3** — the `𝒜₄` exponent bookkeeping checked term-by-term and found to close
  *exactly*, with no term silently needing a higher moment than stated; this is a sharper
  finding than the note's own self-doubting hedge, which turns out not to be realised (§2).
- **Theorem E.4 / Corollary E.5** — the boundary-forcing composition and the two-branch
  trichotomy synthesis both re-traced and found logically airtight, with no illegitimate
  combination of the primal- and adjoint-side exclusions (§3, §6).
- **Numerics** — all committed scripts reproduce bit-for-bit; the left-singular-vector
  "pure Walsh degree 1, main = control" claim independently reconfirmed with genuinely
  different code (§5, `verify11_a11.py`/`verify11_out.txt`).

**Nothing REFUTED.** One small, explicitly-labelled partial observation is offered on item 6
(§7) — not a theorem, does not change any conclusion. **OP-A remains open**, exactly at the
boundary attempt 11 itself draws: a counterexample (or a case-(ii) certificate) at this freeze
must now be an intrinsically infinite-chaos object on *both* sides of the duality pairing, with
no finite-dimensional shadow, no analogue in attempt 2's Theorem B (which needs a sign
violation this family's no-bluffing coefficients never produce), and no numerical trace at
dimensions up to 8190 across rounds 9–11.

---

## 9. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a11_adjoint_mirror.py`, `a11_left_diag.py` | fresh foreground re-run, diffed against committed `*_out.txt` | bit-for-bit identical (only elapsed-time annotations differ) |
| Attempt 6 Theorem 2.3, attempt 7 Theorem 4.1(iv) | re-read from `git show` of their own branches, not attempt 11's paraphrase | both confirmed as attempt 11 characterises them; E.1 confirmed genuinely new composition |
| `c₁, c₂` formulas | independent hand re-derivation from Lemma E.2's general formulas | matches S5's machine-checked output exactly |
| `𝒜₄` exponent bookkeeping (Theorem E.3 Steps 1, 4; Lemma E.2's moments) | independent term-by-term Cauchy–Schwarz/Hölder tracing | closes exactly at `𝒜₄`; no higher moment silently needed |
| Corollary E.5's logical structure | direct re-reading against Theorem C / Theorem E.4's literal hypotheses | conjunction only, no gap |
| Stroock–Varadhan 1972, Millet–Sanz-Solé 1994 | WebSearch, fresh, not from memory | both confirmed real, correctly cited (title/authors/venue/year/pages) |
| Left-singular-vector Walsh-degree claim | independent code (`verify11_a11.py`: Kronecker-product WHT + `scipy.linalg.svd`) | confirms "pure degree 1, main = control" to 4+ significant figures |
| TODO/PLACEHOLDER/FIXME/NotImplemented | grep, note + both `a11_*.py` | clean |

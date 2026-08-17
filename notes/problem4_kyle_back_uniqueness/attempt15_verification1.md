# Problem 4, Attempt 15 — Adversarial Verification #1

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt15_kappa_roundtrip.md`
(commit `5bd01f4`), on branch `attempts/problem4-kappa-roundtrip` (based on
`attempts/problem4-riemann-characteristics`). **Verdict: PARTIAL — mathematical content
CONFIRMED, one specific numerical downgrade.** Every load-bearing theorem (X.1, X.2, X.3 +
Corollary X.4/X.5, X.6, Lemma X.5) was independently hand-re-derived from the cited
definitions (attempt 13's S9 identities and attempt 14's Theorem W.1/Lemma W.3a, not attempt
15's own paraphrase) and found **correct, with no gap, sign error, or unjustified step**. A
genuine implementation bug was found and fixed in the committed numerics
(`a15_composition.py`'s composed-operator matrix `C`); after the fix, the note's *qualitative*
headline finding (partial `|κ|`-cancellation, composed rate close to `|κ|`) is **not
overturned — the corrected numbers show a slightly stronger effect than the buggy ones
originally reported** — but the note's specific quoted digits for the measured composed rate,
interference deficit, and the N1b/N2 composition numbers need correction (given below), and
**one specific corroborating claim (§5.4/N5, "σ_min increasing under refinement, no kernel
forming") is reversed by the fix and should be treated as unestablished**, not confirmed.
**Nothing PROVEN is refuted.** No multiplicity is constructed by attempt 15, and none is
constructed or suggested by this verification. **OP-A remains open**, exactly as attempt 15
itself concludes.

I am independent adversarial verifier #1 of 2.

---

## 0. What was read, in full, before opening attempt 15

In the order the task specified: `notes/problem4_kyle_back_uniqueness/attempt1.md`,
`attempt2_symmetric_sector.md` (Theorem A, Theorem B); `attempt7_blowup.md` (via
`git show attempts/problem4-blowup:...`) for Theorem 2.1 (the normalised system), Theorem 4.1
(the wave mechanism, the first appearance of the `m₁₂m₂₁≥0` invariant), Lemma 5.1/Theorem 5.2
(the staged blow-up family); `attempt8_nonmarkov.md` (via `git show
attempts/problem4-nonmarkov:...`) for Definition 1.1, Lemma 2.1, Theorem 2.4, Theorem 3.1,
Corollary 2.6, Theorem 5.1 (the trichotomy); then, present directly on this branch's own
history: `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem R.1, the
reduction); `attempt10_chaos_duality.md` + both verifications (Theorem C, the adjoint duality
D.2/D.5/D.6/D.8); `attempt11_adjoint_mirror.md` + both verifications (Theorem E.1 — the
*second* appearance of the hyperbolic invariant and the "unbounded comparison flow"
Proposition E.1′ that attempt 14 identifies as W.4's extremizer; Lemma E.2, Theorem E.3,
Theorem E.4); `attempt12_spectral_threshold.md` + both verifications (Theorem H.7's
heavy-or-divisible dichotomy, Theorem H.9); `attempt13_divisible_energy.md` + both
verifications (Theorem M.1, M.2/M.2\*, **M.3 with its S9 verification-pair identities and the
`m₁₂,m₂₁,G,w` definitions this round's proofs are built directly on top of**, Theorem M.6 —
the *third* appearance of the invariant); `attempt14_riemann_characteristics.md` **in full**
plus both its verifications (Theorem W.1 — the Riemann-invariant diagonalization; Theorem
W.2/Proposition W.2′ — the characteristic representation and the `𝒯 = Φ_fwd∘ℐ_char∘(W̃·)`
fixed-point form; Lemma W.3a/W.3b and Theorem W.3 — the certificate; Theorem W.4 — the exact
sharpness of `e^{∫G}` and its identification with E.1′'s flow; Corollary W.5 and **§7.3's exact
open question**, read directly, not from attempt 15's paraphrase). Then
`attempt15_kappa_roundtrip.md` in full, `a15_symbolic.py` and `a15_composition.py` in full
(both before and after my own edit — see §3), and both output files.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt15_kappa_roundtrip.md` and
`research/problem4_kyle_back/a15_*.py`: **clean, no matches.**

---

## 1. Theorem X.1 (the round-trip cancellation) — independently re-derived, CONFIRMED

Re-derived from the exact closed-form frozen flow (attempt 14 Lemma W.3b's own closed form,
re-verified there and here): `|U|(τ) = e^{|κ|τ}|c̄| + (2a/|κ|)(e^{|κ|τ}−1)`,
`ρ = 1+½b|U| ≥ 1+(ab/|κ|)(x−1)`, `x := e^{|κ|τ}` (dropping the `|c̄|`-term only helps).

**(i)** `KV = x/ρ ≤ f(x) := x/(1+(ab/|κ|)(x−1))`. I computed `f'(x) = (1−c)/(1−c+cx)²`,
`c:=ab/|κ|`, independently: if `c<1` (`|κ|>ab`), `f` increases from `f(1)=1` toward the
asymptote `1/c=|κ|/(ab)`, and `f(x)−1/c = (c−1)/(c(1−c+cx)) < 0` for all `x≥1`, so
`f(x)<1/c` strictly, sup `=|κ|/(ab)`; if `c≥1`, `f` is non-increasing, sup `=f(1)=1`. Either
way `f(x) ≤ max(1,|κ|/(ab)) = C₁`, matching the theorem exactly, and I confirmed the reference
family (`ab=8>|κ|=3`) sits in the `c≥1` branch, so `C₁=1`, matching the grid check's
`worst=1.000000` attained at `x=1` (`u=t1`). **Confirmed.**

**(ii)** `K²/w = a·(x/ρ)·(x/φ)`, first factor `≤C₁` by (i). For the second, using
`ρ−1 ≥ (ab/|κ|)(x−1)` (from (i)'s bound) and `φ=a+θ(ρ−1)≥max(a,θ(ab/|κ|)(x−1))`, I split
into the two regimes `x≤1+a/c'` and `x≥1+a/c'` (`c':=θab/|κ|`) exactly as the note does, and
independently confirmed both give `x/φ ≤ 1/a+1/c' = 1/a+|κ|/(θab)`, matching
`C₂² = a·C₁·(1/a+|κ|/(θab))` exactly. **Confirmed.**

Re-ran `a15_symbolic.py` fresh: **bit-for-bit identical** to the committed
`a15_symbolic_out.txt` (S17a–d, S18a–b, S19a–d all PASS; `diff` against a fresh run: no
output). I additionally hand-verified S17a/b myself before running: `V²w = (1/ρ²)(φρ/a) =
φ/(aρ) = G/a²` (using `G=aφ/ρ`) — trivial but exact identity, correctly used later as the
load-bearing cancellation lever in Theorem X.3.

---

## 2. Theorem X.2 (the discounted energy estimate) — independently re-derived, CONFIRMED

This is the round's one genuinely new *inequality* (as opposed to algebraic identity), so I
re-derived it from Lemma W.3a's own **integral identity** (not from attempt 15's differential
restatement), independently, before comparing.

From attempt 14's Lemma W.3a proof (twice adversarially confirmed in round 14), backward-
integrating `d(R₊²+R₋²)` from `t` to `t1` gives the *exact* identity (not yet an inequality)

  `F(t) + E∫_t^{t1}[(I₊−√GR₊)²+(I₋+√GR₋)²] = 2E[ξ²] + E∫_t^{t1}[GF − 2γ(R₊−R₋)²]`,

`F:=E[R₊²+R₋²]`. Differentiating in `t` (treating `t` as the lower limit,
`d/dt∫_t^{t1}h = −h(t)`) gives, at a.e. `t`, with `Q(t):=E[(I₊−√GR₊)²+(I₋+√GR₋)²](t)`
(the *density*, not the cumulative integral):

  `F′(t) − Q(t) = −[G(t)F(t) − 2γ(t)E[(R₊−R₋)²](t)]  ⟺  Q(t) = F′(t)+GF−2γE(R₊−R₋)²`,

**exactly** attempt 15's displayed differential identity — I derived this myself from the
integral form before reading attempt 15's own derivation, and it matches term for term.
Bounding `−2γE(R₊−R₋)² ≤ |w′/w|F` (as in W.3a) gives `Q ≤ F′+gF`, `g:=G+|w′/w|`.

**The discount trick, checked.** `Ψ(u):=e^{−∫_u^{t1}g}` has `Ψ′=gΨ` (elementary — S19a
machine-checks this on a toy constant-`g` model and I additionally re-derived it directly:
`d/du[−∫_u^{t1}g] = g(u)`, so `Ψ′=g·Ψ` by the chain rule — no toy-model dependence needed for
this step, it is a pointwise fact for any locally-integrable `g`). Multiplying `Q≤F′+gF` by
`Ψ≥0` and integrating `[0,t1]`:

  `∫ΨQ ≤ ∫ΨF′ + ∫ΨgF = [Ψ(t1)F(t1)−Ψ(0)F(0)−∫Ψ′F] + ∫ΨgF = Ψ(t1)F(t1)−Ψ(0)F(0)`

(the `∫Ψ′F=∫gΨF` term **cancels the `∫ΨgF` term identically**, since `Ψ′=gΨ` — this is the
genuinely new move, correctly identified as such by the note; it is not present in W.3a, which
integrates the *inequality* directly rather than resolving *where in time* the backward energy
sits). With `Ψ(t1)=1`, `F(t1)=2E[ξ²]`, `Ψ(0)F(0)≥0` dropped: `∫₀^{t1}ΨQ ≤ 2E[ξ²]`.

**The integrand bound.** `I₊² ≤ 2(I₊−√GR₊)²+2GR₊²` (elementary `(a+b)²≤2a²+2b²`) and its
mirror give `E[I₊²+I₋²] ≤ 2Q+2GF`. Integrating against `Ψ`: `∫ΨE[I₊²+I₋²] ≤ 2∫ΨQ + 2∫GΨF ≤
2·2E[ξ²] + 2∫G·(ΨF)`. Using `ΨF ≤ 2E[ξ²]` pointwise (this is exactly W.3a's own already-
established Grönwall bound `F(u)≤2E[ξ²]e^{∫_u^{t1}g}=2E[ξ²]/Ψ(u)`, re-used, not re-derived —
correctly cited, not smuggled): `∫G·(ΨF) ≤ 2E[ξ²]∫G`. Total: `∫ΨE[I₊²+I₋²] ≤
4E[ξ²]+4E[ξ²]∫G = 4(1+∫G)E[ξ²]`, **exactly Theorem X.2**. **Confirmed by hand, no gap.**

**Numerics.** Re-ran the N3 block (embedded in `a15_composition.py`): fresh 20-draw random-`ξ`
check reproduces `max LHS/RHS = 0.0251` bit-for-bit against the committed output. This is a
validity check on non-extremal data (correctly disclosed as such, not a sharpness claim) and
I confirm it is not overstated anywhere in the note.

---

## 3. Theorem X.3 + Corollary X.4/X.5 (the composed bound, the certificate) — the round's core; independently re-derived channel by channel, CONFIRMED with no gap

This is exactly the place the task instructed me to apply maximum scrutiny ("composed-operator
norm bounds are a classically easy place to make a subtle error — conflating operator norm of
a composition with the product of individual norms incorrectly, or an unjustified
orthogonality assumption"). I re-derived the whole proof independently before checking it
against the note's own write-up.

**First: does the proof commit the classic fallacy?** No. Theorem X.3's proof never invokes
submultiplicativity `‖AB‖≤‖A‖‖B‖` and never assumes any orthogonality between the two
operators' extremizers. It bounds `E[e(t1)²]` **directly**, by splitting the explicit integral
definition `e(t1) = Φ_fwd[ν] = ∫K[½bVν₁dB − ½θbν₂du]` into a martingale channel and a drift
channel and bounding each with Theorem X.2's *time-resolved* energy estimate plus one exact
algebraic identity per channel. The "extremizer disjointness" material (Theorem X.6, Lemma
X.5) is presented **separately, afterward**, and — I confirmed this explicitly by tracing every
step of X.3's proof — is **not an ingredient of Theorem X.3's proof at all**. This is the
methodologically correct way to get a real composed-operator gain: derive the estimate through
the concrete definitions, not by assuming orthogonality and appealing to it.

**Channel (a) (martingale, `ν₁`), re-derived from scratch.** `ν₁²≤½(I₊²+I₋²)` (S17c: exact
algebra, `(I₊²+I₋²)/2−ν₁²=(I₊−I₋)²/4≥0`, re-checked). Writing
`K²V²e^{∫_u^{t1}g} = K²V²·e^{∫_u^{t1}g}` and inserting Ψ (`e^{∫_u^{t1}g}=1/Ψ(u)`), then using
the two identities `e^{∫_u^{t1}g}=e^{∫_u^{t1}G}·w(u)/w(t1)` (from `∫|w′/w|=ln(w(u)/w(t1))`,
`w` nonincreasing — attempt 14 Lemma W.3b, twice verified there, re-confirmed S19d here) and
**`V²w=G/a²`** (S17a, re-derived by me independently in §1): I got
`K²V²e^{∫_u^{t1}g} = K²(u)G(u)e^{∫_u^{t1}G}/(a²w(t1))`, **the same computation the note
performs**, and bounding `K²≤e^{2|κ|t1}`, `G≤Ḡ`, `e^{∫_u^{t1}G}≤e^{∫_0^{t1}G}`, `w(t1)≥1`
gives `≤ e^{2|κ|t1}Ḡe^{∫G}/a²`. Composing with X.2 (`∫ΨE[I₊²+I₋²]≤4(1+∫G)E[ξ²]`):

  `∫K²V²E[ν₁²]du ≤ ½·sup_u{K²V²/Ψ}·4(1+∫G)E[ξ²] ≤ 2(Ḡ/a²)(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`,

**exactly** what the note calls "channel (a)" — this is the bound on the *raw* integral
`∫K²V²E[ν₁²]`, before the `½b²` prefactor of the outer split `(*)` is applied; I checked this
against the final assembly and confirmed the `½b²`-prefactor is applied correctly downstream
(the note's "channel (a) ≤ 2(Ḡ/a²)…" phrase is not, on a literal reading, "the contribution to
`E[e(t1)²]`" — it is the bound on the pre-prefactor integral — this is not an error, just a
place a careless reader (I was one, briefly) could momentarily mis-attribute the `b²` factor;
the final formula is unambiguous and correct).

**Channel (b) (drift, `ν₂`), re-derived from scratch.** Pathwise Cauchy–Schwarz with weight
`wΨ`: `(∫K|ν₂|du)² ≤ (∫K²/(wΨ)du)·(∫wΨν₂²du)` — I confirmed this is legitimate Cauchy–Schwarz
(`K|ν₂| = [K/√(wΨ)]·[√(wΨ)|ν₂|]`) with the **first factor deterministic** (since `w,Ψ,K` are
all deterministic functions of the frozen coefficient trajectory, not of `ω`), so it factors
out of the expectation cleanly — `E[(∫K|ν₂|)²] ≤ (∫K²/(wΨ)du)·E∫wΨν₂²du`, matching the note.
Second factor: `wν₂²≤½(I₊²+I₋²)` (S17d, re-derived: `(I₊²+I₋²)/2−wν₂²=(I₊+I₋)²/4≥0`), so
`E∫wΨν₂² ≤ 2(1+∫G)E[ξ²]` by X.2 directly. First factor: `K²/(wΨ)=K²e^{∫_u^{t1}G}(w(u)/w(t1))/
w(u) = K²e^{∫_u^{t1}G}/w(t1)` — **I confirmed the `w(u)` cancellation is exact and identical**
(the `w(u)` in the numerator, from the `1/Ψ` identity, and the `w(u)` in the denominator,
from `wν₂²`'s own weight, cancel literally, not approximately) — so `∫K²/(wΨ)du ≤
e^{∫G}(e^{2|κ|t1}−1)/(2|κ|) ≤ e^{∫G+2|κ|t1}/(2|κ|)`, matching. Channel (b)'s contribution:
`(1/|κ|)(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`, matching exactly.

**Final assembly, re-derived and checked against the note digit for digit:**
`E[e(t1)²] ≤ ½b²·[2(Ḡ/a²)(1+∫G)e^{∫G+2|κ|t1}] + ½θ²b²·[(2/(2|κ|))(1+∫G)e^{∫G+2|κ|t1}]
= (1+∫G)e^{∫G+2|κ|t1}[b²Ḡ/a² + θ²b²/(2|κ|)]E[ξ²]`, giving
`C_comp = b²(max(a,θ)/a + θ²/(2|κ|))` **exactly as stated**. Numerically:
`C_comp = 16(2/2+1/6) = 16·7/6 = 18.6667` — hand-computed independently, matches
`a15_composition_out.txt`'s printed `18.6667` exactly.

**Corollary X.4's contradiction argument** (`E[ξ²]≤ω²E[e(t1)²]≤ω²·(X.3 bound)·E[ξ²]<E[ξ²]`
unless `ξ=0`, then `ν≡0` by W.2-uniqueness, then `e≡0`, `R₊≡R₋≡0` via the pathwise ODE
`d(R₊−R₋)=2γ(R₊−R₋)dt` backward from zero terminal) is routine and correct, re-checked.

**Corollary X.5(i)'s arithmetic**, hand-recomputed independently before consulting the script:
`Ξ_comp=Ḡ+2|κ|=4+6=10`; `2|κ|/Ξ_comp=6/10=0.600`; `>½ ⟺ 4|κ|>Ḡ+2|κ| ⟺ Ḡ<2|κ|`, true at the
reference family (`4<6`). **All matches, confirmed.** Corollary X.5(ii)'s modulo-status
(inheriting Proposition M.5(ii) verbatim, i.e. attempt 7 Theorem 5.2's Step-3 bootstrap
constants) is correctly and explicitly disclosed, not silently upgraded — checked against
attempt 13/14's own identical disclosures for the same inherited status.

**Numerics.** `a15_symbolic.py` and the `N4` block of `a15_composition.py` reproduce
bit-for-bit (see §5 for the composition-matrix caveat, which does **not** touch N4 — N4 is
pure closed-form arithmetic on `intG_of`/`cert_lhs`, no matrix involved).

**Verdict on Theorem X.3/Corollary X.4/X.5: CONFIRMED, no gap.** This is a real,
non-tautological composed-operator gain, obtained by legitimate direct estimation through
the concrete integral definitions — not by an unjustified orthogonality shortcut.

---

## 4. Theorem X.6 and Lemma X.5 (the extremizer geometry) — independently re-derived, CONFIRMED

**Theorem X.6.** Upper bound: `‖Φν‖ ≤ ½b(∫K²V²Eν₁²)^{1/2} + ½θb‖K‖₂‖ν₂‖` (triangle inequality
on the two terms of `Φ_fwd`'s definition, then `KV≤C₁` from X.1(i) and pathwise
Cauchy–Schwarz in `u` for the drift term), then Cauchy–Schwarz on the pair
`(½bC₁,½θb‖K‖₂)·(‖ν₁‖,‖ν₂‖)` gives `‖Φ_fwd‖ ≤ (¼b²C₁²+¼θ²b²‖K‖₂²)^{1/2}`. Lower bound: direct
evaluation at `ν*=(0,K/‖K‖₂)` gives the deterministic value `−½θb‖K‖₂`, `‖ν*‖=1`. Both
re-derived independently, matching exactly.

**Lemma X.5 (the twisted-parity lemma) — this is the round's most delicate new argument, and
I re-derived the whole intertwining computation from scratch before reading the note's own
proof.** Starting from attempt 13's own (twice-verified) `dΛ₁=m₁₂ν₂dt+ν₁dB`,
`dΛ₂=m₂₁ν₁dt+ν₂dB` with **deterministic** `m₁₂,m₂₁` (the frozen-coefficient hypothesis is
essential here and is respected — the note never applies this lemma off the frozen setting):
for the path-flip `S:B↦−B` (Wiener-measure-preserving), writing `d(X∘S)` for a process `X`
built from the *same* functional form of the driving path, `d(B∘S)=−dB` gives
`d(Λ₁∘S) = m₁₂(ν₂∘S)dt − (ν₁∘S)dB`. I then computed `d(−Λ₁∘S) = −m₁₂(ν₂∘S)dt+(ν₁∘S)dB
= m₁₂·(−ν₂∘S)dt + (ν₁∘S)dB`, matching the note's `dΛ̃₁=m₁₂ν̃₂dt+ν̃₁dB` **exactly**, with
`ν̃₁:=ν₁∘S`, `ν̃₂:=−ν₂∘S`; the mirror computation for `Λ̃₂:=+Λ₂∘S` gives `dΛ̃₂=m₂₁ν̃₁dt+ν̃₂dB`,
also exact. Terminal data: `Λ̃₁(t1)=−ξ∘S`, `Λ̃₂(t1)=0` (since `Λ₂(t1)≡0` always, part of the
R.1 boundary, independent of `ξ`).

**For `ξ` odd** (`ξ∘S=−ξ`): terminal becomes `(ξ,0)` — the **same** terminal data as the
original system — so by linear-BSDE uniqueness (Pardoux–Peng, the same well-posedness class
Theorem W.2 already establishes for this exact system) `(Λ̃,ν̃)≡(Λ,ν)`, giving the parity table
`Λ₁` odd, `Λ₂` even, `ν₁` even, `ν₂` odd — **matching the note exactly**, independently
re-derived. **For `ξ` even**: terminal becomes `(−ξ,0)`, so by *linearity* of the system in
the terminal data, `(Λ̃,ν̃)=−(Λ,ν)`, giving all four parities flipped relative to the odd case
— again matching exactly.

**The mean-zero consequence, checked.** Since `S` preserves Wiener measure,
`E[ν₂(u)] = E[ν₂(u)∘S] = E[−ν₂(u)] = −E[ν₂(u)]` for odd `ξ`, forcing `E[ν₂(u)]≡0` for every
`u` — elementary and correct. **The corollary** (`⟨ℐ_char[ξ],ν*⟩=0` for every odd `ξ` and every
*deterministic* `ν₂`-profile `ν*`, since `⟨(ν₁,ν₂),(0,K/‖K‖)⟩=∫(K/‖K‖)E[ν₂(u)]du=0`) is then
immediate and exact — **this is a genuine, rigorously proven exact orthogonality on half the
domain, not a numerically-suggested near-orthogonality.** I confirm the note does **not**
overstate this: it is explicit that the even sector is only *suppressed* (by `aV(t1)`), not
exactly zero, and correctly does not claim the two operators' extremizers coincide or that the
lemma alone closes the `|κ|`-round-trip question.

**Numerics (unaffected by the bug found in §5 — see there).** Re-ran the N2c block: bit-for-
bit reproduction, `ell_det(odd xi)` at `4.4e-20, 3.9e-19, 9.0e-20` and `max|E[ν2]|(odd)` /
`max|E[ν1]|(even)` at `8e-20…2.8e-17` across three trials — matching the note's claimed
`10⁻¹⁹⁻²⁰` exactly. The even-sector suppression scale `aV(t1)=1.8200e-2` also matches exactly.
**These numbers are computed via `apply_Ichar_levels`, which independently re-solves the
backward `(Λ,ν)` recursion from scratch for each `ξ` and never touches the `AF`/`C` matrices
at all** — so, unlike §5's finding, **N2c's exact-zero verification of Lemma X.5 is fully
reliable as reported.**

**Verdict on Theorem X.6/Lemma X.5: CONFIRMED, no gap.** A genuinely new, elegant, and
correctly-scoped exact symmetry — not previously observed in 14 rounds, and directly answers
half of attempt 14 §7.3's overlap question with a hard zero rather than a numerical estimate.

---

## 5. The numerics — a genuine implementation bug found, fixed, and its impact assessed

Per the task's explicit instruction to run all committed numerics and independently
reimplement at least one claim with different code/seeds, I did both, and found a real bug.

### 5.1 Reproduction

Fresh, unmodified runs of both committed scripts, foreground:

```
python a15_symbolic.py       → bit-for-bit identical to a15_symbolic_out.txt
python a15_composition.py    → bit-for-bit identical to a15_composition_out.txt (pre-fix)
```

Every number quoted in the note's prose traced to these files before I touched anything.

### 5.2 The bug

`build_ops(n, t1)` constructs three matrices: `AI_w` (representing `ℐ_char`, properly
normalised so its Euclidean-norm operator norm equals the physical `L²→ℍ²×ℍ²` operator norm),
`AF_w` (representing `Φ_fwd`, same normalisation convention), and — separately — an
**unnormalised** pair `AI_w_unnorm` (columns = raw leaf basis vectors, but each stacked block
scaled by `wgt(k):=√(dt·2⁻ᵏ)`, i.e. its OUTPUT is *already weighted*) and `AF` (built with
coefficients calibrated to accept **raw, unweighted** `ν`-values as input). The composition was
built as

```python
C = AF @ AI_w_unnorm    # comment: "both unweighted; correct since AF acts on
                        #  unweighted nu values and AI_w_unnorm produces them"
```

**The comment is false.** `AI_w_unnorm`'s output is `wgt(k)·ν`, not raw `ν` — I verified this
directly from the code (`blocks.append(wgt * nu1)` etc.). So `C=AF@AI_w_unnorm` silently feeds
`AF` (calibrated for raw `ν`) a *weighted* `ν`, introducing a spurious extra factor of
`wgt(level)` at every level's contribution to `e(t1)`.

**Independent confirmation, by direct simulation.** I wrote a from-scratch forward simulator
(no reuse of `AF`/`AI_w_unnorm`/`C`): given a random terminal `ξ`, solve the *same* backward
`(Λ,ν)` recursion (re-typed independently, matching attempt 13's `dΛ₁=m₁₂ν₂dt+ν₁dB` etc.
symbol for symbol) to get the raw `ν` arrays, then propagate the exact closed-form forward
integral `e_{child}=e_{parent}+K·½bV·ν₁·(±√dt) − K·½θb·ν₂·dt` level by level to the leaves —
this needs no matrix at all. At `n=5,6`, several random seeds and `t1` values:

| check | result |
|---|---|
| `AF @ (raw ν stack)` vs. direct forward simulation | matches to `2.8·10⁻¹⁷`–`2.5·10⁻¹⁷` (machine precision) |
| `AF @ (weighted ν stack)` [= what `AI_w_unnorm` actually outputs] vs. direct simulation | **off by `0.036`–`0.045`, against a signal scale of `0.037`–`0.073` — a 60–100% relative error** |
| committed `C = AF @ AI_w_unnorm` applied to a random `ξ` vs. direct simulation | **same large mismatch** (since `C@ξ = AF@(AI_w_unnorm@ξ) = AF@(weighted ν stack)`) |
| `AI_w` alone (properly normalised `ℐ_char`) vs. direct backward-recursion output | matches to `2.2·10⁻¹⁶` — **`AI_w` itself is correct** |
| `AF_w` alone (properly normalised `Φ_fwd`) vs. direct forward simulation, on a random *adapted* `(ν₁,ν₂)` process not derived from any `ξ` | matches to `1.8·10⁻¹⁵` — **`AF_w` itself is correct** |
| **fixed** `C := AF_w @ AI_w` (composing the two independently-verified-correct normalised operators; the internal `2^{±n/2}` factors cancel exactly) vs. direct simulation | matches to `2.5·10⁻¹⁷` |

So: **`AI_w` and `AF_w` are each individually correct** (this matters — see §5.4), but the
composition `C` as committed is **not** `Φ_fwd∘ℐ_char`; it is a different operator that
happens to agree with `Φ_fwd∘ℐ_char` only in the degenerate case `wgt(k)≡1` for every level
(never true here). This is exactly the kind of subtle error the task warned about, though its
actual character is a scaling/normalisation bug in the numerical harness, not a conceptual
error in composing two operator norms — the *proof* of Theorem X.3 (§3 above) never uses this
code and is unaffected.

### 5.3 The fix, applied directly

Per the task's instruction and this project's standing practice of fixing clean, well-isolated
bugs directly: I replaced the buggy line in `research/problem4_kyle_back/a15_composition.py`
with `C = AF_w @ AI_w` (verified correct in §5.2's table above), added a comment recording
what was wrong and why, and regenerated `a15_composition_out.txt` end to end (full script,
`≈2m20s`, all of N1–N5). The diff is two lines of substance plus an explanatory comment; no
other logic was touched. This is now committed (see §7 for the hash).

### 5.4 Impact on the note's specific numerical claims

**What is *not* affected** (these do not use `C`/`AI_w_unnorm`/`AF` at all, only the
independently-verified-correct `AI_w`/`AF_w`, or pure closed-form arithmetic, or a fresh
from-scratch backward solve):

- N3 (Theorem X.2 validity check), N4 (certificate arithmetic — pure closed-form), N2's
  `overlap = |⟨top-output(I_char), top-input(Phi_fwd)⟩|` value (`2.9·10⁻¹⁶`, computed from
  `AI_w`/`AF_w`'s own SVDs directly, not via `C`), N2b's parity-mass table, and **N2c's
  exact-zero verification of Lemma X.5** — all reproduce identically before and after the fix,
  and are correctly reported.

**What *is* affected, and the corrected values:**

| quantity | note's value (buggy `C`) | corrected value | direction of change |
|---|---|---|---|
| `r_I` (`‖ℐ_char‖` rate, n=10) | 2.67 | 2.67 (unaffected) | — |
| `r_F` (`‖Φ_fwd‖` rate, n=10) | 3.12 | 3.12 (unaffected) | — |
| `r_comp` (composed rate, n=8) | 3.20 | **2.92** | fixed value is *smaller*, i.e. closer to `\|κ\|=3` from below |
| `r_comp` (composed rate, n=10) | 3.27 | **2.98** | same direction, even closer to `\|κ\|=3` |
| deficit `r_I+r_F−r_comp` (n=8) | 2.48 | **2.76** | *larger* deficit, i.e. *stronger* cancellation |
| deficit (n=10) | 2.52 | **2.81** | same |
| N1b `‖comp‖` at `t1=1,2,3` (n=11) | `3.08·10⁻², 1.08, 27.44` | `1.309·10⁻¹, 2.819, 55.40` | changed (see note below on why the composed-rate *fit*, which is what matters, still moves the *same direction*) |
| N5 `σ_min(I−T)`, e.g. at `t1=1.57` | `n=8: 0.145 → n=10: 0.196` (**increasing**) | `n=8: 0.0728 → n=10: 0.0447` (**decreasing**) | **reversed** |
| N5 at `t1=2.00` | `n=8: 0.0146 → n=10: 0.0359` (increasing) | `n=8: 0.0307 → n=10: 0.0193` (decreasing) | **reversed** |

(Full corrected N1/N1b/N2/N5 tables are in the regenerated `a15_composition_out.txt`; every
number above is reproduced bit-for-bit by the committed, fixed script — I ran it twice.)

**Reading (i): the headline "interference / partial cancellation" finding survives, and is if
anything strengthened, not weakened.** The corrected composed-rate measurements (`2.92`–`2.98`)
sit *even closer* to `|κ|=3` than the buggy ones (`3.20`–`3.27`) — and now from *below*, at
both tested resolutions — while remaining comfortably under the proven ceiling
`(Ḡ+2|κ|)/2 ≈ 4.00`–`5.00` and far under the naive product `7.00`. So the note's central
qualitative claim in §0 item 6 and §5.3 — "the composition grows at essentially `Φ_fwd`'s rate
alone… whether the true composed rate is exactly `|κ|`… is the new sharp residue" — is **not
overturned by this bug; the corrected numbers make the `≈|κ|` reading more compelling, not
less.** The specific digits `3.27`/`2.52` throughout §0, §5.3, §6, §7.2 should be read as
`2.98`/`2.81` (n=10) instead; this does not change any conclusion drawn from them.

**Reading (ii): N5's specific corroboration does *not* survive, and should be withdrawn as
stated.** The note's §5.4 presents N5 as "a new, cleaner-normalized independent probe…
consistent with… no branch-(i) kernel forming", citing `σ_min` **increasing** under
refinement at every tested `t1`. With the fix, `σ_min` **decreases** under refinement at
`t1=1.57` and `t1=2.00` (the two points closest to and past the blow-up horizon `L*≈1.57`) —
the opposite of what is claimed. I extended this check to `n=11` (not in the note's own
harness) at both points: `t1=1.57`: `0.0728→0.0447→0.0373` (n=8,10,11); `t1=2.00`:
`0.0307→0.0193→0.0166`. The decrements are *shrinking* at each step (ratios `0.61,0.84` and
`0.63,0.86` respectively), which is *consistent with* eventual stabilisation but does **not**
establish it over only three points — and, critically, this is **exactly the ambiguous
signature rounds 9 and 10 of this thread specifically warned against reading on its own**:
raw `σ_min` decay under refinement is the *generic, expected* behaviour of this discretisation
even for provably-rigid deterministic-coefficient control problems (attempt 9 §5.2's own
control run), and only a **ratio against a matched control** (as rounds 9–11 did, and as this
round's N5 does *not* do) can distinguish genuine narrowing from ordinary non-compactness
conditioning. **My assessment: N5, as currently written and even after my fix, is
inconclusive — not evidence for a kernel, but also not the "no kernel forming" corroboration
claimed.** This is a real, if narrow, downgrade: the note's own §5.4 conclusion should be
read as unestablished by this diagnostic, pending a control-normalised re-run (the natural
fix — build `T` from a deterministic/constant boundary weight as the rounds-9-13 control did —
was not attempted in this pass either, for time; I flag it as the natural next step rather
than leaving the ambiguity unremarked).

**What this does and does not mean for OP-A.** Nothing here suggests a kernel exists — the
finding is that one *specific, new* piece of claimed corroborating evidence (N5) is not
actually established, not that the opposite is true. Rounds 9–11's own (independently, and
differently, verified) ratio/chaos diagnostics, and attempt 15's own Lemma X.5 (unaffected by
this bug, and rigorously proven, not merely numerical), are untouched and still argue against
a finite-chaos or parity-symmetric kernel living in the direction these operators probe.
**OP-A's status is unchanged: still open.**

---

## 6. Citation check

- **G. Liang, A. Lionnet, Z. Qian, arXiv:1011.3228** — not re-fetched this round (already
  independently fetched and confirmed accurate in both of attempt 14's verifications); the
  note's re-citation here ("re-confirmed... contains neither the channel-split cancellation
  nor any composed-tilt interference bound") is consistent with that prior, independently-
  verified finding.
- **arXiv:2402.15482** ("Norm attaining composition operators on Segal-Bargmann spaces",
  Bala & Bhuia) — **independently fetched this round** (WebFetch). Confirmed: real paper,
  title and authors as characterized, establishes norm-attainment of composition operators on
  Fock space and a criterion for sums of kernel functions to be extremal — **confirms the
  note's own characterization exactly** ("different setting, no interference bound"): the
  paper is about *single* composition operators attaining their own norm, not about the
  *interference* between two independently-defined operators' extremizers under composition,
  which is attempt 15's actual question. No overclaim found.
- **Fresh WebSearch** for "joint extremizer composed operator norm interference bound Girsanov
  tilt FBSDE": returned FBSDE/Girsanov-transform literature and unrelated hits (a wireless-
  spectrum "interference bound" false-positive); nothing resembling the channel-split
  cancellation or twisted-parity mechanism was found — consistent with the note's own "nothing
  found that supplies or pre-empts X.1–X.6" disclosure.

No citation issue found.

---

## 7. Task-specific questions, answered directly

**1. Is `Φ_fwd`'s extremizer/characterization correctly derived and correctly traced to its
origin in earlier rounds?** Yes. `Φ_fwd`'s definition is attempt 14 Proposition W.2′'s own
(twice-CONFIRMED) closed form, unchanged here; Theorem X.6's extremal-direction claim
(deterministic, drift-channel, `K`-profiled) is independently re-derived in §4 above and
matches the note exactly, with the martingale-channel boundedness (the structural sharpening
of attempt 13 Lemma M.3c) correctly attributed to Theorem X.1.

**2. The disjoint/small-overlap claim and the improved combined bound — checked very
carefully; is the actual overlap/inner-product computation independent and correct, and is
there an unjustified orthogonality assumption or a conflated composition-norm bound?** As
detailed in §3, **Theorem X.3's proof does not use or assume any orthogonality at all** — it
is a direct estimate through the concrete definitions, channel by channel, and I re-derived
every step by hand and found it correct. The *actual* orthogonality claim (Lemma X.5) is a
separate, later, independently-proven exact symmetry (§4), also verified correct and
correctly *not* used as an ingredient of X.3's proof. Neither result commits the fallacy the
task warned about. The one place a real error was found is not in this reasoning at all, but
in the **numerical harness** (§5) — a normalization-convention bug in matrix construction,
unrelated to the composed-operator-norm reasoning itself.

**3. Full or partial closure of OP-A, or of an entire H.7 subsector?** Not claimed anywhere.
Checked explicitly: §0, §7.1, §7.2 of the note all state OP-A remains open, both H.7
subsectors (spectrally heavy / boundary-divisible) remain open, and no multiplicity is
constructed. I confirm this framing is accurate and not oversold anywhere, including in the
places (§0 item 5's "measured truth is stronger than the theorem") that could tempt an
overclaim — the note consistently keeps the *proven* claim (`Ξ_comp=Ḡ+2|κ|`, frontier `<1`
universally) separate from the *measured* speculation (`≈|κ|` exactly), and explicitly labels
the latter OPEN.

**4. Do the extremizers coincide (a sharp final obstruction)?** Not claimed — the note claims
the opposite (partial *disjointness*), and I have independently verified that claim (Lemma
X.5) is exact and correct on the odd sector, with the even-sector suppression correctly
labelled NUMERICAL rather than proven.

**5. Does the note's honest "resists a clean answer" framing hold up?** Yes — attempt 14's
§7.3 question is answered as "partially disjoint, provably" (a real theorem, X.3, plus a
partial exact-orthogonality mechanism, Lemma X.5) but the *full* question ("is the true
composed rate exactly `|κ|`?") is honestly left open, and after my fix, the empirical evidence
for that residual conjecture is if anything *more* supportive than what the note itself
reports (§5.4 above) — a genuine, checked instance of the note under-claiming rather than
over-claiming on its own numerics.

**6/7. Numerics and citations.** Covered in §5–6 above.

---

## 8. Overall verdict

**PARTIAL.** All six load-bearing theorems (X.1, X.2, X.3, Corollary X.4/X.5, X.6, Lemma X.5)
are **CONFIRMED**: independently hand-re-derived from the actual cited definitions (not
attempt 15's paraphrase), with no sign error, no circularity, no unjustified orthogonality
assumption, and no gap found anywhere, including at the specific place (the composed-operator
bound) the task demanded the most scrutiny. `a15_symbolic.py` reproduces bit-for-bit. **Nothing
PROVEN is refuted.**

A genuine, confirmed implementation bug was found in `a15_composition.py`'s composed-operator
matrix construction (§5), independently diagnosed via a from-scratch brute-force cross-check,
fixed directly in the repository, and the full script re-run end to end. The fix:

- **does not** touch any proven theorem (none of which depends on this code);
- **does not** overturn the note's qualitative headline numerical finding (partial
  `|κ|`-cancellation, composed rate near `|κ|`) — the corrected numbers show a *slightly
  stronger* version of the same effect;
- **does** require correcting the specific quoted digits for the measured composed rate and
  interference deficit throughout §0/§5.3/§6/§7.2 (`3.27→2.98`, `2.52→2.81` at n=10; see the
  table in §5.4);
- **does** reverse and thereby withdraw the specific N5 claim ("`σ_min` increasing under
  refinement, no kernel forming") — this specific corroboration is unestablished, not
  confirmed, and should not be cited as evidence either for or against a kernel without a
  proper control-normalized re-run.

**No multiplicity is constructed, no non-existence proof beyond the certificate's own explicit
reach is established, by attempt 15 or by this verification. OP-A remains open**, exactly as
attempt 15 itself concludes, and this verification's one substantive downgrade (N5) does not
change that status — it only means one piece of *proposed new* corroborating evidence should
not yet be counted, while everything else in the note's proven mathematical content stands.

**Residual open items, unchanged:** both of attempt 12 Theorem H.7's subsectors (spectrally
heavy / boundary-divisible); the equilibrium-realisation gap (attempt 8 §5.5); `(Q3)`
(path-dependent families beyond `δ₀`); attempt 2 §4.4's borderline sliver; the
Markov-throughout blow-up families (outside Theorem R.1's scope); all of OP-B. **Sharpened by
this verification:** attempt 15's own successor question ("is the true composed rate exactly
`|κ|`?") — now on firmer empirical footing (§5.4) than the note's own (buggy) numbers gave it,
still unproven. **New from this verification:** N5's `σ_min`-refinement claim needs a proper
control-normalised re-run before it can be counted as corroboration in either direction.

---

## 9. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a15_symbolic.py` | fresh re-run | bit-for-bit identical to committed output |
| `a15_composition.py` (pre-fix) | fresh re-run | bit-for-bit identical to (pre-fix) committed output |
| Theorem X.1 | independent hand re-derivation, both parts | matches exactly |
| Theorem X.2 | independent hand re-derivation from Lemma W.3a's *integral* identity (not attempt 15's differential restatement) | matches exactly, including the `Ψ′=gΨ` cancellation mechanism |
| Theorem X.3 (channels a, b) | independent hand re-derivation of every inequality and identity, checked for the specific composed-norm fallacy the task named | matches exactly; no orthogonality assumption used |
| Corollary X.4/X.5 | independent hand recomputation of all arithmetic | matches exactly |
| Theorem X.6 | independent hand re-derivation (upper + lower bound) | matches exactly |
| Lemma X.5 (twisted parity) | full independent re-derivation of the intertwining SDEs and both parity tables, from attempt 13's primary `(Λ,ν)` definitions | matches exactly |
| `verify15_composition_check2.py` | from-scratch brute-force forward/backward tree simulation (no reuse of `a15_composition.py`'s matrix code), used to discover the `C`-matrix bug | found the bug: `C=AF@AI_w_unnorm` disagrees with direct simulation by 60-100% of signal; `AI_w`, `AF_w` individually agree to machine precision |
| `verify15_fixed_composition.py`, `verify15_fixed_N5_N2.py` | recomputation of N1/N1b/N2/N5 with the corrected `C=AF_w@AI_w`, cross-checked against the actual repo fix's own re-run | consistent; drove the corrected-values table in §5.4 |
| `a15_composition.py` (post-fix) | fixed and re-run end to end (`≈2m20s`) | new `a15_composition_out.txt` committed |
| Liang–Lionnet–Qian arXiv:1011.3228 | relied on attempt 14's own two independent fetches (not re-fetched) | consistent |
| arXiv:2402.15482 | independently fetched (WebFetch) | confirmed accurate as characterized |
| Literature search (composed Girsanov/joint-extremizer) | independent WebSearch | nothing found, consistent with the note's disclosure |
| `TODO\|PLACEHOLDER\|FIXME\|NotImplemented` grep | note + both `a15_*.py` | clean, no matches |

All scratch/exploratory scripts referenced above live at
`D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\verify15_*.py`
(verification-only, not committed — the durable fix is the two-line change to
`research/problem4_kyle_back/a15_composition.py` plus its regenerated output file, both
committed on this branch — see the commit referenced below).

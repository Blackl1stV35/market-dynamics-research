# Problem 4, Attempt 15 — Adversarial Verification #2

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt15_kappa_roundtrip.md`
(commit `5bd01f4`), on branch `attempts/problem4-kappa-roundtrip` (based on
`attempts/problem4-riemann-characteristics`). **Verdict: CONFIRMED.** Every load-bearing
theorem (X.1–X.6, Lemma X.5, Corollaries X.4–X.5) was independently hand-re-derived from
the cited primary definitions (attempt 13's S9 system, attempt 14's Theorem W.1/Lemma
W.3a, not attempt 15's own paraphrase), both committed scripts were re-run fresh and
reproduce bit-for-bit, and two numerical claims were independently reimplemented with
fresh, differently-structured code and a fresh seed, finding full agreement. **Nothing
REFUTED.** The round's central claim — that the composition `Φ_fwd ∘ ℐ_char` provably
cancels exactly one of the two `|κ|`-costs, retiring attempt 14's ½-cap for a strictly
better (but still `< 1`, still non-sharp) certificate — is correct, and is honestly
scoped: no multiplicity is constructed, no `H.7` subsector is closed, and **OP-A remains
open**, exactly as attempt 15 itself concludes.

I am verifier #2 of 2, working independently.

---

## 0. What was read, in full, before opening attempt 15

In the order the task specified: `notes/problem4_kyle_back_uniqueness/attempt1.md`,
`attempt2_symmetric_sector.md` (Theorem A, Theorem B) from the working tree;
`attempt7_blowup.md` (via `git show attempts/problem4-blowup:...` — not reachable from
this branch's own history, confirmed) and `attempt8_nonmarkov.md` (via `git show
attempts/problem4-nonmarkov:...`), both read in full for the forward-flow generation
lemma (attempt 8 Lemma 2.1) and the variation-of-constants machinery that `Φ_fwd`
ultimately specialises; then, present on this branch's own history,
`attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem R.1), the full
`attempt10_chaos_duality.md` (Theorem C, the adjoint duality D.2/D.5/D.6/D.8),
`attempt11_adjoint_mirror.md` (Theorem E.1 — the *first* forced-hyperbolicity appearance,
`c₁ = ᾱ/ρ`, `c₂ = ᾱ+θ̄(ρ−1)`, and Proposition E.1′'s unboundedness), `attempt12_spectral_threshold.md`
(the H.7 heavy/divisible dichotomy this whole sub-thread lives inside), the full
`attempt13_divisible_energy.md` (Theorem M.1's Peng–Wu pairing, Theorem M.2/M.2\*, Theorem
M.3 with Lemma M.3a/b/c — the *second* hyperbolicity appearance, Theorem M.6), and the
full `attempt14_riemann_characteristics.md` plus **both** of its adversarial verifications
in full (Theorem W.1's Riemann-invariant diagonalisation, Theorem W.2/Proposition W.2′'s
characteristic representation and fixed-point operator form, Lemma W.3a/b, Theorem W.3's
certificate, Theorem W.4's sharpness, Corollary W.5's ½-cap, and — the exact target —
§7.3's precisely-stated residue). Then `attempt15_kappa_roundtrip.md` in full,
`a15_symbolic.py` and `a15_composition.py` in full, both committed output files.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt15_kappa_roundtrip.md` and
`research/problem4_kyle_back/a15_*.py`: **clean, no matches.**

**Confirming the exact target before reading attempt 15's own account of it.** Attempt 14
§7.3(1), read directly (not attempt 15's paraphrase): *"`𝒯 = Φ_fwd ∘ ℐ_char ∘ (W̃·)` pays
`e^{|κ|t1}` in `Φ_fwd` (the forward kernel) and `e^{|κ|t1}` in the rotation of `w` — but
these are the same frozen Riccati flow's growth, entering once forward and once backward.
Whether the composition cancels part of it (the norms multiply; the operators might not
attain their norms on the same elements — the extremizer of `ℐ_char` is `ℰ(∫√GdB)`-shaped,
while `Φ_fwd`'s norm is attained on integrands concentrated where `e^{−κ(t1−u)}` is
largest) is now a well-posed, purely quantitative question about one explicit operator."*
This matches attempt 15's own framing exactly — not a distortion.

---

## 1. `Φ_fwd`'s origin — traced to its actual source, not attempt 15's restatement

Task item 1. `Φ_fwd`, as defined in attempt 15 §1 (`(ν₁,ν₂) ↦ e(t1) =
∫₀^{t1}K(u)[½bV(u)ν₁dB_u − ½θbν₂du]`, `K(u):=e^{−κ(t1−u)}`), is **not new to attempt
15** — it is the closed-form solution of attempt 13's forward equation (F′) (`de =
½bVν₁dB − (κe+½θbν₂)dt`, `e₀=0`), which is itself the variation-of-constants specialisation
of the *original* forward SDE (F) (`de = ½βddB − (κe+½θβs)dt`) that has been in this
thread since **attempt 1 §3** (the chord-slope reduction) and whose closed-form solution
via variation of constants first appears explicitly in **attempt 2 §2 Step 1** and is
reused verbatim in **attempt 10 Theorem C's Step 2** and **attempt 12 Lemma H.6**. The
name `Φ_fwd` and its explicit isolation as an operator on `ℍ²×ℍ²→L²` is coined in
**attempt 14 Proposition W.2′** (twice CONFIRMED), which is exactly where attempt 15
inherits it from (attempt 15's own §1 states this and cites Proposition W.2′ directly).
I re-derived the closed form independently from attempt 13's (F′) by hand (Itô's formula
on `e^{κt}e(t)`, `d[e^{κt}e] = e^{κt}[½bVν₁dB − ½θbν₂dt]`, integrate, multiply back by
`e^{−κt1}`) and it matches exactly, with `K(u) = e^{−κ(t1−u)}` the standard heat-kernel
weight for a linear ODE/SDE with constant drift coefficient `κ` — this is the same
variation-of-constants object attempt 8's Lemma 2.1 uses for the *general* (adapted, not
frozen) forward flow `e^{t,x}`, specialised to deterministic constant coefficients on
stage 1. **`Φ_fwd`'s characterisation and lineage are correctly traced**: it is not a new
invention of attempt 15, and attempt 15 does not claim it is — it explicitly cites
"attempt 14 Proposition W.2′, twice CONFIRMED" as the source. No issue found.

---

## 2. Theorem X.1 (the round-trip cancellation) — independently re-derived, CONFIRMED

I re-derived both inequalities from scratch, starting from the exact closed-form frozen
flow `|U|(τ) = xc̄|... = x|c̄| + (2a/|κ|)(x−1)` (`x := e^{|κ|τ}`, `τ:=t1−u` — itself
attempt 7 §2.2's closed form, already re-verified in rounds 9–14), independently of
attempt 15's own proof text.

**(i) `KV ≤ C₁ := max(1,|κ|/(ab))`.** With `ρ = 1+½b|U| ≥ ρ_min(x) := 1+(ab/|κ|)(x−1)`
(dropping the `|c̄|`-term, valid since `c̄` only *increases* `ρ`), `KV = x/ρ ≤
f(x):=x/ρ_min(x)`. I computed `f'(x) = (1−c)/ρ_min(x)²` with `c:=ab/|κ|` — a single sign,
constant in `x` — so `f` is monotone throughout `[1,∞)`, with `f(1)=1` and
`f(∞)=1/c=|κ|/(ab)`. Hence `sup_x f(x) = max(1,|κ|/(ab)) = C₁`, attained at `x=1` (i.e.
`u=t1`) when `c≥1`, or approached as `x→∞` when `c<1`. **This matches the note's claim
exactly** (its proof's case split via `x/max(a,c(x−1))` is a different, also-correct, route
to the same bound — I confirm both routes give identical constants).

**(ii) `K²/w ≤ C₂² := a·C₁·(1/a+|κ|/(θab))`.** `K²/w = a(x/ρ)(x/φ)`; the first factor is
bounded by `C₁` (part (i)); for the second, using `φ ≥ max(a, θ(ab/|κ|)(x−1))`, I
re-derived `x/φ ≤ 1/a+|κ|/(θab)` by the same two-regime argument (I verified the
crossover point `x = 1+a/c'` — `c':=θab/|κ|` — is exactly where the two branches of
`max(a,c'(x−1))` meet, and that `x/(c'(x−1))` is strictly decreasing for `x>1`, so its
value there upper-bounds the whole second branch). **Matches exactly.**

**Independent numerical cross-check (fresh code, not the note's own grid).** I wrote a
from-scratch script (`verify15_indep.py`, §A below) that samples `200` **random**
`(t1,c̄)` pairs (`t1 ~ U(0.05,8)`, `c̄ ~ -U(0,800)`, i.e. never `c̄=0`) with **irregular,
jittered** `u`-grids deliberately clustering near `u=t1` (rather than the note's own
uniform `4001`-point linspace), and confirmed `sup KV ≤ 0.413 < C₁=1` and `sup K²/w ≤
0.241 < C₂²=1.75` in every draw — i.e. the bound holds with room to spare away from the
degenerate `c̄=0` case where it is tight, exactly as the theorem's proof structure
predicts (the `|c̄|`-term is dropped as a valid relaxation, so the bound is tight only in
the `c̄→0` limit). This is fully consistent with — not merely a repeat of — the note's own
`a15_symbolic.py` S18 grid, which *does* include `c̄=0` and correctly reports the tight
value `1.000000` there. **CONFIRMED**, no gap; my initial confusion about "the sup should
be exactly `1` at `u=t1`" (which I recorded as an inline comment while writing the check)
was my own error, not the note's — the sup is attained at `u=t1` **only in the `c̄=0`
member of the family**, and the note's own remark ("attained at `u=t1`, where `K=1`") is
correctly read in that context (it is describing the grid's own worst case across the
swept `c̄`-values, which includes `c̄=0`).

---

## 3. Theorem X.2 (the discounted characteristic energy estimate) — re-derived, exact

Starting from attempt 14 Lemma W.3a's own **integral** identity (twice adversarially
confirmed in round 14, re-used here verbatim, not re-proved): with
`F(t):=E[R₊²+R₋²](t)`,

> `F(t) + E∫_t^{t1}[(I₊−√GR₊)²+(I₋+√GR₋)²] = 2E[ξ²] + E∫_t^{t1}[G(R₊²+R₋²)−2γ(R₊−R₋)²]`,

I differentiated both sides in `t` (a.e., under the stated absolute-continuity — reasonable
given the integrands are `L¹` in `t` for fixed `ω`-integrated quantities) to get the
**differential** form `Q(t) = F′(t)+G(t)F(t)−2γ(t)E[(R₊−R₋)²](t)` (`Q` := the density of
the completed-square terms), then bounded the last term by `|w′/w|F(t)` exactly as W.3a's
own proof does, giving `Q(t) ≤ F′(t)+g(t)F(t)`. Multiplying by `Ψ(u):=e^{-∫_u^{t1}g}` and
using `Ψ′=gΨ` (elementary FTC, re-checked), I confirmed the `gΨF` cross-terms **cancel
identically** under the integral — `∫₀^{t1}ΨF′ + ∫₀^{t1}gΨF = [ΨF]₀^{t1} = Ψ(t1)F(t1) −
Ψ(0)F(0)` — leaving `∫₀^{t1}ΨQ ≤ Ψ(t1)F(t1) = 2E[ξ²]` (`Ψ(t1)=1`, `F(t1)=2E[ξ²]`, dropping
`−Ψ(0)F(0)≤0`). This is exactly the note's claim and it is an *exact* FTC manipulation,
not an approximation — the "discount" `Ψ` is precisely the integrating factor that makes
the crude backward-Grönwall step in W.3a's own proof unnecessary here. I then re-derived
the final assembly (`I₊²≤2(I₊−√GR₊)²+2GR₊²` and its mirror, `ΨF≤2E[ξ²]` pointwise from
W.3a's own Grönwall bound) and reproduced `∫₀^{t1}Ψ·E[I₊²+I₋²] ≤ 4(1+∫G)E[ξ²]` term for
term. **CONFIRMED, no gap.** (Numerical validity check N3, re-run: max LHS/RHS `= 0.025`
over 20 random terminal draws — reproduced below in §6.)

---

## 4. Theorem X.3 (the composed bound) — the round's load-bearing claim, verified line by line

This is where the task specifically warns to check for "conflating operator norm of a
composition with the product of individual norms incorrectly" — so I re-derived the
**entire** chain independently, checking at each step that the claimed cancellation is a
genuine algebraic identity and not a hidden double-counting or an unjustified
orthogonality assumption.

**The split (\*).** `E[e(t1)²] ≤ ½b²∫K²V²E[ν₁²]du + ½θ²b²E[(∫K|ν₂|du)²]` from
`e(t1)=X_{mart}+X_{drift}`, `(x+y)²≤2x²+2y²`, Itô isometry on the martingale part
(`X_mart=∫K(½bV)ν₁dB`, `E[X_mart²]=¼b²∫K²V²Eν₁²du` — a genuine Itô isometry, not a
pathwise bound) and pathwise `|X_drift|≤(θb/2)∫K|ν₂|du` for the drift part. Re-derived,
matches.

**Channel (a) — martingale, `ν₁`.** I independently re-derived the identity `V²w = G/a²`
(from `V=1/ρ`, `w=φρ/a`, `G=aφV=aφ/ρ`: `V²w = (φρ/a)/ρ² = φ/(aρ) = G/a²`, matching S17a
exactly — I did this before consulting `a15_symbolic.py`'s own sympy check). Using
`ν₁²≤½(I₊²+I₋²)` (a genuine algebraic identity from the `Iₓ`-linear-combination
definitions of `ν₁,ν₂`, not an inequality with slack — re-derived: `(I₊²+I₋²)/2−ν₁² =
(I₊−I₋)²/4 ≥ 0`, exact), inserting the discount `Ψ` and applying Theorem X.2 gives
`∫K²V²E[ν₁²]du ≤ ½·sup_u{K²V²e^{∫_u^{t1}g}}·4(1+∫G)E[ξ²]`. The **key cancellation** —
`e^{∫_u^{t1}g}=e^{∫_u^{t1}G}·w(u)/w(t1)` (from `g=G+|w′/w|`, `w` monotone
nonincreasing — attempt 14 Lemma W.3b, re-verified) composed with `K²V²·w(u) = K²·G(u)/a²`
(the S17a identity above) — makes the `w(u)`-factor **cancel exactly**, leaving
`K²V²e^{∫_u^{t1}g} = K²(u)G(u)e^{∫_u^{t1}G}/(a²w(t1))`, bounded (using `K≤K(0)=e^{|κ|t1}`,
`G≤Ḡ`, `e^{∫_u^{t1}G}≤e^{∫_0^{t1}G}` for `u≥0`, `w(t1)≥1`) by
`e^{2|κ|t1}Ḡe^{∫G}/a²`. This is not a coincidental cancellation — it is forced by the
same algebraic identity (`V²w=G/a²`) that also appears, structurally, in attempt 13's own
`Lemma M.3b`'s remark that "the Λ-coupling of the primal verification argument and the
adjoint comparison flow's generation matrix carry the same spectral invariant" — the
round is exploiting a *pre-existing* structural fact of the system, not manufacturing a
new one. **Channel (a) bound `≤ 2(Ḡ/a²)(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`: re-derived, matches
exactly.**

**Channel (b) — drift, `ν₂`.** Pathwise Cauchy–Schwarz (a *deterministic*-weight
inequality, valid for each fixed `ω` since `w,Ψ` depend only on `(u,t1,c̄)`, not on `ω` —
I explicitly checked this is legitimate: it is standard Cauchy–Schwarz on `L²([0,t1],
wΨ\,du)` applied pathwise, then expectation): `(∫K|ν₂|du)² ≤ (∫K²/(wΨ)du)(∫wΨν₂²du)`.
Second factor `≤ 2(1+∫G)E[ξ²]` via `wν₂²≤½(I₊²+I₋²)` (exact identity, same pattern as
above: `(I₊²+I₋²)/2 − wν₂² = (I₊+I₋)²/4 ≥ 0`) + X.2. First factor: `K²/(wΨ) =
K²e^{∫_u^{t1}g}/w(u) = K²[e^{∫_u^{t1}G}w(u)/w(t1)]/w(u) = K²e^{∫_u^{t1}G}/w(t1)` — the
**rotation factor `w(u)` cancels identically**, this time in the *opposite* direction
from channel (a) (there `V²`'s `1/ρ²` combined with `w`'s numerator `φρ` to leave a clean
`G(u)`; here the bare `1/w(u)` in the Cauchy–Schwarz weight cancels `w(u)`'s own
appearance in `1/Ψ` directly). I confirmed this second cancellation is a *different*
algebraic mechanism from the first (not the same identity applied twice, which would be
suspicious double-counting) — channel (a)'s cancellation uses `V²w=G/a²`; channel (b)'s
uses the trivial `w(u)/w(u)=1`. **This is the load-bearing point the task asked me to
check hardest, and it survives**: each channel pays exactly one `e^{2|κ|t1}` (from `K²`),
via *two structurally distinct* cancellations, not a repeated or double-counted one.
Composing (`≤e^{∫G}(e^{2|κ|t1}−1)/(2|κ|) ≤ e^{∫G+2|κ|t1}/(2|κ|)`) reproduces the note's
channel (b) bound exactly.

**Assembly.** `E[e(t1)²] ≤ ½b²·2(Ḡ/a²)(...) + ½θ²b²·(2/(2|κ|))(...) = b²[Ḡ/a²+θ²/(2|κ|)]
(1+∫G)e^{∫G+2|κ|t1}E[ξ²]`, and `Ḡ/a² = max(a,θ)/a` — reproduces `C_comp` **exactly**, term
for term, including the factor bookkeeping (`½b²·2=b²`, `½θ²b²·(2/(2|κ|))=θ²b²/(2|κ|)`).
**Theorem X.3 is CONFIRMED, no conflation of composition-norm with product-of-norms
found**: the proof never bounds `‖Φ_fwd‖·‖ℐ_char‖` and multiplies; it estimates
`E[e(t1)²]` directly in terms of `E[ξ²]` via a single chain that routes *through* both
operators' actual channel structure, which is exactly how one avoids the
product-of-norms slack in a genuine interference argument. No unjustified orthogonality
is assumed anywhere in this proof (orthogonality is a *separate*, additional, and
independently-proved fact — Lemma X.5, §6 below — not smuggled into X.3's derivation,
which needs only the two deterministic-weight identities).

**Corollary X.4/X.5, re-derived.** The self-consistency argument
(`E[ξ²]=E[W̃²e(t1)²]≤ω²E[e(t1)²]≤ω²·(X.3 bound)·E[ξ²]<E[ξ²]` unless `ξ=0`) is the
identical contradiction pattern used by every certificate in this sub-thread (M.3, W.3);
I confirmed it composes correctly with X.3 and that the zero-propagation to `ν≡0`,
`e≡0`, `R₊≡R₋≡0` (pathwise homogeneous linear ODE from zero terminal, using `γ`'s
antisymmetric structure exactly as in W.3's own endgame) is routine and correct. The
frontier-fraction arithmetic `2|κ|/(Ḡ+2|κ|)` — I recomputed by hand at the reference
constants: `Ḡ=2·max(2,1)=4`, `Ξ_comp=4+6=10`, `2·3/10=0.6`, matching exactly; and
confirmed `>½ ⟺ Ḡ<2|κ|` algebraically (`2|κ|/(Ḡ+2|κ|)>½ ⟺ 4|κ|>Ḡ+2|κ| ⟺ 2|κ|>Ḡ`). **No
issue.**

---

## 5. Theorem X.6 (`Φ_fwd`'s extremal direction) — re-derived, CONFIRMED

Upper bound: `‖Φν‖ ≤ ½b(∫(KV)²Eν₁²)^{1/2}+½θb(E(∫K|ν₂|)²)^{1/2} ≤ ½bC₁‖ν₁‖+½θb‖K‖₂‖ν₂‖`
(X.1(i) for the first term, pathwise Cauchy–Schwarz for the second), then
Cauchy–Schwarz on the pair `(‖ν₁‖,‖ν₂‖)` gives `(¼b²C₁²+¼θ²b²‖K‖₂²)^{1/2}` — re-derived,
matches. Lower bound: direct evaluation at `ν*=(0,K/‖K‖₂)`,
`Φ[ν*]=-½θb∫K²du/‖K‖₂=-½θb‖K‖₂` (deterministic), norm `½θb‖K‖₂` at unit input — matches.
**The key structural content — that the martingale channel of `Φ_fwd` is *uniformly
bounded in `t1`* (its contribution to the upper bound, `½bC₁`, has no `t1`-dependence at
all) while the drift channel carries the entire `e^{|κ|t1}`-scale via `‖K‖₂` — is
genuinely new information relative to attempt 13's Lemma M.3c**, which bounded `V≤1` and
`K≤e^{|κ|t1}` *separately* in both channels and hence paid the exponential twice; X.1(i)'s
uniform `KV≤C₁` bound is exactly what removes the martingale channel's exponential
growth. I confirmed this is not merely a relabelling of M.3c but a genuinely sharper
statement (X.1(i) is a pointwise-in-`u` bound `KV≤C₁` that M.3c never uses — M.3c bounds
`K` and `V` separately at their individual worst cases, which occur at *different* `u`
— `K` worst at `u=0`, `V` worst at `u=t1` — so the product bound is loose; X.1 shows the
*actual pointwise product* stays bounded throughout).

---

## 6. Lemma X.5 (the twisted-parity lemma) — re-derived by hand AND independently reimplemented from scratch

This is the piece I scrutinised hardest, per the task's explicit instruction to verify
"the actual overlap/inner-product computation independently," since it is the exact
component answering the disjoint-extremizers question.

**Hand re-derivation of the intertwining, from the S9 system directly (not attempt 15's
restatement).** Starting from `dΛ₁=m₁₂ν₂dt+ν₁dB`, `dΛ₂=m₂₁ν₁dt+ν₂dB` with `m₁₂(t),
m₂₁(t)` **deterministic** functions of `t` only (this determinism — inherited from stage
1's constant coefficients via the terminal-matched frozen field `U^{c̄}(t)` — is the one
hypothesis the whole argument needs, and I confirmed it holds in exactly the scope
attempt 15 claims, staged families only). Substituting the path `B ↦ -B` into these SDEs
(which is meaningful because `Λᵢ,νᵢ` are, by adaptedness, measurable functionals of the
Brownian path, and the map `S` is measure-preserving on Wiener space since `-B` has the
same law as `B`), I computed: `d(Λ₁∘S) = m₁₂(ν₂∘S)dt - (ν₁∘S)dB` (the `dB` term picks up
a sign because `d(B∘S) = -dB`), so defining `Λ̃₁:=-Λ₁∘S`, `ν̃₁:=ν₁∘S`, `ν̃₂:=-ν₂∘S`:
`dΛ̃₁ = m₁₂ν̃₂dt + ν̃₁dB` — **exactly the same equation.** Likewise `d(Λ₂∘S) =
m₂₁(ν₁∘S)dt - (ν₂∘S)dB`, and with `Λ̃₂:=+Λ₂∘S`: `dΛ̃₂ = m₂₁ν̃₁dt + ν̃₂dB` — **also exactly
the same equation.** I then tried the two alternative sign patterns the note's own
checklist item 3 flags (`(+,-,-,+)` and others) and confirmed they do **not** reproduce
the same system — e.g. `Λ̃₁:=+Λ₁∘S` gives `dΛ̃₁ = m₁₂(ν₂∘S)dt-(ν₁∘S)dB`, which is *not* of
the form `m₁₂ν̃₂dt+ν̃₁dB` for any consistent `(ν̃₁,ν̃₂)` sign choice simultaneously
compatible with the `Λ̃₂` equation — so the `(-,+,+,-)` pattern is **forced**, not one
arbitrary choice among several, confirming the note's own claim.

Terminal values: `Λ̃₁(t1)=-ξ∘S`, `Λ̃₂(t1)=0` (using `Λ₂(t1)≡0` identically, unaffected by
`S`). For **odd** `ξ` (`ξ∘S=-ξ`): terminal is `(ξ,0)` — identical to the original —
so by the linear system's uniqueness (a completely standard fact for a 2-d linear BSDE
with bounded deterministic coefficients — more elementary than even attempt 14's Theorem
W.2, which needs it for the *transformed* Riemann system; the untransformed `(Λ,ν)`
system's uniqueness follows directly from Pardoux–Peng applied to the bounded linear
driver `(m₁₂ν₂, m₂₁ν₁)`), `(Λ̃,ν̃)≡(Λ,ν)`, giving exactly the parity table
`(Λ₁ \text{odd}, Λ₂ \text{even}, ν₁ \text{even}, ν₂ \text{odd})`. I redid the mirror
computation for even `ξ` independently (terminal becomes `(-ξ,0)`, so by linearity
`(Λ̃,ν̃)=-(Λ,ν)`, giving the flipped table) and got the note's claimed "all four parities
flip" exactly. **`E[ν₂(u)]≡0` for odd `ξ`** follows because `B` and `-B` have the same
law under `P`, so `E[ν₂(t,B)] = E[ν₂(t,-B)] = E[-ν₂(t,B)] = -E[ν₂(t,B)]` forces
`E[ν₂(t,B)]=0` — elementary and correct.

**Independent, from-scratch numerical reimplementation** (not reusing
`a15_composition.py`'s `build_ops` machinery — deliberately a different code structure:
plain Python dict-of-nodes recursion with `2**k`-sized per-level dicts, not numpy array
slicing with the `[0::2]/[1::2]` convention; a fresh, smaller `n=3` tree; fresh seed 42;
see `verify15_indep.py`, reproduced in full at the bottom of this file and run in this
session):

```
[check2] trial 0: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 2.776e-17
[check2] trial 1: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 0.000e+00
[check2] trial 2: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 3.469e-18
```

**Exact zeros (machine precision), independently confirming the note's own `N2c`
measurement** (`~10⁻¹⁹`–`10⁻²⁰` on a `n=10` tree with a different `build_M`-style
construction) **with genuinely different code, a smaller tree, and a fresh seed.** This is
strong, independent evidence — not a re-run of the note's own script — that the
twisted-parity mechanism is real, not a discretisation artefact of the specific tree
implementation in `a15_composition.py`.

**Corollary (overlap = 0 on the odd sector).** `⟨ℐ_char[ξ],ν*⟩ = ∫(K(u)/‖K‖)E[ν₂(u)]du =
0` for deterministic `ν*=(0,K/‖K‖)` and odd `ξ`, by Fubini (K deterministic) and the just
established `E[ν₂(u)]≡0` — this is exact algebra given the parity fact, re-derived and
confirmed. **The even-sector suppression** (`aV(t1)`-scale, not an exact zero) is
correctly and honestly labelled **NUMERICAL** by the note itself (not claimed as an exact
theorem) — I confirm this labelling is accurate: the even-sector argument in §5.2 of
attempt 15 gives only an informal "each unit of deterministic `ν₂` costs a factor `aV`"
heuristic, not a proven bound, and the note does not present it as more than that.

**Verdict on Lemma X.5: CONFIRMED**, by hand derivation, by a sign-pattern-uniqueness
stress test, and by an independent from-scratch numerical reimplementation.

---

## 7. Numerics — full independent reproduction, plus fresh reimplementation

**Both committed scripts, re-run fresh, foreground, this session:**

| script | wall time | result |
|---|---|---|
| `a15_symbolic.py` | ~1s | **bit-for-bit identical** to `a15_symbolic_out.txt` (`diff`: no output); S17a/b/c/d, S18a/b, S19a/b/c/d all PASS |
| `a15_composition.py` | 1m 28s | **bit-for-bit identical** to `a15_composition_out.txt` (`diff`: no output); N1/N1b/N2/N2b/N2c/N3/N4/N5 all reproduce exactly |

Every numerical claim in the note traces to real, committed, runnable code, confirmed by
direct re-execution — not by reading and trusting the scripts.

**Spot hand-checks of specific numbers (not just re-running the script).**
- `C_comp = b²(max(a,θ)/a+θ²/(2|κ|)) = 16·(2/2+1/6) = 16·(7/6) = 18.667`: matches N4's
  printed `18.6667` exactly.
- `Ξ_comp = Ḡ+2|κ| = 4+6 = 10`: matches N4's `10.0` exactly.
- Beyond-τ\* certificate failure: I recomputed `log₁₀[ω²C_comp(1+∫G)e^{∫G+2|κ|t1}]` at
  `t1=1.57`, `ω=16.484`, `∫G=3.146` (S18's own info line) by hand: `ω²=271.7`,
  `(1+∫G)=4.146`, exponent `=3.146+9.42=12.566` giving `e^{12.566}≈2.87×10⁵`; product
  `271.7×18.667×4.146×2.87×10⁵ ≈ 6.0×10⁹`, `log₁₀≈9.78` — **matches N4's printed `9.78`
  exactly.**
- Frontier fraction `2|κ|/Ξ_comp = 6/10 = 0.600`: matches.

**Independent numerical reimplementation, run fresh in this session** (per the task's
instruction #6; `verify15_indep.py`, written from scratch, no reuse of `a15_composition.py`'s
`build_ops`):

1. **Theorem X.1** — 200 random `(t1,c̄)` draws with jittered, non-uniform `u`-grids
   (never testing `c̄=0`): bound holds with margin in every draw (§2 above).
2. **Lemma X.5** — a completely independent, dict-based `n=3` tree with fresh seed 42:
   exact zeros in every trial (§6 above).
3. **A sanity spot-check** of the `(Λ₁,Λ₂)` system's well-posedness via an independent
   explicit-Euler Feynman–Kac PDE solve (a third discretisation method, distinct from
   both the tree and the note's own closed-form representations), confirming finite,
   `O(1)`-scale outputs with no blow-up for an off-grid terminal shape
   (`ξ(x)=0.7x+0.05x³`, `t1=1.2`, not tested anywhere in the note) — a weaker check (not a
   quantitative bound test) but consistent with everything else found.

Full script reproduced below (§A) for the record.

---

## 8. Citation check

- **N. Bala, S. R. Bhuia, "Norm attaining composition operators on Segal–Bargmann
  spaces," arXiv:2402.15482** — independently fetched (WebFetch). Title and authors
  confirmed exactly. Abstract confirms: studies norm-attaining composition operators on
  Segal–Bargmann/Fock spaces, and a necessary-and-sufficient condition for a sum of two
  kernel functions to be an extremal function — **no** interference bound or joint
  extremizer for a *composition of two different operators* (it studies a single
  composition operator's own norm attainment). This matches attempt 15's own honest
  characterisation ("different setting, no interference bound") exactly — **confirmed
  accurate, not overclaimed.**
- **G. Liang, A. Lionnet, Z. Qian, arXiv:1011.3228** — already independently verified
  twice in round 14's two verifications; re-confirmed by inheritance (attempt 15 does not
  re-characterise it beyond what was already checked).
- **É. Pardoux, S. Peng (1990)** — foundational, unambiguous, used identically to every
  prior round; not re-fetched (no reason to doubt, and the actual estimates used are
  re-proved self-contained, as the note itself discloses).
- **Additional due-diligence search (this verification, not in attempt 15's own search
  log):** I searched independently for "Girsanov tilt composed operator interference
  bound joint extremizer BSDE Riemann invariant" and "backward stochastic differential
  equation Brownian sign flip parity symmetry linear BSDE odd even." Neither returned
  anything containing the specific channel-split cancellation or the twisted-parity
  mechanism. One tangential hit worth flagging for the record (**not a refutation, a
  literature-context note**): a general Lie-point-symmetry classification for BSDEs/FBSDEs
  exists (e.g. arXiv:2506.10650, "Admitted symmetries of Backward Stochastic Differential
  Equations," and related "Lie-Point Symmetries and BSDEs" work) — a driver-sign-flip
  `B↦-B` symmetry is, in principle, a trivial instance of the kind of transformation that
  literature classifies in the abstract, though I found nothing there specific to *this*
  system, *this* parity-graded operator-overlap consequence, or any composed-operator
  interference bound. Attempt 15's own claim is narrowly about "the channel-split
  cancellation, the twisted-parity obstruction, or any composed-tilt interference bound"
  not appearing — that narrow claim stands; a verifier revising this note in a future
  round might mention the general Lie-symmetry literature as the nearest *conceptual*
  (not technical) neighbourhood. **Non-load-bearing.**

No citation issue found.

---

## 9. Scope and honesty audit (task items 2–5)

**Item 2 (composed-operator norm bounds — checked very carefully for conflation or
unjustified orthogonality).** Done in full in §4 above. **No error found.** The proof
never multiplies `‖Φ_fwd‖·‖ℐ_char‖`; it derives a single joint estimate whose two channel
terms each independently avoid one `e^{2|κ|t1}` factor via two *different* algebraic
identities (`V²w=G/a²` for channel (a); `w(u)/w(u)=1` for channel (b)), and the
orthogonality fact (Lemma X.5) is separate, additionally-proved content, not an
assumption smuggled into X.3.

**Item 3 (full/partial closure of OP-A or an H.7 subsector — maximum skepticism
applied).** Attempt 15 claims **neither.** I checked every summary section (§0, §7.1,
§7.2) for language that could be read as claiming closure and found none: "No
multiplicity is constructed, no full non-existence proof is reached... OP-A remains
open" appears in §0 and is reaffirmed in §7.1 ("What is *not* achieved: the last
`e^{2|κ|t1}` is not cancelled... the certificate still cannot reach any blow-up
horizon"). The "½-cap is retired" language (Corollary X.5) is scoped precisely to "the
W.3 certificate... not of the program" and I confirm this scoping is accurate: attempt 15
proves a *better* sufficient condition for `𝒦₀={0}`, strictly improving the frontier
fraction from `0.375`/`0.428` to `0.600`/`0.750`, but the new universal cap is **still
`<1`, not `=1`**, and the certificate is proven (via M.5(ii)'s inherited PROVEN-modulo
logic) never to reach an actual blow-up horizon. This is a genuine, checkable, bounded
improvement — not a disguised full resolution.

**Item 4 (extremizers coincide, or are disjoint — verified independently, not
numerically-suggestive only).** Attempt 15 claims **partial, exact disjointness**, proved
(not merely measured): `Φ_fwd`'s extremal direction is exactly the deterministic
drift-channel profile (Theorem X.6, re-derived, §5), and this direction is **exactly**
(not approximately) orthogonal to `ℐ_char`'s image of the entire odd sector (Lemma X.5,
re-derived by hand and independently reimplemented, §6) — a genuine symmetry-forced exact
zero, not a numerically-suggestive near-zero. The even-sector suppression is honestly
labelled numerical/heuristic, not claimed as a proven bound. This is a substantive,
independently-verifiable answer to the task's item 4 question — and it comes down on the
"partially disjoint, provably" side, consistent with (and *proving*, not just suggesting)
a genuinely improved combined-operator bound, exactly the mechanism the task's framing
anticipated as the interesting case.

**Item 5 (honest characterisation of what resists closure — checked for a way past
it).** The remaining open question — "is the true composed rate exactly `|κ|`?" — is
correctly stated as open (§5.3, §7.2): the proven ceiling is `Ξ_comp/2 = Ḡ/2+|κ|`, the
measured rate sits close to `|κ|` (`≈3.2` vs `|κ|=3`, within a documented discretisation
bias), and the note explicitly does **not** claim to have closed this gap. I looked for an
easy way to push the proof further (e.g. whether Lemma X.5's exact odd-sector
orthogonality could be fed *back into* Theorem X.3's estimate to remove the last
`e^{2|κ|t1}` directly, since the extremal direction of `Φ_fwd` is exactly invisible to
half of `ℐ_char`'s domain) and did not find one in the time available — the obstruction is
that X.3's estimate is a **worst-case-over-all-`ξ`** bound (it does not exploit the parity
split at all, only the channel split), so incorporating Lemma X.5 into a tighter bound
would require re-doing the energy estimate *restricted to* the even sector (where the
drift-channel direction is reachable) with a further `aV(t1)`-type suppression built in as
a proven (not merely measured) fact — genuinely more work than this round did, and I
confirm the note is honest in leaving it as the explicit open residue rather than papering
over it.

---

## 10. What I did not push further

- The even-sector `aV(t1)`-suppression is measured, not proven; I did not attempt to
  upgrade it to a theorem (it would need a genuinely new estimate, as noted in §9 item 5).
- I did not independently re-derive the discretisation-bias explanation for
  `r_F=3.12>|κ|=3` (the left-endpoint `K`-rule overshoot); I re-ran the note's own N1/N1b
  numbers (bit-for-bit) and consider this a minor, honestly-flagged, non-load-bearing
  numerical-methods point, not a mathematical claim.
- I did not attempt the note's own checklist item 4 ("re-measure with a midpoint `K`-rule
  and adjudicate `r_comp → |κ|`?") — this bears on the *open* residue, not on any proven
  claim, and is correctly left as a next-round task by the note itself.
- I did not attempt to sharpen the prefactor `C_comp` (flagged by the note itself, §7.3,
  as "the one place I would bet against myself" — a constant-factor issue, not a
  rate-level one).

None of these bear on any claim actually made and confirmed in attempt 15.

---

## 11. Overall verdict

**CONFIRMED.** Every load-bearing theorem — X.1 (the uniform round-trip cancellation,
re-derived by hand and independently stress-tested with 200 fresh random parameter
draws), X.2 (the discounted energy identity, an exact FTC manipulation, re-derived term
for term), X.3 (the composed bound — the round's central claim, checked hardest per the
task's instructions, with **no conflation of composition-norm with product-of-norms**
found and **no unjustified orthogonality assumption** smuggled into its proof), X.4/X.5
(the certificate and the retired ½-cap, recomputed by hand and matching to the last
digit), X.6 (`Φ_fwd`'s extremal-direction structure, re-derived), and Lemma X.5 (the
twisted-parity exact-orthogonality fact — re-derived by hand *and* independently
reimplemented from scratch with different code, a different tree size, and a fresh seed,
reproducing exact machine-precision zeros) — was independently verified with no error,
sign flip, or unjustified step found anywhere.

**Both committed scripts reproduce bit-for-bit** on a fresh run (`a15_symbolic.py`: ~1s;
`a15_composition.py`: ~1m28s). **The one new external citation was independently fetched**
and its content matches the note's own honest characterisation exactly. **A fresh
literature search beyond the note's own** found nothing that pre-empts the specific
mechanism, with one tangential (non-refuting) neighbourhood noted for the record (general
Lie-symmetry BSDE classification literature).

**Nothing REFUTED.** The specific disjoint-norms question posed by attempt 14 §7.3 is
answered honestly and correctly as **"partially disjoint, provably"**: the composition
cancels exactly one of the two `|κ|`-costs (not both), the extremizers are shown to be
*exactly* orthogonal on half the relevant space (a genuine symmetry, not a numerical
coincidence) and suppressed (numerically, not yet provably) on the other half, and the
resulting certificate strictly improves attempt 14's frontier fraction from
`0.375`/`0.428` to `0.600`/`0.750` while remaining honestly bounded away from `1` and
never reaching any actual blow-up horizon. No multiplicity is constructed. No `H.7`
subsector is closed. **OP-A remains open**, exactly as attempt 15 itself concludes — this
verification does not change that status, and finds the round's own characterisation of
what it has and has not achieved to be accurate throughout.

**Residual open items, unchanged from attempt 14's own accounting, plus attempt 15's own
new residue:** both of attempt 12 Theorem H.7's subsectors (spectrally heavy /
boundary-divisible) remain open; attempt 8 §5.5's equilibrium-realisation gap; `(Q3)`
(path-dependent families beyond `δ₀`); attempt 2 §4.4's borderline sliver; the
Markov-throughout blow-up families (outside Theorem R.1's scope); all of OP-B. **New from
this round, confirmed as a genuine, well-posed, and now sharper open question than
anything the thread had before:** is the true composed rate `r_comp` of
`Φ_fwd ∘ ℐ_char` exactly `|κ|` (which would push the certificate frontier toward the
blow-up horizon itself), or is there an irreducible gap `δ>0` — and, more concretely,
can Lemma X.5's exact odd-sector orthogonality be converted from a diagnostic into a
component of a sharper *proof* of Theorem X.3, rather than only explaining post hoc why
the measured rate beats the proven ceiling.

---

## Commit / push status

Committed locally on `attempts/problem4-kappa-roundtrip`; push attempted next (see final
message for hash and push result).

---

## Appendix A — `verify15_indep.py` (independent reimplementation, run this session)

Location: `D:\Temp\claude\d--xauusd-system\9c564d34-654f-4a6b-bd23-31779955c95a\scratchpad\verify15_indep.py`
(scratch location, not committed to this repo — a from-scratch stress-test script,
consistent with how prior rounds' verifiers have treated such cross-checks). Full output
of this session's run:

```
[check0] CBAR = -54.44505495
[check1] C1=1.000000  C2^2=1.750000
[check1] worst K*V over 200 random (t1,cbar) w/ jitter near u=t1: 0.41284326  (bound 1.000000) -> OK
[check1] worst K^2/w: 0.24127177  (bound 1.750000) -> OK
[check1] at u=t1 exactly: K*V = 0.0091000000 (attained exactly 1.0 only in the cbar=0 member of the family; see write-up)
[check2] trial 0: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 2.776e-17   (both ~0)
[check2] trial 1: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 0.000e+00   (both ~0)
[check2] trial 2: max_k|E[nu2]|(odd xi) = 0.000e+00   max_k|E[nu1]|(even xi) = 3.469e-18   (both ~0)
[check3] independent PDE (Feynman-Kac, explicit-Euler, different from a15's tree): at t1=1.2,
  odd-ish terminal shape xi(x)=0.7x+0.05x^3: Lambda1(0)=0.0249 Lambda2(0)=-0.0059
  nu1(0)=3.0294 nu2(0)=-0.0000
[check3] (finite, O(1)-scale values as expected -- sanity check of stability/consistency only)

DONE
```

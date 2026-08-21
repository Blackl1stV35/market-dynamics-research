# Problem 4, Attempt 26 — Adversarial Verification #2

**Verdict: CONFIRMED.** Every theorem attempt 26 labels PROVEN is correct; every
numerical claim reproduces exactly from fresh, independent execution; the note does
**not** claim (SGN₂), (MON_Σ), (CAP), Gap G2, or OP-A resolved or refuted, and its own
"neither proven nor refuted" framing is accurate. This is genuine, honestly-scoped
partial progress (task category 4): a real negative result (Theorem T.3) plus a real
but incomplete localization/barrier program. Nothing in attempts 1–25 is refuted. I
worked independently (own hand derivations and a from-scratch re-implementation of the
symbolic checks via a different computational route) and compared notes with
`attempt26_verification1.md` only after reaching my own conclusions; my findings agree
with verifier #1's, reached independently.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest branch
`attempts/problem4-touch-localization` (tip `3ef2faf` at the time of my read, `e2b9c4e`
after verifier #1's report landed), two commits ahead of
`attempts/problem4-cap-sign-reduction` — genuinely new, nothing from attempts 1–25
touched.

## Independent hand re-derivation

Re-derived from the primary definitions (attempts 22–25, read in full, in the mandated
order): **P1's normal forms** SP, C, C̃ from a=Ẑ¹, b=−Ẑ², D=a+b, Z̄=xa−(1−x)b (matches
exactly, including C+C̃=D); **Lemma N.1** (monotonicity + Lemma B.1's pinned traces
⟹ no-bluffing; the strict-interior-positivity argument via Lemma Z.1's ζ-continuity
against the trace ζ₁(τ,1)=−2, correct); **Theorem T.2**, in particular item (0)'s
interiority argument, which I checked carefully as the note's own flagged hardest
point: a violating sequence (τₙ,xₙ) has χ(xₙ)>0 strictly (since η≡0 exactly on the
lines), so if a subsequence xₙ→x̄∈{0,1}, Lemma Z.1's continuity of **ζ** (not just η)
up to the closed boundary forces ζ_{i₀}(τ*,x̄)≥0, contradicting the strictly negative
pinned traces (≤−2) — this is the correct mechanism, not merely asserted; item (4)'s
substitution η₁=0, η₂=−δ into Lemma Q.2's F, giving F=−2β²χΩ₁, hence F≥0⟺Ω₁≤0 at the
touch, re-derived independently and matching.

**Theorem T.3's witness**, recomputed from scratch: x=3/10, a=½, b=3/2 ⟹ D=2,
Z̄=xa−(1−x)b=−0.9, SP=x(2−3x)a+(1−x)(3x−1)b=3/50, D·SP=3/25, C=2(1−x)D−a=23/10,
C·δ=23/20, Ω₁=3/25−23/20=**−103/100** — exact match. Confirmed compatibility with
every listed invariant (a,b∈(0,2), D=2∈(0,2], δ=½≥0, |η₂|=δ=½≤⅝=Theorem Q.3's cap at
τ*→0⁺) — genuinely admissible, not artificially forced, and the note's own honest
caveat (kinematic, not dynamical, admissibility; no branch shown to realize it) is
accurate.

**Corollary T.4**: re-derived SP≥μ(x)D on the band from the coefficient bounds (P5:
max of both x(2−3x), (1−x)(3x−1) on [0,1] is 1/3, confirmed by sympy `maximum`), and
the δ-lower-bound chain Cδ≥D·SP, C≤2(1−x)D ⟹ δ≥D·SP/C.

**Theorem T.5's barrier identity** — the round's most novel claim — I verified via a
**genuinely independent computational route**: rather than the committed script's
formal jet-symbol substitution, I built a second sympy script using `Function` objects
of `y` with `x = 1/(1+exp(-y))` (the actual logit-inverse map) and true symbolic
differentiation, re-deriving both the (η)-equation (P2) and the v-evolution identity
with the exact ∂_y²D-cancellation (P3) from first principles. This caught and fixed
**my own** transcription slip (using the wrong jet order in the diffusion term) before
landing on residual 0 for both v₁ and v₂, and independently confirming S_κ, S̃_κ are
free of η′, η″ — the claimed cancellation is real, not a jet-formalism artifact. I also
independently re-verified P4's touch-reduction algebra (pure substitution into F, S_κ)
with plain symbols, residual 0.

## Independent code execution

Fresh runs, all **byte-identical** to committed output: `a26_touch_identities.py`
(P1–P6, ~4s); `a26_touch_numerics.py ref` (both grids, τ≤8, 3m41s); `...quad` (both
grids, τ≤2.5, 2m29s — the load-bearing model per §10.3's scope caveat); `...asym`
(both grids, τ≤4, 2m59s); `a26_collar_probe.py` (6s, including the +3.4×10⁻⁶ /
+6.6×10⁻¹¹ positive-underflow readings that explain the table's "0.0000" collar rows).
Cross-checked several in-text numeric claims against the raw tables directly (not just
trusting the prose): Ω\*/D\*² ≈0.153→0.135 (ref) and ≈0.194→0.183 (quad) recompute
exactly from the columns; quad's κ_eff=0.5000 at every printed row, matching the exact
boundary identity ζ₁(τ,1)≡−2, D(τ,1)≡2 (Lemma Z.1/B.1). `grep -rniE
"TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` clean. Citation `arXiv:2109.09578`
independently fetched: confirmed "cooperative" (quasi-monotone) parabolic systems,
matching the note's use (their non-cooperative source is exactly what such theory
excludes).

## Minor, non-blocking observations

`a26_collar_probe.py` imports `solve_touch` but reimplements the loop inline instead
of calling it — cosmetic, already noted by verifier #1. §6.3's symmetric-point
threshold values (0.88/0.63/0.46) come from a coarse (step-0.005) numerical scan, not
a closed form — the "exact" in "exact thresholds (scanned with all terms)" is a bit
strong wording, but the qualitative claim (𝔅(κ)≠∅ for every κ<½) is independently
confirmable from the asymptotic balance D²/2 vs 1/(12κ) as D→0, which I re-derived by
hand and matches the note's stated D≲(6κ)^{−1/2}.

## Bottom line

(SGN₂), (MON_Σ), (CAP), Gap G2, and OP-A remain open in both directions. The naming
collision between attempt 22's (SGN) and attempt 25/26's (SGN₂) is flagged correctly
and never conflated. This round's real contribution — the touch dossier (T.2), the
proven pointwise unsignability of Ω₁ via an explicit witness (T.3), the band
exclusions (T.4), and the χD²-conjugate barrier reducing the obstruction to an
explicit, still-nonempty small-D/large-δ failure set (T.5–T.6) — is correct and
honestly reported.

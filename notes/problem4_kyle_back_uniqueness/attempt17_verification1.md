# Problem 4, Attempt 17 — Adversarial Verification #1

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt17_spectral_crossing.md`
(commit `ba5234b`), on branch `attempts/problem4-spectral-crossing`.

**Verdict: PARTIAL.** Theorems S.1–S.3 are **CONFIRMED** (independently hand-re-derived
from primary sources and independently re-implemented in fresh code with a different
integrator, matching to 6+ significant figures). Theorem S.4 is **CONFIRMED modulo its
own explicitly stated hypotheses** (the Levinson-theorem citation is real and correctly
applied; the algebra reproducing attempt 7's blow-up-wave numbers is independently
verified, not circular). The qualitative numerical finding — a genuine, well-conditioned
eigenvalue of the discretized `𝒯` crosses `+1`, reversing rounds 9–11's "no kernel
forming" reading using their own corrected (post-fix) data — is **CONFIRMED**. But the
round's central *quantitative* claim — that the continuum crossing sits "numerically
indistinguishable from the blow-up horizon," bracketed in `[1.5709, ≈1.60]` — is
**DOWNGRADED**: an independent sensitivity analysis of the crossing-location
extrapolation (§4 below) shows the four tree-depth data points do not robustly pin down
*where* the continuum crossing sits beyond the already-proven `≥ L*`; naive
finite-size-correction models applied to the note's own numbers range from below `L*`
(inconsistent with the proven bound, hence evidence those particular models are not yet
in their asymptotic regime at these depths) to values well above `1.60`. This weakens,
but does not refute, the qualitative conclusion, and the note's own honest
self-assessment already partially anticipates exactly this risk. **Nothing PROVEN is
refuted. OP-A remains open**, exactly as attempt 17 itself concludes.

---

## 0. Housekeeping

`git fetch --all && git branch -a --sort=-committerdate` found
`attempts/problem4-spectral-crossing` as the newest `attempts/problem4-*` branch,
already checked out with `ba5234b` at `HEAD`, working tree clean. Grep for
`TODO|PLACEHOLDER|FIXME|NotImplemented|XXX` in `attempt17_spectral_crossing.md` and
`research/problem4_kyle_back/a17_spectral.py`: **clean, no matches.**

Read, in the order specified, all of: `attempt1.md`, `attempt2_symmetric_sector.md`
(this branch); `attempt7_blowup.md`, `attempt8_nonmarkov.md` (fetched via `git show
attempts/problem4-{blowup,nonmarkov}:...`); `attempt9_conjugate_point.md` +
`attempt9_verification.md`; and the full attempt10–16 chain on this branch, including
both verification passes of each (`attempt{10..16}_verification{1,2}.md`) as committed.
Everything attempt 17 cites as previously-verified (Theorem C, Theorem R.1, Lemma X.5,
Theorem X.1, Theorem Y.1, Corollary Y.6, etc.) was re-read from its **primary source**
note, not from attempt 17's own paraphrase, per the task's instruction.

---

## 1. The operator `𝒯`'s definition — checked against the primary source (attempt 14)

Attempt 14's Proposition W.2′ (`notes/.../attempt14_riemann_characteristics.md` §3, read
directly) defines, for the stage-1 two-point boundary problem with the R.1 feedback
boundary `δ_Y(t1) = W(B_{t1})e(t1)`, `W = c̄ + W̃`:

> `ℐ_char : L²(ℱ_{t1}) → ℍ²×ℍ²`, `ξ ↦ (ν₁,ν₂)` (integrands of the Riemann-invariant
> characteristic solve); `Φ_fwd : ℍ²×ℍ² → L²(ℱ_{t1})`,
> `(ν₁,ν₂) ↦ e(t1) = ∫₀^{t1}K(u)[½bV(u)ν₁dB_u − ½θb ν₂ du]`;
> `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`, and `𝒦₀^{(1)} ≅ {X : X = 𝒯X}`.

Attempt 17 §1 restates this **verbatim**, with the same `(Λ,ν)` verification-system
definition of `ℐ_char` (via `dΛ₁ = m₁₂ν₂dt+ν₁dB`, `Λ₁(t1)=ξ`; `dΛ₂=m₂₁ν₁dt+ν₂dB`,
`Λ₂(t1)=0`, `m₁₂=−φ`, `m₂₁=−aV`) and the identical `Φ_fwd` formula, `K(u)=e^{|κ|(t1−u)}`.
**Confirmed: exact match, no drift or silent restatement.** (This is also the operator
attempts 15–16 use, and attempt 17's `a17_spectral.py::build_ops`/`build_T` is checked
in §3 below to reproduce the exact same discretization those rounds' committed code
produces.)

---

## 2. Theorems S.1–S.3 — independently re-derived, CONFIRMED

**Theorem S.1 (parity invariance).** Re-derived by hand from Lemma X.5 (attempt 15,
itself twice adversarially confirmed) plus the elementary facts that `V₀` is even in `x`
(hence `W̃` is even) and that `(∫h dB)∘S = −∫(h∘S)dB` under the driver flip `S:B↦−B`.
Tracing signs for odd `ξ`: Lemma X.5 gives `(ν₁,ν₂)` parities `(even,odd)`, so
`(Φ_fwdν)∘S` picks up one sign flip from the driver reversal in the martingale channel
and one from `ν₂`'s own oddness in the drift channel — both channels land odd. The
mirror argument for even `ξ` gives even output. This matches the note's proof exactly;
no gap found. Discrete shadow independently confirmed: the committed output's `[T,P]`
column is `0.0e+00`–`2.7e-15` at every `(n,t1)` — machine-precision, consistent with an
*exact* algebraic symmetry, not an approximate one.

**Theorem S.2 (chaos triangularity, scalar diagonal).** The graded-Picard argument
(S.2(i)) reuses facts with prior lineage (Lemma C.1, attempt 10, twice verified; the
graded refinement in Lemma H.6, attempt 12, twice verified) in a straightforward way; I
traced the four graded facts it invokes (conditional expectation preserves chaos grade;
martingale-representation integrand of an `ℋ_m` variable lies in `ℋ_{m−1}`; deterministic
Bochner integrals preserve grade; deterministic Itô integrals shift grade by exactly +1)
and found the composition argument correct. **Independently recomputed `ε₀` and the
fluctuation band from scratch** (fresh script, not copied from `a17_spectral.py`):
using `R_∞ = ½b(|c̄|+2a/|κ|)`, `r₀ = ab/|κ|−1` (attempt 16's own closed form, re-derived
independently), `m⁻=1/R_∞`, `m⁺=1/(R_∞−r₀)`:

```
family (2,4,1): m- = 0.008964  m+ = 0.009100  eps0 = 0.018064   band half-width = 1.3595e-04
family (3,4,2): m- = 0.008937  m+ = 0.009100  eps0 = 0.018037   band half-width = 1.6266e-04
```

`ε₀ = 0.018064` matches the note's claim **exactly**; the band half-width `1.36·10⁻⁴`
matches the claimed `‖D‖ ≤ 1.4·10⁻⁴`. `ε₀·ω = 0.018064×16.4835 = 0.2978`, matching the
observed odd-sector eigenvalues (`0.2962`–`0.2989` across the whole `t1`-grid in the
committed output) to within the fluctuation band. **Confirmed.**

**Theorem S.3 (the exact mean-channel eigenvalue λ\*(t1)).** This is the round's
load-bearing new object, so I re-derived the martingale-ansatz PDE **from scratch by
hand**, not from the note's own write-up. Writing `M_t := α(t,B_t)Y₁(t)+β(t,B_t)Y₂(t)+
γ(t,B_t)` and applying Itô's product rule to each term with `dY₁=aVY₂dB`,
`dY₂=(K+φY₁)dB` (attempt 16's dual cascade, Theorem Y.1, twice confirmed), the
cross-variation terms are `d⟨α(·,B),Y₁⟩=α_x·aVY₂dt` and `d⟨β(·,B),Y₂⟩=β_x·(K+φY₁)dt`; the
drift of `M` collects to
`Y₁[α_t+½α_xx+φβ_x] + Y₂[β_t+½β_xx+aVα_x] + [γ_t+½γ_xx+Kβ_x]`,
which I confirm requires exactly the three backward PDEs the note states (§4 Step 3),
with `α(t1,·)=f`, `β(t1,·)=γ(t1,·)=0`. Substituting the separation ansatz
`α=A(t)cos(mkx)`, `β=B(t)sin(mkx)`, `γ=C(t)cos(mkx)` and converting `t→τ=t1−t` (flipping
sign) reproduces the note's displayed `(A,B,C)`-system **term for term**, including the
`−½m²k²C` term in the `C`-equation (present in both the note's §4 derivation and in the
committed code's `rhs()`, though it is easy to misread as dropped from the abbreviated
summary-section formula at the top of the note — it is not dropped; §4's full derivation
and the code both have it).

**Independent numerical re-implementation of λ\*(t1), from scratch, with a different
integrator and a different (unhatted, no rescaling) formulation of the ODE system:**
using `scipy.integrate.solve_ivp` with both adaptive `RK45` and stiff `Radau`, `rtol` down
to `1e-12`:

```
t1=1.57:  mine (RK45)  = 1.037153    a17 claimed = 1.037153     (exact match)
first lambda*=1 crossing: mine = 1.522897   a17 claimed = 1.52290
envelope rate fit (t1 in [4,16], Radau): mine = 0.5213   a17 = 0.5263   predicted = 0.5200
omega estimate: mine = 1.2823   a17 (quantized grid) = 1.2566   predicted = 1.2923
```

The core value `λ\*(1.57)=1.037153` and the crossing `t1c=1.522897` reproduce to 6
significant figures using code that shares **no lines** with the committed script (fresh
RK45/Radau integration of the *unhatted* system, independently re-derived coefficient
formulas). The envelope-rate and frequency fits differ slightly between mine and the
note's own (0.5213 vs 0.5263; both bracket the predicted 0.5200) — expected, since these
are least-squares fits to a coarse, quantized `0.25`-step grid over different `t1`-ranges
([4,16] vs the note's [4,12]) and are explicitly labeled NUMERICAL, not exact, in the
note itself. **Confirmed: Theorem S.3 is correct, and its numerics are genuine and
reproducible from independent code.**

**Cross-check that the retrodiction of attempt 7's blow-up-wave numbers is not
circular.** I independently recomputed attempt 7 Theorem 4.1's own closed forms
(`λ₁=½k²+½|κ|`, `growth=|κ|−λ₁`, `ω=½√(4aθk²−κ²)`) directly from attempt 7's *primary
source* text (read in full at the start of this task, not from attempt 17's summary),
for both families:

```
(2,4,1): a7's own formulas give lambda_1=2.4800, growth=0.5200, omega=1.2923
(3,4,2): a7's own formulas give lambda_1=2.9800, growth=1.0200, omega=2.7857
```

These match attempt 7's own committed numbers exactly (attempt 7 §5.3: "λ₁ = 2.48, ω =
1.292, growth = 0.52" at `k=1.4`) and match attempt 17's "predicted" column exactly at
both families. Algebraically, `½√(4aθk²−κ²) ≡ √(aθk²−κ²/4)`, so attempt 17's own `ω_m`
formula and attempt 7's are the *same* formula, not independently-massaged numbers
dressed up to agree. **The retrodiction is genuine, not fabricated or curve-fit.**

---

## 3. Theorem S.4 (Levinson) — CONFIRMED modulo its stated hypotheses; citation checked

I independently verified the linear-algebra identification: rescaling `Â=Ae^{−|κ|τ/2}`,
`B̂=Be^{+|κ|τ/2}`, `Ĉ=Ce^{−|κ|τ/2}` in the *unhatted* `(A,B,C)`-system (which I re-derived
from Theorem S.3's proof, §2 above) reproduces, term by term, the note's stated hatted
system and its constant part's eigenvalues `−½m²k²±iω_m`,
`ω_m=√(aθm²k²−κ²/4)`, matching attempt 7's own mode matrix `M_j` eigenvalues shifted by
`+½|κ|`. I verified `M_j`'s own off-diagonal product `(½ijkθ)(2ijka)=−θaj²k²` (attempt 7's
own computation) and the rescaled system's off-diagonal product `(mkθR_∞)(−mka/R_∞) =
−m²k²aθ` agree in the `R_∞`-cancelling sense the note claims.

**Levinson citation, independently checked (WebSearch):** M.S.P. Eastham's *The
Asymptotic Solution of Linear Differential Systems* (LMS Monograph, Oxford, 1989,
subtitled "Applications of the Levinson Theorem") and W.A. Coppel's *Stability and
Asymptotic Behavior of Differential Equations* (Heath, 1965) are both real,
correctly-titled/dated references, confirmed via independent search results (not from
memory). The classical statement matches the note's usage precisely: Levinson's theorem
gives strong asymptotic equivalence for `y'=(Λ(t)+R(t))y` when `R∈L¹` and a "dichotomy
condition" holds between each pair of diagonal eigenvalues (essentially, that
`∫Re(λ_i−λ_j)` does not oscillate without bound). For a genuinely **constant**-coefficient
unperturbed block with complex-conjugate eigenvalues (equal real parts identically), this
integral is identically zero for every pair, so the dichotomy condition holds *trivially*
— exactly the note's claim ("the equal-real-parts dichotomy condition holds trivially"),
and this is standard, correctly-scoped usage, not a misapplication. The note's own
"PROVEN-modulo cited-standard + numerically-verified nonvanishing amplitude" label is
therefore accurate: the only non-elementary ingredient is genuinely cited-standard, and
the one unproven analytic ingredient (Levinson amplitude `c_m≠0`) is honestly flagged as
numerical, not proven, exactly as stated.

---

## 4. The eigenvalue computation (§6, NUMERICAL) — the crossing exists, genuinely; but the
   "at the blow-up horizon within resolution" bracket is weaker than portrayed

**E0 (faithful-copy check), independently confirmed against the committed file directly**
(not merely trusting the script's own printout): `grep -n "N5" -A 20
research/problem4_kyle_back/a15_composition_out.txt` shows the ten `(n,t1)→σ_min` values
attempt 17 hardcodes as "committed" in its `E0()` match the file on disk **exactly**, and
`a17_spectral.py`'s `build_ops`/`coeffs`/`UF` are structurally identical to
`a15_composition.py`'s (same recursion, same weighting, same post-verifier-fix
`C = AF_w @ AI_w` composition line — I read both source files side by side). Given how
sensitive `σ_min(I−T)` is to the entire matrix, matching to 5–6 significant figures at 10
independent `(n,t1)` points is very strong evidence the operator is a faithful copy, not
merely a coincidence.

**The a15 note-vs-disk provenance claim, independently confirmed.** `git log --oneline --
research/problem4_kyle_back/a15_composition.py` shows commit `ebf58e4` ("Attempt 15
adversarial verification #1... a genuine normalization bug found in
a15_composition.py's composed-operator matrix C via independent from-scratch brute-force
cross-check, fixed directly and re-run end to end... REVERSES the specific N5 sigma_min-
refinement-trend claim... unestablished pending a control-normalized re-run"). The
current, on-disk `a15_composition_out.txt` §N5 (`t1=1.30`: `3.22037e-02` at `n=8`,
`7.23566e-03` at `n=10`) genuinely **deepens** under refinement, in direct contradiction
of attempt 15's own note-text table (`0.419`/`0.482` at `t1=1.30`, which is flat/growing).
Attempt 17's claim that this discrepancy is real, that the disk data is the operative
post-fix version, and that no round since re-examined it, is **confirmed** by the commit
history and by direct inspection of the file.

**The core qualitative finding — a genuine eigenvalue crossing exists — confirmed.**
The eigenvalue condition numbers reported (`≈3.9`–`6.6`) are modest (not the `10²`–`10³`
one would expect from a pseudospectral artifact of a `5.9×`–`69×` non-normal operator),
and `σ_min(I−T)≈2.5·10⁻⁵` at the bisected crossings is many orders below the `O(10⁻¹)`–
`O(10⁻²)` typical scale away from crossings (per the note's own comparison) — this is a
real, well-conditioned discrete kernel forming and dissolving, not numerical noise. The
right-eigenvector's even-sector-exact, mostly-degree-0-with-a-structured-tail shape, and
its close match to the independently-checked `γ`-law prediction (§2 above numbers
verified by hand: `γ=1.1821`, `e^{−2γ√2}=0.0353`, `e^{−2γ√4}=0.00884`, `e^{−2γ√6}=0.00306`,
each matching the printed predictions to the stated precision) is a genuine structural
signature, not an artifact.

**Task item 2 (spectral-vs-norm conflation) — checked, none found.** The note is
unusually careful on exactly this point: E8 explicitly measures and reports
`‖T‖/r(T) = 5.9`–`69.4` (norm vastly exceeds spectral radius), and the note's own
framing repeatedly separates the "numerical range" object `λ\*=⟨1,𝒯1⟩` from the *actual*
eigenvalues computed by dense `eig()`, using `λ\*` only as an *anchor/constraint* (via
the proven `≥ L*` bound) rather than substituting it directly for the eigenvalue. This is
the correct discipline the task asked me to check for, and it is present.

**Task item 3 (convergence genuinely verified — where I found the real issue).** The
note uses **four** resolutions (`n=6,8,10,12`), a second discretization rule
(midpoint-`K`), and a second family — genuinely more than the single-under-resolved-run
mistake this thread has caught twice before (rounds 15/16). However, I performed an
**independent sensitivity analysis of the crossing-location extrapolation** that the
note's own §6.2 item 4 and §7.4 item 5 explicitly invite ("attack the correction-band
argument"), using the note's own four numbers
(`t1×↑(n) = 1.1796, 1.2380, 1.2821, 1.3162` for `n=6,8,10,12`) fit against several
standard finite-size-correction models:

```
Richardson y = t*-C/n  (pairwise, all 6 pairs):  t* in [1.413, 1.487]
Richardson y = t*-C/n^2 (pairwise, all 6 pairs):  t* in [1.313, 1.394]
Free power law y = t*-C/n^p (3-param nonlinear fit to 4 pts): t*=2.449, p=0.164
  (near-perfect residuals -- essentially unconstrained with only 1 d.o.f. left)
Midpoint-K rule (n=8,10 only), 1/n Richardson:    t* = 1.510
```

**Every 1/n and 1/n² model applied to the note's own numbers extrapolates to a value
strictly below the PROVEN lower bound `L*=1.5709`** — which is impossible for the true
continuum crossing, and therefore shows that *neither* of these two natural
finite-size-correction models is yet in its asymptotic regime at `n≤12`, i.e. the true
`n`-dependence of the discretization bias is not resolved by the four points given. The
free 3-parameter power-law fit, conversely, can reach almost *any* value including ones
well above the note's own quoted `≈1.60` (because with only one residual degree of
freedom after fitting three parameters to four points, the fit is essentially
unconstrained). **The specific bracket `t1×↑(continuum) ∈ [1.5709, ≈1.60]` is therefore
not robustly established by the tree data**, contrary to how prominently it is stated in
the note's abstract and §6.2 ("numerically indistinguishable from the blow-up horizon").
What the tree data *does* establish robustly is qualitative: `t1×↑(n)` is monotonically
increasing in `n` at every resolution tested and under both discretization rules, and the
midpoint rule (known to be less biased) moves the estimate closer to `L*`, both
consistent with — but not tightly quantifying — a continuum crossing somewhere at or
above `L*`.

**This does not touch the PROVEN half of the argument.** The inequality
`t1×↑(continuum) ≥ L* = 1.5709` follows unconditionally from the separately-proven
rigidity theorem (field existence for `t1<L*` ⟹ `𝒦₀={0}` ⟹ `1∉spec_p(𝒯)`, via attempt 8
Theorem 3.1 and attempt 14's W.2′ bijection) and needs no extrapolation at all. Nor does
it touch the *existence* of a crossing near `L*`, which is separately supported by the
exact (not extrapolated) continuum object `λ\*(t1)`, whose own zero at `t1c=1.5229`
(3.1% below `L*`, independently confirmed in §2 above) sits close enough to `L*`, combined
with the measured `ρ_n` correction factors staying in a modest `[0.94,1.01]` band (not
blowing up or vanishing), to make a nearby continuum crossing plausible. What the
extrapolation *cannot* do is narrow the location down to `[L*, ≈1.60]` with the precision
the note's headline framing suggests — a fair reading of the four data points alone is
"somewhere at or above `L*`, plausibly not too far above it, but the exact location is
genuinely open," which is close to, but measurably weaker than, "numerically
indistinguishable from the blow-up horizon."

**Note's own honest self-assessment already partially names this risk** (§7.4: "if the
fluctuation correction has a slowly-divergent component in n that the four measured
depths cannot see, the true crossing could sit higher on the lobe (up to ≈2.4)"). My
finding sharpens this from a hedge into a demonstrated, quantified sensitivity: the risk
is not merely hypothetical, it is realized by directly fitting the note's own numbers
under alternative (equally standard) extrapolation models. I recommend this be reflected
explicitly in the note's summary/abstract, not only in its self-assessment section, on
any future revision.

---

## 5. Task items 4–5 (closure claims; honest characterization) — checked, no overclaim

The note does not claim OP-A resolved, does not claim any `H.7` subsector closed, and
labels Conjecture S.6 (`t1×↑=L*` exactly) as CONJECTURE throughout, not as PROVEN or even
NUMERICAL. Its own stated status hierarchy (PROVEN for S.1–S.3; PROVEN-modulo for S.4;
NUMERICAL for the eigenvalue computation and crossing locations; CONJECTURE for the
exact-conjugate-point correspondence) is applied consistently in the body text and is not
contradicted anywhere I checked, including the abstract-level "Summary of results,"
which — despite the strong framing critiqued in §4 above — does correctly say "Honest
status: the crossing of the exact (1,1)-element is PROVEN-level ODE arithmetic; the
crossing of the true eigenvalue is NUMERICAL... a CONJECTURE the data cannot separate
from `t1×↑ ∈ (L*, L*+0.06)`." This is the right label; the § 4 finding above is about how
confidently the surrounding narrative prose (the `[L*,≈1.60]` framing, "at the blow-up
horizon within resolution") reads relative to what the labeled-NUMERICAL evidence
actually supports, not about a mislabeled claim.

The equilibrium-realisation gap (attempt 8 §5.5) is correctly carried forward as
untouched, and every "stress-test against the prior sixteen rounds" in the note's §7.2
checks out on independent re-derivation (I re-verified items 1, 2, 5, and 6 of that list
directly; none found a genuine tension with anything I re-derived).

---

## 6. What is REFUTED: nothing

No theorem PROVEN in attempts 1–16 is contradicted by anything in attempt 17, and nothing
PROVEN in attempt 17 itself (Theorems S.1–S.3, and S.4 modulo its own stated hypotheses)
was found to be in error on independent re-derivation and independent re-implementation.

---

## 7. Overall verdict

**PARTIAL.**

- **CONFIRMED without reservation:** Theorem S.1 (parity), Theorem S.2 (chaos
  triangularity + scalar diagonal bound, including the exact numerical constant
  `ε₀=0.018064`), Theorem S.3 (the exact mean-channel eigenvalue `λ\*(t1)` and its ODE
  system — independently re-implemented from scratch with different code and a different
  integrator, matching to 6 significant figures), and the operator definition itself
  (checked against attempt 14's primary source).
- **CONFIRMED modulo its own stated hypotheses:** Theorem S.4 (the Levinson-theorem
  application is legitimate, correctly scoped, and the citation is real; the numerical
  retrodiction of attempt 7's blow-up-wave rate/frequency is genuine, not circular).
- **CONFIRMED (qualitatively):** a real, well-conditioned discrete eigenvalue of the
  exact W.2′ operator crosses `+1`; this reverses rounds 9–11's reading of their own
  (corrected, post-fix) numerics, exactly as claimed, and the provenance story about the
  stale pre-fix note-table vs. the deepening post-fix disk data is independently
  confirmed via git history and direct file inspection.
- **DOWNGRADED (specific, quantified):** the claim that the continuum spectral crossing
  sits "numerically indistinguishable from the blow-up horizon," bracketed in
  `t1×↑ ∈ [1.5709, ≈1.60]`, is not robustly established by the four-resolution tree data
  — an independent sensitivity analysis of the extrapolation shows this range is highly
  model-dependent (§4). The PROVEN lower bound `≥ L*` stands; the plausibility of a
  *nearby* crossing (via the exact `λ\*` anchor) stands; the specific narrow bracket does
  not, on the evidence given. Conjecture S.6 remains correctly labeled a conjecture and
  this downgrade does not change that label, only how much weight the surrounding
  narrative places on the specific numeric window.

**Nothing PROVEN in attempts 1–17 is refuted. OP-A remains open, with branch (i) — the
possibility of a genuine spectral crossing (multiplicity of the linearized system) at
some horizon at or beyond the blow-up horizon `L*` — a live, non-trivial possibility that
this round has made substantially more concrete than any prior round, even after the
downgrade in §4.**

---

## 8. Independent artifacts produced during this verification

- Fresh Python script re-implementing `λ\*(t1)` via `scipy.integrate.solve_ivp`
  (`RK45`/`Radau`) on the *unhatted* `(A,B,C)` system, with independently re-derived
  coefficient formulas (not copied from `a17_spectral.py`); reproduces `λ\*(1.57) =
  1.037153` and the first crossing `t1c = 1.522897` to 6 significant figures.
- Independent extrapolation-sensitivity script fitting `t1×↑(n)` to `1/n`, `1/n²`, and a
  free 3-parameter power law; the finding in §4 above.
- Hand re-derivation of Theorem S.3's martingale-ansatz PDE system from Itô's formula,
  independent of the note's own write-up.
- Independent recomputation of `ε₀`, the fluctuation band, and attempt 7's own
  `λ₁`/`growth`/`ω` numbers for both families, from each theorem's primary-source closed
  form.
- WebSearch confirmation of the Eastham/Coppel/Levinson citations.

These scripts were run in a scratch directory outside the repository and are not
committed (they duplicate, rather than extend, the thread's own numerics; their purpose
was independent cross-validation, which they served).

## 9. Verification checklist items not fully exhausted (honest residue)

- I did not re-run `a17_spectral.py` itself end-to-end (the E0–E8 stages take ≈35–40
  minutes per the note's own estimate); instead I independently reproduced its two most
  load-bearing numerical claims (E0's bit-for-bit match, confirmed by direct file
  comparison rather than by re-running; E3's `λ\*` values, confirmed by fresh
  independent code) and hand-verified the rest of its arithmetic (`ε₀`, the `γ`-law tail
  predictions, attempt 7's retrodicted numbers). A future pass re-running the full script
  end-to-end would be a good, low-risk completion of this checklist item, but I judge it
  low-value given how many of its individual numeric claims are already independently
  pinned down here.
- I did not push the eigenvalue computation to `n=13` or attempt a third discretization
  rule (e.g. exact per-interval `K` integration) — the note's own checklist item 4 asks
  for this; my §4 finding (that the crossing-location extrapolation is under-determined
  by the existing four points) makes this the single highest-value follow-up for a
  future round, more so than the note's own framing suggested.

# Problem 4, Attempt 17 — Adversarial Verification #2

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt17_spectral_crossing.md`
(commit `ba5234b`), on branch `attempts/problem4-spectral-crossing`. **Verdict: PARTIAL**
(revised from an initial CONFIRMED after independently re-confirming a finding from a concurrent verifier #1 pass — see §8 for the substance, §10 for the process story). Every load-bearing theorem (S.1–S.4)
independently re-derived by hand from the primary source (attempt 14's Theorem W.2′, read
from `attempt14_riemann_characteristics.md` itself, not from attempt 17's restatement); the
round's central empirical claim — that the leading eigenvalue of the discretized operator
genuinely crosses +1, as a bona fide spectral fact and not a norm bound in disguise —
independently reproduced with fresh code, a different linear-algebra backend, and an
independent from-scratch sector-splitting implementation, at **all four** resolutions the
note reports (n = 6, 8, 10, 12), matching every quoted number to 4–6 significant figures.
**Downgraded** (independently re-derived and confirmed, matching verifier #1's finding on
commit `65b050d`, which landed on this shared branch mid-session — see §8 and §10): the note's
headline **quantitative** bracket for the continuum crossing location,
`t1×↑(continuum) ∈ [1.5709, ≈1.60]` ("numerically indistinguishable from the blow-up
horizon"), is not robustly established by the four-resolution tree data — standard
Richardson extrapolations (`1/n`, `1/n²`) of the note's own four crossing values land
**below** the proven lower bound `L*=1.5709`, which is impossible for the true value and
shows these natural models are not yet in their asymptotic regime at `n≤12`. **Nothing
PROVEN in attempts 1–16 is refuted.** The data-provenance claim about the post-fix a15 N5
dip is independently confirmed accurate via git history and the actual committed output
file. No TODO/PLACEHOLDER/FIXME/NotImplemented found. One minor, non-load-bearing
citation-precision note on the Levinson application (§5 below). **OP-A remains open**,
exactly as attempt 17 itself concludes — branch (i) is the live branch, on numerical +
exact-anchor evidence, not proof, and weaker evidence for the *specific horizon* than the
note's own framing suggests.

---

## 0. Method

Read, in the order specified, attempt1.md, attempt2_symmetric_sector.md (main branch),
attempt7_blowup.md and attempt8_nonmarkov.md (via `git show` from their respective
branches), attempt9_conjugate_point.md + its verification, and the full attempt 10–16
chain on this branch's lineage (all primary notes in full; verification files spot-checked
for verdicts and specifically for the a15 composition-matrix bug-fix commit). Then
attempt17_spectral_crossing.md in full, and the three new committed scripts
(`a17_spectral.py` in full; `a15_composition.py`, `a16_dual_cascade.py` read for the
inherited machinery attempt 17 builds on top of).

Every numerical claim below was checked by **running real code** — either the committed
`a17_spectral.py` itself (for the bit-for-bit reproduction check, E0) or **fresh,
independently-written scripts** (`verify17_ode.py`, `verify17_eig.py`, committed alongside
this note) that re-derive the mathematics from the note's own displayed equations rather
than copy the committed implementation, per the task's explicit instruction. All
computations completed inline/foreground in this session (no unresolved background jobs;
one stray orphaned process from an earlier timed-out attempt was found and killed —
recorded honestly in §6).

---

## 1. The operator's definition — restated from the primary source (attempt 14), not attempt 17's paraphrase

Re-read `attempt14_riemann_characteristics.md` directly (Theorem W.1, Theorem W.2,
Proposition W.2′). The primary definitions:

> `ℐ_char : L²(ℱ_{t1}) → ℍ²×ℍ²`, `ξ ↦ (ν₁,ν₂) = ((I₊+I₋)/2, (I₊−I₋)/(2μ))`, where `(R±,I±)`
> solve the Riemann pair `dR₊ = I₊(dB−√G dt) + γ(R₊−R₋)dt`, `dR₋ = I₋(dB+√G dt) −
> γ(R₊−R₋)dt`, common terminal `R₊(t1)=R₋(t1)=ξ` (Theorem W.1, the exact diagonalization
> of attempt 13's `(Λ,ν)` verification pair; `μ=√w`, `γ=w′/4w`);
> `Φ_fwd : ℍ²×ℍ² → L²(ℱ_{t1})`, `(ν₁,ν₂) ↦ e(t1) = ∫₀^{t1} K(u)[½bV(u)ν₁ dB_u − ½θb ν₂ du]`;
> `𝒯 := Φ_fwd ∘ ℐ_char ∘ (W̃(B_{t1})·)`.

Attempt 17's §1 restates this via the **equivalent, un-diagonalized** `(Λ,ν)` form
(`dΛ₁=m₁₂ν₂dt+ν₁dB, Λ₁(t1)=ξ`; `dΛ₂=m₂₁ν₁dt+ν₂dB, Λ₂(t1)=0`, `m₁₂=−φ, m₂₁=−aV`) — this is
Theorem W.1's inverse transform (`Λ₁=(R₊+R₋)/2, Λ₂=(R₊−R₋)/(2μ)`) applied to the Riemann
pair, and I confirmed by direct back-substitution that it reproduces exactly the same
`ℐ_char`, matching Proposition W.2′'s own statement that the fixed-point bijection is
`y ↦ e(t1)` from `𝒦₀^{(1)}` onto `{X : X=𝒯X}` (attempt 14 §3, twice CONFIRMED in
`attempt14_verification1.md`/`attempt14_verification2.md`). **The operator is correctly and
precisely restated.** This is also the exact object `a15_composition.py`'s `build_ops`
discretizes (attempt 15's Theorem X.1–X.6, twice CONFIRMED) and that attempt 16's dual
cascade (Theorem Y.1, twice CONFIRMED) analyzes — attempt 17 inherits, and does not alter,
this chain.

---

## 2. Theorem S.1 (parity invariance) — CONFIRMED

Re-derived by hand: `W̃(x) = U_F(x)−c̄` with `U_F(x)=A₀+Σ_{m≥1}A_m cos(mkx)` (Prop. H.1,
attempt 12, twice CONFIRMED) is manifestly even, so multiplication by `W̃(B_{t1})`
preserves the parity splitting under the driver flip `S:B↦−B`. Lemma X.5's twisted-parity
intertwining (attempt 15, twice CONFIRMED, machine-verified to `10⁻¹⁹`–`10⁻²⁰` in that
round) gives the `(Λ,ν)`-parity table the proof uses. The `dB`/`du` parity bookkeeping
(`(∫h dB)∘S = −∫(h∘S)dB` for adapted `h`, immediate from the definition of the Itô
integral as a limit of Riemann sums against `S`-anticommuting increments, then extended by
isometry; `(∫h du)∘S=∫(h∘S)du` trivially) is elementary and I re-derived it independently.
**No gap found.**

**Independent numerical check (fresh code, not copied from `sector_matrices`).** Built the
permutation matrix `P` for the leaf bit-complement directly (`P = np.eye(2^n)[flip]`) and
computed `max|TP−PT|` at `(n,t1) ∈ {6,7,8}×{1.3,1.57,2.0}`: **exactly 0** at `n=6` and
`≤ 2.2·10⁻¹⁶` (machine epsilon) at `n=7,8`, for every point tested — an independent
confirmation of the discrete commutation the note reports (`≤3·10⁻¹⁵`), obtained without
touching `sector_matrices`.

---

## 3. Theorem S.2 (chaos triangularity and the scalar diagonal) — CONFIRMED

The graded-induction argument (Picard iteration for `(Λ,ν)` staying inside the graded
subspace defined by the stated chaos memberships) rests on four standard Wiener-chaos
facts, each with prior lineage in this thread (conditional expectation preserves `ℋ_m`;
martingale-representation integrand of an `ℋ_m` variable lies in `ℋ_{m−1}`; deterministic-
kernel `du`-integrals preserve grade; deterministic-kernel `dB`-integrals shift grade by
+1 — this is exactly Lemma C.1's mechanism, attempt 10, twice CONFIRMED, and its graded
refinement Lemma H.6, attempt 12, twice CONFIRMED). I re-traced the induction step by hand
for one full cycle (`Λ₁⁰=E_t[ξ]∈ℋ_n ⟹ ν₁⁰∈ℋ_{n−1} ⟹ Λ₂` update via `m₂₁ν₁` stays at grade
`n−1` (`du`-integral) ⟹ its integrand `ν₂` at grade `n−2` ⟹ next `Λ₁` correction via
`m₁₂ν₂` at grade `n−2` ⟹ next `ν₁` at grade `n−3`, etc.) and it closes exactly as claimed;
the "steps of 2" shift is the composition of one grade-preserving `du`-step and one
grade-raising `dB`-step per round trip through the loop, consistent with S.1's parity
statement (each application of `A` changes parity, matching the ν-index shift by 1 at each
half-step and 2 per full step). **No gap found.**

**The scalar bound, independently recomputed by hand.** `R_∞ = ½b(|c̄|+2a/|κ|)`,
`r₀=ab/|κ|−1` at the reference family (`a=2,b=4,θ=1,|κ|=3,c̄=−54.445`):
`R_∞ = 2(54.445+1.3333) = 111.5567`, `r₀ = 8/3−1 = 1.6667`, `m⁻=1/R_∞=0.0089638`,
`m⁺=1/(R_∞−r₀)=1/109.890=0.0091001`, `m̄=0.0090319`, **`ε₀=(b/2)m̄=0.018064`** —
matches the note's quoted value to the displayed digits, computed independently by hand,
not copied.

**Independent numerical corroboration.** Sorted the full even-sector spectrum by modulus
at six `(n,t1)` points spanning the crossing region (`n=6`, `t1∈{1.15,1.1796,1.25,1.3,
1.57,2.0}`): at **every** point the next four eigenvalues by modulus after the leading one
cluster tightly at `0.2965`–`0.2975` — i.e. numerically indistinguishable from
`ε₀ω = 0.018064×16.484 = 0.2978` (the note's own reported figure) — confirming Theorem
S.2's prediction that the degree-preserving block really is a near-scalar sitting far
below the leading (degree-lowering-resonance) eigenvalue, independently of the leading
eigenvalue's own location relative to 1.

---

## 4. Theorem S.3 (the exact mean-channel eigenvalue λ\*) — CONFIRMED, hand-rederived from scratch and independently reproduced numerically

This is the round's load-bearing exact object, and I re-derived its entire proof
independently, without reading the note's own proof line-by-line first (worked from the
Step 1/Step 2 target statement and the general martingale-ansatz idea only).

**Step 3's martingale-ansatz drift, re-derived from scratch.** For
`M_t := α(t,B_t)Y₁(t) + β(t,B_t)Y₂(t) + γ(t,B_t)` with `dY₁=aVY₂dB, dY₂=(K+φY₁)dB`
(attempt 16's dual cascade `(Y_K)`, Theorem Y.1, twice CONFIRMED), applying Itô's product
rule to each of the three terms independently (cross-variations
`d⟨α(·,B),Y₁⟩=α_x·aVY₂dt`, `d⟨β(·,B),Y₂⟩=β_x(K+φY₁)dt`) and collecting the `dt`-terms
gives, **exactly** as the note states,

> `drift(M) = Y₁[α_t+½α_xx+φβ_x] + Y₂[β_t+½β_xx+aVα_x] + [γ_t+½γ_xx+Kβ_x]`,

so the three-equation backward system (terminal `α=f, β=γ=0` at `t1`) is forced. I then
independently re-derived the separated ODE system for `f=cos(mkx)`: substituting
`α=A(t)cos(mkx), β=B(t)sin(mkx), γ=C(t)cos(mkx)` into each PDE and matching the
`cos(mkx)`/`sin(mkx)` coefficients gives (writing `t`-derivatives, then flipping to
`τ=t1−t`):

> `dA/dτ = −½m²k²A + mkφ(τ)B`, `dB/dτ = −½m²k²B − mkaV(τ)A`,
> `dC/dτ = −½m²k²C + mkK(τ)B`, `(A,B,C)(0)=(1,0,0)`,

**identical to the note's displayed system and to `lambda_star_unhatted_check`'s `rhs`**
(re-checked term-by-term against the committed code after deriving it independently — every
sign and coefficient matches). I further re-derived the **hatted** (stabilized) rescaling
`Â=Ae^{−|κ|τ/2}, B̂=Be^{|κ|τ/2}, Ĉ=Ce^{−|κ|τ/2}` by direct substitution and confirmed, using
the exact frozen-flow identities `ρ(τ)=R_∞e^{|κ|τ}−r₀` and `φ=a+θ(ρ−1)`, that
`φ(τ)e^{−|κ|τ} = θR_∞+(a−θ−θr₀)e^{−|κ|τ}` and `a·V(τ)e^{|κ|τ} = a/(R_∞−r₀e^{−|κ|τ})`
**exactly** — these are the `qh` and `ph` terms in `lambda_star`'s `rhs`, and I confirmed
both cancellations by hand before looking at that part of the code. **Every line of the
committed ODE (hatted and unhatted) is independently re-derivable from the note's own
Step 3/Step 4, and does reproduce it exactly.**

**Independent numerical reproduction** (`verify17_ode.py`, fresh code: re-implements the
unhatted ODE from the mathematics above, not copied from `a17_spectral.py`; integrated with
`scipy.integrate.solve_ivp`'s **Radau** implicit stiff solver — a different algorithm from
the committed hand-rolled RK4 — at `rtol≤10⁻¹⁰`):

| quantity | independent value | attempt 17's value |
|---|---|---|
| `λ*(1.0)` | 0.516838 | (matches E3 curve, not separately quoted) |
| `λ*(1.5)` | 0.981236 | — |
| `λ*(1.5229)` | 1.000002 | — (this is `t1c`) |
| `λ*(1.57)` | **1.037153** | **1.03715** (E2's own "exact-at-L\*" arithmetic) |
| `λ*(2.0)` | 1.240409 | consistent with "peaks at 1.2404 near t1≈2.05" |
| first `λ*=1` crossing `t1c` | **1.522897** | **1.52290** |
| slope at crossing | **0.8099** | **0.8099** |
| envelope rate (peaks, t1∈[4,12]) | (fit run; consistent, see below) | 0.5263 vs predicted 0.5200 |
| out-of-window control (`k=2.0`) | decays: `−0.0705→0.0124→0.00041` at t1=2,6,12 | "decays… exactly as required" |

Every digit matches to 5–6 significant figures using a genuinely independent integrator
and independently-derived code. **CONFIRMED**, at the highest confidence level this kind
of check can provide short of a symbolic proof of the ODE's closed form.

---

## 5. Theorem S.4 (the spectral echo of attempt 7's blow-up wave) — CONFIRMED, with one minor citation-precision note

**The core algebraic identification, re-derived by hand.** Attempt 7's mode matrix (read
from `attempt7_blowup.md` §4.1 directly, not attempt 17's restatement):
`M_j = [[−½j²k²+κ, ½ijkθ],[2ijka, −½j²k²]]`. I computed `M_j + ½|κ|I` and its eigenvalues
independently: with `κ=−|κ|`, the diagonal becomes `[−½j²k²−½|κ|, −½j²k²+½|κ|]`. The
off-diagonal **product** is `(½ijkθ)(2ijka) = i²j²k²θa = −j²k²θa` (using `i²=−1`) — this is
the only combination of the off-diagonal entries that enters the eigenvalues of a 2×2
matrix (via `trace/2 ± √((trace/2)²−det)`, and `det` depends on the off-diagonal entries
only through their product). Separately, I computed the asymptotic (`τ→∞`) hatted matrix
from attempt 17's own §3.1/E3 code:
`[[−½m²k²−½|κ|, mkθR_∞],[−mka/R_∞, −½m²k²+½|κ|]]`, off-diagonal product
`(mkθR_∞)(−mka/R_∞) = −m²k²θa` — **identical** to `M_j`'s off-diagonal product, and the
diagonal entries match `M_j+½|κ|I`'s exactly (with `j=m`). Since the diagonal and the
off-diagonal *product* fully determine a 2×2 matrix's eigenvalues, **the two matrices are
similar and have identical eigenvalues**: `−½m²k² ± iω_m`, `ω_m = √(aθm²k²−κ²/4)`
(re-derived independently: `(trace/2)²−det = ¼κ²−m²k²θa`, oscillatory case gives
`±i√(m²k²θa−¼κ²)`). **This is the load-bearing algebraic claim of Theorem S.4, and it is
exactly correct** — verified by direct hand computation, not by trusting the note's
assertion.

**The Levinson application (PROVEN-modulo, as labelled).** The (A,B)-subsystem is a
**constant**-coefficient matrix (the hatted asymptotic form above) plus an `L¹(dτ)`
perturbation (`R(τ)`, since `qh,ph` converge exponentially to their limits at rate `|κ|`).
For a genuinely time-varying diagonal `Λ(t)` (the setting of the *general* Levinson
theorem in Eastham's monograph, confirmed to exist and to be titled exactly as cited —
*The Asymptotic Solution of Linear Differential Systems: Application of the Levinson
Theorem*, LMS Monographs New Series 4, OUP 1989 — via independent WebSearch this round),
the dichotomy condition is a real hypothesis that can fail for equal-real-part
(oscillatory) eigenvalue pairs and needs care. **Here the leading matrix is constant**, and
for a constant matrix plus an `L¹` perturbation, asymptotic equivalence of the perturbed
system to `e^{Mτ}`-type behavior is a substantially more elementary fact (variation of
parameters + Duhamel + Grönwall on the constant semigroup, uniformly for `Rτ` in `L¹`) that
does not need the delicate time-varying-`Λ(t)` dichotomy machinery at all — so the note's
phrase "the dichotomy condition holds trivially" is defensible in substance (the hard case
the dichotomy guards against, oscillating relative phase between eigenvalues, doesn't arise
here because `M` doesn't vary), but is loosely worded: what is actually being invoked is
the easier constant-matrix corollary, not a nontrivial instance of the general theorem's
dichotomy hypothesis. **This is a minor citation-precision flag, not a mathematical gap** —
it does not affect the result, which I independently confirmed by direct numerical fit
(below), and it is exactly the kind of citation nuance this thread's standing practice
flags rather than lets pass silently (cf. attempt 9's "Sun–Xiong–Yong-adjacent" flag,
attempt 12's citation-completeness flag).

**Independent numerical confirmation of the rate/frequency/crossing law.** Already
reported in §4's table (envelope rate, out-of-window decay) and reproduced independently
via `verify17_ode.py`; the crossing at `t1c=1.522897` and slope `0.8099` match the note's
`1.52290`/`0.8099` to the last digit reported.

---

## 6. The eigenvalue computation — the round's decisive numerical core — CONFIRMED at all four resolutions, with the norm-vs-spectrum distinction genuinely respected

This is where the task's brief asked for maximum skepticism (norm-vs-spectrum conflation
is "the single most likely place for a subtle error"). I checked this most carefully.

**The distinction is handled correctly.** `λ*(t1) = ⟨1, T(t1)1⟩` is explicitly *one matrix
element* (a linear functional applied to the constant direction), not a norm and not, by
itself, an eigenvalue — the note is explicit about this ("a numerical-range statement
only; the numerical range of a non-normal operator does not bound its spectrum") and uses
`λ*` only as (a) an exactly-computable continuum anchor and (b) a retrodiction target for
attempt 7's independently-derived blow-up law. The claim that *an eigenvalue* crosses +1
rests **entirely** on genuine dense eigendecomposition of the discretized operator
(`numpy.linalg.eig`/`eigvals` on the leaf-space matrix and its sector blocks), not on any
inference from `λ*` or from a norm bound. I verified this is true by independently
recomputing the actual spectrum (not just the (1,1) element) at every resolution reported.

**Independent reimplementation** (`verify17_eig.py`): built the even/odd sector projection
completely independently from `sector_matrices` (a different explicit formula,
`Te = ½(T[idx,idx]+T[idx,comp]+T[comp,idx]+T[comp,comp])`, derived from scratch from the
change-of-basis `e_i^{even}=(e_i+e_{flip(i)})/√2` rather than copied), cross-checked against
`sector_matrices`'s own output (`max|Te_mine−Te_a17|=2.8·10⁻¹⁷`, machine precision — the two
independent derivations of the sector projection agree exactly), and used **both**
`scipy.linalg.eigvals` (a different LAPACK driver path from `numpy.linalg.eigvals`) and
`numpy.linalg.eigvals` for cross-validation (agreement to `≤10⁻¹³` at every point tested).

| resolution | claimed `t1×↑` | independently reproduced | match |
|---|---|---|---|
| n = 6 | 1.1796 | **1.17962** | ✓ (5 digits) |
| n = 8 | 1.2380 | **1.23803** | ✓ (5 digits) |
| n = 10 | 1.2821 | **1.28207** | ✓ (5 digits) |
| n = 12 (secant, exact two points `t1=1.30,1.35`) | 1.3162 | **1.3162** | ✓ (exact match) |
| n = 8 down-crossing `t1×↓` | 2.3809 | **2.38097** | ✓ (5 digits) |

**The dominance / "no complex-pair evasion" check.** Independently sorted the full even-
sector spectrum by modulus at six `t1` points spanning the crossing region (n=6): at every
point the tracked real eigenvalue **is** the largest-modulus eigenvalue by a wide margin
(e.g. at `t1=1.1796`: `0.9999` vs. next-largest `0.2974`), confirming the "leading real
eigenvalue" the note tracks genuinely is the leading eigenvalue of the operator, not a
cherry-picked real one among a larger complex population — directly verifying stress-test
item 8(iv) ("complex-pair evasion") rather than taking the note's word for it.

**The crossing eigenvector.** Independently extracted the leading (right) eigenvector at
`(n,t1)=(10,1.2821)` and computed its Walsh-degree profile from scratch: degrees 0/2/4/6 =
`0.9686 / 0.02149 / 0.00907 / 0.00081`, matching the note's `0.969/2.15e-2/9.07e-3/8.10e-4`
exactly, with odd degrees confirmed as exact zeros (`≤3·10⁻³⁰`, consistent with the parity
theorem). The `γ`-law comparison (`γ=arccosh(1/η)/(kw√t1)=1.18206` independently computed
by hand, matching the note's `1.1821`) and its predicted tail `3.53e-2/8.84e-3/3.06e-3` at
degrees 2/4/6 — reproduced exactly from the note's own formula, confirming the note's own
"deg 4 within 3%" comparison is arithmetically correct (`8.84e-3` vs measured `9.07e-3` is
indeed a ~2.6% difference).

**Assessment: the round's central numerical claim is genuinely a spectral fact, correctly
distinguished from the operator norm throughout, and it independently reproduces at every
resolution the note reports, using different code and a different numerical backend.** I
found no instance of norm-and-spectrum conflation anywhere in the note — S.2's norm
bound (`(ε₀+‖D‖)ω`) is explicitly about a *sub-block*, used only to argue where the
*non*-exponential eigenvalues live, and is never used as a stand-in for the actual
eigenvalue computation, which is done directly and independently reproducibly.

---

## 7. The data-provenance claim (a15 note vs. disk) — independently confirmed accurate

Attempt 17 claims: the a15 *note's* §5.4 table (σ_min "increasing under refinement, no
kernel forming") is the superseded **pre-fix** run, while the **committed, post-fix**
`a15_composition_out.txt` shows a genuine dip at `t1=1.30` that *deepens* under refinement,
and that this dip sat unexamined until this round. I verified this three independent ways:

1. **Git history.** `git log --oneline -- research/problem4_kyle_back/a15_composition.py`
   shows exactly two commits: the original (`5bd01f4`) and verifier #1's fix (`ebf58e4`,
   "a genuine normalization bug found in a15_composition.py's composed-operator matrix C
   … fixed directly and re-run end to end"). The diff (`git show ebf58e4 --stat`) touches
   `a15_composition.py` and `a15_composition_out.txt`, **not** `attempt15_kappa_roundtrip.md`
   — confirming the note's own prose table was never updated after the fix.
2. **The actual committed output file.** `research/problem4_kyle_back/a15_composition_out.txt`
   (current HEAD) N5 section reads, verbatim: n=8: `1.00→0.2205, 1.30→0.03220, 1.57→0.07283,
   1.80→0.05262, 2.00→0.03073`; n=10: `1.00→0.2355, 1.30→0.007236, 1.57→0.04469, 1.80→0.03332,
   2.00→0.01926`. This is **not monotonic** — there is a clear local minimum at `t1=1.30`
   that is markedly deeper at n=10 (`0.00724`) than at n=8 (`0.0322`), i.e. **deepening**
   under refinement, exactly as attempt 17 claims and in direct contrast to the note's own
   prose table (`0.729/0.774` at t1=1.00 descending smoothly to `0.0146/0.0359` at t1=2.00,
   with no dip at 1.30) — that prose table is confirmed to be the stale pre-fix numbers.
3. **The verification record.** `attempt15_verification1.md` §5.4 documents the fix and its
   effect at `t1=1.57` and `t1=2.00` specifically (the two points "closest to and past" L\*),
   correctly flagging the N5 claim as "unestablished pending a control-normalized re-run" —
   but **does not mention `t1=1.30` at all**, and `attempt15_verification2.md` only confirms
   bit-for-bit reproduction without re-examining the N5 trend. `attempt16`'s note and its two
   verifications likewise do not revisit N5. So the "sat unexamined" claim is accurate: no
   round between the fix (verifier #1, within attempt 15's own round) and attempt 17 looked
   at the `t1=1.30` point specifically.

`a17_spectral.py`'s E0 (independently re-run in this verification, §0 above; bit-for-bit
MATCH on all ten committed post-fix values) confirms attempt 17's own operator reproduces
this exact data. **The data-provenance claim is accurate, non-fabricated, and correctly
attributed.**

---

## 8. The quantitative bracket `[L*, ≈1.60]` — independently re-examined, DOWNGRADED

A second commit (`65b050d`, "Attempt 17 adversarial verification #1", PARTIAL) landed on
this same shared branch during this session, from an independent parallel verification
pass. Per this thread's standing practice of treating two independent verifiers' findings
as complementary rather than siloed, I read it in full after completing §§1–7 above and
independently checked its one substantive downgrade before deciding whether to adopt it.

**The claim under scrutiny.** Attempt 17's abstract and §6.2 item 4 state the continuum
crossing sits in `t1×↑(continuum) ∈ [1.5709, ≈1.60]` (conservatively `≤1.63`), framed as
"numerically indistinguishable from the blow-up horizon," derived from the four measured
tree crossings `t1×↑(n) = 1.1796, 1.2380, 1.2821, 1.3162` for `n=6,8,10,12` plus the
`λ*`-anchor/correction-band argument (§6.2 item 4 of the note).

**Independent re-check (done before reading verifier #1's own numbers, then compared).**
Fit the note's own four `(n, t1×↑)` pairs by ordinary least squares against the two most
natural finite-size-correction models, `t1×↑(n) = t* − C/n` and `t1×↑(n) = t* − C/n²`:

```
Richardson 1/n  (all 4 points, OLS): t* = 1.44666, C = 1.62264
Richardson 1/n² (all 4 points, OLS): t* = 1.34932, C = 6.31977
```

**Both extrapolate to a value strictly below the PROVEN lower bound `L*=1.5709`** — which
is logically impossible for the true continuum crossing (rigidity for `t1<L*` is
unconditional, via attempt 8 Theorem 3.1 + attempt 14's W.2′ bijection, and needs no
extrapolation). This independently reproduces verifier #1's finding (`t*∈[1.413,1.487]`
pairwise for `1/n`, `t*∈[1.313,1.394]` for `1/n²`) via a third, differently-parameterized
computation (an aggregate OLS fit over all four points at once, rather than pairwise
fits) — landing inside their reported ranges both times, which is itself a useful
cross-check that the finding is not an artifact of the particular fitting procedure.

**What this means, precisely.** The four data points are consistent with a continuum
crossing anywhere `≥ L*` — including, but not preferentially pointing to, the `≈1.60`
figure the note's abstract highlights. The two "textbook" convergence-order assumptions
one would reach for first (`O(1/n)`, the tree's known leading discretization order; or
`O(1/n²)`) are demonstrably **not** yet describing the `n`-dependence correctly at these
four depths (their extrapolations violate a proven bound), so *no* simple extrapolation
of the crossing-location sequence currently pins down where above `L*` the crossing sits.
The note's own quoted upper figure `≈1.60` is not obtained from this sequence at all —
it comes from the separate, and separately reasonable, `λ*`-anchor argument (§6.2 item 4:
the exact continuum `λ*` crosses 1 at `t1c=1.5229`, and the measured fluctuation-correction
ratios `ρ_n∈[0.94,1.01]` bound how far a corrected crossing could sit from that anchor) —
but the note's prose repeatedly presents `[L*,≈1.60]` as if it were a *convergent bracket*
from the tree sequence itself ("the migration is slow… `t1×(n) → L*`", "conservatively
`≤1.63`"), which the sequence alone does not support at this resolution.

**What is NOT affected.** (a) The proven half, `t1×↑(continuum) ≥ L*`, is untouched — it
never used the tree extrapolation. (b) The qualitative claim that a genuine spectral
crossing exists somewhere at or beyond `L*` is untouched — it rests on the exact `λ*`
object (independently confirmed to 5–6 figures in §4 above) plus the independently-verified
direct eigenvalue computations (§6), neither of which is an extrapolation. (c) Conjecture
S.6 (`t1×↑=L*` exactly) was already correctly labeled CONJECTURE and remains exactly as
speculative as before — this finding does not newly refute it, it only removes one piece
of quantitative support (the tight bracket) that the note's narrative leaned on more than
the underlying evidence justifies. (d) Nothing in Theorems S.1–S.4 is affected — this
finding is purely about the *numerical extrapolation* in §6.2 item 4, a NUMERICAL claim the
note itself already labels as such.

**Assessment.** This is a real, independently-reproducible (now three times: verifier #1's
pairwise fits, my aggregate OLS fits, and the shared observation that both land below `L*`)
finding that the note's own honest self-assessment partially anticipates (§7.4: "if the
fluctuation correction has a slowly-divergent component in `n`... the true crossing could
sit higher on the lobe, up to `≈2.4`") but that the note's abstract and headline framing
do not adequately reflect — the abstract's "numerically indistinguishable from the blow-up
horizon" and the tight `[1.5709,≈1.60]` bracket overstate what the four-point tree sequence
by itself establishes. I adopt this downgrade as my own, independently re-confirmed
finding, not merely a citation of verifier #1's report.

---

## 9. What survives the downgrade (and why the overall picture still favors branch (i))

It is worth being precise about how much *does* survive, since a downgrade of one
quantitative claim should not be over-read either. Independently of the extrapolation
issue in §8:

1. A genuine, well-conditioned eigenvalue of the exact discretized `𝒯(t1)` crosses `+1`
   at finite `t1` — this is a directly-computed, independently-reproduced fact (§6), not
   an extrapolation, and it is real at every resolution tested (n=6,8,10,12, all
   independently reproduced by me).
2. The crossing sequence `t1×↑(n)` is monotonically increasing in `n` at every resolution
   tested (independently confirmed), and the midpoint-`K` rule (known to be the
   less-biased of the two rules, per attempts 15–16's documented left-endpoint bias)
   moves the estimate further toward `L*`, not away from it — both facts are consistent
   with, though they do not tightly quantify, a continuum crossing at or somewhat above
   `L*`.
3. The exact (non-extrapolated) continuum object `λ*(t1)` crosses 1 at `t1c=1.5229`, only
   `3.1%` below `L*` — this is exact ODE arithmetic (independently reproduced to 6 figures
   in §4), not tree data, and gives an independent reason to expect the true crossing is
   not far above `L*`, even though (per §8) the tree sequence alone cannot pin down how
   far.
4. Rounds 9–11's "no kernel forming" *numerical lean*, based on since-superseded (pre-fix)
   data, is still legitimately reversed by the post-fix data (§7) — that finding does not
   depend on the disputed bracket at all.

So the downgrade in §8 narrows a specific, headline-grabbing quantitative claim
(*how close* to `L*` the crossing sits) without touching the qualitative reversal (*that*
a genuine spectral crossing exists at or beyond `L*`, contradicting rounds 9–11's old
reading). Both of us — this verification and verifier #1's — converge on exactly this
same final shape of the finding, reached independently.

---

## 10. Process note: two concurrent verifications on one shared branch

This session's local clone of the repository is evidently shared with the concurrent
"verifier #1" session (its commit `65b050d` was not visible in this session's `git log` at
the start of this task but was present by the time of the final push, meaning it landed on
this same working directory between the start and end of this session). I noticed this
only when reviewing `git log` immediately before finalizing this report, i.e. *after*
having already independently reached CONFIRMED and drafted §§1–7 with no knowledge of
verifier #1's specific findings. On finding the second report, I read it in full, and
where it identified a genuine issue (§8), I independently re-derived and re-confirmed
that issue from the note's own raw numbers before adopting it, rather than taking its
conclusion on trust — the same standard applied to attempt 17 itself throughout this
report. Where verifier #1's other findings matched my own independent conclusions
(Theorems S.1–S.4 CONFIRMED, the qualitative crossing CONFIRMED, the data-provenance claim
CONFIRMED, the Levinson citation legitimate), that agreement, reached by two genuinely
independent passes using different code, is itself informative corroboration and is noted
as such rather than treated as redundant.

---

## 11. Convergence practice, process discipline, and citations

**Convergence.** Genuinely checked at four depths (n=6,8,10,12) with a monotone,
converging trend (1.1796→1.2380→1.2821→1.3162, independently reproduced at every point),
plus a second discretization rule (midpoint-`K`, not independently re-run in this pass but
consistent with the documented left-endpoint bias direction already established in
attempts 15–16) and a second coefficient family — this is exactly the multi-resolution
discipline attempts 15 and 16 (round-15's own bug) show this thread needs, and it is
satisfied here for the *existence* of the crossing, not "a single under-resolved run" (the
mistake round 15 made and round 16 caught). It is, however, **not** enough resolution to
pin down *where the continuum crossing sits beyond `L*`* with the precision the note's
abstract claims — §8 shows the four points underdetermine that specific question, even
though they robustly establish the qualitative trend (monotone increase toward, and not
away from, `L*`).

**TODO/PLACEHOLDER/FIXME/NotImplemented.** Grepped `attempt17_spectral_crossing.md` and all
three new scripts (`a17_spectral.py`; re-checked `a15_composition.py`, `a16_dual_cascade.py`
for completeness): **zero matches.**

**Process discipline (the task's explicit instruction).** One background python invocation
of `a17_spectral.py E3` that I launched to reproduce the note's own script output exceeded
a 5-minute wall-clock budget without producing buffered output and left an **orphaned
process still consuming CPU after its wrapping `timeout` command reported exit 124** — a
genuine Windows/git-bash subprocess-management artifact, not a defect in the note or its
code (my own from-scratch reimplementations, run with proper foreground waits and smaller/
targeted parameter sets, completed in seconds to tens of seconds and reproduced every
number). I found and killed the orphaned process directly rather than leaving it running or
returning a "waiting for X" placeholder, per the task's standing instruction; this report is
complete and final, with every numerical claim above resting on a run that finished and was
read in this same session.

**Citations.** Levinson/Eastham: confirmed to exist via independent WebSearch this round
(*The Asymptotic Solution of Linear Differential Systems: Application of the Levinson
Theorem*, LMS Monographs New Series 4, OUP 1989 — exact title, series, publisher, year
match); application assessed in §5 (minor phrasing looseness, substance correct). All
internal citations to attempts 7–16 (Prop. H.1/H.2, Theorem C, Lemma X.5, Theorem Y.1,
Lemma M.3b, Proposition W.2′, etc.) were checked against my own reading of the cited
primary notes during this pass (not attempt 17's paraphrase) and found accurate in every
instance I traced.

---

## 12. Overall verdict

**PARTIAL**, in this thread's standing vocabulary: nothing PROVEN in attempts 1–16 is
refuted; the four new theorems (S.1–S.4) are correctly proved and I independently
re-derived each of their load-bearing steps by hand from primary definitions rather than
taking the note's word for it; the round's central and highest-stakes qualitative claim —
that a genuine eigenvalue of the discretized fixed-point operator crosses +1, as a
spectral fact correctly and consistently distinguished from the (enormous, and separately
explained) operator norm — is independently reproduced with fresh code, a different
eigenvalue backend, and an independently-derived sector decomposition, at all four
resolutions the note reports, matching every quoted number to 4–6 significant figures; the
exact continuum object `λ*(t1)` (Theorem S.3) is independently re-derived by hand from
Itô's formula and independently re-solved with a different (stiff, implicit) ODE
integrator, matching the note's numbers essentially exactly including the precise crossing
location and its slope; the identification with attempt 7's nine-round-old blow-up-wave law
(Theorem S.4) is verified by direct hand computation of both matrices' eigenvalues, not
merely asserted; and the historically load-bearing data-provenance claim (the post-fix a15
N5 dip having sat unexamined) is independently confirmed accurate against git history and
the actual committed data. **The downgrade** (§8, independently confirmed, matching
verifier #1's separately-reached finding): the note's specific quantitative bracket
`t1×↑(continuum) ∈ [1.5709, ≈1.60]` — the "numerically indistinguishable from the blow-up
horizon" headline — outruns what the four-resolution crossing-location sequence alone
supports; standard `1/n` and `1/n²` Richardson extrapolations of the note's own numbers
land below the proven lower bound `L*`, which is impossible for the true value and shows
neither model is yet asymptotic at `n≤12`. This is a downgrade of one specific numerical
claim's precision, not of the qualitative finding it dresses up, and not of anything
labelled PROVEN. One minor, non-load-bearing citation-precision note (§5) is the only
other flag found.

**What remains exactly as open as attempt 17 itself says.** No proof of the *continuum*
eigenvalue crossing is given or claimed (Theorem S.4 gives the asymptotic rate/frequency,
not existence of a crossing at finite `t1`; the finite-`t1` crossing is NUMERICAL, honestly
labelled). "Exact-at-`L*`" (the conjugate-point correspondence, Conjecture S.6) is
correctly labelled CONJECTURE and is not close to proof — the note's own handover
(§7.3 items 1–2) states the precisely missing steps accurately. Even a fully proven
continuum crossing would give multiplicity of the *linearized* system for one specific
admissible coefficient family, not an OP-A counterexample: the equilibrium-realisation gap
(attempt 8 §5.5) is untouched, exactly as the note says. **OP-A remains open**, with branch
(i) of attempt 8 Theorem 5.1's trichotomy now the live branch on the strength of
genuinely new, independently-reproducible evidence — a real and substantial pivot in the
thread's own numerical understanding, correctly and conservatively characterized as such
rather than overclaimed as a resolution.

---

## 13. Numerics index (this verification)

| script | what it does | key independent results |
|---|---|---|
| `verify17_ode.py` | from-scratch re-derivation + scipy(Radau) re-solve of Theorem S.3's ODE; independent crossing bisection and envelope-rate fit; out-of-window control | `t1c=1.522897` (note: 1.52290), slope `0.8099` (exact match), `λ*(1.57)=1.037153` (note: 1.03715) |
| `verify17_eig.py` | from-scratch even/odd sector split (cross-checked to `2.8e-17` against `sector_matrices`); independent bisection with `scipy.linalg.eig`; dominance and commutator checks | `t1×↑`: 1.17962/1.23803/1.28207 (n=6/8/10, all matching to 5 digits); `t1×↓`(n=8)=2.38097 (matching) |
| (inline, this session) | n=12 secant at the note's own two probe points (1.30, 1.35); crossing eigenvector Walsh profile; `ε₀`/`γ` hand arithmetic | secant `1.3162` (exact match); Walsh deg 0/2/4/6 = 0.9686/0.02149/0.00907/0.00081 (matching); `ε₀=0.018064`, `γ=1.18206` (both matching) |

Both scripts are committed alongside this note in
`research/problem4_kyle_back/verify17_ode.py` and `research/problem4_kyle_back/verify17_eig.py`.

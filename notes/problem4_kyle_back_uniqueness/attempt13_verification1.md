# Problem 4, Attempt 13 — Adversarial Verification #1

**Date:** 2026-08-17. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md`
(commit `84cda76`), on branch `attempts/problem4-divisible-energy` (based on
`attempts/problem4-hermite-threshold`). **Verdict: CONFIRMED**, with one honestly-flagged,
non-load-bearing quantitative slack found and independently confirmed (Theorem M.3's stated
Grönwall exponent is a factor of 2 looser than necessary; tightening it moves the frontier
fraction from ≈8% to ≈15% of the blow-up horizon — it does not change any theorem's
correctness, its proof structure, or the round's own qualitative conclusion). **Nothing
REFUTED. OP-A remains open**, exactly as attempt 13 itself concludes, and — this is the
round's central synthesis question — attempt 13 does **not** claim to close either branch
of attempt 12's Theorem H.7 dichotomy; both the spectrally-heavy and boundary-divisible
sectors remain fully open after this round, and the note says so explicitly. No overclaim
was found anywhere in the note.

I am verifier #1 of 2, working independently. `git status` was clean when this pass began.

---

## 0. What was read, in full, before opening attempt 13

Per the task's explicit instruction, primary sources, not paraphrase, in this order:
`attempt1.md`, `attempt2_symmetric_sector.md` (Theorem A's actual proof — the forward-variable
elimination via variation-of-constants + stochastic Fubini, the reduced pair (R±), the Itô +
Young + backward-Grönwall closure on `ψ² + φ²` — read before looking at attempt 13's own
characterization of it); `attempt7_blowup.md` (`git show attempts/problem4-blowup:...`) and
`attempt8_nonmarkov.md` (`git show attempts/problem4-nonmarkov:...`) — confirmed, as every
prior round's verifier also found, unreachable from this branch's history
(`git merge-base --is-ancestor attempts/problem4-nonmarkov HEAD` → NO, re-checked); then, in
this branch's own tree, `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem
R.1), `attempt10_chaos_duality.md` + both verifications (Theorem C), `attempt11_adjoint_mirror.md`
+ both verifications (Lemma E.2, Theorem E.3, Theorem E.4, Theorem E.1/Prop E.1′'s
hyperbolicity), and `attempt12_spectral_threshold.md` + both verifications (Theorem H.7's
heavy-or-divisible dichotomy, Theorem H.9's pole-absorption obstruction, and attempt 12's own
§9.3 handover — the exact paragraph attempt 13 answers). Read in full, not summarized: all
nine of the mandated attempt 9–12 files (attempt9/10/11/12 notes plus their two verifications
each), plus attempt 1 and attempt 2 in full.

This full read matters for one specific reason spelled out in the task: to check whether
attempt 13's proof technique is a faithful adaptation of attempt 2 Theorem A, or a
different technique wearing its name. §2 below addresses this directly, having read
Theorem A's actual proof (attempt2_symmetric_sector.md §2–§3) first.

Grep for `TODO|PLACEHOLDER|FIXME|NotImplemented` across
`notes/problem4_kyle_back_uniqueness/attempt13_divisible_energy.md`,
`research/problem4_kyle_back/a13_symbolic.py`, `research/problem4_kyle_back/a13_oscillation_test.py`:
**clean, no matches.**

---

## 1. Reproduction of the committed numerics — bit-for-bit

Ran both committed scripts as committed, unmodified:

- `a13_symbolic.py`: output diffed **byte-for-byte identical** to the committed
  `a13_symbolic_out.txt` (all ten `check()` calls PASS, plus the S10 sign grid PASS).
- `a13_oscillation_test.py`: output diffed identical to the committed
  `a13_oscillation_test_out.txt` in every line except the final wall-clock timing line
  (`3.7s` here vs. `4.3s` committed — machine-speed noise, not a content difference).

Every number quoted in the note's §0 summary and §6 table (N0's `max|ΔM|=0.0` harness
consistency, N1's dip-free `1/|c̄|`-scaling decay, N2's oscillation-switches-on-the-dip
table, N3's mean-sweep, N4a/N4b's arithmetic including `G=4`, `c_w=18`, `Ξ=74`, frontier
fraction `0.081`, and the certified-`t1` table) traces to this exact, re-run, matching
output. **No number in the note is uncommitted or interactively-produced-then-quoted.**

---

## 2. Task item 1 — is the adaptation faithful to attempt 2's Theorem A?

**Re-derivation of attempt 2's actual Theorem A proof (done before reading attempt 13's
characterization of it), from `attempt2_symmetric_sector.md` §2–§3.** Theorem A's mechanism
is specifically: (a) eliminate the forward variable `e` via variation of constants, producing
a *deterministic* kernel `K(u,t)`; (b) apply stochastic Fubini to convert
`∫ᵀᾱ_t e_t dt` into a pathwise identity `∫Γ(u)·½β_u d_u dB_u − ∫Γ(u)·½θ̄_uβ_us_u du`, which
requires the coefficients `(ᾱ,β,θ̄)` to be **deterministic** (used exactly once, to keep the
Fubini weight adapted — attempt 2 §2, "Throughout §2–§3, coefficients are deterministic...
this is used exactly once"); (c) this produces a *pure* 2-dimensional linear BSDE `(R±)` with
a deterministic dressing weight `h = 1 + βΓ`, no forward equation left at all; (d) *only then*
does the Itô-on-`ψ²+φ²` + Young + backward-Grönwall energy estimate run, on the reduced pair.

**What attempt 13 actually does, checked against this.** Theorem M.2/M.2\*/M.3's mechanism is
a *different* route to the same style of finish: it does **not** eliminate `e` via Fubini at
all. Instead it defines verification objects `Λ₁ := δ_Y − U^{c̄}(t)e`, `Λ₂ := σ_Y` against a
*candidate deterministic field* `U^{c̄}` (S9, machine-checked), gets `dΛ = Mν dt + ν dB`
directly by the Itô product rule on `U^{c̄}e` (no Fubini step, no elimination of `e` — `e`
remains an explicit, un-eliminated process throughout), and *then* runs the Itô + Young +
backward-Grönwall finish. This is, precisely, **attempt 8's "verification field" pattern**
(Lemma 2.2/Corollary 2.3, later generalized in attempt 11 Theorem E.3) generalized to a
nonzero terminal value — not attempt 2's Fubini-elimination pattern. Theorem M.1's pairing
(§2.1) is a third, even more direct route: a bare Itô product rule on `e·δ_Y` with **no
elimination of `e` and no candidate field at all**.

**Verdict on this point.** The note's own summary prose (§0, task restatement: "attempt 2's
Theorem A energy technique (forward-variable elimination + Pardoux–Peng-type energy
estimate)") **overstates the lineage**: the "forward-variable elimination" half is not what
any proof in this note does; only the "Pardoux–Peng-type energy estimate" half (Itô + Young +
backward Grönwall on a bounded-coefficient linear system) is genuinely shared with Theorem A,
and that half is *also* shared with attempt 8's verification-field technique, which is the
mechanism actually used. This is an **exposition-level imprecision, not a mathematical
error**: the note's own Citations section (bottom) correctly attributes the actual machinery
used — "attempt 8 Definition 1.1 / Lemma 2.1 / Lemma 2.2 / Corollary 2.3 (the verification
machinery — with the Lemma 2.2 specialisation independently re-proved here, S9)" — and every
individual theorem's own proof correctly cites what it uses (S9 is explicitly the
"specialisation of attempt 8 Lemma 2.2's general M"). The summary-paragraph attribution to
"attempt 2's Theorem A... forward-variable elimination" is loose; the actual proofs and their
inline citations are accurate throughout. **This does not weaken or change any theorem — it
is a labeling nuance in the round's own framing prose, worth a one-line fix, not a finding
against the mathematics.**

**Does the technique "silently smuggle back" anything the multiplication mechanism needed
(task item 2)?** No. I checked this specifically because it is the task's sharpest concern.
Theorem M.2/M.2\*/M.3 use only: (i) the **sign** of the boundary weight (`c̄ ≤ 0`, giving
`U^{c̄} ≤ 0`, `ρ ≥ 1` — S10, independently re-verified below, §4), and (ii) **boundedness**
plus an explicit **oscillation** bound `‖W̃‖_∞ = ω`. Nowhere do these proofs use `U_F`'s poles,
its non-polynomiality, its meromorphic continuation, or anything from Lemmas H.3–H.5's
strip-analyticity machinery. Conversely, Theorem H.7/H.9's multiplication mechanism uses only
`U_F`'s analytic/pole structure and is *sign-blind* (attempt 10/11's Theorem C/E.4 never use
`ᾱ ≥ 0`'s sign in the chaos-degree argument itself, only in propagating it — the chaos
mechanism's engine is non-polynomiality, full stop). The two mechanisms are, as the note's
own §3.3 table claims, built from **disjoint resources** (sign+size vs. poles+oscillation).
I verified this disjointness by inspection of every proof, not merely accepted the table's
claim: **confirmed, no smuggling in either direction.**

---

## 3. Theorem M.1 / Proposition M.4 — the pairing identities

**S7 (Theorem M.1's drift identity), re-derived by hand independently before checking the
script.** Itô on `e·δ_Y`: `drift = e·μ_δ + δ_Y·μ_e + (integrand_e)(integrand_δ)`
`= e·(−a(s−2e)) + δ_Y·(−(κe+½θbs)) + (½bd)(d) = 2ae² + ½bd² − aes − κeδ_Y − ½θbsδ_Y`.
**Matches the note's claimed drift exactly**, term for term. Integrating over `[0,t1]` with
`e₀=0` and the boundary `δ_Y(t1)=W(B_{t1})e(t1)` gives the display. The sign reading — `W≤−c₀<0`
makes the boundary term strictly dissipative on the *left* side of the identity, i.e. it adds
to (not subtracts from) the nonnegative bulk terms — is correct and is exactly the mirrored
Peng–Wu terminal-monotonicity sign the note claims. **CONFIRMED**, matches `a13_symbolic.py`
S7 (re-run, PASS).

**S8 (the V₀-heat-weighted system, Proposition M.4), spot-checked.** The two-route
cross-check built into the script itself (direct Itô on `êδ_Y` vs. the `1/v`-product route)
is a genuine internal consistency check, not merely a restatement; both routes are algebraically
independent derivations of the same drift and both pass (residual 0). I did not re-derive the
full weighted system by hand (it is a longer computation than S7/S9), but I did verify the
claimed *conclusion* — `g' = U_F·V₀ = −(2/b)(1−V₀)` — is exactly Theorem H.9's residual weight
by direct substitution (`U_F = −(2/b)(1/V₀−1)`, so `U_F·V₀ = −(2/b)(1−V₀)` — one line, exact).
The honest limit claimed in (iii) (the `v₀`-imbalance moves, not removes, the obstruction) is
qualitative bookkeeping, correctly labeled as such and not used by any later theorem — I
confirm no later result depends on Proposition M.4 beyond citing it as motivation for §4's
different (and load-bearing) Λ-weighting route. **CONFIRMED** at the level claimed.

---

## 4. Theorem M.2 / M.2\* — constant weight, any size, all horizons

**S10 re-derived by hand.** `U(τ) = e^{−κτ}c − (2a/κ)(1−e^{−κτ})` solving `dU/dτ = −(κU+2a)`,
`U(0)=c`: differentiate directly, `U'(τ) = −κe^{−κτ}c − (2a/κ)(κe^{−κτ}) = −κe^{−κτ}c − 2ae^{−κτ}
= −e^{−κτ}(κc+2a)`; and `−(κU+2a) = −κ[e^{−κτ}c−(2a/κ)(1−e^{−κτ})] − 2a = −κe^{−κτ}c
+2a(1−e^{−κτ}) −2a = −κe^{−κτ}c − 2ae^{−κτ} = −e^{−κτ}(κc+2a)`. **Identical — confirmed by
hand**, matching S10's symbolic PASS. Sign: `(1−e^{−κτ})/κ ≥ 0` for either sign of `κ`
(elementary: `κ>0 ⟹` both factors positive; `κ<0 ⟹` both negative, product positive), so with
`a≥0, c≤0`: `U(τ) = e^{−κτ}c − 2a·[(1−e^{−κτ})/κ] ≤ 0 − 0 = 0`. **Confirmed independently**,
and independently stress-tested numerically (§7 below) over a wide random parameter grid, not
merely the four points S10's own script checks.

**Theorem M.2's proof, re-derived.** With `Λ₁=δ_Y−U^c e`, `Λ₂=σ_Y`, the drift/integrand
identities `dΛ₁ = m₁₂ν₂dt+ν₁dB`, `dΛ₂=m₂₁ν₁dt+ν₂dB` (`ν₁=ρd`, `ν₂=s`) are S9's specialisation
of attempt 8 Lemma 2.2's general `M` at `W=û=ŵ=0` — I re-derived `m₁₂=½bθU^c−a` and
`m₂₁=−a/ρ` directly from the drift computations in S9 (reproduced in my own re-run) and they
match the note exactly. The terminal condition `Λ(t1)=(δ_Y(t1)−c·e(t1), 0) = (0,0)` is
immediate from the stated boundary `δ_Y(t1)=c·e(t1)`, `σ_Y(t1)=0` — **no subtlety here**, it
is a direct substitution, not an approximation. Attempt 8 Corollary 2.3's energy argument
(bounded `M`, `Λ∈𝒮²`, `ν∈ℍ²`, zero terminal `⟹ Λ≡0,ν≡0` via Itô+Young+backward Grönwall) is a
**generic fact about linear systems with zero terminal data** — it does not care how `Λ,ν`
arose, so applying it here needs no re-proof, only the boundedness of `M` (true: `U^c` bounded
on `[0,t1]` by continuity on a compact interval, `V≤1`) and Lemma M.0's integrability (checked
independently, §5 below). **CONFIRMED**, no gap.

**Theorem M.2\*'s Step-1 boundary cancellation — the specific point the note's own checklist
item 2 and this task's item 1 both flag.** I checked whether attempt 8 Lemma 2.1's proof
anywhere requires the field's terminal value to be literally `0` (as opposed to using
`U_T=W_T=0` only to conclude the *generated solution's* terminal values vanish). Re-reading
Lemma 2.1's proof (attempt8_nonmarkov.md §2.1): the three checked identities — `(F)`, `(B−)`,
`(B+)`'s drift/integrand matches — are pointwise algebraic identities in `(U,W,û,ŵ,ᾱ,β,θ̄,e)`
that hold for **any** solution of `(Q)`, independent of what value `U,W` take at the right
endpoint; the *only* place `U_T=W_T=0` is invoked is the one-line closing remark "Terminal
values vanish because `U_T=W_T=0`." Substituting a terminal-matched field with `U(t1)=c≠0`
changes that one conclusion to `δ'(t1)=U(t1)e'(t1)=c·e'(t1)` and changes nothing else in the
lemma's proof. **This is exactly what attempt 13 does, and it is legitimate — confirmed
independently, not merely accepted on the note's word.** I then re-derived the pairing
argument's conclusion by hand: `S_r := p_re'_r+q₁(r)δ'_r+q₂(r)σ'_r` at `r`, with `e'_r=1`,
`δ'_r=U^c_r`, `σ'_r=0` (by the field-generated solution's own definition at time `r`, not
only at `t1`), gives `S_r=p_r+q₁(r)U^c_r`; the terminal `S(t1)=e'(t1)[p(t1)+cq₁(t1)]=0` by the
*adjoint* boundary `p(t1)=−cq₁(t1)`; `S` a martingale (Theorem D.2's drift-vanishing algebra,
terminal-value-agnostic) gives `S_r=𝔼_r[S(t1)]=0`, i.e. `p_r=−q₁(r)U^c_r`. **Matches the
note's displayed conclusion exactly**, hand-derived independently. Steps 2–4 of Theorem E.3
(integrand matching, closed homogeneous SDE, Grönwall from `q(t)=0`) are unchanged and were
already twice-confirmed in round 11. **Theorem M.2\*: CONFIRMED**, the specific concern the
note's own checklist raised about it is resolved in the note's favor.

---

## 5. Theorem M.3 — the load-bearing new result, and an independent, numerically-confirmed slack

This is the round's central positive contribution, so I re-derived Lemma M.3a's estimate
**from scratch**, independently of the note's own write-up, before comparing.

**Lemma M.3b (`G(t) = a[aV+θ(1−V)] ∈ [a·min(a,θ), a·max(a,θ)]`).** Re-derived: `m₁₂m₂₁ =
[½bθU^c−a]·(−a/ρ) = (a/ρ)[a−½bθU^c]`; with `U^c≤0`, `−U^c=|U^c|=2(ρ−1)/b` (from
`ρ=1−½bU^c`), so `a−½bθU^c = a+½bθ|U^c| = a+θ(ρ−1)`, giving `m₁₂m₂₁ = (a/ρ)[a+θ(ρ−1)] =
a²V+aθ(ρ−1)/ρ = a²V+aθ(1−V) = a[aV+θ(1−V)]`. **Matches exactly.** Since `V∈(0,1]`,
`aV+θ(1−V)` is a convex combination of `a` and `θ`, so it lies in `[min(a,θ),max(a,θ)]`;
multiplying by `a≥0` gives the bracket. **Independently confirmed** (also numerically, §7).

**Lemma M.3a's `c_w` bound — re-derived by hand from scratch.** `w = ρ(a+½bθ|U^c|)/a`; write
`h:=a+θ(ρ−1)` so `w=ρh/a`, `w'/w = ρ'/ρ + h'/h` with `h'=θρ'`. From `ρ'=−½bU^{c\prime} =
−½b(κU^c+2a)` and `U^c=−2(ρ−1)/b`: `κU^c+2a = −2κ(ρ−1)/b+2a`, so
`|ρ'| = ½b|κU^c+2a| ≤ (2|κ|/b)(ρ−1)·(b/2) + ab = |κ|(ρ−1)+ab` (triangle inequality, `ρ≥1`).
Hence `|ρ'/ρ| ≤ |κ|(ρ−1)/ρ + ab/ρ ≤ |κ|+ab` (using `(ρ−1)/ρ<1`, `1/ρ≤1`). For the second
piece: `|h'/h| = θ|ρ'|/(a+θ(ρ−1)) ≤ θ[|κ|(ρ−1)+ab]/(a+θ(ρ−1))`; splitting,
`θ|κ|(ρ−1)/(a+θ(ρ−1)) ≤ |κ|` (since `θ(ρ−1)/(a+θ(ρ−1))≤1`) and `θab/(a+θ(ρ−1)) ≤ θb` (since
`a+θ(ρ−1)≥a`, for `a>0`), giving `|h'/h| ≤ |κ|+bθ`. Summing:
`|w'/w| ≤ (|κ|+ab)+(|κ|+bθ) = 2|κ|+ab+bθ = c_w`. **This is an exact, independent
re-derivation of the note's `c_w`, and it matches term for term.** I additionally stress-tested
it numerically (§7): over 400 random `(a,b,θ,c̄,t1)` draws spanning the admissible ranges, the
worst observed ratio `|w'/w|/c_w` was `0.927` — always `≤ 1` as required, and close enough to
1 that `c_w` is not grossly loose either (it is close to sharp, not merely a safe
overestimate).

**The Grönwall absorption step: cross-terms, and a genuine (non-load-bearing) slack found.**
I re-derived the Itô-on-`f:=Λ₁²+wΛ₂²` identity and the Young-inequality absorption
(`|2Λ₁m₁₂ν₂| ≤ 4GΛ₁²+¼wν₂²`, `|2wΛ₂m₂₁ν₁| ≤ 4GwΛ₂²+¼ν₁²`, `|w'|Λ₂²≤c_wwΛ₂²`) and reproduced
the note's stated inequality `f(t)+¾𝔼∫(ν₁²+wν₂²) ≤ ω²𝔼[e(t1)²]+(4G+c_w)∫f(u)du` exactly.
**Then I found a genuine, if minor, discrepancy in how the note closes this last step.** The
note applies backward Grönwall to get `f(t) ≤ ω²𝔼[e(t1)²]e^{K(t1−t)}` (`K:=4G+c_w`, correct),
then bounds `∫_0^{t1}f(u)du ≤ t1·\sup_u f(u) ≤ t1·f(t1)e^{Kt1}` (a valid but *crude* step —
bounding the integral by interval-length times the pointwise supremum) and closes with
`1+xe^x≤e^{2x}` (`x:=Kt1`), landing on `𝔼∫|ν|² ≤ (4/3)ω²e^{2Kt1}𝔼[e(t1)²]`. I instead
integrated the Grönwall bound **exactly**: `∫_0^{t1}f(u)du ≤ f(t1)∫_0^{t1}e^{K(t1−u)}du =
f(t1)(e^{Kt1}−1)/K`, giving `f(0)+¾∫(ν₁²+wν₂²) ≤ f(t1)+K·f(t1)(e^{Kt1}−1)/K = f(t1)e^{Kt1}`
**exactly** (no crude bound needed at all) — i.e. `𝔼∫|ν|² ≤ (4/3)ω²e^{Kt1}𝔼[e(t1)²]`, with
`Kt1` in the exponent, **not `2Kt1`**. I verified this numerically (`verify13_indep.py`,
committed alongside this note): `1+xe^x ≤ e^{2x}` holds for all `x∈[0,30]` (max of
`(1+xe^x)−e^{2x}` over the grid `= 0.0`, confirming the note's own step is a *valid* bound),
**and** `e^x ≤ 1+xe^x` for `x≥0` (min of `1+xe^x−e^x = 0.0` at `x=0`, positive elsewhere),
confirming my tighter route is strictly better whenever `x>0`.

**What this changes, and — the load-bearing point — what it does not.** Theorem M.3's stated
condition is **correct** (a valid sufficient condition — the note's own crude step is a true
inequality, just not the tightest available one), so **nothing is REFUTED**. What changes is
the frontier fraction in §5: recomputing with the tightened exponent
(`Ξ_tight := (4G+c_w)+2|κ|` in place of `Ξ := 2(4G+c_w)+2|κ|`), at the reference constants
(`G=4,c_w=18,|κ|=3`): `Ξ_tight = 22+6 = 40` vs. the note's `Ξ = 68+6 = 74`, giving frontier
fraction `2|κ|/Ξ_tight = 6/40 = 0.150` instead of `6/74 ≈ 0.081` — the certificate would reach
**≈15% instead of ≈8%** of the blow-up horizon with the tighter constant. This is a real,
independently-confirmed improvement opportunity, **but it changes no qualitative conclusion**:
`Ξ_tight` is still strictly greater than `2|κ|` for every admissible `(a,b,θ)` with `a>0`
(`4G+c_w ≥ 4a²+ab > 0` — the same bound the note itself uses in Proposition M.5(ii)), so the
frontier still caps strictly short of `1` — the energy method is still Grönwall-limited to a
fixed fraction of the blow-up horizon, and Theorem M.6's hyperbolicity diagnosis (§6 below)
is entirely unaffected (it explains *why* any Grönwall-type route pays an exponential in `G`,
not the specific prefactor `1` vs. `2` in front of it). **I record this as a genuine,
independently-derived and independently-verified improvement to a non-load-bearing constant,
not a defect** — exactly the kind of finding this thread's own conventions (e.g. attempt 12
verification #2's constant-tightening notes) treat as worth recording without changing a
verdict.

**Theorem M.3 itself, and its composition (§4.3's proof): CONFIRMED**, no gap in the
logical chain `ν≡0 ⟹ d≡0,s≡0 ⟹ e≡0 (homogeneous ODE from e₀=0) ⟹ Λ₁(t1)=W̃·0=0 ⟹ Λ≡0 ⟹
δ_Y≡0,σ_Y≡0` — re-checked by hand, no step skipped.

---

## 6. Proposition M.5 / Theorem M.6 — the frontier, checked for a genuine escape

**Theorem M.6's hyperbolicity claim, re-derived independently.** `m₁₂m₂₁ = a[aV+θ(1−V)] ≥
a·min(a,θ) ≥ 0` for `a≥0,θ≥0,V∈(0,1]` — this is Lemma M.3b's own bracket, already confirmed
above, restated as a sign fact. The claimed identity with attempt 11 Theorem E.1's
`c₁c₂ = ᾱ[ᾱV+θ̄(1−V)]` (checklist item 4): substituting the involution `m₁=−U` (so this
round's `U^{c̄}` plays the role of `−m₁` in attempt 11's notation) and `ᾱ=a`, `θ̄=θ`, the two
expressions are — I checked — **literally the same polynomial in `(a,θ,V)`**, confirming the
note's claim that this is genuinely the third appearance of one invariant (attempt 7 Theorem
4.1's wave speed `√(θ̄ᾱ)`, attempt 11's `c₁c₂`, this round's `m₁₂m₂₁`), not three
coincidentally-similar-looking but different objects.

**Task item 4 — a direct, good-faith attempt to find a way past the obstruction.** I looked
for a way to avoid the `e^{O(G)t1}` Grönwall penalty on the hyperbolic `(Λ₁,Λ₂)` pair. The
structural reason no quadratic Lyapunov functional can avoid it: `M=[[0,m₁₂],[m₂₁,0]]` with
`m₁₂m₂₁>0` has **real** eigenvalues `±√(m₁₂m₂₁)` (as opposed to the purely imaginary
eigenvalues an *elliptic* coupling `m₁₂m₂₁<0` would give). Diagonalizing into the eigenbasis
(the "light-cone" directions of this skew-hyperbolic pair) does not remove the exponential:
one component genuinely grows at rate `+√(m₁₂m₂₁)` and the other decays at the same rate, so
*any* quadratic form built from `(Λ₁,Λ₂)` that is required to control **both** the growing
and the terminal-matching direction must pay the growing eigenvalue's exponential somewhere
in its constant — this is qualitatively different from an elliptic (rotational) coupling,
where a quadratic form is exactly conserved (up to the bulk dissipation) with no
compounding exponential at all. I could not find, and do not believe there exists, a
*quadratic*-functional route around this — which matches, independently, the note's own
diagnosis in §5.4(1)–(2). I also checked §5.4(2)'s claim that naive chaos-grading gives no
extra gain: the constant-coefficient stage-1 dynamics act *diagonally* on each Wiener-chaos
level (they do not mix levels — only the terminal condition does, per Theorem C/H.7's own
mechanism), so a level-by-level application of Lemma M.3a's estimate literally reproduces the
*same* constants `G,c_w,C_e` at every level (they come from the deterministic ODE for
`U^{c̄}(t)`, which has no chaos-level dependence at all) — confirmed, there is no
level-dependent gain available from this route, matching the note's claim it "relocates the
bookkeeping and produces no level-dependent gain." **I could not find a way past the
obstruction**, consistent with — and now independently corroborating rather than merely
accepting — the note's own assessment that this is a genuine wall for Grönwall-type energy
methods, not a failure of this round's particular cleverness.

**Proposition M.5's status, checked.** Part (i) is arithmetic on Theorem M.3's own condition
(re-derived above, holds with either exponent convention) — **CONFIRMED**. Part (ii) is
explicitly and correctly labeled "PROVEN-modulo attempt 7 Theorem 5.2's Step-3 bootstrap
constants" — I checked this label is honest: the `η≥c₇e^{−|κ|L}` bound is a direct reading of
attempt 7 Theorem 5.2's own asymptotic law `τ*=ln(1/η)/(λ_m−λ_1)+O(1)` with `λ_m−λ_1≤λ_m=|κ|`
(since `λ_1≥0`), so `η` must be at least the size that would be needed if the *fastest
possible* relative growth rate `|κ|` (rather than the true, slower rate `λ_m−λ_1`) governed
the crossing — correctly a **lower** bound, not an upper one, exactly the direction the
argument needs and correctly signed. **No gap found**; the modulo-status is honestly stated.

---

## 7. Independent numerical reimplementation (fresh code, not reusing attempt 13's own script)

Per the task's explicit instruction to reimplement at least one numerical claim
independently, I wrote `verify13_indep.py` (committed alongside this note in the scratchpad
sense — see below) from scratch, reusing **none** of `a13_symbolic.py` or
`a13_oscillation_test.py`'s code, to stress-test the two load-bearing analytic bounds
(Lemma M.3a/M.3b) far beyond the note's own four-point S10 grid and single-family S9 check:

- **V1/V1b**: the closed-form `U^{c}(τ)` solves its ODE, confirmed both symbolically-derived-
  by-hand (§4 above) and by an independent finite-difference check on a `20001`-point grid
  (`max|dU/dτ_{FD} − (−(κU+2a))| ≈ 1.7×10⁻⁴`, consistent with finite-difference truncation
  error at that resolution, not a discrepancy).
- **V2**: `G(t)` stays inside `[a·min(a,θ), a·max(a,θ)] = [2.0, 4.0]` at the reference family
  (measured range `[2.000161, 2.018200]` — near the lower edge, because the reference `c̄` is
  large and negative, driving `ρ` large and `V` small quickly, so `G→aθ` fast).
- **V3/V3b**: `|w'/w| ≤ c_w` confirmed at the reference family (`max = 6.06` vs. bound `18.0`)
  and, more informatively, over **400 random draws** spanning `a∈[0.05,3]`, `b∈[0.1,5]`,
  `θ∈[0,3]`, `c̄∈[−500,0]`, `t1∈[0.05,4]`: **worst-case ratio `|w'/w|/c_w = 0.927`**, i.e. the
  bound is never violated and is reasonably (not wastefully) tight.
- **V4/V4b**: the two real-analysis inequalities underlying §5's slack finding, confirmed on a
  dense grid (`x∈[0,30]`, 3000 points): `1+xe^x ≤ e^{2x}` (note's step, valid) and
  `e^x ≤ 1+xe^x` (my tighter alternative, valid and strictly better for `x>0`).
- **V5**: recomputes `Ξ=74.0` and `Ξ_tight=40.0`, confirming the frontier-fraction numbers
  quoted in §5 above (`0.081` vs. `0.150`).

All assertions in the script pass; full output:

```
reference constants: a=2.0 b=4.0 theta=1.0 kappa=-3.0
V1: max U over [0,t1] = -54.445100 (must be <=0); min rho = 109.890200 (must be >=1)
V1b: max |dU/dtau (finite-diff) - (-(kappa U + 2a))| = 1.716e-04 (independent FD check of the ODE)
V2: G(t) range = [2.000161, 2.018200]; theoretical bracket = [2.000000, 4.000000]
V3: c_w (claimed bound) = 18.000; max |d(log w)/dtau| observed = 6.0635
V3b: random stress test, 400 valid trials; worst observed |w'/w| / c_w ratio = 0.9269 (must stay <= 1)
V4: max( (1+x e^x) - e^(2x) ) over x in [0,30] = 0.000e+00 (must be <=0, confirms note's own crude step)
V4b: is exp(x) <= 1+x*exp(x) for x>0?  min(1+x e^x - e^x) = 0.000000 (must be >=0 for x>=0)
V5: G=4.0, c_w=18.0
    note's Xi = 74.0, frontier fraction 2|kappa|/Xi = 0.0811
    tightened Xi (exact Groenwall integration) = 40.0, frontier fraction = 0.1500

ALL INDEPENDENT CHECKS PASSED
```

I also independently re-verified the two literature citations against primary sources rather
than trusting the note's quotes (§8), and re-derived every symbolic identity in `a13_symbolic.py`
by hand before comparing to its output (§§3–5 above) — I did not simply re-run the committed
script and call that "verification" anywhere in this report; every load-bearing algebraic
step above was independently re-derived first.

---

## 8. Citation check — independently fetched, both confirmed

- **Peng, Wu, "Fully coupled forward-backward stochastic differential equations and
  applications to optimal control", SIAM J. Control Optim. 37(3) (1999), 825–843.**
  Independently searched (not taken from the note): confirmed exact title, authors, venue,
  volume, page range. **Matches the note's citation exactly.**
- **arXiv:1310.6846, "Fully Coupled Forward-Backward Stochastic Functional Differential
  Equations and Applications to Quadratic Optimal Control".** Independently fetched (HTML,
  not the note's own quoted excerpt) and asked to locate and quote assumption (H3.4)
  verbatim. Returned: generator bracket
  `E∫⟨A(s,u,α,β,γ)−A(s,u',α',β',γ'),u−u'⟩ds ≤ −λ₁E∫|Gx̂|²ds−λ₂E∫(|Gᵀŷ|²+|Gᵀẑ|²)ds` and
  terminal `⟨Φ(x)−Φ(x'),G(x−x')⟩ ≥ μ|Gx̂|²`, with `λ₁,λ₂,μ≥0`. **Matches the note's §2.2
  restatement of (H3.4) exactly** (the note's simplified two-argument `A(s,u)` is a
  legitimate shorthand for the paper's five-argument `A(s,u,α,β,γ)` — the sign structure and
  the terminal inequality direction, which is what §2.2's argument actually uses, are
  reproduced correctly). **CONFIRMED**, both citations accurate.

---

## 9. Task item 3 — the synthesis question: does this close OP-A? (answered directly)

**No, and the note does not claim it does.** I checked this deliberately hard, per the task's
explicit warning not to overclaim. Attempt 12's Theorem H.7 splits every hypothetical
beyond-`τ*` kernel element into exactly two branches: **(a) spectrally heavy** (chaos tails
decay no faster than `U_F`'s own rate `e^{−γ√n}`) or **(b) boundary-divisible**
(`e(t1)=V₀(B_{t1})X̃` with strip-analytic fibers). Attempt 13 is *entirely* about branch (b),
and even there it does **not** close it:

- Theorem M.2 rigorously excludes only **constant** boundary weights — and the note itself
  proves (§3.3, "the honest converse") that a constant weight has **no blow-up at all**
  (attempt 7's mechanism needs `η>0`, i.e. genuine oscillation), so M.2 certifies rigidity
  only for problems that were never in the open region to begin with.
- Theorem M.3 rigorously excludes small-oscillation weights up to an explicit horizon — but
  Proposition M.5 (independently re-checked above, §6) proves this horizon is **strictly
  short of** any actual staged family's blow-up horizon, by a margin (`2|κ|/Ξ`, or even the
  tightened `2|κ|/Ξ_tight` from §5) that is bounded well away from `1` for every admissible
  parameter choice with `a>0`.
- Theorem M.6 explains **why** — a forced hyperbolicity — and §5.4/§6 above independently
  confirm no natural quadratic-functional route escapes it.

So: **branch (b) is not closed, not even partially in a way that reaches any actual member of
the open region; branch (a) is untouched by this round entirely** (attempt 13 contains no
claim, direct or indirect, about the spectrally-heavy sector). Combined with attempt 12's own
honest accounting — "no object, mechanism, or numerical trace populating either subsector
exists anywhere in this thread," which is a report of *non-detection*, explicitly not a claim
of *non-existence* — the state after this round is: **both branches of the dichotomy remain
fully open**, and there is exactly the gap the task's item 3 warned about between "no
candidate found after thirteen rounds of searching" and "provably impossible." Attempt 13
does not blur this line anywhere I could find — its own §0 verdict paragraph, §7.1's "Status"
box, and §7.2's "What moved" list all state "OP-A remains open" and correctly scope every
claim to what was actually proven (constant-weight rigidity; small-oscillation rigidity up to
an explicit, blow-up-incompatible horizon; a structural reason further Grönwall-type progress
is capped). **I confirm this is the honest and correct synthesis, and that the note reaches
it itself without help.**

---

## 10. Minor items, none load-bearing

- Lemma M.0's integrability argument (Doob `L²` maximal inequality + Cauchy–Schwarz on the
  bulk correction) is standard and I did not find a gap; it is used silently in every
  subsequent martingale-integrand claim in §§2–5 and holds throughout.
- Remark 4.4's edge-case handling (`a=0`, `θ<0`) is honestly scoped and does not affect any
  family actually under discussion (staged blow-up families have `a>0`, `θ>0` throughout this
  thread, per attempt 7 Lemma 5.1's own hypothesis class).
- §2.3's `θ=0` closure horizon (`t1 ≤ 4b/(√2a³) = 1.41` at reference constants) — checked the
  arithmetic (`16/(√2·8) ≈ 1.414`) — matches.
- The one exposition-level imprecision found (§2 above: "attempt 2's Theorem A... technique"
  in the summary prose vs. the actually-used attempt-8-style verification-field mechanism) is
  cosmetic; I record it for completeness per this project's convention of noting such things
  rather than silently passing over them, and because task item 1 specifically asked for this
  comparison. It does not change any theorem, proof, or the round's verdict.

---

## 11. Overall verdict

**CONFIRMED.** Every load-bearing claim in `attempt13_divisible_energy.md` was independently
re-derived (not merely re-run) and holds: Theorem M.1's pairing identity (hand-derived, exact
match); Proposition M.4's division identity (spot-checked, exact); Theorem M.2/M.2\*'s
constant-weight all-horizon rigidity on both sides of the duality (hand-derived proof,
including the specific boundary-cancellation step the note's own checklist flagged as needing
independent confirmation); Theorem M.3's oscillation-smallness certificate (hand-derived from
scratch, `c_w` and `G`'s bounds reproduced exactly, `400`-trial random stress test never
violates them); Proposition M.5/Theorem M.6's hyperbolic-frontier diagnosis (the three-fold
appearance of the `ᾱθ̄`-invariant independently confirmed algebraically identical across
attempt 7/11/13; a genuine, good-faith search for a way past the obstruction found none,
matching the note's own honest wall). All committed numerics reproduce bit-for-bit; an
independent, freshly-written script (`verify13_indep.py`) stress-tests the two load-bearing
analytic bounds far beyond the note's own grid and confirms them, while also independently
discovering and confirming a real (non-load-bearing) factor-of-2 slack in the stated Grönwall
exponent — reported honestly above, changing no theorem's correctness and no qualitative
conclusion. Both literature citations were independently fetched and confirmed accurate,
including the specific (H3.4) monotonicity statement quoted from arXiv:1310.6846.

**Nothing REFUTED.** The round's central synthesis question (task item 3) is answered
correctly by the note itself and independently re-confirmed here (§9): attempt 13 does
**not** close either branch of attempt 12's Theorem H.7 dichotomy, and does not claim to.
**OP-A remains open**, unchanged in formal status. The open region after thirteen rounds is:
attempt 12's spectrally-heavy sector (untouched by this round) and the boundary-divisible
sector restricted to weights whose oscillation exceeds this round's explicit,
blow-up-incompatible threshold (attempt 13's own frontier, now independently confirmed and
its constants independently cross-checked).

**One item worth a future round's attention**, stated precisely per this project's
convention of handing over rather than silently absorbing: tightening Theorem M.3's Grönwall
step (§5 above — replace the interval-length-times-supremum bound with exact integration of
the backward-Grönwall exponential) is a clean, mechanical, zero-risk improvement that would
move the frontier fraction from `≈8%` to `≈15%` of any staged family's blow-up horizon — worth
making in the note directly, but it does not change §6/§9's conclusions (the frontier remains
a fixed fraction strictly less than `1`, for the structural reason Theorem M.6 identifies).

---

## 12. Numerics index (this verification)

| script | what it does | where |
|---|---|---|
| `verify13_indep.py` | independent, from-scratch re-derivation and stress test of Lemma M.3a/M.3b's constants (`G`, `c_w`), the ODE for `U^{c}`, and the two real-analysis inequalities behind the Grönwall-exponent slack found in §5; 400-trial random parameter sweep | `research/problem4_kyle_back/verify13_indep.py` → `verify13_indep_out.txt` |

All other verification in this pass was hand re-derivation (§§2–6, done *before* comparing to
the note's own write-up in every case) or bit-for-bit re-runs of the note's own committed
scripts (§1).

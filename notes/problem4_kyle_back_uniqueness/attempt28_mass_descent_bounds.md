# Problem 4, Attempt 28 — the a-profile/mass channel executed: exact mass–excess decomposition, new τ-free descent bounds a ≤ min D − κ∫D² with a τ-free parabolicity floor min D ≥ κ‖D‖₂², the touch gradient identified as the other component's excess (δ\* = χe₂), a genuine SP lower bound in the outer region — and the honest closure of the channel's strong hope: explicit full-profile witnesses prove that no static argument, even with the complete mass structure, can empty the outer failure set

**Date:** 2026-08-21. **Status:** attempt (pre-verification). Labels PROVEN / PROVEN-modulo
(cited-standard or explicitly flagged hypothesis) / NUMERICAL / CONJECTURE / OPEN, as in
attempts 1–27. Code (all new this round, in `research/problem4_kyle_back/`):
`a28_mass_identities.py` (M1–M4: the SP linear identities, the τ = 0/κ = ½ saturation
of the descent bounds, the touch-gradient identities, the G₁ re-transcription guards —
all residuals exact symbolic zeros → `a28_mass_identities_out.txt`);
`a28_witness.py` (Theorem M.5's four static profile witnesses at κ = 0, 1/8, 1/4,
49/100, constructed and verified in exact rational arithmetic, every inequality by an
exact Bernstein-certificate positivity check with subdivision → `a28_witness_out.txt`); `a28_mass_numerics.py` (the mass/descent
diagnostics measured along the real branches, three models, two resolutions →
`a28_mass_ref.txt`, `a28_mass_quad.txt`, `a28_mass_asym.txt`).

**Task, as set for this round.** Attempts 26 (§7.2) and 27 (§9.4) — both twice
CONFIRMED — independently flagged, as the alternate channel that might close the
touch program without Conjecture (RATIO), an **a-profile/mass-conservation argument**:
use the invariant mass identity ∫₀¹ζ₁ dx = −2 (Lemma Q.2(v); mirror for ζ₂) to sign
SP = x(2−3x)a + (1−x)(3x−1)b directly in the outer region (x outside [1/3, 2/3] —
the slice/band being handled by T.4/J.3), where the SP-degenerate channel of 𝔅(κ) is
by construction invisible to every ratio bound. This round executes that argument in
full: what mass conservation proves, what it measurably delivers, and — decisively —
what it can never deliver at the static level.

---

## 0. Summary of results

**Verdict in one paragraph.** The mass channel is executed to the end, and its honest
outcome is again a sharp split — this time with the negative half *proven at a
strictly stronger level than attempt 26's T.3*. On the positive side, the mass
identity (which is exactly Lemma B.1's pinned traces read through the fundamental
theorem of calculus — §1.2 makes this deflation precise) interacts with the barrier
(SGN₂⁺_κ) to produce genuinely new, **τ-free** pointwise invariants: the exact
decomposition a = κ∫ₓ¹D² + E₁, b = κ∫₀ˣD² + E₂ into barrier mass and excess mass
(Lemma M.1, with the exact budget ∫e_i dx = 2 − κ‖D‖₂² and the pointwise identity
D(x) = κ‖D‖₂² + E₁(x) + E₂(x)); the **descent bounds** (Theorem M.2)

> **a(τ,x) ≤ min_{[0,x]} D − κ∫₀ˣD² and b(τ,x) ≤ min_{[x,1]} D − κ∫ₓ¹D²**,

with complementary lower bounds, exactly saturated by the initial data at κ = ½ —
the first quantitative profile bounds on the operating points in the thread, and
precisely the "a(τ,x) ≤ interpolation" statement attempt 26 §7.2 asked for, in its
correct sharp form: **the running minimum of D, not the traces, is the true
interpolant**; the corollary **min_x D ≥ κ‖D‖₂²** — the thread's first τ-uniform
parabolicity floor (Corollary Q.7's floor decays like e^{−8β²τ}; this one has no τ
in it at all, at the price of the right side being a solution functional); the exact
**touch-gradient identity** δ\* = χ(x\*)·e₂(τ\*,x\*) at any first (SGN₂⁺_κ)-touch of
component 1 (Theorem M.3) — the D-gradient the whole corner program revolves around
IS the other component's pointwise excess, so the corner is an
excess-concentration statement and every ratio bound is secretly an excess bound;
a genuine SP lower bound in the outer region (Theorem M.4): SP = (1−x)(3x−1)D +
χ′a exactly, hence **SP ≥ (1−x)(3x−1)D − (2x−1)·min{2(1−x), min_{[0,x]}D −
κ∫₀ˣD²} on [½, 1)** — a τ-free, (a,b)-free necessary-condition machine that adds
two nonlocal profile functionals (m₀(x) = min_{[0,x]}D and A₂(x) = ∫₀ˣD²) to the
touch dossier; and — found by this round's own pre-commit stress-test — the
**(SGN)-envelope** (Lemma M.4⁰): attempt 22's proven w₁ ≤ 0 ≤ w₂ has said
**a ≤ 2(1−x), b ≤ 2x** since round 22 without anyone exploiting it, and it
yields the τ-free, κ-free, *unconditional* bound SP ≥ (1−x)[(3x−1)D − 2(2x−1)]
on [½,1) — strictly positive wherever D > 2(2x−1)/(3x−1), which proves the
collar's measured SP-positivity quantitatively (SP ≥ 2(1−x)(D−1) + O((1−x)²)
near the line). On the negative side — the round's decisive result — **Theorem
M.5**: for each κ ∈ {0, 1/8, 1/4, 49/100} there is an explicit
piecewise-polynomial C¹ **full-profile** witness (rational data,
machine-verified in exact rational arithmetic) satisfying **every** static invariant
proven in attempts 1–27 *plus* every new bound of this round — level-0 and
level-1 traces (B.1, Z.1), the barrier e_i ≥ 0 with an order-4 touch zero (C³),
the (SGN)-envelopes strictly, Theorem Q.3's cap and Corollary Q.7's floor at an
explicit admissible time (τ_w = ln4/4 for Q(1,3)), Theorem J.2's ratio bound,
G.6's gradient cap, the mass identities, the descent bounds, the mass floor —
and realizing a component-1 touch configuration at x\* = 3/4 with **G₁ < 0**
(κ > 0; Ω₁ < 0 for the κ = 0 variant), the a-profile hugging the
(SGN)-envelope on the right tail, which the envelope's rate-2 decay *forces* on
any near-extremal outer failure profile. Consequently the a-profile/mass
channel **cannot close the outer region statically**: attempt 26 §7.2's hope,
in its strong form ("sign SP in the outer region from the mass constraint"), is
closed negatively — SP genuinely takes values below the ν-threshold on
mass-admissible profiles — and any future closure of the outer channel must be
dynamical. Numerics (three models, two resolutions): the invariant
mass is reproduced to **−2.0000** at every output (solver-fidelity guard); the mass
floor κ_eff‖D‖₂² captures 81% of the true min D at τ = 1 on the reference branch
(1.124 vs 1.382) and degrades to 45% by τ = 8 — strong early, weak late, honestly
reported; the measured near-touch a\* runs 30–75% below the *binding* static cap — which
is, at every computed near-touch point on every model, the (SGN)-envelope
rather than the mass bound — with the gap widening along every flow; and the
combined (envelope ∧ descent) Theorem M.4 bound at the near-touch point is
strong enough that on the exact model it **covers the ν-threshold on a
midrange window** (quad: LB = +0.171/+0.120 vs thr = 0.163/0.119 at
τ = 1/1.5 — the static machinery genuinely excludes SP-degenerate touches at
Q(1,3)'s measured near-touch configurations there) and **loses coverage at
late τ** (LB < thr from τ = 2 on quad; LB < 0 from τ ≈ 5 on ref) — while the
measured SP\* itself stays above threshold from τ ≈ 2 on: the late-τ
exclusion at reachable configs remains a *dynamical* fact the static bounds do
not reproduce, and that dynamical margin is exactly what a successor round
must capture. **(SGN₂), (MON_Σ), (CAP), Gap G2, and OP-A all remain open, in both
directions; nothing in attempts 1–27 is refuted; Conjecture (RATIO) remains the
primary path for the slice/steep corner, and the outer channel now needs a
dynamical a-profile bound — the two residual sub-problems are stated exactly in
§7.**

Item by item:

1. **(§1.2 — the mass identity deflated; PROVEN.)** ∫₀¹ζ_i dx = −2 is exactly
   B.1's trace pinning plus the fundamental theorem of calculus (Z.1's continuity);
   its entire content beyond rounds 22–24 is the *interaction with the barrier*,
   which is what M.1–M.4 extract. Confirmed against Lemma Q.2(v)'s primary text.
2. **(Lemma M.1 — mass–excess decomposition; PROVEN.)** The excess fields
   e_i := −ζ_i − κD² ≥ 0, the representation a = κA₁ + E₁, b = κA₂ + E₂, the budget
   ∫e_i = 2 − κ‖D‖₂² (equal for both components), the pointwise identity
   D(x) = κ‖D‖₂² + E₁(x) + E₂(x), and D′ = e₂ − e₁ (the barrier parts cancel).
3. **(Theorem M.2 — descent bounds and the τ-free floor; PROVEN.)** The four
   bounds, their exact κ = ½ saturation at τ = 0 (machine check M2), the floor
   min D ≥ κ‖D‖₂², and availability free at any first (SGN₂⁺_κ)-touch.
4. **(Theorem M.3 — the touch gradient is the other component's excess; PROVEN,
   machine check M3.)** δ\* = χe₂(x\*) (component 1; mirror −χe₁), so
   g\* = χe₂(x\*)/D\* and the corner's requirement g ≥ g₋(D) ≈ ½ is the pointwise
   excess requirement e₂(x\*) ≥ g₋D\*/χ\* — which the integral budget alone cannot
   cap (the level-3 wall, §4.2).
5. **(Lemma M.4⁰ — the (SGN)-envelope, exploited at last; PROVEN.)** a ≤ 2(1−x),
   b ≤ 2x (S.1 + the definitional decomposition), unconditional under (REG°);
   the induced κ-free SP bound; the quantitative collar positivity, with the
   exact collar leading-order coefficient of G₁ = 8(1−2κ)(1−4κ) + 4(2−α)
   (machine check M5: positive for every envelope-admissible α iff κ < ¼);
   found by the self-audit that killed the first-draft witnesses (§10.3).
6. **(Theorem M.4 — SP in the outer region; PROVEN, machine checks M1/M4.)** The
   exact linear identities SP = (1−x)(3x−1)D + χ′a = x(2−3x)D − χ′b; the
   combined (envelope ∧ descent) outer lower bound and its mirror; the refined
   dossier (two nonlocal functionals) and the SP-degeneracy criterion that any
   outer failure must now satisfy.
7. **(Theorem M.5 — static profile witnesses; PROVEN, machine-verified exact.)**
   Four explicit witnesses (κ = 0, 1/8, 1/4, 49/100) at x\* = 3/4 with per-κ
   plateaus (D\* = 11/12, 11/12, 49/60, 43/60), envelope-hugging tails,
   satisfying the full static invariant list of attempts 1–28 with G₁ < 0
   (≈ −0.082/−0.022/−0.010) resp. Ω₁ ≈ −0.0058 < 0 at κ = 0. The static sign
   program for the outer region is closed, negatively, at the profile level —
   T.3's pointwise unsignability persists against the complete mass structure.
8. **(Numerics; NUMERICAL.)** Mass −2.0000 exact on every branch/output; floor
   tightness 81% → 45% (ref); the (SGN)-envelope is the binding static cap at
   every measured near-touch point, with a\* running 30–75% below it and
   pulling away; SP − LB ≥ 0 everywhere (theorem check, nearly tight at the
   collar); combined LB covers the ν-threshold at quad's near-touch configs on
   τ ∈ [1, 1.5] and loses coverage late — the late-τ exclusion at reachable
   configs remains dynamical; witness configurations far outside the computed
   dynamics' visited set.

**Nothing in attempts 1–27 or their verifications is refuted.** Both flagged
formulations of the alternate channel are now answered: the weak form ("extract
profile constraints from mass") yields M.1–M.4 and is genuinely useful; the strong
form ("sign SP outright in the outer region") is impossible statically (M.5).
**OP-A remains open in both directions.**

---

## 1. Target and standing frame

### 1.1 Standing objects (read from attempts 22–27, used as proven)

All notation as in attempt 27 §1.1: N = 2, Q(c,R) with R > 2, β = 1/c, chart
y = logit(x), χ = x(1−x), χ′ = 1 − 2x, state a := Ẑ¹, b := −Ẑ², D = a + b ∈ (0,2],
Z̄ = xa − (1−x)b, q = βD; η_i = ∂_yẐ_i = χζ_i, δ = η₁ − η₂ = ∂_yD, s = η₁ + η₂;
SP = x(2−3x)a + (1−x)(3x−1)b, C = 2(1−x)D − a, C̃ = 2xD − b, C + C̃ = D. Used as
proven (all twice-CONFIRMED): Lemma B.1 (traces a: 2→0, b: 0→2, D = 2 on the
lines), Lemma Z.1 (ζ_i continuous up to the boundary; traces ζ₁(τ,0) = −2e^{q₀²τ},
ζ₁(τ,1) = −2, mirrors), Lemma G.1 (D ∈ (0,2], |Z̄| ≤ 2), Theorem Q.1 (the state
system and (D,Σ)-form), Lemma Q.2 (the (η)-equations, F, and clause (v): the mass
identity), Theorem Q.3 ((SGN₂) ⟹ (CAP), cap c(τ) = ⅝e^{8β²τ}), Corollary Q.7
(min D ≥ D_Q7(τ) = [½ + (5/64)(e^{8β²τ}−1)]^{−1}), attempt 26's Lemma N.1 and
Theorems T.2/T.3/T.5/T.6 (the touch dossier, 𝔅(κ), G₁), and attempt 27's Lemma
J.1, Theorems J.2/J.3, Corollary J.4 (the ratio-jet system, |∂_y log D| ≤ Γ_w(τ),
the corner geometry with g_crit ≈ 0.48–0.50, the ν-item). Standing regularity
(REG⁴); the (SGN)/(SGN₂)/(SGN₂⁺_κ)/G2-M naming discipline of a26 §1.2 inherited
unchanged. Throughout, κ ∈ [0, ½); **(SGN₂⁺_0) means (SGN₂)**.

### 1.2 The mass identity, confirmed and deflated (PROVEN)

Lemma Q.2(v)'s exact statement (checked against the attempt 25 primary text, not a
paraphrase): **∫₀¹ ζ_i(τ,x) dx = Ẑ_i(τ,1) − Ẑ_i(τ,0) = −2 for all τ, i = 1, 2**
(component 1: 0 − 2; component 2: −2 − 0). Its proof is the fundamental theorem of
calculus in x (legitimate: ζ_i extends continuously to the closed rectangle, Lemma
Z.1) plus Lemma B.1's pinned corner values. Two consequences for how this round
must be read:

(a) **The identity is not extra information.** Any profile satisfying B.1's traces
with integrable ζ satisfies it automatically; "mass conservation" here is trace
pinning, full stop. The channel's real content is therefore not the identity
itself but its interaction with the *barrier*: under (SGN₂⁺_κ) the fixed L¹ charge
2 = ∫(−ζ_i) splits into a compulsory part κ∫D² and a nonnegative excess, and it is
the compulsory part — pinned to the solution's own D-profile — that produces
pointwise information. That is Lemma M.1.

(b) **The representation direction matters.** a(τ,x) = ∫ₓ¹(−ζ₁)dx′ (integrating
from the pinned right trace a(τ,1) = 0) and b(τ,x) = ∫₀ˣ(−ζ₂)dx′ (from
b(τ,0) = 0): each operating point is the *tail mass of its own slope field*, on
the side where its trace vanishes. All four bounds of Theorem M.2 come from
choosing the integration side.

### 1.3 What "executing the channel" must decide

Attempt 26 §7.2's hope, verbatim: a bound "a(τ,x) ≤ (interpolation of the traces)"
signing SP in the observed outer region; attempt 27 §9.4's sharpened reading: the
ν-margin grows along the flow, so a profile argument "might close the whole small-D
region without ever proving (RATIO)". The round must therefore answer three
questions. (Q1) What pointwise profile bounds does mass + monotonicity + barrier
actually prove? (§§2–3.) (Q2) Do they sign SP (above the ν-threshold) in the outer
region — at reachable configurations, and at all admissible ones? (§5, §8.) (Q3)
If not at all admissible ones, is that a provable impossibility rather than a
failure of technique? (§6 — yes, by explicit witness.)

---

## 2. Lemma M.1 — the mass–excess decomposition (PROVEN)

**Lemma M.1.** Let a Q(c,R) branch satisfy (REG°) on [0,T] and suppose (SGN₂⁺_κ)
holds at time τ ∈ [0,T] (η_i ≤ −κχD², equivalently ζ_i ≤ −κD², for some fixed
κ ∈ [0, ½)). Define the **excess fields** and their tail masses

> **e_i(τ,x) := −ζ_i(τ,x) − κD(τ,x)² ≥ 0**,
> A₁(x) := ∫ₓ¹D² dx′, A₂(x) := ∫₀ˣD² dx′, E₁(x) := ∫ₓ¹e₁ dx′, E₂(x) := ∫₀ˣe₂ dx′.

Then, at that τ, for every x ∈ [0,1]:

(i) **(representation)** a = κA₁ + E₁ and b = κA₂ + E₂; in particular
a(x) ≥ κ∫ₓ¹D² and b(x) ≥ κ∫₀ˣD²;

(ii) **(budget)** ∫₀¹e₁ dx = ∫₀¹e₂ dx = 2 − κ‖D‖₂², where ‖D‖₂² := ∫₀¹D² dx
(so κ‖D‖₂² ≤ 2, with equality exactly at the τ = 0, κ = ½ configuration);

(iii) **(pointwise identity)** D(x) = κ‖D‖₂² + E₁(x) + E₂(x);

(iv) **(slope difference)** ∂ₓD = e₂ − e₁ (the κD²-parts cancel), hence
δ = ∂_yD = χ·(e₂ − e₁) and |δ| ≤ χ(e₁ + e₂).

*Proof.* (i): a(x) = a(1) + ∫ₓ¹(−ζ₁) = ∫ₓ¹(κD² + e₁) (Z.1's continuity for the
FTC, B.1's trace a(1) = 0); mirror for b from b(0) = 0. (ii): evaluate (i) at
x = 0 (resp. x = 1) and use a(0) = 2, b(1) = 2: 2 = κ‖D‖₂² + ∫₀¹e₁, same for e₂.
(iii): add the two representations: D = a + b = κ(A₁ + A₂) + E₁ + E₂ and
A₁(x) + A₂(x) = ‖D‖₂² for every x. (iv): ∂ₓa = ζ₁ = −κD² − e₁,
∂ₓb = −ζ₂ = κD² + e₂; add. ∎

**Remark M.1′ (availability at a touch).** If τ\*_κ is a first (SGN₂⁺_κ)-failure
time (a26 §6.2), (SGN₂⁺_κ) holds on the closed interval [0, τ\*_κ] by Z.1's
continuity, so Lemma M.1 and everything below hold **at the touch time**, with no
extra hypothesis — the same closedness mechanism as J.2(c). At τ = 0 with κ = ½,
e_i ≡ 0: the initial data are the zero-excess configuration, and every inequality
built on e_i ≥ 0 below is saturated there — the barrier κ = ½ is the exact
zero-excess calibration, which is the structural reason the κ → ½ barrier is sharp
for Q(1,3) (a26 §8 item 4: boundary-pinned κ_eff = ½).

---

## 3. Theorem M.2 — the descent bounds and the τ-free floor (PROVEN)

**Theorem M.2.** Under the hypotheses of Lemma M.1, with m₀(x) := min_{[0,x]} D
and m₁(x) := min_{[x,1]} D, at the time τ in question, for every x ∈ [0,1]:

> **(i) a(x) ≤ m₀(x) − κA₂(x)**  and  **(ii) b(x) ≤ m₁(x) − κA₁(x)**;
> **(iii) a(x) ≥ κA₁(x) + [D(x) − m₁(x)]** and **(iv) b(x) ≥ κA₂(x) + [D(x) − m₀(x)]**

((i)+(iv) and (ii)+(iii) are exactly complementary under a + b = D). Consequently:

(v) **(τ-free parabolicity floor)** min_x D(τ,·) ≥ κ‖D‖₂²(τ) — no constant in
this inequality depends on τ, β, or the branch;

(vi) **(sharpness)** at τ = 0 with κ = ½ all of (i)–(v) hold with equality
(machine check M2: a₀ = 2(1−x) = 2 − ½·4x exactly);

(vii) **(κ = 0 form)** under plain (SGN₂): a(x) ≤ m₀(x) and b(x) ≤ m₁(x) — each
operating point is bounded by the running minimum of the gap *from its pinned-trace
side*.

*Proof.* (i): for any x₀ ∈ [0,x]: a(x) = a(x₀) − ∫_{x₀}ˣ(κD² + e₁) ≤ a(x₀) −
κ∫_{x₀}ˣD² (e₁ ≥ 0), and a(x₀) = D(x₀) − b(x₀) ≤ D(x₀) − κA₂(x₀) (Lemma M.1(i));
adding the two integrals gives a(x) ≤ D(x₀) − κA₂(x); minimize over x₀. (ii)
mirror (integrate b from x to x₁ ∈ [x,1], bound b(x₁) ≤ D(x₁) − κA₁(x₁)). (iii),
(iv): subtract (ii), (i) from a + b = D. (v): immediate from Lemma M.1(iii),
D(x) = κ‖D‖₂² + E₁(x) + E₂(x) ≥ κ‖D‖₂² at every x — restated here because it is
the descent mechanism's global face (side consequence of (iv) with b ≤ D:
κA₂(x) ≤ m₀(x), mirror κA₁(x) ≤ m₁(x) — two weaker running-mass caps, recorded).
(vi): D₀ ≡ 2, m₀ = m₁ = 2, A₂ = 4x, A₁ = 4(1−x), κ = ½: right side of (i) is
2 − 2x = a₀(x) exactly. (vii): κ = 0 in (i)–(ii). ∎

**Remark M.2′ (what is genuinely new here).** (vii) is elementary — monotonicity
plus positivity of the partner (Lemma N.1) gives a(x) ≤ a(x₀) ≤ D(x₀) directly —
but it was never stated or used in rounds 1–27, and it is *not* implied by
N.1(iii)'s pointwise a ≤ D: at the reference branch's τ = 8 near-touch point,
a ≤ D(x\*) reads a ≤ 0.656 while (vii) reads a ≤ 0.573 (the dip is to the *left*
of the touch). The κ-strengthened (i) is strictly stronger again (0.480 at κ = ¼).
(v) is the thread's first τ-uniform floor: Corollary Q.7's floor is
[½ + (5/64)(e^{8β²τ}−1)]^{−1} → 0, while (v) never decays — its weakness is that
the right side is a solution functional, so it converts the D-floor conjecture
(a25 §8 item 5) into an **L²-mass persistence question**: if lim inf_τ ‖D‖₂² =: L
> 0 along a (SGN₂⁺_κ)-respecting branch, then min D ≥ κL for all such τ — a
conditional uniform parabolicity statement. Honest numerical reading (§8): the
measured ‖D‖₂² itself decays (2.50 → 0.54 on the reference by τ = 8, roughly
tracking min D), so (v) is strong early (81% of the true min at τ = 1) and weak
late (45% at τ = 8); nothing here proves L > 0, and the late-τ regime is exactly
where the floor question lives. No claim is made that (v) improves the exclusion
windows of J.4 — it does not (checked: κD_Q7² < D_Q7, so (v) with ‖D‖₂² ≥ D_Q7²
is weaker than Q.7 itself early; its value is that it survives all τ).

---

## 4. Theorem M.3 — the touch gradient is the other component's excess (PROVEN)

### 4.1 Statement

**Theorem M.3.** Let τ\*_κ be a first (SGN₂⁺_κ)-failure time of a Q(c,R)
(REG⁴)-branch with touching component i₀ at interior x\* (a26 T.6's dossier).
Then, exactly:

> **i₀ = 1: δ\* = χ(x\*)·e₂(τ\*_κ, x\*) ≥ 0; i₀ = 2: δ\* = −χ(x\*)·e₁(τ\*_κ, x\*) ≤ 0**,

and hence g\* := δ\*/D\* = χ\*e₂(x\*)/D\* (resp. −χ\*e₁(x\*)/D\*). In particular
every dossier item bounding g\* from below (J.3(ii)'s g ≥ ν; the slice corner's
g ≥ g₋(D) → ½) is *identically* a pointwise lower bound on the **other**
component's excess at the touch point:

> ν-item: e₂(x\*) ≥ ν·D\*/χ\*;  slice corner: e₂(½) ≥ 4·g₋(D\*)·D\* = 2D\*(1 + O(D\*)),

and every upper bound on g\* (J.2's Γ_w; Conjecture (RATIO)) is an excess cap.

*Proof.* At an i₀ = 1 touch, ζ₁(τ\*,x\*) = −κD\*² (v₁ = 0 with v₁ = χ(ζ₁+κD²)
= −χe₁, machine check M3: the identity δ = χ(ζ₁ − ζ₂) = χ(e₂ − e₁) of Lemma
M.1(iv) with e₁(x\*) = 0). Mirror for i₀ = 2. Signs from T.2(2). ∎

### 4.2 What this relocates — and the wall it makes explicit (assessment)

The corner program's central quantity ∂_y log D is now, at any touch, a *single
pointwise value of a signed field with a fixed integral budget*: ∫₀¹e₂ dx =
2 − κ‖D‖₂² ≤ 2. The strong hope would be: budget small ⟹ pointwise value small.
That implication is false without a gradient bound on e₂ — i.e. on ∂ₓζ₂, the
**level-3 wall** of Lemma J.0, reappearing in excess variables — and this is not a
removable artifact: e₂ can concentrate an O(1) spike of width O(ε) at x\* at
budget cost O(ε). So Theorem M.3 does not close the corner; what it contributes is
(a) the exact dictionary between the ratio program and the excess fields (used in
§6's witness design, where e₂(x\*) is a free dial), and (b) the precise statement
of what a *dynamical* excess estimate would need to control: sup e₂ at spatial
maxima of χe₂-type functionals — a Bernstein-type target one level below ξ = ∂_yη,
possibly accessible because e₂'s defining combination −ζ₂ − κD² is exactly the
quantity whose evolution the conjugate-barrier identity (T.5) already organizes.
Recorded as a successor lead, not claimed.

---

## 5. Theorem M.4 — SP in the outer region (PROVEN)

### 5.0 The (SGN)-envelope, exploited at last (PROVEN; found by this round's self-audit)

**Lemma M.4⁰.** For any admissible H, under (REG°) alone (no sign hypothesis on
ζ), on [0,T]×[0,1]:

> **a(τ,x) ≤ 2(1−x)** and **b(τ,x) ≤ 2x** — strict in the interior for τ > 0
> wherever w₁ < 0 resp. w₂ > 0 —

with equality at τ = 0 (the initial data ARE the envelopes).

*Proof.* Attempt 22's Theorem S.1 (twice CONFIRMED, unconditional under (REG°)):
w₁ ≤ 0 ≤ w₂; the definitional decomposition Ẑ_i = A_i + w_iσ with A₁ = 2(1−x),
A₂ = −2x and σ > 0 interior (σ = χq, q > 0 for Q(c,R) by Lemma G.1's D > 0; for
general admissible H by Corollary S.2's q ≥ 0 with the (UC)-interior positivity
rounds 23–24 record). So a = Ẑ¹ ≤ A₁ and b = −Ẑ² = 2x − w₂σ ≤ 2x. ∎

**Remark M.4⁰′ (an honest archaeology note).** This one-line bound has been
*available since round 22* and was never stated: N.1's a ∈ [0,2] (round 26) is
strictly weaker at every interior x. It surfaced in this round's self-audit when
the first-draft κ ∈ {0, 1/8} witnesses of Theorem M.5 — which passed every
*other* invariant — were found to violate it (§10.3): the envelope does real
exclusion work exactly where the mass bounds are loosest. Its structural
significance for the touch program: combined with §5.1's identity it gives an
SP lower bound that is **τ-free AND κ-free and unconditional**,

> **SP(x) ≥ (1−x)·[(3x−1)D(x) − 2(2x−1)] for x ∈ [½, 1)**
> (mirror: SP ≥ x·[(2−3x)D − 2(1−2x)] for x ∈ (0, ½]),

positive wherever D(x) > 2(2x−1)/(3x−1) — a threshold that increases from 0 (at
x = ½) to 1 (at x = 1). In particular **SP > 0 holds unconditionally on the
entire region {x ∈ [½, 1), D(x) > 2(2x−1)/(3x−1)}**, which at the collar reads:
SP ≥ 2(1−x)(D−1) + O((1−x)²) — the proven quantitative form of the collar
asymptotics SP ≈ 2(1−x) that a26 §8 measured (D → 2 at the line). This
partially repairs Remark M.4′(1)'s degeneration: the collar's SP-*positivity*
is no longer only qualitative; what remains open there is only the gap to the
ν-threshold (κχD² + κD³/6 → 4κ/3 ≠ 0 at the line while SP → 0).

### 5.1 The exact linear identities (machine check M1)

For any a, b with a + b = D (no hypothesis at all):

> **SP = (1−x)(3x−1)·D + χ′·a = x(2−3x)·D − χ′·b** (residual-0 identities),

and at x = ½ both read SP = D/4 (consistent with a26 T.2's slice value). So SP is
*affine in the single state variable a* at fixed (x, D), decreasing in a exactly
on {x > ½} (χ′ < 0) and increasing on {x < ½}: signing SP in the outer region is
*equivalent* to bounding the touching-side state variable from above — the
a-profile question, exactly as attempt 26 §7.2 intuited from the numerics.

### 5.2 The outer lower bound

**Theorem M.4.** Under Lemma M.1's hypotheses, at the time in question:

(i) for x ∈ [½, 1): **SP(x) ≥ LB_κ(x) := (1−x)(3x−1)·D(x) − (2x−1)·min{2(1−x),
m₀(x) − κA₂(x)}** (the two envelopes of Lemma M.4⁰ and Theorem M.2(i) combined);
for x ∈ (0, ½]: SP(x) ≥ x(2−3x)·D(x) − (1−2x)·min{2x, m₁(x) − κA₁(x)} (mirror);
at x = ½ both coincide with the exact SP = D/4.

(ii) **(refined dossier at a touch.)** At a first (SGN₂⁺_κ)-failure of component
1 at x\* ∈ [½, 1) (the measured flank — a26 §8: x\* ≈ 0.70–0.80): on top of the
T.2/T.6/J.3/J.4 dossier,

> **SP\* ≥ LB_κ(x\*)**, with m₀(x\*), A₂(x\*) evaluated at the touch time —

two *nonlocal* profile functionals enter the dossier for the first time; and the
SP-degenerate channel (SP ≤ κχD² + (κ/6)D³, where the ν-item is vacuous) is
possible at x\* only if

> **(1−x\*)(3x\*−1)·D\* − (2x\*−1)·min{2(1−x\*), m₀(x\*) − κA₂(x\*)} ≤
> κχ\*D\*² + (κ/6)D\*³.** (SPdeg)

(iii) **(the C-refinement.)** In J.3(ii)'s ν = [SP − κχD² − (κ/6)D³]/C, the
denominator obeys C = 2(1−x)D − a ≤ 2(1−x)D − κA₁(x) − [D − m₁(x)] (Theorem
M.2(iii)) — a strictly smaller admissible C, hence a strictly larger ν, whenever
the bracket is positive.

*Proof.* (i): the identity of §5.1 with a ≤ min{2(1−x), m₀ − κA₂} (Lemma M.4⁰
and Theorem M.2(i)) and χ′ ≤ 0 on [½,1); mirror with b ≤ min{2x, m₁ − κA₁},
χ′ ≥ 0. (ii): (i) at the touch (Lemma M.1 and Theorem M.2 hold at τ\*_κ by
Remark M.1′; Lemma M.4⁰ needs only (REG°)) plus J.3(ii)'s dichotomy. (iii):
Theorem M.2(iii) in C's definition. ∎

**Remark M.4′ (how far this reaches, honestly).** LB_κ is a genuine, τ-free lower
bound, but three of its features must be reported plainly. (1) It vanishes
at the right line: as x → 1 the envelope term takes over (min → 2(1−x)) and
LB_κ → (1−x)·2(D−1) → 0⁺ — positive but vanishing (Lemma M.4⁰'s collar form) —
while the ν-threshold tends to 4κ/3 > 0 (D → 2 on the line) — so (SPdeg) is
*unavoidably satisfiable near the right line*,
where the collar's own trace structure (SP ≈ 2(1−x) → 0, from B.1/Z.1's slopes)
takes over qualitatively but no proven quantitative collar width exists in the
thread. (2) On the measured branches LB_κ at the near-touch point covers the
ν-threshold only on the exact model's midrange window (quad, τ ∈ [1, 1.5]) and
goes negative late on ref (§8 item 4) — the measured SP\* > 0 with
scale-invariant margin (a26 §8) is at late τ a *dynamical* fact the static
bound does not reproduce: the binding envelope a ≤ 2(1−x) is loose by 30–75%
along the flow (§8 item 3). (3) The
bound consumes m₀ and A₂, which no prior dossier item constrains from below in a
useful direction; its power is therefore as a *criterion* — (SPdeg) — that any
outer failure configuration must satisfy, and §6 settles that (SPdeg) plus the
entire static list is in fact satisfiable. The channel's static half is thereby
exactly delimited.

---

## 6. Theorem M.5 — the static profile witnesses (PROVEN, machine-verified exact)

### 6.1 What must be beaten

A static (profile-level) proof of (SGN₂⁺_κ) via the T.6 touch reduction would
show: no profile satisfying every invariant provable at a first touch can have
G₁ ≤ 0 (component 1; mirror 2) at the touch point. The invariant list, complete
through this round, at a touch time τ\* of Q(1,3) (β = 1; general Q(c,R) by
Q.1(iv)'s rescaling):

- (L0) traces a(0) = 2, a(1) = 0, b(0) = 0, b(1) = 2 (B.1); D = 2 on the lines;
  0 < a, b interior with a, b ∈ (0,2) (N.1); D ∈ (0,2] (G.1);
- (L1) slope traces −∂ₓa(τ,0) = 2e^{4τ}, −∂ₓa(τ,1) = 2, ∂ₓb(τ,0) = 2,
  ∂ₓb(τ,1) = 2e^{4τ} (Z.1 with q₀ = q̃ = 2);
- (BAR) e₁, e₂ ≥ 0 on [0,1] (the (SGN₂⁺_κ)-invariant up to the touch), with the
  touch structure: e₁(x\*) = 0, ∂ₓe₁(x\*) = 0, e₁ > 0 elsewhere in the interior
  (v₁ = −χe₁ has its interior maximum 0 exactly at x\*), e₁ smooth enough at
  x\* for the dossier's second-order conditions (the witnesses give it an
  order-4 zero: C³ at x\*);
- (ENV) the (SGN)-envelopes a ≤ 2(1−x), b ≤ 2x (Lemma M.4⁰ / S.1) — strict in
  the interior; and Lemma G.1's identity Mσ = 2 − D (automatic for any profile
  pair, checked);
- (CAPS) χ|ζ_i| ≤ ⅝e^{8τ} (Q.3), min D ≥ D_Q7(τ) (Q.7), ‖ζ‖_∞ ≤ 2√2e^{λ_ζτ/2}
  (Z.6), |∂_y log D| ≤ Γ_w(τ) (J.2), ‖w‖ within Theorem G.6's cap (a23);
- (MASS) all of Lemma M.1, Theorem M.2, Theorem M.4 (automatic for any profile
  with (L0)+(L1)+(BAR), being consequences — verified explicitly anyway);
- (TOUCH) δ\* = χ\*e₂(x\*) ≥ 0 (M.3), the ν-item if SP\* is above threshold
  (J.3(ii)), g\* ≤ Γ_w (J.4(1)), and the failure inequality G₁ ≤ 0 (T.6) — resp.
  Ω₁ ≤ 0 for κ = 0 (T.2(4)).

### 6.2 The witnesses

**Theorem M.5.** Fix τ_w := ln(4)/4 (so e^{4τ_w} = 4, e^{8τ_w} = 16: cap
⅝·16 = 10, floor D_Q7 = 64/107, slope traces 8 and 2 — all rational). For each
κ ∈ {0, 1/8, 1/4, 49/100} there is an explicit piecewise-polynomial C¹ profile
pair (a, b) on [0,1] with rational breakpoints and coefficients — a per-κ
D-profile of five cubic-Hermite/constant pieces (nodes {1/8, 17/24, 3/4, 7/8}):
a plateau D ≡ plat on [1/8, 17/24] with plat = 9/10 (κ = 49/100, 1/4), 4/5
(κ = 1/8), 7/10 (κ = 0), a rise of exactly 1/60 into the touch (D\* = plat +
1/60, ∂ₓD(3/4) = s\* := e₂(x\*)), and a per-κ excess field e₁ with an
**order-4 zero at x\* = 3/4** (C³ there) whose right tail **hugs the
(SGN)-envelope**: e₁ = (2 − κD²)·G(x − 3/4) with G a C¹ ramp-and-reserve
profile reaching 1 exactly at x = 1 (§6.3) — satisfying **every** item of
§6.1's list at τ_w, with touch configuration

> x\* = 3/4; (plat, D\*, s\*, a\*) = (9/10, 11/12, 1/5, 12/25) at κ = 49/100;
> (9/10, 11/12, 1/5, 49/100) at κ = 1/4; (4/5, 49/60, 1/5, 97/200) at κ = 1/8;
> (7/10, 43/60, 1/10, 47/100) at κ = 0; δ\* = (3/16)·s\*,

and failure values (exact rationals, `a28_witness_out.txt`):

> **G₁ = −541526213/6635520000 ≈ −0.0816 (κ = 49/100),
> −29333713/1327104000 ≈ −0.0221 (κ = 1/4),
> −148785559/14745600000 ≈ −0.0101 (κ = 1/8);
> Ω₁ = −419/72000 ≈ −0.0058 (κ = 0)** — all < 0 strictly,

with the ν-item vacuous in all three κ > 0 cases (SP\* below the threshold: the
SP-degenerate channel) and SP\* < 0 at κ = 0. Every inequality is verified by
an exact positivity certificate on each polynomial piece — including the strict interior
envelope inequalities a < 2(1−x), b < 2x — and every equality (traces, mass
∫(−ζ_i) = 2, a(3/4) = a\*, e₂(3/4) = s\*) is exact rational arithmetic.
**Consequently: no touch-reduction argument consuming only the static
invariant list of attempts 1–28 — mass structure, descent bounds, floor, and
(SGN)-envelopes included — can prove (SGN₂⁺_κ) at these κ (in particular at
κ = 0, i.e. (SGN₂) itself). The a-profile/mass channel cannot close the outer
region statically.**

*Proof.* The construction and the checks are the content of `a28_witness.py`
(§6.3 sketches the design); the "consequently" is the same logic as T.3's, one
level up: a static touch argument needs the invariant set to exclude G₁ ≤ 0
configurations, and the witness profiles are in the invariant set. ∎

### 6.3 Design notes (for the verifier)

The design has four load-bearing ideas. (1) **Work in (D, e₁, e₂)-space:**
choosing D and e₁ freely and setting e₂ := ∂ₓD + e₁ (Lemma M.1(iv)) makes a and b
*definitions* (a := 2 − ∫₀ˣ(κD² + e₁), b := D − a); all traces at x = 1 then come
out automatically once ∫₀¹e₁ = 2 − κ‖D‖₂² is imposed — one scalar equation. (2)
**The descent mechanism is a real constraint:** e₂ ≥ (∂ₓD)₊ pointwise means
every unit of D-rise left of x\* costs a unit of ∫e₂ = b-mass, which caps a\* at
m₀ − κA₂ (Theorem M.2 seen from inside); the witness therefore keeps D at a low
plateau on [1/8, 17/24] and rises only 1/60 into the touch, so that a\* can sit
close to the binding envelope while G₁'s κ-terms (−2κχD³ + κ(1−x)(1−3x)D⁴ < 0
in the outer region) dominate the small 2D·SP\* — resp., at κ = 0, so that
SP\* < 0 with C < 0 and δ\* small keeps Ω₁ < 0. No steep δ is needed anywhere
(g\* = δ\*/D\* ≈ 0.03–0.04, an order below the slice corner's ½). (3) **The
right tail must hug the (SGN)-envelope — this is forced, not chosen:** the
envelope 2(1−x) decays at rate exactly 2 while the touch forces f₁(x\*) =
κD\*² < 2 (e₁'s zero), so an a\* within k\* := 2(1−x\*) − a\* ≈ 0.01–0.03 of
the envelope survives only if e₁ ramps to ≈ 2 − κD² within the exactly-budgeted
deficit k\* and then *tracks* 2 − κD² up to x = 1 — implemented as e₁ =
(2−κD²)·[(1−ε)S₄(u/d) then (1−ε) + ε((u−d)/(¼−d))²], d = 1/50 resp. 1/100
(the smaller k\*'s need the narrower ramp), with ε solved exactly from the
tail budget (ε ≈ 0.004–0.031 across the κ's); the reserve ε
keeps a < 2(1−x) *strictly* on the whole open tail (k(x) = ∫ₓ¹(2−κD²)(1−G) > 0
for x < 1), and G(¼) = 1 reproduces the x = 1 slope trace exactly. The
first-draft witnesses ignored this and were killed by the envelope (§10.3) —
outer failure profiles are squeezed into a thin corridor between the envelope
above and the barrier-mass floor below, the round's sharpest structural
finding about the outer channel. (4) **The left layer is trace-driven:**
∂ₓD(0) = e₂(0) − e₁(0) = (2−4κ) − (8−4κ) = −6 for every κ — the slope traces
pin D's initial descent rate, so a deep-plateau design costs nothing extra.
The τ_w-dependent constraints are all slack by construction (cap 10 vs max
χ|ζ| ≲ 2; floor 0.598 vs min D ≥ 0.7; Γ_w(τ_w) ≈ 4·10²³ vs max|∂_y log D| ≲ 1;
Z.6's λ_ζ ≈ 3.7·10³ and G.6's λ ≈ 1.3·10³ make their caps astronomically
slack — all printed in the committed output).

### 6.4 Scope — what M.5 does and does not say

- It does **not** refute (SGN₂⁺_κ) or (SGN₂): the witnesses are profiles, not
  branch values; no dynamics is shown to reach them, and §8's measured branches
  sit 30–75% inside the binding (SGN)-envelope where the witnesses sit within
  2–6% of it (k\* = 0.01–0.03 against 2(1−x\*) = ½). Exactly T.3's caveat,
  inherited deliberately.
- It closes the *static* program at the stated κ values (including κ = 0 and the
  thread's benchmark 49/100 near the sharp ½). It does not exhibit a witness for
  *every* κ ∈ (0, ½) — the four constructions and the monotone easing of the
  budget constraints as κ decreases (larger a\*-headroom at smaller κ, checked at
  the three positive κ's) make the all-κ statement a safe conjecture, but it is
  left labeled CONJECTURE, since a κ-parametric exact construction was not built.
- The witnesses are C¹ (C³ at the touch point). Any invariant
  list containing only the §6.1 items cannot distinguish C¹ from C^∞ profiles:
  all inequalities off x\* are strict, so a mollification preserves them, and the
  equalities at x\* are local smoothness conditions the construction satisfies
  exactly. Recorded so a verifier need not litigate smoothness classes.
- The mirror component never touches on the witnesses (e₂ > 0 everywhere on
  [0,1], checked exactly), so no G₂-condition applies anywhere;
  only the single component-1 touch is claimed, which is all T.6 requires.

---

## 7. The failure-set map after this round (assessment; OPEN)

The reachable-failure question for (SGN₂⁺_κ) now splits cleanly:

1. **Slice/steep corner** (band-interior, small D, g ≈ ½): closed for all τ under
   Conjecture **(RATIO)** (a27 J.4(6)); unconditionally empty on the explicit
   early windows (J.4(4,5)); untouched by this round (the witnesses live at
   g\* ≈ 0.04, the opposite regime). (RATIO) remains the primary analytic target,
   with its measured factor-≈2 margins.
2. **Outer/SP-degenerate channel**: now carries the (SPdeg) criterion with two
   nonlocal functionals (M.4(ii)) and the excess dictionary (M.3) — but is
   **statically irreducible** (M.5): closure requires a *dynamical* input. The
   sharpest formulation this round leaves behind: prove a flow bound

   > **a(τ, x) ≤ θ·min{2(1−x), m₀(x) − κA₂(x)} at near-touch configurations,
   > for some θ < 1 uniform in τ** — measured against the combined cap:
   > θ ≈ 0.30–0.75, decreasing along every computed flow; against the descent
   > part alone: 0.27–0.44 (§8 item 3) —

   or equivalently an excess-concentration bound (M.3's dictionary). Either
   would, combined with M.4, sign SP above the ν-threshold at reachable outer
   configurations and — with (RATIO) for the corner — complete the reachable
   dossier. Neither is attempted here.
3. **Collar** (x → 1): SP-positivity now *proven* quantitatively wherever
   D > 2(2x−1)/(3x−1) (Lemma M.4⁰ — τ-free, κ-free), but the ν-threshold gap
   remains (thr → 4κ/3 while SP → 0 at the line). A leading-order collar
   expansion of G₁ (machine check M5: x = 1−ρ, a = αρ with α ≤ 2 by the
   envelope, b = 2 − μρ, δ = O(ρ)) has exact (ρ)-coefficient
   **8(1−2κ)(1−4κ) + 4(2−α)** — envelope saturation α = 2 is the worst case,
   and the coefficient is **positive for every admissible α whenever κ < ¼**,
   flagging that the collar channel may close outright at small κ via the
   envelope plus a quantitative trace modulus (an honest leading-order
   observation, NOT a proof: the expansion is asymptotic and the ρ²-terms are
   uncontrolled here); for κ ∈ (¼, ½) the leading order goes negative only for
   a-profiles within 2(4κ−1)(1−2κ)·ρ of the envelope — the collar failure
   corridor is explicitly thin. A quantitative collar estimate is the third,
   bounded successor target — now with a specific κ < ¼ lead.

**What would close (SGN₂) from here** (updating a26 §7, a27 §6): (RATIO) for
channel 1, a dynamical a-profile/excess bound for channel 2, a collar modulus for
channel 3 — all three now stated as sharp, separate sub-problems with measured
margins. The mass channel per se is *finished*: everything static it can give is
in M.1–M.4, and M.5 proves nothing further of this kind is available.

---

## 8. Numerics (NUMERICAL)

`a28_mass_numerics.py` re-runs attempt 23 S4's logit-grid solver (update loop
verbatim, as in a24–a27) with the mass/descent diagnostics; three models
(reference to τ = 8; Q(1,3) to τ = 2.5 — the exact model for the SP/LB/thr
columns; the a25 asymmetric H₃ ≠ 0 model to τ = 4, structural-diagnostic scope
per a26 §10.3), two resolutions each; every quoted figure agrees across the
resolution pair to the printed digits (LB\* to ±0.002) except the coarsest
guard-resolution mass rows (ref τ = 8 and asym τ = 3–4: −1.9999/−1.9995 vs
−2.0000 — discretization, not drift; the primary resolutions print −2.0000
everywhere). Committed tables:
`a28_mass_ref.txt`, `a28_mass_quad.txt`, `a28_mass_asym.txt`. Findings:

1. **The invariant mass is exact along the flow.** ∫ζ₁ dx = ∫ζ₂ dx = −2.0000 at
   every output on every model/resolution — a nontrivial solver-fidelity guard
   (the solver never imposes it; it emerges from the trace handling), and the
   numerical confirmation that Q.2(v) is the right normalization.
2. **The mass floor (M.2(v)) is tight early, loose late.** Reference: κ_eff‖D‖₂²
   = 1.124/0.778/0.474/0.335/0.255 vs min D = 1.382/1.091/0.805/0.661/0.573 at
   τ = 1/2/4/6/8 — capture ratio 81% → 45%, decaying because ‖D‖₂² itself decays
   with the profile. Quad (κ_eff = 0.5000 pinned): 1.231/0.899/0.709/0.586/0.499
   vs 1.453/1.211/1.063/0.960/0.882 — 85% → 57%; asym 74% → 50%. (min-D columns
   reproduce a25 §8 item 5's committed values exactly, as they must — same
   solver.)
3. **Which envelope binds, and how far inside the dynamics sits.** At the
   near-touch point (argmax ζ₁) the (SGN)-envelope 2(1−x\*) is *stricter* than
   the descent bound at every computed output on every model (ref: 0.41–0.47 vs
   0.48–0.93; quad: 0.59–0.61 vs 0.72–1.04; asym similar) — the near-touch
   points sit far enough out (x\* ≈ 0.70–0.80) that S.1's envelope, not the
   mass bound, is the binding static cap there. Measured a\* vs the combined
   cap: ref 0.333/0.467 = 0.71 at τ = 1 decreasing to 0.128/0.428 = 0.30 at
   τ = 8; quad 0.75 → 0.46; the flow pulls away from the static cap along
   every computed branch — the §7 item-2 target's measured content (and its
   honest caveat: at early τ the margin is only ≈ 25–30%).
4. **The combined static bound now covers the ν-threshold at the exact model's
   near-touch configs on a midrange window — but not uniformly, and not across
   the whole outer window: the honest split measurement.** Combined LB_¼ at
   the near-touch point, quad (the model where SP/LB/thr are the exact touch
   quantities): +0.254/+0.171/+0.120/+0.085/+0.058 at τ = 0.5…2.5 vs
   thresholds 0.255/0.163/0.119/0.093/0.076 — **LB ≥ thr at τ = 1 and 1.5**
   (margins +0.008, +0.001), within 0.5% below at τ = 0.5, and falling behind
   from τ = 2 on: the static machinery genuinely excludes SP-degenerate
   touches at Q(1,3)'s measured near-touch configurations on a midrange
   τ-window, and loses coverage as D\* decays. Ref: LB = +0.215/+0.124/+0.028/
   −0.023/−0.054 (positive through τ = 4, negative later; its x\* sits deeper
   in the outer region); asym: LB = +0.251/+0.157/+0.097/+0.054 at τ = 1…4 —
   positive throughout, below its thresholds (0.260/0.161/0.113/0.085) at
   every output but within 0.4–2.5% at τ = 1–2 (structural-diagnostic scope).
   Meanwhile the measured SP\* itself stays above the threshold
   from τ ≈ 2 on (ref 0.117…0.286 vs 0.030…0.254) — so on the real branches
   the ν-item is active at late near-touch configs (consistent with a27 §7
   item 3's growing ν-margins), but the late-τ *guarantee* delivering it
   remains dynamical, not static. Across the whole outer window: SP − LB ≥
   +0.002 to +0.020 (the cov column — Theorem M.4 verified pointwise, and now
   *nearly tight*: the envelope bound is asymptotically exact at the collar),
   while LB − threshold < 0 somewhere in the window at every τ (the excl
   column, −0.08 to −0.30) — as Remark M.4′(1) predicts (LB → 0 < 4κ/3 at the
   right edge).
5. **Consistency with committed prior tables:** min D, x\*, D\* columns reproduce
   a25/a26/a27's committed values to the printed digits; κ_eff reproduces a26 §8
   item 4 (0.4497/0.4402/0.4481/0.4628/0.4748 on ref; 0.5000 pinned on quad).

What the numerics do NOT establish: anything beyond the resolved τ-ranges;
whether ‖D‖₂² stabilizes (the L²-mass persistence question of Remark M.2′);
θ < 1 as a theorem; the H₃ ≠ 0 models' exact touch functionals (a26 §10.3's
caveat applies to the SP/LB/thr columns on ref/asym).

---

## 9. Consistency sweep against attempts 1–27

1. **Attempt 27.** Consumed as proven: J.2 (the witness satisfies its bound with
   10²³ slack — and M.5 shows a ratio bound alone can never see the outer
   channel, confirming a27 Remark J.3′'s decomposition rather than contradicting
   it); J.3(ii)'s ν-item enters the witness checklist (vacuous at the witnesses,
   exactly the SP-degenerate case a27 §4.2 delimited); J.4's dossier inherited
   intact. a27 §9.4's speculation ("the ν-mechanism might close the reachable
   corner without (RATIO)") is *refined, not refuted*: at reachable configs the
   ν-bracket is positive dynamically (§8 item 4), but the static guarantee LB_κ
   does not reproduce it, so the speculation's burden moves to the dynamical
   a-bound (§7 item 2). No a27 claim is touched.
2. **Attempt 26.** T.2/T.3/T.5/T.6 and N.1 consumed unchanged; G₁ re-transcribed
   and machine-guarded against the κ = 0 and slice specializations (M4c). §7.2's
   channel is executed: its weak form delivered (M.1–M.4), its strong form
   refuted (M.5) — the note's own framing ("a quantitative
   monotonicity-plus-mass bound … would sign SP in the observed outer region")
   survives with "observed" doing the load-bearing work: signed at observed
   (dynamical) configs, unsignable at admissible (static) ones. T.3 is extended,
   not contradicted: its pointwise witness becomes a full-profile witness.
3. **Attempt 25.** Q.1/Q.2/Q.3/Q.6/Q.7 consumed as stated; Q.2(v) confirmed
   against the primary text (§1.2); the witness's τ_w-constants (cap 10, floor
   64/107) computed from Q.3/Q.7's exact displays.
4. **Attempt 24.** Z.1's traces are load-bearing in the witness (the L1 items —
   with q₀ = q̃ = 2 for Q(1,3) from ∂zH(±2) = ±2, |±2| < R = 3); Z.6's cap
   computed at the witness parameters (λ_ζ ≈ 3737 for Θ = 3, c = 10) and
   verified astronomically slack — cited for what it costs, not what it gives.
   Lemma J.0's level-3 wall reappears as §4.2's excess wall — same wall, new
   variables, honestly flagged as such.
5. **Attempts 19–21 (multiplicity vs rigidity).** Everything here quantifies
   over Q(c,R) (REG⁴)-branches and static profiles; nothing touches the
   frozen/staged class of attempt 19's proven crossing (RG.1/RG.3/RG.4,
   re-checked from their statements). A future positive resolution of (SGN₂)
   feeds the V.4 ← S.1 ← G.6 ← Z.6 ← Q.3 chain exactly as in a26 §1.3; this
   round resolves nothing by itself and no such claim appears.
6. **Attempt 22 — newly load-bearing.** Theorem S.1's (SGN) becomes, for the
   first time in the thread, a *profile-level* tool (Lemma M.4⁰): w₁ ≤ 0 ≤ w₂
   plus the definitional Ẑ_i = A_i + w_iσ and σ > 0 interior. Its consumption
   is checked against S.1's actual statement (unconditional under (REG°),
   N = 2, admissible H ∈ C²) — no strictness is claimed beyond what w_i ≠ 0
   supplies, and the witnesses keep w₁ < 0 strictly in the interior so no
   equality-case question arises. Lemma B.1's corner values and G.1's identity
   Mσ = 2 − D (checked: automatic for any profile pair, so not a separate
   witness constraint) are consumed as stated.
7. **Attempt 3 / naming.** (SGN) ≠ (SGN₂) ≠ (SGN₂⁺_κ) ≠ G2-M maintained
   throughout; the κ = 0 witness speaks to (SGN₂)'s touch dossier (T.2(4)),
   not to attempt 22's proven level-1 (SGN) — which the witness *satisfies*
   (Lemma M.4⁰'s envelopes, checked exactly).

---

## 10. Honest self-assessment

### 10.1 What is delivered, at what strength

- **Lemma M.1, Theorems M.2–M.4: PROVEN.** Elementary given rounds 22–27 — the
  proofs are integration, monotonicity, and one change of representation — but
  genuinely new as statements, τ-free (the thread's first), and exactly the
  profile bounds the channel called for. Machine-checked where mechanical.
- **Theorem M.5: PROVEN** (exact rational construction, machine-verified). The
  round's decisive result and its honest center of gravity: it converts "we
  could not make the mass argument close the outer region" into "no such static
  argument exists".
- **The three-channel map (§7): assessment**, not theorem — but each channel's
  residual sub-problem is now stated with a measured margin.
- **Conjecture (all-κ witnesses), L²-mass persistence, θ < 1: CONJECTURE /
  OPEN**, labeled as such.
- **(SGN₂), (MON_Σ), (CAP), Gap G2, OP-A: OPEN**, both directions, unchanged.

### 10.2 Where a verifier should push hardest

1. **Theorem M.2(i)'s two-step chain** — the x₀-minimization uses Lemma M.1(i)
   at x₀ and e₁ ≥ 0 on [x₀,x]: check no circularity and the endpoint cases
   x₀ ∈ {0, x} (x₀ = 0 recovers a ≤ 2 − κA₂; x₀ = x recovers a ≤ D − κ·0 —
   both weaker, the minimum is over the closed interval).
2. **The witness verification** — re-run `a28_witness.py`; re-derive by
   hand: the automatic-trace bookkeeping of §6.3(1) (that a(1) = 0 and b'(1)
   trace follow from the single ∫e₁ equation), the G₁ evaluation at κ = 49/100
   (exact rational), the envelope-hugging tail's budget algebra (§6.3(3): the
   deficit identity ∫(2−f₁) over the tail = 2(1−x\*) − a\*), and the claim
   that e₂ > 0 everywhere (component 2 never touches). Scrutinize the
   checking infrastructure itself: `rng_ok`'s positivity certificate
   ((1+t)ⁿp(t/(1+t)) with all coefficients ≥ 0 and one positive ⟹ p > 0 on
   the open interval; subdivision on inconclusive; exact division of declared
   root factors) — this replaced full root isolation for speed and is now
   load-bearing for every inequality. Then attack the *list*: is any
   pointwise or integral invariant proven in attempts 1–27 missing from §6.1
   that excludes the witnesses? (This is M.5's T.3-style soft spot — §10.3's
   caught envelope episode shows it is a live risk, not a formality.)
3. **Theorem M.3's identity** — one line, but check the mirror signs and that
   e₁(x\*) = 0 uses the touch of the *conjugate* variable v₁ = −χe₁ (not η₁ = 0,
   which is the κ = 0 case).
4. **Remark M.4′(1)'s right-edge degeneration** — confirm LB_κ < threshold near
   x = 1 is structural (not a numerics artifact), from the displayed limits.
5. **Numerics** — re-run; cross-check the reproduced columns against a25/a26/a27
   committed tables; confirm mass = −2.0000 and cov ≥ 0 at both resolutions.
6. **Scope** — the note must nowhere claim (SGN₂)/(CAP)/G2/OP-A resolved, nor
   that M.5 refutes (SGN₂⁺_κ); check §0, §6.4, §7, this section.

### 10.3 Honest process notes

- **The self-audit catch (the round's most important process event).** The
  first-draft witnesses (κ = 0, 1/8, 1/4, 49/100 at a shared D\* = 11/12,
  a\* up to 3/5) passed every check in the then-current list — and were then
  found, in this round's own pre-commit stress-test against attempts 1–27, to
  violate the never-stated (SGN)-envelope a ≤ 2(1−x) at κ ∈ {0, 1/8} (a\* =
  0.56, 0.60 > 0.5 = 2(1−x\*)), with the κ = 1/4 draft sitting exactly on the
  envelope and the κ = 49/100 draft violating it on the tail (x ≈ 0.9), where
  the double-zero of e₁ forces f₁ < 2 just past the touch while the envelope
  decays at rate exactly 2. This is precisely the failure mode Theorem T.3's
  scope note (a26 §10.4) warned about — "a future round might prove a new
  pointwise invariant that excludes the witness" — except the invariant was
  not new, only unexploited. Consequences drawn: (i) the envelope was promoted
  to a stated lemma (M.4⁰) and added to Theorem M.4's combined bound; (ii) all
  four witnesses were rebuilt with envelope-hugging tails (e₁ tracking
  2 − κD² to within an exactly-budgeted reserve) and per-κ plateaus, and every
  check re-run from scratch; (iii) the episode is reported here rather than
  erased, both as calibration of how hard M.5's "complete list" claim must be
  policed (§10.2 item 2 remains the soft spot) and because the *way* the
  first drafts failed — the envelope's slope-2 decay against the touch's
  forced f₁ = κD\*² < 2 — is itself the strongest structural constraint this
  round found on outer failure profiles: they must hug both envelopes, so the
  admissible corridor is thin in a way a successor can try to quantify.
- The round was planned around the hope that LB_κ would cover the ν-threshold at
  reachable configs (making the outer channel close under the barrier alone,
  τ-free). The first reference-branch table falsified the descent-only version
  within minutes (LB\* < 0 at every ref output); adding the envelope recovered
  genuine partial coverage (§8 item 4's quad midrange window) but not the
  uniform statement; the note reports the split as measured rather than burying
  either half, and the witness construction was *hardened*
  as a result (the earlier draft's witness at D\* = 1.4 over a 0.55-plateau was
  killed by the descent bound during design — the bound is strong enough to
  destroy naive witnesses, which is precisely why the surviving witness has to
  hug the plateau; recorded because it shows M.2 doing real exclusion work even
  though it cannot finish).
- The e₂-on-layer trace bookkeeping initially used e₂(0) = 1/25 hard-coded
  (κ = 49/100's value); generalizing to 2 − 4κ was required for the κ-family and
  is where the "automatic traces" observation of §6.3(1) crystallized.
- Two checking-infrastructure defects were caught and fixed during the rebuild,
  recorded per house discipline: (i) the endpoint-zero stripping in the
  positivity checker divided by (x−1), silently flipping the cofactor's sign on
  [0,1) — every right-endpoint-vanishing check (monotonicity, range, both
  envelopes) reported false FAILs until the division was flipped to (1−x);
  (ii) `sympy.nsimplify`, applied cosmetically to already-exact huge rationals
  (the κ = 1/8 witness's ε has a 23-digit numerator), *replaced the exact value
  by an irrational closed-form approximation*, breaking the exact budget
  identities downstream (a(1) = 0 failed by a residual ≈ 10⁻⁸) — all nsimplify
  calls were removed in favor of exact `cancel`. Both defects produced FAILs,
  not false PASSes (fail-safe direction), but the second is exactly the class
  of silent-corruption bug a verifier should re-hunt for.
- The first committed witness-check run used full real-root isolation on the
  degree ≤ 14 verification polynomials and did not terminate in reasonable
  time; it was replaced by the Goursat/Bernstein certificate with exact
  subdivision (§10.2 item 2), which verifies the same inequalities exactly in
  ≈ minutes. The certificate direction is sound (all-nonnegative coefficients
  of (1+t)ⁿp(t/(1+t)) with one positive ⟹ p > 0 on the open interval); a
  verifier should confirm both the mathematics and the implementation.
- ∂ₓD(0) = −6 for every κ (slope-trace difference is κ-free) was found by the
  construction, then recognized as a general fact worth recording: the *chart
  slope of D off the lines is trace-pinned*, δ_y(0⁺) → −6χ — potentially useful
  for the collar target (§7 item 3), left as an observation.

### 10.4 The one place I would bet against myself

That the "dynamical a-bound with θ < 1" (§7 item 2) is the right successor
formulation. The measured θ decays (0.36 → 0.27), which is encouraging, but θ is
a ratio of two quantities that both degenerate late (a\* → small, bound → κ-floor
dominated), and a proof would need a mechanism — presumably the damping in
Q.1(iii)'s Σ-equation pushing s ≤ 0 quantitatively below zero at the flank —
that no round has yet extracted. If a successor finds θ → 1 along some family,
the outer channel would need the collar/excess routes instead; the deliverables
are stated so either continuation consumes them unchanged.

---

## 11. Verification checklist for the adversarial pass

1. Re-run `a28_mass_identities.py` (~1 min): all residuals exact zeros,
   including the M5 collar coefficients.
2. Re-derive Lemma M.1 (a half page: FTC + traces + barrier split) and Theorem
   M.2 (the x₀-chain, the complementarity, the κ = ½ saturation).
3. Re-derive Theorem M.3's identity and M.4's linear identities by hand (two
   lines each); check the sign discipline at x ≷ ½ and the x = ½ consistency
   (SP = D/4).
4. Re-run `a28_witness.py` (~7 min): all 103 PASS lines, exact rationals as
   printed; then §10.2 item 2's list attack.
5. Re-run `a28_mass_numerics.py` (ref ≈ 5 min, quad ≈ 15 min, asym ≈ 4 min);
   cross-check overlap columns against a25/a26/a27 committed tables.
6. Consistency sweep §9 against the primary texts (hardest: item 1's reading of
   a27 §9.4, item 2's reading of a26 §7.2 — confirm the executed channel matches
   what was flagged, and that M.5 answers it rather than a strawman).
7. Scope discipline per §10.2 item 6.

---

## 12. Literature (fresh searches this round)

Searched (WebSearch, 2026-08-21): (i) conserved-mass/integral constraints used
for pointwise sign control in parabolic systems; (ii) running-minimum /
rearrangement-type profile bounds under monotonicity constraints. Findings: the
conserved-integral parabolic literature concerns flows where ∫u is conserved *by
a nonlocal Lagrange multiplier or structure* (nonlocal parabolic problems,
blow-up/convergence results — e.g. the conserved-spatial-integral line, and
maximum-bound-principle work for semilinear equations), with the recurring
observation that comparison principles *fail* for such nonlocal couplings —
consistent with, and orthogonal to, our setting, where the "conservation" is a
trace/FTC identity of the solution itself and no multiplier exists. Nothing
found supplies a pointwise sign from an integral constraint for a
non-cooperative system; the descent-bound mechanism (monotone slope field with
pinned traces + partner-positivity ⟹ running-minimum bound) appears not to be a
named technique — it is elementary, and no external result is load-bearing
anywhere in this note. (Representative anchors from the search transcripts:
ScienceDirect S1468121817301311 (conserved spatial integral, finite-time
blow-up); the OSTI maximum-bound-principle survey; arXiv:1809.02353 (nonlocal
parabolic solutions); arXiv:1902.05763 (monotone rearrangement) — all
calibration only, **NOT load-bearing**.)

## Citations

- Attempts 1–27 of this thread and their verifications, as cited inline.
  Load-bearing: attempt 27 (J.2/J.3/J.4, the ν-item, §9.4's flag), attempt 26
  (T.2/T.3/T.5/T.6, N.1, 𝔅(κ), §7.2's flag), attempt 25 (Q.1–Q.3, Q.6, Q.7,
  and Q.2(v) — the mass identity, §1.2), attempt 24 (Z.1's traces, Z.6's
  constants), attempt 23 (G.1, Theorem G.6's cap for the witness guard, the
  S4 solver), attempt 22 (B.1; **Theorem S.1 — newly load-bearing** through
  Lemma M.4⁰'s envelopes).
- B. Qiao & J. Zhang, arXiv:2506.12281 ([QZ]) — the model class.
- §12's anchors — calibration only; NOT load-bearing.

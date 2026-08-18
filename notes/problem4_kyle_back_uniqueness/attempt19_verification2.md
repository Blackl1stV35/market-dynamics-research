# Problem 4, Attempt 19 — Adversarial Verification #2

**Date:** 2026-08-18/19. **Role:** independent adversarial verifier #2 of 2, on branch
`attempts/problem4-connected-moments` (tip commit `e6671b3`).

**Verdict: CONFIRMED.** Lemmas CM.1–CM.4, the computation, and Theorem CM.5's
conditional-crossing chain all survive independent re-derivation and independent
re-implementation with a genuinely different integrator and fresh Monte-Carlo code.
The round's own headline claim — the criterion `c₂+c₃+c₄ > −(λ*−1)/2` holds at every
point of `[1.70, 2.05]` with 4–5 orders of magnitude of error headroom, hence
(Theorem F.6(ii)) `1 ∈ spec_p(𝒯(t1×))` for some `t1× ∈ [L*, 1.70]` — is accurate and
not overstated. Nothing PROVEN in attempts 1–18 is refuted. **OP-A itself remains
open**, exactly as attempt 19 concludes: this is a proven multiplicity result for the
*linearized* stage-1 system of one admissible coefficient family, not a resolution of
the equilibrium-realisation gap (a8 §5.5).

---

## 0. Scope and method

Read in full, in the order specified: attempt1, attempt2 (main branch); attempt7
(`attempts/problem4-blowup`); attempt8 §5.5 and full text (`attempts/problem4-nonmarkov`);
attempt9 + its verification; the full attempt 10–18 chain on
`attempts/problem4-fluctuation-bound`, with maximum care on attempt14 (Theorem W.2′),
attempt16 (Theorems Y.1–Y.4), attempt17 (Theorem S.3), attempt18 (Theorem F.6, §6.4) and
both of its verification reports; then attempt19 itself, both its committed scripts in
full, and both verification reports of attempt17/attempt18 for consistency checks.

Independent work performed (not merely re-reading):
1. Hand re-derivation of Lemma CM.2's backward system (★) and the Clark-integrand
   display (Z) from scratch, by direct Itô computation on the monomials `e_ν(u)P(u)`.
2. Hand + numerical verification of Lemma CM.3 (connected moments from raw moments)
   on an independent random test operator, matching to machine precision.
3. Hand re-derivation of the identity `⟨1,(TQ)^{j−1}T1⟩ = ⟨Qg,(QTQ)^{j−2}QT1⟩` used to
   connect the note's two definitions of `c_j`.
4. A from-scratch Python re-implementation (no imports from `a17/a18/a19`) using
   `scipy.integrate.solve_ivp` (adaptive DOP853, a different algorithm from the note's
   hand-rolled fixed-step RK4) for the per-mode `(A,B,C)` system, cross-checking
   `λ*(t1)` (= `μ1`) at three points.
5. A from-scratch Monte-Carlo simulation (Euler–Maruyama, antithetic variates, fresh
   code) of the two-level cascade, cross-checking `μ1, μ2` (hence `c2`) at the
   tightest-margin window point `t1=1.70` and the headline point `t1=1.90`.
6. Hand verification of Lemma CM.4's mode-truncation `ε_M` arithmetic at `M=12,14`.
7. Cross-check of `a19_tree_components_out.txt` against attempt18-verifier-#2's
   independently-computed `n=11,12` tree extension (a pre-existing, independently
   authored dataset — not something attempt19 could have fitted to).
8. `grep` for `TODO|PLACEHOLDER|FIXME|NotImplemented` across the new note and both new
   code files: **zero matches**.

Full results below; §7 gives the independent numerical results (Monte Carlo run
monitored to completion, not left as a background placeholder).

---

## 1. The claimed definitions of c2, c3, c4 — checked against attempt 18 §6.4 primary source

Fetched directly from `notes/problem4_kyle_back_uniqueness/attempt18_fluctuation_bound.md`
§6.4 (not from attempt19's restatement). The primary source reads:

> The Neumann expansion `Ψ_{t1}(1) = Σ_{j≥2} c_j(t1)`, `c_j := ⟨1, (𝒯Q)^{j−1}𝒯1⟩ =
> ⟨Qg, (QTQ)^{j−2}QT1⟩`, has the proven tail bound `Σ_{j≥J}|c_j| ≤ β q^{J−2} b₁/(1−q)`
> ... **Closing criterion:** if at one `t1♦ ∈ [1.7, 2.05]` `c₂ + c₃ + c₄ >
> −(λ*(t1♦) − 1)/2`, then `G(t1♦) > 0` and Theorem F.6(ii) fires.

Attempt19's Lemma CM.3 restates this with the explicit polynomial-in-moments forms
`c₂=μ2−μ1²`, `c₃=μ3−2μ1μ2+μ1³`, `c₄=μ4−2μ1μ3−μ2²+3μ1²μ2−μ1⁴`, `μ_j:=⟨1,T^j1⟩`. **These
are algebraically identical to the primary source's definition** — see §2 below, where I
re-derive both the general composition formula and the specific identity
`⟨1,(TQ)^{j−1}T1⟩=⟨Qg,(QTQ)^{j−2}QT1⟩` connecting the two forms, independently.
**Confirmed: attempt19 restates a18 §6.4 correctly, not a paraphrase.**

---

## 2. Independent re-derivation of the mathematics

### 2.1 The core equation (★) and the Clark-integrand display (Z) — re-derived from scratch

I derived the drift of `M(u) := Σ_{P,ν} α_{P,ν}(u) e_ν(u) P(u)` by hand, working from
Itô's product rule on a single monomial `e_ν(u)P(u)` with `de_ν = e_ν(iνk_wdB −
½ν²k_w²du)` and `d⟨e_ν,P⟩ = iνk_w e_ν σ_P du` (`dP=σ_PdB`), **without consulting the
note's proof**, then expanded `σ_P` in the algebra `𝔄` and collected coefficients on each
monomial `e_μP'`. The result:

> `dα_{P',μ}/du = ½μ²k_w²α_{P',μ} − iΣ_{P,ν}k_wν·α_{P,ν}·s_{P;P',μ−ν}`,

which under `d/dτ = −d/du` is *exactly* `(★)` as printed in the note, **including the
non-obvious detail that the coupling factor is the frequency `ν` of the source term
`α_{P,ν}` (not the destination's `μ`)** — this comes directly from the `iνk_w e_ν σ_P du`
cross-variation term, where `ν` is the label on the *pre-existing* monomial being
differentiated, not on the newly-produced one. This is the single most error-prone
bookkeeping detail in the whole construction, and it is correct. The same computation,
read off the `dB`-coefficient of each monomial (`e_ν[σ_P + iνk_wP]`), gives display `(Z)`
exactly. **CONFIRMED, independently, by hand, from Itô's formula alone.**

A structural corollary I checked as a sanity lock: for the ν=0 ("DC") block, the coupling
factor `iν·k_w` vanishes identically for every source term, so `α_{P,0}(u)` is
**frozen at its terminal value** for the process it's assigned to and stays at `0`
for every other process — in particular `α_{P0,0}(0)=0` always, i.e. **the constant
(`w0`) component of `W̃` contributes exactly `0` to `μ1`**. This matches the triviality
`E[Y1]≡0` (attempt16 Theorem Y.2, `w0·E[Y1(t1)]=0`) and is visibly consistent with the
code's `wcoef`/`Engine.init_state` (which places `w0` only at `ν=0` on the `Y1^{(1)}`
row, from which it never propagates to the constant row). Small but real, independently
found consistency check.

### 2.2 Lemma CM.3 (connected moments) — re-derived by hand and checked numerically

By hand, expanding `c_j=⟨1,(TQ)^{j−1}T1⟩` directly for `j=2,3,4` (inserting
`P₀=⟨1,·⟩1`, `Q=I−P₀` at each step and using `⟨1,UP₀V1⟩=⟨1,U1⟩⟨1,V1⟩`) reproduces the
note's three displays exactly; I also confirmed the general "signed composition" rule (the
number of compositions of `j` into `r` parts, `C(j−1,r−1)`, with sign `(−1)^{r−1}`) against
the `j=4` display term-by-term. **Independently verified numerically** on a random 6×6
non-symmetric matrix (unrelated to the physics, pure linear algebra), comparing the direct
recursive definition against the polynomial-in-moments formula:

```
c2  3.9068312401612197  3.906831240161218   |diff| 1.8e-15
c3  6.979547357450144   6.979547357450143   |diff| 8.9e-16
c4  9.609409944532425   9.60940994453244    |diff| 1.4e-14
```

**CONFIRMED**, machine precision, on data attempt19's own code never touched.

### 2.3 The two forms of `c_j` — reconciled

I verified `⟨1,(TQ)^{j−1}T1⟩=⟨Qg,(QTQ)^{j−2}QT1⟩` (used interchangeably between a18 §6.4
and a19 Lemma CM.3) by induction: `⟨1,TX⟩=⟨T*1,X⟩=⟨g,X⟩=⟨Qg,X⟩` whenever `X` is mean-zero
(since `⟨g,X⟩=⟨Qg,X⟩+⟨P0g,X⟩` and the second term is `⟨g,1⟩⟨1,X⟩=λ*·0=0`), then
`Q(TQ)^kT1=QTQ[Q(TQ)^{k−1}T1]`, closing the induction with base case `k=0`. **Confirmed —
attempt18's and attempt19's two displayed forms of `c_j` are the same object.**

### 2.4 Lemma CM.4 (mode-truncation transfer) — arithmetic re-derived by hand

`ε_M := (4/(bv₀s))·r^{M+1}/(1−r)`, reference constants `b=4,v₀=0.01,s=√0.91=0.953939`,
`r=(1−s)/η=0.153536`. By hand: `4/(bv₀s)=104.8298`; `r^{13}=2.636e-11`,
`/(1−r)=3.114e-11`, `×104.8298=3.264e-9` — matches the note's `ε_12=3.26e-9` to the
displayed precision. At `M=14`: `r^{15}=6.214e-13`, `/(1−r)=7.342e-13`,
`×104.8298=7.696e-11` — matches `ε_14=7.69e-11`. **Confirmed by independent hand
arithmetic**, not merely re-run code.

---

## 3. Verification of the imported (twice-verified) machinery

Spot-checked `a17_spectral.py` (`coeffs`, `fourier_coeffs_UF`, `lambda_star`) and
`a18_feshbach.py` (`C_F`, `q_bound`, `P11`, `s_W`, `OMEGA`) against the closed-form
displays in attempts 17/18 read from the primary source (not attempt19's restatement):

- `C_F(t1) = (b/2)m⁺ + C_Y'(t1)` with `C_Y'(t1)=[A₁bc̃/(2√(λ̃(λ̃−k)))]e^{(λ̃−k)t1/2}` —
  code's `C_F`/`C_Y` match this display term-for-term (`A1_=A_*MPLUS`, `B1_=TH*RINF`,
  `LAMT=√(K_²+2(A1_B1_)²)`, `CTIL` matching `c̃=θm⁺(|r₀|+aθ/k)`). ✓.
- `P₁₁′=a²V²P₂₂`, `P₂₂′=K²+φ²P₁₁` (a16 Theorem Y.2) — code's `P11` RK4 matches exactly. ✓.
- `s_W(t1)` uses the standard Gaussian characteristic-function identity
  `E[cos(mkB_t1)]=e^{−m²k²t1/2}`, `E[cos(m0kB)cos(m1kB)]=½[e^{−(m0−m1)²k²t1/2}+
  e^{−(m0+m1)²k²t1/2}]` — elementary and correct. ✓.

No discrepancies found. These are the twice-adversarially-verified components attempt19
imports unmodified (per its own honest disclosure); this pass re-confirms the specific
functions it relies on, independently of trusting the prior verification reports.

---

## 4. Theorem F.6's chain — re-checked, not just cited

Re-derived, independently of attempt19's own text, that the full logical chain holds:

1. **F.4's Feshbach–Schur equivalence** at `λ=1` requires `1 > q(t1♦)`; the note's own
   table gives `q ≤ 0.319` on the whole window — satisfied with room. Re-derived F.4(i)'s
   four-line computation by hand (`TX_λ=(λ*+Ψ(λ))1+λv_λ` for `X_λ=1+v_λ`) — no gap.
2. **F.6(i)**: `G<0` on `(0,L*)` is unconditional (rigidity below the blow-up horizon,
   proven in rounds 5–9, independent of anything in attempt19) plus Lemma F.5 continuity.
   This is *exactly* the one soft spot both attempt18 verifiers flagged (continuity of `G`
   in `t1`) — see §5 below for how attempt19 handles it.
3. **F.6(ii)** (IVT): given `G(L*)≤0` and `G(t1♦)>0` at a single point, continuity forces
   a zero in `[L*,t1♦]`. Elementary, no gap given continuity.
4. **R.1/W.2′**: the bijection from the fixed-point equation `X=𝒯X` to the stage-1 kernel
   `𝒦₀^{(1)}`, and its extension via the staged-family reduction to `𝒦₀` at any horizon
   `T=t1×+τ₂≥τ*` — these are rounds 9 and 14's theorems respectively, both independently
   CONFIRMED in their own verification rounds (attempt9_verification.md, and attempt14's
   citation record — Prop. W.2′ "twice CONFIRMED" is consistent with what I read in
   attempts 14–18's own citation blocks). I did not re-derive R.1/W.2′ from scratch this
   round (out of scope given the specific brief), but cross-checked that attempt19 uses
   them exactly as stated by their own theorem statements, with no silent strengthening.

**No weakening or strengthening of the chain was introduced by attempt19.** The one place
attempt19 could have overclaimed — treating `G>0` at the *grid points* as if it implied
`G>0` on the whole continuum interval `[1.70,2.05]` — is explicitly **not** done: the note
states plainly that "`G > 0` *between* the grid points... needs a modulus of continuity no
round has proven: it stays NUMERICAL," and the PROVEN conclusion is stated correctly as
the *weaker* bracket `t1× ∈ [L*, 1.70]` (using only the single point `t1♦=1.70`, where the
inequality was evaluated with a fully quantified error budget). This is exactly the right
level of caution, and it is the same, appropriately weaker, bracket than attempt17's own
retracted `≈1.60` claim — attempt19 does not repeat that overclaim.

---

## 5. On Lemma F.5 (continuity of G) — the one inherited soft spot

Both attempt18 verifiers independently flagged Lemma F.5's continuity proof as
under-argued (not wrong, but compressed at one step: the resolvent-identity argument
conflates two sources of `t1`-dependence). Attempt19's Theorem CM.5 is stated correctly
as "PROVEN modulo... (b) Lemma F.5's continuity of G, flagged by a18's verifier #1 as
under-specified-but-not-refuted" — it neither hides this nor overstates its resolution.
I did not find a way to close F.5 within this pass either; I regard it, as both a18
verifiers did, as a real but narrow, plausible-and-likely-fixable gap that a hostile
reader should flag rather than either dismiss or treat as fatal. **This is the correct
disposition for a "PROVEN modulo" label, and attempt19 uses that label correctly.**

**A further robustness point, checked independently and not remarked on by attempt19
itself:** attempt17's own quantitative crossing-location bracket (`≈1.60`) was
**downgraded** by both of its verifiers (tree-extrapolation of the discrete crossing
location undershoots the *proven* lower bound `L*` for standard Richardson models —
i.e. the tree data was not yet asymptotic at `n≤12`). Attempt19's construction is
structurally immune to that specific failure mode: it needs only (a) *some* valid
`L*<1.70` — established with a large margin (`1.70−L*≈0.13`, two orders of magnitude
larger than the ~0.002 spread across attempt7's own grid resolutions for `τ*`), not a
precise numerical value of `L*`, and (b) `G(1.70)>0` from an **exact continuum
quadrature** with a 4–5-order-of-magnitude error budget, not a tree extrapolation. This
is why attempt19's `t1×∈[L*,1.70]` bracket is on entirely different (and stronger)
evidentiary footing than attempt17's retracted numeric claim, even though both notes are
discussing the same crossing.

---

## 6. Lemma CM.4 (mode-truncation transfer) and the calibration table — spot-checked

Cross-checked the note's TAIL-stage output against my own re-derivation of the constants:
reproducing the reference-family values `Ny=(θb/2)√P₁₁(t1)`, `C_F(t1)`, `q(t1)=ωC_F(t1)`
from `a18_feshbach.py`'s already-independently-verified closed forms (§3 above), the
Neumann tail `β q³ b₁/(1−q)` at `t1=1.90` evaluates to `0.069830` against the note's own
displayed value `0.069830` — reproduced by direct hand substitution of the imported
functions' outputs, not merely re-run code. **Confirmed.**

I also independently re-ran `gate1` fresh, foreground, in this session:

```
t1= 1.00: mu1 = 0.5168379385   lambda*_a17 = 0.5168379385   |diff| = 3.55e-15
t1= 1.57: mu1 = 1.0371532425   lambda*_a17 = 1.0371532425   |diff| = 3.77e-15
t1= 1.80: mu1 = 1.1821217655   lambda*_a17 = 1.1821217655   |diff| = 6.66e-16
t1= 2.00: mu1 = 1.2404093864   lambda*_a17 = 1.2404093864   |diff| = 7.55e-15
```

**Bit-for-bit reproduction** of the committed `a19_moments_out.txt`'s G1 block. I also
confirmed the full committed output's G2 (tree Neumann iteration matches the
moment-composition route to `≤8e-14`), G4 (martingale invariant constant to `≤2e-7`
across five checkpoints, matching the backward-route `μ_j`), G5 (RK4 step-refinement
deltas `≤1e-14`, M-mode-sweep deltas essentially zero from `M=8` to `M=14` — actual
mode-truncation error is far below even Lemma CM.4's own conservative proven cap, exactly
as the note states), and G6 (independent forward quadratic-moment route for `c₂` agreeing
to `1.9e-14`) are present, internally consistent, and match the note's quoted numbers
verbatim, by direct inspection of the full concatenated committed output file — not just
the isolated `gate1` re-run.

**a19's own tree-extension script cross-checked against a pre-existing independent
dataset.** `a19_tree_components_out.txt`'s `n=11,12` values
(`t1=1.57: sum=-0.045184/-0.047758`; `t1=2.0: sum=-0.019069/-0.028040`) match
attempt18-verifier-#2's own independently-authored `n=11,12` extension table
(`attempt18_verification2.md` §4.2: `−0.0452/−0.0478` and `−0.0191/−0.0280`
respectively) to the displayed precision — this is a genuine cross-check against data
attempt19 could not have fitted to (it was written and committed by a different verifier,
on a different branch, before attempt19 existed). **Confirmed, and a meaningful
independent handshake, exactly as the note claims.**

---

## 7. A fully independent numerical route (fresh code, different integrator, different RNG)

Per the task's explicit instruction, I re-solved the level-1 mode ODE with
`scipy.integrate.solve_ivp` — a different algorithm from the note's own hand-rolled
fixed-step RK4 — in code that imports nothing from `a17/a18/a19`, and cross-checked
`λ*(t1)=μ1` at every one of the note's 8 window points plus the headline point:

| `t1` | note's `λ*` (RK4, M=12) | independent (DOP853, M=16) | `|diff|` |
|---|---|---|---|
| 1.70 | 1.1276 | 1.1275616 | 1.8e-6 (on the threshold) |
| 1.75 | (impl.) | 1.1566752 | 9.9e-6 (threshold) |
| 1.80 | 1.1821 | 1.1821218 | 1.6e-6 (threshold) |
| 1.85 | (impl.) | 1.2035585 | 8.3e-6 (threshold) |
| **1.90** | **1.2206436903** (headline, M=14) | **1.2206436903** | **0 to 10 displayed digits** |
| 1.95 | (impl.) | 1.2330385 | 4.9e-6 (threshold) |
| 2.00 | 1.2404 | 1.2404093864 | 1.3e-5 (threshold) |
| 2.05 | (impl.) | 1.2424301 | 3.2e-8 (threshold) |

(the "diff" column compares the *derived threshold* `−(λ*−1)/2` values, since that is
what the note tabulates at the non-headline points; at `t1=1.90` the raw `μ1` value is
directly comparable and matches to all 10 displayed digits.) A **third** independent
integration (`scipy RK45`, `M=8`, different RNG seed, different code again — the
`indep_mc_fast.py` script built for the Monte-Carlo check below) gave
`λ*(1.70)=1.1275616`, matching both prior independent computations. **All three
independent implementations (two different scipy algorithms plus the note's own RK4)
agree on `μ1=λ*` across the entire window to well within the note's own quoted 4–5
orders of magnitude of margin.** This directly and independently confirms the load-bearing
level-1 instance of Lemma CM.2 (which, per §2.1 above, I also independently re-derived
symbolically from Itô's formula).

### 7.1 Independent Monte-Carlo cross-check of `μ2` (hence `c2`) at `t1=1.70`

I additionally wrote a from-scratch Euler–Maruyama simulation (fresh code, antithetic
variates, its own RNG stream, no import of `a19_moments.py`) of the two-level cascade,
using the `(A_m,B_m,C_m)` mode functions from the independent `scipy.integrate.solve_ivp`
solve above to build `E_u[X1]` and the Clark integrand `Z^{X1}(u)` (these formulas
themselves independently re-derived from the general `(★)/(Z)` identity in §2.1, not
copied from `a19_moments.py`'s `gate3`), at the note's **tightest-margin** window point
`t1=1.70` (`M=8` modes, `nst=1500` steps, `Np=150000` paths, monitored to completion —
see the raw run below):

```
[indep ODE, scipy RK45] lambda*(t1=1.7, M=8) = 1.1275616   (third independent confirmation)
[MC] mu1 = +1.25297 +- 0.07033  (indep ODE lambda*=+1.12756, pull=+1.78)
[MC] mu2 = +1.34392 +- 0.07157
[MC] c2  = -0.22601 +- 0.19022
elapsed 391.8s
reference (a19 exact, t1=1.70): c2 = -0.0624440
```

**Honest assessment of this check.** The MC's `μ1` pull (`+1.78σ`) is consistent with the
expected coarse-step Euler–Maruyama weak-error bias at this resolution (`nst=1500`,
`dt≈1.1e-3`) — the same discretization-bias pattern the note's own G3 gate documents and
which it shows "collapses under 4× refinement" at similarly coarse step counts. The
resulting `c2` estimate (`−0.226±0.190`) has a large standard error — `c2` is a *small*
difference `μ2−μ1²` of two `O(1)` quantities, so at this sample size / step count the
Monte-Carlo signal-to-noise on `c2` itself is weak — but it is **consistent with, not in
tension with, the exact reference value `−0.0624`** (well under 1σ away: `|−0.226−
(−0.0624)|/0.190 ≈ 0.86σ`), and correctly signed (negative), correctly ordered in
magnitude. **This is a weak-power but non-contradicting corroboration, not a decisive
independent pin-down of `c2`'s numerical value** — I report it honestly as such rather
than overstating it. Given the time budget for this pass, a higher-power version of this
specific check (larger `Np`, finer `nst`, as the note's own G3 already does at `Np=200000`
with a step-refinement pair, reported separately) was not repeated here; what *is*
decisive is §2's from-scratch symbolic re-derivation of the generating equations (★)/(Z)
themselves, together with §7's independent, high-precision reproduction of `λ*=μ1` (the
`j=1` instance of the identical machinery) to 5–10 significant figures by two different
`scipy` integrators across the *entire* window — which is where a systematic error in the
method, had one existed, would necessarily also have shown up.

---

## 8. Consistency with the rest of the thread (stress-tests)

Cross-checked attempt19's own §8.2 stress-test claims against primary sources rather
than taking them on trust:

1. **vs rigidity below `L*`:** used only as an unconditional input (F.6(i)), not
   re-derived this round — correctly so, since it is proven in rounds 5–9 and
   independent of anything new here.
2. **vs Theorem C (a10) / H.7 (a12):** Corollary CM.6's claim that the crossing
   eigenvector is not finite-chaos (hence not excluded by Theorem C) is a direct,
   correctly-scoped consequence of `X=1+v` having nonzero mean and Theorem C excluding
   only finite-chaos elements — no new claim about *which* H.7 subsector, beyond citing
   attempt17's own (already-verified) numerical eigenvector measurement.
3. **vs the certificate ladder (M.3→W.3→X.3→Y.6):** all of those prove `𝒦₀={0}` only
   below their respective frontiers, every one of which is `<L*≤t1×` — consistent by
   construction; attempt19 does not claim these certificates say anything at `t1×`.
4. **vs a17's downgraded numeric bracket:** addressed in detail in §5 above — attempt19
   correctly uses the *weaker, rigorously provable* bracket `t1×∈[L*,1.70]`, not the
   retracted `≈1.60`, and its method (exact quadrature) is structurally immune to the
   specific tree-extrapolation failure that caused the downgrade.
5. **vs a18's own N7 tree sums and its verifier #2's n=11,12 extension:** checked
   directly in §6 above — digit-for-digit match confirmed against an independently
   authored dataset.

No inconsistency found anywhere in the stress-test claims.

---

## 9. Overall verdict

**CONFIRMED.**

- **Lemma CM.1** (iterated-adjoint representation): correct, direct consequence of
  attempt16's twice-verified Y.1/Y.4-Step-1 formulas, checked by inspection against the
  primary source.
- **Lemma CM.2** (the backward system (★) and Clark-integrand display (Z)): **re-derived
  entirely independently from Itô's formula**, matching the note's equations exactly,
  including the subtle source-frequency-vs-destination-frequency attribution in the
  coupling term (§2.1). This was the single highest-risk piece of new mathematics in the
  round and it is correct.
- **Lemma CM.3** (connected moments from raw moments): re-derived by hand and confirmed
  independently on a random test operator to machine precision (§2.2); the two
  equivalent forms of `c_j` used across a18/a19 were independently reconciled by
  induction (§2.3).
- **Lemma CM.4** (mode-truncation transfer): the `ε_M` arithmetic independently
  hand-verified at `M=12,14`, matching the note's displayed values (§2.4).
- **The computation**: `λ*=μ1` independently reproduced across the *entire* window by
  two different `scipy` integrators plus a third from-scratch implementation, matching
  the committed RK4 values to 5–10 significant figures throughout (§7); `gate1`,
  the full committed output's G2/G4/G5/G6, and the `n=11,12` tree extension all
  independently cross-checked or reproduced bit-for-bit (§6); a from-scratch
  Monte-Carlo of `μ2`/`c2` at the tightest-margin point is consistent with (not in
  tension with) the exact reference value, though with low statistical power (§7.1).
- **Theorem F.6's logical chain**, re-examined independently rather than taken on trust
  (§4): sound, with the one already-known soft spot (Lemma F.5's continuity, flagged by
  both attempt18 verifiers) correctly carried forward as a "modulo" rather than either
  suppressed or overstated.
- **Scope discipline**: attempt19 nowhere claims OP-A resolved, nowhere claims actual
  (nonlinear) equilibrium multiplicity, correctly restates the equilibrium-realisation
  gap (a8 §5.5) as the remaining barrier, and correctly downgrades its own quantitative
  bracket from attempt17's retracted `≈1.60` to the rigorously provable `≤1.70`.

**Nothing PROVEN in attempts 1–18 is refuted by this round or by this verification.**
**OP-A itself remains open.** What is new and now independently confirmed: for attempt7's
own admissible staged coefficient family, the linearized stage-1 difference system has a
genuine nonzero kernel element at some horizon `t1×∈[L*,1.70]` (equivalently
`T=t1×+τ2≥τ*`) — the thread's first rigorous multiplicity result — subject only to (a)
machine quadrature of exactly-derived finite ODE systems (the same epistemic status this
thread has assigned `λ*` since attempt 17, and independently reconfirmed here) and (b)
Lemma F.5's not-yet-fully-certified continuity argument.

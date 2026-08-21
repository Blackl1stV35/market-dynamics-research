# Problem 4, Attempt 25 — adversarial verification #1

**Verdict: CONFIRMED**, exactly at the scope the note itself claims. Attempt 25 does
**not** claim to resolve (CAP), Gap G2, or OP-A. Its own abstract states plainly: "(CAP)
is **not proven and not refuted**"; for Q(c,R) it is reduced, with full proofs, to two
named open sign invariants — (SGN₂): ζ_i ≤ 0, and the strictly weaker (MON_Σ):
s = ∂_y(Ẑ¹+Ẑ²) ≤ 0 — neither of which this round proves. This is category 4 of the
mandate ("genuine partial progress / a new, more precisely located obstruction"), not
category 1 or 2 (no full-closure claim is made anywhere) or category 3 (no counterexample
is claimed). I independently re-derived by hand essentially all of the round's load-bearing
analysis and independently re-executed its exact (non-Monte-Carlo) symbolic checks.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-cap-sign-reduction` (tip `4d5ad87`), branched off
`attempts/problem4-zhat-quasilinear` at the attempt-24-verification-2 commit (`0810e77`).
`git diff --stat` against the parent: 10 new files, 1560 insertions, 0 modifications —
genuinely new content; nothing from attempts 1–24 touched.

## Reading performed, in the mandated order

`attempt21_realizable_slice_rigidity.md` in full (Theorems V.0–V.2, Prop V.3, Cor V.4);
`attempt22_sgn_from_reg.md` in full (Theorem S.1, Cor S.2, Lemma B.1, Lemma W.0);
`attempt23_bernstein_gradient.md` in full (Lemma G.1, Lemma G.4/G.5, Theorem G.6, Cor
G.7–G.9, Gap (REG″)); `attempt24_zhat_second_bernstein.md` in full plus both of its
verification reports (Theorem Z.0, Lemmas Z.1/Z.2/Z.5, Theorem Z.6, Cor Z.7–Z.9, Gap
(REG‴) and (CAP), §8.2's three leads). Then attempt 25's note in full (862 lines) and all
three of its code files.

## Independent hand re-derivation

**Theorem Q.1 (the chart collapse).** Re-derived independently: with χ′=1−2x,
(1−x) − ½χ′ = (1−x) − ½(1−2x) = ½, and mirror x + ½χ′ = ½ — confirms the ζ₁/ζ₂
first-order coefficients of Theorem Z.0's B_i (attempt 24, used as proven) recombine with
the ∂ₓ²→∂_y² chart correction to exactly ±½q², with no remainder. Confirmed
ρ = 1 − χβ(w₁−w₂) = 1 + χβM = N₁ = N₂ at β¹=β²=β directly from the a24 definitions, and
that substituting H₃=0, N_i/ρ=1 into attempt 24's own displayed B₁ = σq(1−x)ζ₁ − χw₁h −
2σX̄(1+χβ²M)/ρ collapses exactly to attempt 25's B₁ = σq(1−x)ζ₁ − 2σX̄ (h≡0 since H₃=0).

**Lemma Q.2 ((η) and its F-bound).** Re-derived ∂τη₁ from ∂_y of (Ẑ_y) using
∂_y(q²) = 2qβδ (q=βD, ∂_yD=δ) by hand: ∂_y[½q²∂_y²Ẑ₁] + ∂_y[½q²∂_yẐ₁] collects to
½q²∂_y²η₁ + (qβδ+½q²)∂_yη₁ + qβδη₁ — matches the note's (η) exactly. Re-checked the
F-bound term by term: |χ′DZ̄|≤4, χD²≤1, |Z̄+xD|≤4, |(1−x)D−Z̄|≤4 (all from Lemma G.1's
D∈(0,2], Z̄∈[−2,2], used as proven), giving |F|≤2β²χ(5+4|η₁|+4|η₂|)≤½β²(5+4|η₁|+4|η₂|)
via χ≤¼ — matches exactly.

**Theorem Q.3 (the round's first headline).** Re-ran the full max-principle arithmetic:
at the interior extremum, |F|≤½β²(5+8(−η₁)) (using |η_j|≤|η₁| under (SGN₂)) =
5/2β²+4β²(−η₁); with λ=8β², (λ−4β²)(−η₁)≤5/2β² gives −η₁≤5/8 exactly, matching the
claimed ⅝. Confirmed the quadratic term's favorable sign (i₀ smaller component, η₁<0 ⟹
δ≤0 ⟹ qβδη₁≥0 ⟹ dropped with correct sign) and that no lower bound on σ, q, or D is used
anywhere — only their evaluation at the extremum, exactly as Remark Q.3′ claims.

**Theorem Q.4 (the round's second headline; the "third Bernstein" pair functional).**
Re-derived the drift-mismatch identity ½q²(η₁∂_yη₁−η₂∂_yη₂) = q²η₁∂_yη₁ at ∂_yΨ=0 by
hand (uses η₂∂_yη₂=−η₁∂_yη₁ from the first-order condition); re-ran the Young step
q²|η|X ≤ ½q²X²+½q²|η|² and confirmed the ½q²X² term cancels the good diffusion term
−½q²X² *exactly* (zero margin there, as the note's own §10.2 item 3 flags — I confirm
this is correct, not an error: the remaining ½q²|η|²≤4β²Ψ is what survives). Re-derived
the source bound |F·s|≤β²(5√Ψ+8Ψ)≤(5/2)β²+(21/2)β²Ψ via 5√Ψ≤5/2+(5/2)Ψ (AM–GM).
Total: λΨ≤5/2β²+(4+21/2)β²Ψ=5/2β²+29/2β²Ψ; λ=17β² forces Ψ≤1 (17−29/2=5/2). All
constants match the note's displayed values exactly, including the cubic term
qβδ²s ≤ 0 under (MON_Σ) being the *only* place that hypothesis is consumed.

**Proposition Q.6 (unconditional tan-barrier).** Solved the ODE independently:
substituting Ȳ=u−½ into Ȳ′=β²(4Ȳ²+4Ȳ+5/2) gives u′=β²(4u²+3/2)=4β²(u²+(a/2)²) with
a=√(3/2); the standard Riccati/tan solution u(τ)=(a/2)tan(2aβ²τ+φ₀), φ₀=arctan(2/a),
reproduces the note's Ȳ(τ) exactly, and τ_∞=(π/2−φ₀)/(2aβ²)≈0.2243/β² checks out
numerically (φ₀≈1.0213, matching the note's 1.02133).

**Corollary Q.7.** ∫₀^τ (5/8)e^{8β²u}du·β² = (5/64)(e^{8β²τ}−1), giving
min D ≥ [½+(5/64)(e^{8β²τ}−1)]⁻¹ exactly as displayed.

No gap, sign error, or missing term found in any of the above — the second most extensive
hand re-derivation I am aware of in this thread (after attempt 24's), matching its
predecessor's care because the arithmetic, while shorter per-theorem, spans four separate
new results.

## Independent code execution

- `python a25_quad_chart.py` fresh (full run, ~6.5 min): output **byte-identical** to
  committed `a25_quad_chart_out.txt` (`diff` clean). All P1–P7 residuals are literal
  symbolic `0` — not Monte-Carlo near-zero — because this round's checks are fully
  on-shell via the quadratic family's closed-form consistency root, with no abbreviation
  of (θ,β) into independent symbols anywhere (stronger than a24's checks, as the note
  claims and I confirm by reading the script: `onshell()` substitutes the actual
  closed-form root `sig_cf = 2χβ/(1+χβM)`, not a symbolic placeholder).
- `grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and all
  three new scripts: clean (only sympy jet-symbol names like `w1xxx`, `sxxx` match "XXX").
- Independently re-ran `a25_sign_probe.py`'s diagnosis logic on the **reference** model
  (not tested by the note's own probe, which covers only the quad model) at Y=24, τ∈{2,4}
  — see finding below.

## A genuine, verified numerics-honesty finding (non-load-bearing)

The note's §8 item 4 claims reference-model trace-tracking ratios "converged across
Y=16/20/24," quoting 1.0059 at τ=4. The actual committed `a25_cap_ref.txt` shows the
Y=24 row gives ratio **1.0070** at τ=4 (not 1.0059) and **1.0202** at τ=2 (not 1.0174),
with `y@sup` jumping from the interior transition-layer location (y≈−10.29, −6.29 at
Y=16/20) to essentially the domain edge (y≈−23.95, −23.71) at Y=24 — a pattern the note
itself diagnoses as a float artifact for the *quad* model (§8 item 7, `a25_sign_probe.py`:
tiny χ amplifying float noise in `zeta = -2 + (1/chi)*dy(q*g)`), but this diagnosis was
not run on the reference model. I wrote a standalone script reusing `a25_cap_numerics.py`'s
`model_ext` to reproduce the reference solve at Y=24 with the same chi-filtered
diagnostic `a25_sign_probe.py` uses for the quad model, and confirmed: at τ=2 the "safe"
(χ≥10⁻⁸) sup|ζ₁| is **10.078** (matching Y=16/20 exactly), while the naive sup at the
domain edge is the spurious 10.106; at τ=4, safe=**49.354** (matching Y=16/20) vs.
naive 49.412 at the edge. **This confirms the artifact is present, unflagged, in the
reference model's own committed Y=24 rows for τ∈{2,4}**, and confirms it is exactly the
mechanism the note names for the quad model. It does **not** change any headline number:
the note's quoted ratios (1.0244/1.0059/1.0024/1.0012) are the artifact-*free* values and
are correct — only the claim "converged across Y=16/20/24" is inaccurate at τ=2,4 (should
read "converged across Y=16/20; the Y=24 grid shows the same deep-tail division artifact
diagnosed for the quad model, confirmed by filtering to resolve to the same value"). This
is presentational, exactly analogous to the "presentational imprecision" attempt 24's two
verifiers flagged without altering that round's verdict; nothing in §§2–7's PROVEN content
depends on it, since all of Theorems Q.1–Q.7 are proven analytically, independent of this
numerical corroboration.

## Citation check

Independently fetched arXiv:2205.00863 (Kagaya–Liu–Mitake, "Quasiconvexity preserving
property for fully nonlinear nonlocal parabolic equations"): confirmed scalar (including
nonlocal) fully-nonlinear setting, matching the note's characterization exactly ("no
analogue for two components coupled through a shared state-dependent diffusion with
opposite-sign drifts"); not load-bearing anywhere, as claimed. arXiv:2206.08334 (Jackson)
and arXiv:1705.08673 (Barles) were already independently verified by both of attempt 24's
verifiers; characterization is unchanged and consistent here.

## Consistency sweep

Independently re-checked: Theorem Q.1(i)'s B_i collapse against attempt 24's own Theorem
Z.0 display (traced above); the claim that (SGN₂)/(MON_Σ) are genuinely new hypotheses,
not silently smuggled equivalents of anything already proven (attempt 22's (SGN):
w₁≤0≤w₂ is a level-0/1 statement about the gradient of u; (SGN₂) is a level-2 statement
about ∂ₓẐ — distinct objects, confirmed by re-reading Lemma Z.1's boundary traces, which
pin ζ_i(0,·)≡−2<0 and the boundary lines but say nothing about the interior sign, exactly
as the note frames it); the claim that attempts 19–20's proven multiplicity crossing lives
off the Markov-realizable branch and is untouched (re-verified against RG.1/RG.3/RG.4's
own statements, not inherited — nothing in §§2–7 quantifies over staged/frozen families).
No contradiction found anywhere.

## What I did not independently complete

I did not re-implement `a25_cap_numerics.py`'s PDE solver from scratch (it reuses attempt
23's twice-verified logit-grid update loop, is explicitly labeled NUMERICAL, and feeds no
PROVEN result) beyond the targeted reference-model tail-artifact check above. I did not
attempt to push (SGN₂) or (MON_Σ) toward a proof myself — outside this verification's
mandate. I did not re-run the asymmetric or Q(2,4) rescaling-guard numerics fresh (spot
consistency-checked their committed figures against the note's §8 claims only).

## Verdict

**CONFIRMED.** Theorem Q.1, Lemma Q.2, Theorem Q.3, Theorem Q.4, Corollary Q.5,
Proposition Q.6, and Corollary Q.7 are all correct — independently re-derived by hand
from primary definitions and cross-checked against fresh, byte-identical code execution
(all P1–P7 residuals exact symbolic zeros, not sampled). Corollaries Q.5/Q.7 and the
failure-map narrowing (F1)/(F2‴) follow correctly given rounds 21–24's twice-CONFIRMED
results. (SGN₂) and (MON_Σ) are genuinely **not proven** — the note's own scope
discipline (§0, §10.1) is accurate and I found no overstatement of what is closed. One
minor, non-load-bearing numerics-honesty gap found and documented above (reference-model
Y=24 deep-tail artifact at τ=2,4, undiagnosed though the identical mechanism is
diagnosed for the quad model). Nothing in attempts 1–24 or their verifications is
refuted. **(CAP), Gap G2, and OP-A remain open in both directions**, exactly as attempt
25 itself concludes.

**Residual open items, carried forward, narrowed once more**: (SGN₂) — the recommended
target, its touching obstruction now isolated to one unsigned linear functional Ω₁;
(MON_Σ) — weaker but the harder invariant to propagate (quadratic touching obstruction);
the φ-route's single unbounded collar coefficient near the boundary; general (non-Q(c,R))
H, untouched by this round's PROVEN content; classical continuation ((REG‴)(i)); Gap
G2-M; non-Markov equilibria; finite-separation multiplicity; Gap G1; N≥3; all of OP-B.

# Problem 4, Attempt 25 — adversarial verification #2

**Verdict: CONFIRMED**, at exactly the scope the note itself claims. Attempt 25 does
**not** claim to resolve (CAP), Gap G2, or OP-A anywhere. Its own abstract states
plainly: "(CAP) is **not proven and not refuted**." For the capped-quadratic family
Q(c,R) it reduces (CAP), with full proofs and explicit constants, to two named open
sign invariants — (SGN₂): ζ_i ≤ 0, and the strictly weaker (MON_Σ): s = ∂_y(Ẑ¹+Ẑ²) ≤ 0
— neither of which is proven this round. This is mandate category 4 (genuine partial
progress / a more precisely located obstruction), not category 1 (full G2/OP-A
closure) or category 2 (a (CAP) counterexample). I worked independently: I performed
essentially all of my hand re-derivation and my own fresh diagnostic script *before*
reading `attempt25_verification1.md` (already committed on this branch when I started),
and compared notes only afterward. My conclusions agree with verifier #1's; the numerics
finding below was found by both of us independently, via different scripts.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-cap-sign-reduction` (tip `4d5ad87`), branched off
`attempts/problem4-zhat-quasilinear` at the attempt-24-verification-2 commit (`0810e77`).
`git diff --stat` against that base: 11 files changed (including verifier #1's own
report), 1733 insertions, **0 modifications** to any file from attempts 1–24.

## Reading performed, in the mandated order

`attempt21_realizable_slice_rigidity.md` in full (Theorems V.0–V.2, Prop V.3, Cor V.4);
the full `attempt22_sgn_from_reg.md` (Theorem S.1, Cor S.2, Lemma B.1, Lemma W.0); the
full `attempt23_bernstein_gradient.md` (Lemma G.1, Lemma G.4/G.5, Theorem G.6, Cor
G.7–G.9, Gap (REG″)); the full `attempt24_zhat_second_bernstein.md` plus both of its
verification reports (Theorem Z.0, Lemmas Z.1/Z.2/Z.5, Theorem Z.6, Cor Z.7–Z.9, Gap
(REG‴), (CAP), §8.2's three leads). Then attempt 25's note in full (863 lines) and all
three of its code files.

## Independent hand re-derivation (before consulting the note's own algebra chain)

I re-derived, from the primary definitions of attempts 22–24, essentially the entire
proof chain and found it correct at every step:

- **Theorem Q.1(i)–(iii).** Confirmed ρ=1−χβ(w₁−w₂)=1+χβM=N₁=N₂ at β¹=β²=β directly;
  substituted H₃=0, N_i/ρ=1 into attempt 24's own Theorem Z.0 display and got exactly
  attempt 25's B₁=σq(1−x)ζ₁−2σX̄ (h≡0). Independently verified the chart-collapse
  algebra (1−x)−½χ′=½ and mirror x+½χ′=½, giving drift exactly ±½q² with no
  remainder. Independently re-derived the (D,Σ) form: ∂τD=½q²(∂_y²D+s) (the source
  cancels in the difference) and σX̄=½β²χD(Σ−χ′D) via Z̄=xẐ¹+(1−x)Ẑ²=½(Σ−χ′D).
- **Lemma Q.2.** Re-derived ∂τη₁ from ∂_y of (Ẑ_y) using ∂_yq=βδ by a *different* route
  than the note's proof (direct product-rule expansion of ∂_y[½q²∂_y²Ẑ₁]+∂_y[½q²η₁]),
  landing on the note's exact (η)-display. Independently re-derived F's closed form by
  expanding ∂_y(χDZ̄) term by term (χχ′DZ̄+χδZ̄+χ²D²+χxDη₁+χ(1−x)Dη₂) and regrouping
  δZ̄+xDη₁+(1−x)Dη₂ into (Z̄+xD)η₁+((1−x)D−Z̄)η₂ — matches the note's F exactly, via
  algebra the note's own proof does not spell out this way. Confirmed the |F|-bound
  term by term (|χ′DZ̄|≤4, χD²≤1, |Z̄+xD|≤4, |(1−x)D−Z̄|≤4).
- **Theorem Q.3.** Re-derived the full three-case maximum principle, including the
  subtle point the note states without full justification: that at the point achieving
  the global max of φ=e^{−λτ}max(−η₁,−η₂), the *active* component i₀ separately attains
  its own spatial max — I verified this from φ(τ₀,x)≥φ(τ₀,x₀) for all x forcing
  −η_{i₀}(τ₀,x)≤−η_{i₀}(τ₀,x₀) (since max(−η₁,−η₂)(τ₀,x)≥−η_{i₀}(τ₀,x) trivially), a
  genuine argument, not an assumption. Verified the one-sided-time-derivative step via
  the standard barrier comparison (g(τ):=−η_{i₀}(τ,x₀)−e^{λ(τ−τ₀)}(−η_{i₀}(τ₀,x₀))≤0
  for τ≤τ₀, =0 at τ₀ ⟹ left-derivative ≥0), valid even though the active branch of the
  max may change for τ<τ₀. Re-derived the arithmetic: (λ−4β²)(−η₁)≤5/2β², λ=8β² ⟹
  −η₁≤5/8.
- **Theorem Q.4.** Re-derived η₁²−η₂²=δs, the drift-mismatch identity
  ½q²(η₁∂_yη₁−η₂∂_yη₂)=q²η₁∂_yη₁ at ∂_yΨ=0, the Young step (confirmed the ½q²X² term
  cancels the good −½q²X² term with *zero margin* — correctly not an error, since what
  survives, ½q²|η|²≤4β²Ψ, is what the proof uses), the cubic qβδ²s≤0 dropped under
  (MON_Σ) — the *only* place that hypothesis enters — and the source bound via
  5√Ψ≤5/2+5/2Ψ. Total λΨ≤5/2β²+29/2β²Ψ, λ=17β² ⟹ Ψ≤1. All constants match exactly.
- **Proposition Q.6 / Corollary Q.7.** Solved Ȳ′=β²(4Ȳ²+4Ȳ+5/2) independently via
  u:=Ȳ+½, u′=β²(4u²+3/2), landing on the same tan-form barrier and
  τ_∞≈0.2243/β². Re-derived Corollary Q.7's ODE comparison
  (m̄′=−β²c(τ)m̄², min D≥[½+β²∫c]⁻¹) via the same first-touching argument, independently.

No gap, sign error, or missing term found anywhere in this chain.

## Independent code execution

- `python a25_quad_chart.py` fresh (7m41s): output **byte-identical** to committed
  `a25_quad_chart_out.txt`. All P1–P7 residuals are exact symbolic zeros — every check
  is fully on-shell via the family's closed-form consistency root, no abbreviated
  symbols anywhere, confirmed by reading the script directly.
- `python a25_cap_numerics.py quadB05` fresh (1m06s) and `... asym` fresh (2m36s):
  both **byte-identical** to their committed `.txt` files. (Verifier #1 did not run
  this script; I ran two of its four configs fresh, independently of them.)
- Cross-validated the β²-rescaling claim (Theorem Q.1(iv)) *numerically*, independent
  of any script in this round: matched my freshly-reproduced `a25_cap_quadB05.txt`
  (β=½, τ∈{2,4,6}) against attempt 24's own already-twice-verified
  `a24_zeta_numerics_out.txt` (Q(1,3), τ∈{0.5,1,1.5}) — `max_z1`, `max χ|ζ|` agree to
  5 digits, and `max σ|ζ|` is exactly half (0.27869 vs 0.55737, 0.20408 vs 0.40817,
  0.16351 vs 0.32702), exactly as the β-scaling of σ=χq=χβD predicts. This is a strong
  cross-round check: a fabricated table would need to reproduce an independently
  verified prior round's numbers under a nontrivial derived transformation.
- `grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and all
  three scripts: clean (only sympy jet-symbol names like `w1xxx`, `sxxx` match "XXX").

## A genuine numerics-honesty finding — found independently, confirms verifier #1

Before reading verifier #1's report, I noticed the reference-model table
(`a25_cap_ref.txt`) shows, at the finest grid (Y=24), `y@sup` jumping from the interior
transition-layer location (y≈−6.3, −10.3 at Y=16/20, τ=2,4) to the domain edge
(y≈−23.7, −23.9) — the exact signature the note itself diagnoses as a deep-tail
float-division artifact for the *quad* model (§8 item 7), but the note's own probe
script only tests the quad model. I wrote a standalone diagnostic (reusing
`a25_cap_numerics.py`'s `model_ext`) applying the same χ≥10⁻⁸ filter to the reference
model at Y=24, τ∈{2,4}, and confirmed: the filtered ("safe") sup|ζ₁| is 10.078/49.354
— matching Y=16/20 exactly — while the unfiltered edge value is the spurious
10.106/49.412. **This is the same finding verifier #1 reports independently**, to the
same digits, via a separately-written script. It affects only the descriptive
`sup|ζ₁|`/boundary-trace ratio diagnostic at τ=2,4 (§8 item 4's "converged across
Y=16/20/24" is accurate at τ=1,6,8 but not at τ=2,4, where the quoted figures are the
Y=16/20 values, silently not the Y=24 grid's own reading) — the primary (CAP)-relevant
χ-weighted diagnostics (max χ|ζ|, max σ|ζ|, min D) are unaffected (identical to 5 digits
across all three grids, since χ-weighting suppresses exactly this artifact). It touches
no PROVEN theorem (Q.1–Q.7 are proven analytically, independent of this corroborating
numerics). Non-load-bearing, presentational — the same category attempt 24's two
verifiers flagged for that round's abstract.

## Citation check

Independently fetched arXiv:2205.00863: confirms scalar/nonlocal fully-nonlinear
quasiconvexity-preservation setting, matching the note's characterization ("no analogue
for two components coupled through a shared state-dependent diffusion with
opposite-sign drifts"); not load-bearing anywhere.

## Consistency sweep

Re-checked that (SGN₂)/(MON_Σ) are genuinely new, level-2 hypotheses distinct from
attempt 22's (SGN) (a level-0/1 statement about w=∂ₓu, not ζ=∂ₓẐ); re-verified from
RG.1/RG.3/RG.4's own statements (not inherited) that attempt 19's proven multiplicity
crossing lives off the Markov-realizable branch and is untouched by anything here.
Re-derived the §7.1 obstruction: at an (SGN₂)-touch, F|_{η₁=0}=−2β²χΩ₁ with
Ω₁=χ′DZ̄+χD²+((1−x)D−Z̄)η₂ (follows directly from the F-display at η₁=0), and confirmed
by hand that under no-bluffing the η₂-coefficient (1−x)D−Z̄ = χ′Ẑ¹−2(1−x)Ẑ² ≥ 0 on
{x≤½}, making that term ≤0 (unfavorable) since η₂≤0 — the note's claim that even
no-bluffing does not close the touching is correct, not merely asserted.

## Verdict

**CONFIRMED.** Theorem Q.1, Lemma Q.2, Theorem Q.3, Theorem Q.4, Corollary Q.5,
Proposition Q.6, and Corollary Q.7 are all correct — independently re-derived by hand
from primary definitions (via routes that sometimes diverge from the note's own proof
path) and independently re-executed to exact/byte-identical agreement. (SGN₂) and
(MON_Σ) are genuinely **not proven**; the note's scope discipline (§0, §10.1) is
accurate throughout — I found no place where the note overstates what is closed for
general H beyond Q(c,R), or implies (CAP)/G2/OP-A has moved. One minor,
non-load-bearing numerics-honesty gap confirmed (reference-model Y=24 deep-tail
artifact at τ=2,4, found independently and matching verifier #1's report exactly).
Nothing in attempts 1–24 or their verifications is refuted. **(CAP), Gap G2, and OP-A
remain open in both directions**, exactly as attempt 25 concludes.

**Residual open items, unchanged from verifier #1**: (SGN₂) — the recommended target,
touching obstruction isolated to the unsigned linear functional Ω₁ (confirmed above);
(MON_Σ) — weaker but harder to propagate (quadratic touching obstruction); the
φ-route's unbounded collar coefficient; general (non-Q(c,R)) H; classical continuation;
Gap G2-M; non-Markov equilibria; finite-separation multiplicity; Gap G1; N≥3; OP-B.

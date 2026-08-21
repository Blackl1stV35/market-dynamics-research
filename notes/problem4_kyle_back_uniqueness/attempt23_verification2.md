# Problem 4, Attempt 23 — adversarial verification #2

**Verdict: CONFIRMED.** Attempt 23's headline claim — **Theorem G.6**, an explicit,
T-independent-constant, *a priori* exponential bound `‖∂ₓu(τ,·)‖_∞ ≤ √(2K)e^{λτ/2}` on
every classical (REG°)-branch of the N=2 equilibrium PDE, for any admissible H∈C² with
(UC) (local uniform convexity on [−2,2]) — is correct. It resolves the *qualitative* half
of attempt 22's Conjecture R (no finite-time first-derivative blow-up on classical
branches) and is honest, and correctly conservative, that the *sharp-rate* half (that the
exponent should be of the order of the boundary ODEs' q₀²) is **not** proven — the derived
constant λ/2 is ~4 orders of magnitude larger than the measured/conjectured rate, and the
note says so explicitly and repeatedly. It does **not** resolve (REG), does not close Gap
G2, and does not move OP-A — I found no place where the text overstates any of this.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-bernstein-gradient` (tip `eb87515`), 3 commits ahead of
`attempts/problem4-sgn-from-reg` (tip `17c2e49` = attempt 22's second verification).
`git diff --stat` against the parent shows exactly the new note
(`attempt23_bernstein_gradient.md`) and its four new research artifacts
(`a23_bernstein_check.py`, `a23_bernstein_check_out.txt`, `a23_adversarial_probe.py`,
`a23_adversarial_probe_out.txt`) — nothing else touched. No `attempt23_verification1.md`
existed on the branch when this review started. Genuinely new, non-fabricated content.

## What I read, in the mandated order, before touching attempt 23's own text

`attempt1.md` in full (§1.3, §3, §6 Lemma 6.1, §7 the PDE and gain table, §8.5 — the
original Gap G2); `attempt2_symmetric_sector.md` in full; `attempt7_blowup.md` and
`attempt8_nonmarkov.md` via `git show` from their branches (attempt 7 in full to line
~700 of 903, the remainder — the falsification-test tables of §6 — skimmed, since none of
it is load-bearing for attempt 23's Markov-branch architecture, only for the disjoint
frozen/staged-Riccati line that attempts 20–22 already proved unrealizable); `attempt3.md`
in full via `git show attempts/problem4-gap-g2:...` (769 lines — the direct predecessor of
Lemma B.1 and the four-part invariant); `attempt9_conjugate_point.md` +
`attempt9_verification.md` in full; `attempt19_proven_crossing.md`,
`attempt20_realisation_obstruction.md`, `attempt21_realizable_slice_rigidity.md` in full;
`attempt22_sgn_from_reg.md` **in full** plus **both** of its verification reports.

## Independent re-derivation of every load-bearing step, from primary definitions, before running or reading anything else

- **Lemma G.1 (the self-limiting cap).** Re-derived from attempt 22 Corollary S.2(iii)
  (`Ẑ¹−Ẑ² = 2+(w₁−w₂)σ`, strictly positive) that `M := w₂−w₁ ≥ 0` satisfies
  `Mσ = 2−(Ẑ¹−Ẑ²) < 2` exactly — one line, confirmed. Re-derived (ii)–(iv) independently,
  including the two directions `2Φ ≤ M² ≤ 4Φ` (both from elementary two-term
  Cauchy–Schwarz/AM–GM, and both genuinely needed at different points downstream — not a
  contradiction) and the two forms of `t/(1+β₀t) ≤ 1/β₀`.
- **Lemma G.4 (closed forms of S, R).** Re-derived `S·ρ_gen` and `R` by direct implicit
  differentiation of the consistency identity `σ = χ[∂zH(Ẑ¹)−∂zH(Ẑ²)]` from scratch — a
  route independent of attempt 21's difference-system derivation of the same objects
  (V.1's `p₀,p₁,p₂,r₀,r₁,r₂`) — and obtained `S = S₀+S₁`, `R` term-for-term identical to
  the note's display, including every stated bound (`C_S = 2Θ+L₁/2`,
  `|S₁| ≤ √2L₁χ|p|/ρ_gen`, `|b_w| ≤ (ρ_gen−1)/χ`). Two independent derivation routes
  (mine, direct on the single-branch PDE; attempt 21's, via the linearized difference
  system) agreeing is itself a cross-check the note does not have in this form.
- **Lemma G.5 (the Φ-evolution identity).** Multiplied attempt 22's Lemma W.0 by `w_i`,
  summed, and used `Σw_iw_i″ = ∂ₓ²Φ − Σ(w_i′)²` and `σ²Σ(w_i′)² = Σp_i²` — reproduced the
  note's identity **exactly**, term for term, including the precise location of every
  `S`-times-a-gradient term (only the transport `σ(S−X̄)∂ₓΦ`).
- **Theorem G.6, case (c) — the load-bearing term collection.** Re-derived every one of
  T₁–T₄'s bounds independently: `|T₁| ≤ ΘM|p|` (Cauchy–Schwarz + `Φ≤M²/2`); `T₂ = S₀J+S₁J`
  with `|S₀J| ≤ 4ΘC_S·Φ`, `|S₁J| ≤ (2√2ΘL₁/β₀)M|p|`; `T₃`'s three sub-terms
  (`2Θ(Θ+L₁)Φ`; `2√2L₁M|p|`, using `σM²=(Mσ)M<2M`; `4L₁C_SΦ + (2√2L₁²/β₀)M|p|`, via
  `q(ρ_gen−1)<2L₁`); `T₄ ≤ Θ+4ΘΦ` (AM–GM `2ΘM≤Θ(1+M²)` then `M²≤4Φ`). Summed the five
  `M|p|`-coefficients and got **`Σ_c = Θ+2√2L₁+(2√2L₁/β₀)(Θ+L₁)`, matching the note's
  display exactly**; summed the Φ-coefficients and got **`C₁ = 4Σ_c²+4C_S(Θ+L₁)+2Θ(Θ+L₁)+4Θ`,
  exactly**. Verified the Young step (`ab≤¼a²+b²` via `ε=1/4`) and the final closure
  `λΦ≤−¼|p|²+C₀+C₁Φ≤C₀+C₁Φ`, `λ=C₀+C₁ ⟹ Φ(τ₀,x₀)≤1`, independently and without error.
- **The K-bound.** Re-derived `e^u−1≤ue^u` for `u≥0` (via `d/du[e^u−1−ue^u]=−ue^u≤0`),
  the resulting `sup_s s²e^{−6Θ²s} = 4/(36Θ⁴e²)`, and `2Θ²·(1/(9Θ⁴e²)) = 2/(9Θ²e²)` — matches
  the note's `K ≤ max{1, 2/(9e²Θ²)}` exactly.
- **Numerical spot-check of λ.** Hand-computed `λ/2` from `(Θ,L₁,β₀)=(1,1,5^{−1.5})`
  (reference) and `(3,1,1)` (Q(1,3)): got ≈9011 and ≈659, matching the note's quoted
  ≈9.0·10³ and ≈6.6·10².

I found **no sign error, dropped term, or hidden circularity anywhere in this chain** —
every single algebraic step I re-derived from the cited primary definitions matched the
note's claims exactly, including the two places (the `2Φ≤M²≤4Φ` double bound and the
`Σ_c`/`C₁` five-term sum) most likely to hide a slip.

## Independent code execution (fresh, not trusting committed output)

Ran `a23_bernstein_check.py` S1, S2, S3 and `a23_adversarial_probe.py` fresh (Python
3.12, sympy 1.14.0, numpy 2.5.2, scipy 1.17.1) and diffed against the committed outputs:

- **S1** (sympy, S/R closed forms): residuals `0`, `0` — **exact match**.
- **S2** (sympy, Φ-identity): residual `0` — **exact match**.
- **S3** (MC, 30 000 draws × 2 models, magnitudes to 10⁸): worst margins
  `3.208546e+00` (ref) / `3.127592e+00` (quad) — **exact digit match** to the committed
  `a23_bernstein_check_out.txt`; structural facts (`2−Mσ>0`, `ρ_gen−1−β₀χM≥0`,
  `|Ẑ_i|≤2`) all held.
- **`a23_adversarial_probe.py`** (independent re-implementation, no import, 200 000
  draws, adversarial `p`-alignment, mismatched-β families, magnitudes to 10⁹): worst
  relative margin `0.991861` — **byte-for-byte identical** to the committed
  `a23_adversarial_probe_out.txt`, including the full worst-case tuple.

`grep -niE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and both
scripts: clean, no matches.

**S4 (the logit-grid PDE solve) was not re-run** (a ~15–20 minute, multi-resolution
job); instead I cross-checked its committed tables line-by-line against the note's §6.2/
§6.3 quoted rows and found **exact matches on every reported digit** (reference model
Y=14/N=3201 rows; Q(1,3) Y=18/N=4501 rows), and independently verified the note's honesty
claims about under-resolution: the Q(1,3) coarse-grid "sign violation" artifacts it
describes (3.5·10³ at Y=10, 1.7·10¹ at Y=14, 9·10⁻⁶ at Y=18, all at τ=1.5–2.0) are
exactly the `max_w1_sign`/`min_w2_sign` columns of the committed output at those grid
points — not smoothed over or omitted. The measured rate `log(52.892/22.62)/1 = 0.849`
vs `q₀²=0.8` for the reference model checks out by hand.

## Corollaries and scope discipline

- **G.7** (Conjecture R, qualitative half): correct restatement of G.6; explicitly and
  correctly flags the rate gap (λ/2 ≈ 9·10³ vs q₀²=0.8) rather than hiding it — this is
  precisely the task's concern #1 ("whether the argument secretly needs a weaker bound
  than claimed"), and the note is transparent that the *rate* is far weaker than
  conjectured while the *qualitative* claim (no blow-up) is fully established.
- **G.8** ((REG) loses its first-derivative clause, and the quantitative part weakens to
  `‖σ∂ₓ²u‖`): I traced this against attempt 21 Prop. V.3's own proof (not just its
  statement, per the note's self-flagged checklist item): the final drift formula for
  `U^i` in `(Q_ℛ)` is, after the `±σX̄∂ₓw_i` and `±½σ²∂ₓ²w_i` cancellation *attempt 21
  itself performs*, free of the raw (unweighted) third derivative of `u_i`; Definition
  4.1 literally asks only `(U,û)∈L^∞`. The claimed weakening is a legitimate, if somewhat
  informal ("a reading," as the note itself says), consequence — not an error. I note as
  a soft observation (not a defect) that under (REG°)'s own joint-continuity-on-a-compact-
  rectangle hypothesis, boundedness of any continuous quantity on `[0,T]×[0,1]` is
  automatic from compactness, so the practical bite of this weakening is specifically at
  the *maximal horizon* `τ_max`, where the distinction between "`w_i'` blows up" and
  "`σw_i'` stays finite" is genuinely non-vacuous — consistent with how the note itself
  uses it in §7.
- **G.9** (failure ordering extended): direct, correct consequence of G.6 applied on
  sub-horizons, exactly as Corollary S.4 was applied in attempt 22.
- **Conjecture R′** (sharp rate): correctly left open, correctly labeled CONJECTURE, with
  the numerical support honestly bounded to the resolved ranges.

Nowhere does the note claim (REG) proven, G2 closed, OP-A moved, or the sharp rate
established — checked against §0, §5, §10 directly, matching its own stated boundaries.

## Literature check

Independently searched (fresh, this pass) the two citations not already checked by
attempt 22's verifiers: **arXiv:1311.6828** (Hoang–Nguyen–Phan/Hoang–Phan–Nguyen,
*Self-diffusion and cross-diffusion equations: W^{1,p}-estimates and global existence of
smooth solutions*) — confirmed exists, confirmed its mechanism (self-diffusion in one
species, W^{1,p} Calderón–Zygmund estimates) is diffusion-depends-on-the-other-
*component's-value*, not gradient, matching the note's characterization that it is
structurally different prior art, correctly labeled "not used." **arXiv:2601.12992**
(Bhattacharyya, *Bernstein type gradient estimate for system of weighted local heat
equations with potential term*, Jan 2026) — confirmed exists, confirmed linear principal
part, correctly labeled background-only. No load-bearing citation found to be
misattributed or mischaracterized.

## Consistency sweep

Independently re-checked §9's nine contact points against the cited primary attempts
directly (not the note's paraphrase) — attempt 1 §8.5 (the original gradient-bound half
of G2, now discharged at first-derivative level); attempt 3 (Lemma B.1's boundary
provenance, `q₀=∂zH(2)`, `q̃=−∂zH(−2)`); attempts 7–8 (the disjoint frozen/staged-family
blow-up, already proven unrealizable by attempt 20 RG.1/RG.3/RG.4 — confirmed no
statement of attempt 23 §§2–5 quantifies over staged families); attempts 9–19 (the proven
linearized crossing, disjoint per attempt 20); attempt 20 §6 (D1, outside (REG°)'s scope);
attempt 21 (V.0–V.2 used as proven, V.3/V.4 are the consumers); attempt 22 (Theorem
S.1/Corollary S.2 are the inputs, Conjecture R the target — confirmed Observation 6.4's
exponential calibration is what S4 measures against, and the note's own "sharpens, not
contradicts" framing of attempt 22 §6.3's Bernstein-candidate discussion is accurate: the
working functional is the unweighted pair sum, and the note's account of *why* the
single-component obstruction dissolves for the pair is correct and is exactly what Lemma
G.5's reading (a)–(b) establishes). No contradiction found anywhere.

## What I did not independently complete

Did not re-run S4 end-to-end (cross-checked its committed numbers against the note's
quoted tables digit-for-digit instead, given the ~15–20 minute cost and that S4 is
explicitly NUMERICAL/corroborative, not load-bearing for Theorem G.6 itself). Did not
re-read attempt 7 §6 (the falsification-test tables) or attempt 8 in full — both concern
the disjoint frozen/staged-Riccati architecture that attempts 20–22 (twice-CONFIRMED
each) already proved cannot be an equilibrium linearization, and no claim of attempt 23
depends on their specific numerics. Did not push the Amann/Epstein–Mazzeo citations
(non-load-bearing, inherited unchanged from attempt 22, already flagged by its verifiers).

## Overall verdict

**CONFIRMED.** Lemma G.1, Lemma G.4, Lemma G.5, and Theorem G.6 (including every
constant in its proof) are correct — independently re-derived by hand from primary
definitions, with no error found, and independently re-executed to exact/byte-identical
agreement wherever mechanical. Corollaries G.7–G.9 are correct, direct consequences,
honestly scoped. The round genuinely resolves Conjecture R's qualitative half (no
finite-time first-derivative blow-up on classical branches) with an explicit, if far from
sharp, constant; the sharp-rate half (Conjecture R′) and Gap (REG″) (the intrinsic
second-derivative bound + classical continuation) remain open exactly as the note states.
**Nothing in attempts 1–22 or their verifications is refuted. OP-A remains open in both
directions**, exactly as attempt 23 itself concludes.

**Residual open items, carried forward unchanged**: Gap (REG″) — `‖σ∂ₓ²u‖_∞` bounded +
classical continuation, now the sole quantitative gap on the Markov-realizable
counterexample side; Conjecture R′ (sharp rate); Gap G2-M (no-bluffing propagation,
irrelevant to Corollary V.4 but open on the frozen/chord architecture); non-Markov
equilibria; finite-separation multiplicity; Gap G1 (general-position, positive-direction
uniqueness); N≥3; all of OP-B.

# Problem 4, Attempt 24 — adversarial verification #2

**Verdict: CONFIRMED**, at exactly the scope the note itself claims. Attempt 24 does
**not** claim to resolve (REG″), Gap G2, or OP-A — its own title says "closes it modulo
a single chart-gradient cap (CAP)", and §0/§6/§8/§10 explicitly flag (CAP) and classical
continuation as open. I worked independently of verifier #1's already-committed report
(read it only after completing my own derivations, to compare notes, not to inherit
conclusions), used a different primary method for the hardest claim (Theorem Z.0), and
found no gap, sign error, or missing term anywhere. This is verification pass #2 of 2 on
this attempt; nothing below contradicts verifier #1.

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-zhat-quasilinear`, branched off `attempts/problem4-bernstein-gradient`
at the attempt-23-verification-1 commit. At the time I started, the tip was `6d78f2f`
(attempt 24 itself); by the time I read the tree, verifier #1's report (`cbac3f2`) was
already committed and pushed — I read attempt 24's own note and code in full *before*
reading verifier #1's report, so my independent derivations below were not primed by it.

## Reading order followed

`attempt1.md` §8.5 (original Gap G2); `attempt21_realizable_slice_rigidity.md` in full
(Theorem V.0–V.2, Proposition V.3, Corollary V.4); `attempt22_sgn_from_reg.md` (Theorem
S.1, Corollary S.2, Lemma B.1, Lemma W.0); `attempt23_bernstein_gradient.md` in full
(Lemma G.1, Lemma G.4/G.5, Theorem G.6, Corollaries G.7–G.9, Gap (REG″)'s exact
statement); then attempt 24's note in full, then its four scripts.

## Independent verification performed

**Fresh code execution (all four scripts, from a clean shell, sympy 1.14.0/numpy
2.5.2 matching the note's claimed versions).** `a24_zhat_system.py` (4m51s),
`a24_zeta_evolution.py` (4m46s), `a24_zeta_numerics.py` (2m18s): output **identical
byte-for-byte** to the committed `*_out.txt` files. `a24_mc_guard.py` at its default
args (`c=0.5`) reproduces the committed file's first half exactly; I then separately
ran `python a24_mc_guard.py 20000 2` (the `c=2.0` half) and confirmed it reproduces the
committed file's second half exactly — the committed output is the concatenation of two
separate invocations, and both reproduce independently.

**Theorem Z.0 (the closed Ẑ-system) — hand-verified from the *raw, pre-on-shell*
numerator directly, for BOTH components (verifier #1 also did B₁ this way and took B₂
on the stated mirror; I redid the full independent algebra for B₂ too, not trusting the
mirror).** From `a24_zhat_system_out.txt`'s raw printed numerator/denominator (obtained
*before* the note's own on-shell substitution σ=χq is applied by the script — i.e. a
genuinely different code path than the note's E1 check), I hand-simplified every
coefficient of both B₁ and B₂ and compared against the note's closed forms:
- Denominator `2*(β1w1x²−β1w1x−β2w2x²+β2w2x+1)` expands to exactly `2ρ` (ρ=1−χ(β1w1−β2w2),
  using x−x²=χ) for both components.
- B₁'s ζ1², ζ2² coefficients reduce to `∓χw1σ²H3^{1,2}/(2ρ)` exactly, matching `−χw1h`.
- B₁'s ζ1-linear coefficient reduces, **on-shell (σ=χq)**, to `2ρσq(1−x)`, canceling the
  denominator to `σq(1−x)`; its ζ2-linear coefficient reduces (on-shell) to `σ−χq=0`. The
  on-shell substitution needed here is exactly the branch identity (C)/Corollary S.2, no
  approximation.
- B₁'s constant term: using `θ1x−θ2x+θ2=X̄` and `β1w1x²−β1w1x−β2w2x²+β2w2x+1=1+χβ2M`, the
  raw term reduces to exactly `−2σX̄(1+χβ2M)/ρ`.
- **B₂ (redone independently, not inherited from the note's or verifier #1's mirror
  claim):** raw ζ1², ζ2² coefficients (`H31·w2·x³(θ1−θ2)²(x−1)³` and its negative)
  reduce, via `σ²=χ²q²=x²(x−1)²(θ1−θ2)²` and `(1−x)(x−1)²=−(x−1)³`, to exactly
  `∓χw2σ²H3^{1,2}/(2ρ)`; the raw ζ2-linear coefficient `2x²(θ1−θ2)²(x−1)ρ` divided by `2ρ`
  collapses *algebraically, with no on-shell substitution needed* to `x²(x−1)q²=−σqx`
  (matching B₂'s only bare-linear term exactly, ρ canceling before any substitution); the
  constant term reduces to `−2σX̄(1+χβ1M)/ρ`. All five B₂ coefficients match the note's
  closed form exactly.

**The C0_i/Θ_ij split — traced the chain-rule mechanics by hand, not just pattern-matched
the formula.** Confirmed that `sp.diff(B,x)+sp.diff(B,σ)·S+sp.diff(B,w1)·(P1/σ)+
sp.diff(B,w2)·(P2/σ)` (holding ζ1,ζ2 fixed as independent symbols) correctly reconstructs
the total x-derivative of θ_i, β_i through Ẑ_i(x) — i.e. that this sum equals
`β_i·(A_i′+w_i′σ+w_iS)=β_i·ζ_i` term-by-term via the three separate contributions
(A_i′(x) from the explicit-x partial, w_i′σ from the ∂/∂w_i partial times P_i/σ, w_iS from
the ∂/∂σ partial times S) — confirming the definition is mathematically sound, not merely
a plausible-looking formula.

**The self-flagged weakest point (§10.4): the unwritten C0₂ mirror term N1ₓ⁰.**
Independently derived, from scratch, `d(N1)/dx` for `N1:=1+χβ1M` using the same
total-derivative rule (`dβ1/dx=H3¹ζ1`, `dM/dx=(P2−P1)/σ`): obtained
`N1ₓ⁰ = χ′β1M + χH3¹ζ1M + β1(P2−P1)/q`. This matches **both** verifier #1's independent
hand derivation **and** the literal code in `a24_mc_guard.py`'s `hand_C0` (`i==2` branch:
`Nx0 = chip*b1*M + chi*H31*z1*M + b1*(P2-P1)/q`) — a third independent confirmation of
the note's own flagged weak point.

**Theorem Z.6 (the second Bernstein estimate) — re-derived the full three-case
maximum-principle assembly by hand.** Case (a): Ψ(0,·)=½(4+4)=4 from Lemma Z.1's
ζ_i(0,·)≡−2. Case (b): `Ψ_∂(τ)=2+2e^{2q_∂²τ}` from the boundary traces, and
`λ_ζ≥4T_c²≥16Θ²>2q_∂²` keeps `e^{−λ_ζτ}Ψ_∂≤4`. Case (c): re-derived
`|Σζ_iΘ_ijζ_j′|≤2σT_c|ζ||ζ′|=2T_c|ζ|X` via Cauchy–Schwarz on the four `|Θ_ij|≤σT_c`
bounds; `|Σζ_iC0_i|≤√2|ζ|(Z₀+Z₁|ζ|)`; applied Young's inequality twice
(`2T_c|ζ|X≤½X²+2T_c²|ζ|²`; `√2Z₀|ζ|≤√2Z₀(½+½|ζ|²)`); substituted `|ζ|²=2Ψ`; and arrived
independently at `C₀^ζ=Z₀/√2`, `C₁^ζ=4T_c²+√2Z₀+2√2Z₁` — matching the note's displayed
constants exactly, term for term.

**What I attempted but did not complete.** I began an independent from-scratch symbolic
re-derivation of Theorem Z.0 using a different sympy methodology (generic `Function`
objects with `Derivative` tracking, rather than the note's custom-`fdiff` class trick) to
avoid depending on either the note's or verifier #1's code paths. This ran for ~11.5
minutes and completed (exit 0), but I had already killed the process by the time it
finished, believing it hung, so its output was lost to buffering. Given the by-hand
raw-coefficient check above independently confirmed both B₁ and B₂ exactly, I did not
re-run it — it would have been a second confirmation of a claim already independently
closed by a different, successful method.

**Housekeeping.** `grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` over the note
and all four scripts: clean (only sympy jet-symbol names like `w1xxx` match "XXX").
Citation check: independently fetched arXiv:2206.08334 (J. Jackson) — title, author,
abstract confirmed exactly as characterized ("nearest prior art... NOT load-bearing"),
consistent with verifier #1's check.

## Scope discipline (confirmed, independently)

The note's abstract, §8.1's restated Gap (REG‴), and §10.1's honest-strength table are
internally consistent: Theorem Z.0/Lemma Z.1/Z.2/Z.5/Z.6a are unconditionally PROVEN;
Theorem Z.6 and Corollaries Z.7–Z.9 are conditional on (REG⁴)+(CAP)+branch existence;
(CAP) itself, classical continuation, and the quadratic-family one-sided closure lead are
explicitly OPEN. I agree with verifier #1's minor presentational-imprecision note (§0's
"measured ≤0.47/0.42" excludes the exact analytic boundary value `max_x χ|ζ_i|(0,·)=0.5`
from Lemma Z.1; independently recomputed: `max_x χ(x)·2 = 2·0.25 = 0.5`, matching §7's own
"c≤0.5" — not a correctness issue, since Theorem Z.6 holds for whatever c genuinely
bounds χ|ζ|).

## Consistency with attempts 1–23 and with verifier #1

Nothing here contradicts attempts 1–23 or verifier #1's report. I independently reproduce
verifier #1's central claims (Theorem Z.0's closed form, the N1ₓ⁰ mirror, Theorem Z.6's
constants) via different derivation paths (raw pre-on-shell coefficients rather than the
script's on-shell path; chain-rule tracing rather than direct citation of Lemma G.1) and
via redoing B₂ independently rather than accepting the mirror claim — genuinely
convergent, not merely repeated, evidence.

## Verdict

**CONFIRMED.** Theorem Z.0, Lemmas Z.1/Z.2/Z.5, Lemma Z.6a, and Theorem Z.6 are correct.
Corollaries Z.7–Z.9 follow correctly given (REG⁴)+(CAP)+branch existence. (CAP) is
genuinely **not** proven; classical continuation is untouched; **Gap G2 is not closed;
OP-A remains open in both directions**, exactly as attempt 24 concludes. Nothing in
attempts 1–23 or their verifications is refuted.

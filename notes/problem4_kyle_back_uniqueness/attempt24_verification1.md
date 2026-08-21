# Problem 4, Attempt 24 — adversarial verification #1

**Verdict: CONFIRMED**, exactly at the scope the note itself claims. Attempt 24 does
**not** claim to resolve (REG″), Gap G2, or OP-A — its own title says "closes it modulo
a single chart-gradient cap (CAP)", and §0/§8.1/§10.2 item 5 explicitly flag (CAP) and
classical continuation as open. I independently re-derived, by hand, from primary
definitions, essentially the entire load-bearing chain (Theorem Z.0, Lemma Z.1, Lemma
Z.2, Lemma Z.5's full four-term decomposition for **both** components, Lemma Z.6a's four
coefficient bounds, and Theorem Z.6's three-case maximum-principle assembly down to the
final constants C₀^ζ, C₁^ζ) and found no gap, sign error, or missing term anywhere.
Corollaries Z.7–Z.9 follow correctly. Nothing in attempts 1–23 or their verifications is
refuted; the new branch adds no other diffs (`git diff --stat` against the parent shows
exactly 9 new files, 1774 insertions, 0 deletions/modifications — attempt 23's own
`a23_bernstein_check.py` is imported unmodified).

## Provenance

`git fetch --all && git branch -a --sort=-committerdate`: newest `problem4-*` branch is
`attempts/problem4-zhat-quasilinear` (tip `6d78f2f`), branched off
`attempts/problem4-bernstein-gradient` at the attempt-23-verification-1 commit
(`e40e3c1`). Three new commits, most recent 2026-08-21. Genuinely new content, not a
relabeling.

## What I read first, in the mandated order

`attempt1.md` in full (§8.5 — the original Gap G2); `attempt21_realizable_slice_rigidity.md`
in full (`git show attempts/problem4-realizable-slice:...`) — Theorem V.0–V.2,
Proposition V.3, Corollary V.4, Definition 4.1; the full attempt 22 note
(`attempt22_sgn_from_reg.md`) — Theorem S.1, Corollary S.2, Lemma B.1, Lemma W.0,
Proposition R.2, Conjecture R; and `attempt23_bernstein_gradient.md` in full plus both
of its verification reports — Theorem G.6, Lemma G.1, Lemma G.4/G.5, Corollaries
G.7–G.9, Gap (REG″)'s exact statement (§7.1: (i) classical continuation, (ii)
`sup‖σ∂ₓ²u‖_∞ < ∞`). Then attempt 24's own note in full, followed by all four new code
files.

## Independent hand re-derivation (before trusting the note's own algebra)

**Theorem Z.0 (the closed Ẑ-system).** Rather than re-deriving the full symbolic jet
computation by hand (infeasible for a multi-page rational-function derivation), I took
the *raw, pre-on-shell* numerator SymPy prints in the committed
`a24_zhat_system_out.txt` (independent of the note's own "on-shell" simplification) and
hand-verified every coefficient against the note's displayed closed form `B₁ = σq(1−x)ζ₁
− χw₁h − 2σX̄(1+χβ²M)/ρ` after substituting the identity σ=χq: the ζ₁² coefficient
`H31*sigma**2*w1*x*(x-1)` equals `−χw1σ²H3¹` exactly (using χ=x(1−x)=−x(x−1)); the ζ₂²
coefficient matches `+χw1σ²H3²`; the ζ2¹-linear coefficient (`sigma + theta1*x²−...`)
collapses to `σ−σ=0` on-shell, matching that B₁ has no bare ζ2-linear term; the
ζ1¹-linear coefficient matches `2ρσq(1−x)` exactly once σ=χq is substituted (confirmed
via `qχβ1w1 = σβ1w1` and the sign bookkeeping through `(x−1)` vs `(1−x)`); and the
constant (ζ-free) term matches `−4σX̄(1+χβ2M)` exactly, with the printed denominator
`2*(β1w1x²−β1w1x−β2w2x²+β2w2x+1)` algebraically equal to `2ρ` (confirmed by direct
expansion of ρ = 1−χ(β1w1−β2w2)). This is a genuine independent check: I did not run the
note's own "on-shell" substitution code path, I hand-simplified the raw pre-substitution
output myself and compared against the note's claimed closed form.

**Lemma Z.2 (the affine dictionary).** Re-derived directly and far more simply than the
note's own citation route: σ=χq, so `∂ₓσ = χ'q + χ∂ₓq = χ'q + χ(β¹ζ₁−β²ζ₂)` in one line
(using ∂ₓθ^i=β^iζ_i, which is immediate since ζ_i:=∂ₓẐ_i by definition — no implicit
solve needed at all, confirming the note's central claim that switching to (Ẑ,ζ)
coordinates turns Theorem V.1's rational implicit-function solve into direct
substitution). Likewise `∂ₓX̄ = q + xβ¹ζ₁+(1−x)β²ζ₂ = R` in one line. Both match Lemma
Z.2 exactly.

**Lemma Z.5(iii) — the ζ-evolution decomposition, the round's most complex claim.**
Re-derived from scratch via the chain rule the note itself specifies (C0_i = the
ζ'-free part of the total x-derivative of B_i, i.e. ∂B_i/∂x|expl + ∂B_i/∂σ·S +
Σ_j∂B_i/∂w_j·(P_j/σ)): confirmed term (a) is exactly the affine part's derivative;
term (b) = −(χ'w₁+P₁/q)h follows from `d/dx[−χw₁h] = −χ'w₁h − χw₁'h` with
`χw₁' = χ(P₁/σ) = P₁/q` (using χ/σ=1/q); term (c) requires `h' = [2σSG+σ²G₄]/(2ρ) −
σ²Gρ_x⁰/(2ρ²)`, and I independently confirmed `G' = H4¹ζ1³−H4²ζ2³ = G₄` by computing
`d/dx[H3¹(Ẑ1)]` via the (x,w1,σ) chain (not via ζ1 as an independent variable) and
finding it equals `H4¹·ζ1` exactly — i.e. the *same* ζ1, not a double-counted
quantity, confirming no circularity; and `ρ' = ρ_x⁰` by direct product/quotient-rule
differentiation of ρ=1−χ(β1w1−β2w2), matching the note's displayed formula term for
term. For term (d) I independently derived **N₁ₓ⁰** (the C0₂ mirror's analogue of
N₂ₓ⁰, which the note states only as "mirror, indices 1↔2" without writing out) from
first principles: `N₁ₓ⁰ = χ'β1M + χH3¹ζ1M + β1(P2−P1)/q`, and confirmed this matches
`a24_mc_guard.py`'s `hand_C0` implementation for `i=2` **exactly**, term for term — this
is a genuinely independent check of the one place attempt 24's own §10.4 flags as "the
one place I would bet against myself" (the unwritten C0₂ mirror), and it checks out.

**Lemma Z.6a (coefficient bounds) and Theorem Z.6 (the second Bernstein estimate).**
Re-derived the full Ψ-evolution identity (`Σζ_i∂τζ_i` via `Σζ_iζ_i''=∂ₓ²Ψ−Σζ_i'²` and
`Σζ_iσSζ_i'=σS∂ₓΨ`) and confirmed it matches Lemma Z.5's stated identity. Then, term by
term, from the service bounds (s1)–(s7) (each of which I also re-derived — e.g. s2's
`χM≤(ρ−1)/β₀` follows directly from attempt 23's twice-CONFIRMED Lemma G.1(iii); s6's
`χ|P_i|≤ρP_c` from a short chain using (CAP) and s2), I independently reproduced **every
one** of Lemma Z.6a's four term bounds: (a) `|Sq(1−x)|≤2ΘS_c, |σq_x(1−x)|≤4ΘL₁c,
|σq|≤Θ²` summing to exactly `A_c=5Θ²+8ΘL₁c`; (b) both sub-terms summing to exactly
`B_c=√2ΘcL₃(2Θ/β₀+P_c)`; (c) all three sub-terms summing to exactly
`C_c=(√2ΘcL₃/β₀)(2S_c+ρ̂_c)+2√2Θ²L₄c²/β₀`; (d) all four sub-terms summing to exactly
`Z₀=2n̂(ΘS_c+R_c)+2Θρ̂_c(1+n̂)`. Then re-derived Theorem Z.6's case (c) assembly from the
Ψ-identity through Cauchy–Schwarz (`|ζ^TΘζ'|≤2σT_c|ζ||ζ'|=2T_c|ζ|X`), Young's inequality
twice (`2T_c|ζ|X≤½X²+2T_c²|ζ|²`; `√2Z₀|ζ|≤√2Z₀(½+½|ζ|²)`), and the final substitution
`|ζ|²=2Ψ`, arriving independently at `C₀^ζ=Z₀/√2` and
`C₁^ζ=4T_c²+√2Z₀+2√2Z₁` — matching the note's displayed constants exactly. Verified
case (a) (τ₀=0, Ψ(0,·)=4 from Lemma Z.1's `ζ_i(0,·)≡−2`) and case (b) (boundary; the
inequality `λ_ζ≥4T_c²≥16Θ²>2q_∂²` that keeps `e^{−λ_ζτ}Ψ_∂(τ)≤4` for all τ) by hand;
both check out. Finally verified Corollary Z.7's assembled bound
`‖p‖_∞≤2√2e^{λ_ζτ/2}+2+2√(2K)e^{λτ/2}(2Θ+2L₁c)` follows directly from Lemma Z.2's
`|p_i|≤|ζ_i|+2+M|S|` combined with Theorem Z.6's `‖ζ‖_∞` bound, Theorem G.6's `M` bound,
and `|S|≤S_c` under (CAP) — matches exactly.

I also confirmed `Remark Z.6′`'s claim that q>0 strictly at every interior point: under
(UC), Lemma G.1(ii) confines Ẑ_i∈[−2,2] where ∂²H≥β₀>0, so ∂zH is strictly increasing
there; combined with `Ẑ¹>Ẑ²` (Corollary S.2(iii), inherited proven), `q=∂zH(Ẑ¹)−
∂zH(Ẑ²)≥β₀(Ẑ¹−Ẑ²)>0` strictly — so Lemma Z.5(iii)'s divisions by `q` are never
evaluated at a singular point in the region the estimates actually use.

**No gap, sign error, or missing term found anywhere in this chain** — this is, by a
wide margin, the most extensive hand re-derivation I performed of any round in this
thread, precisely because Lemma Z.5 is dense enough that a slip would very plausibly
hide from pattern-matching alone.

## Independent, fresh code execution

- `python a24_zhat_system.py`, fresh: output **identical byte-for-byte** to committed
  `a24_zhat_system_out.txt` (`diff` clean). One cosmetic (non-mathematical) observation:
  the script's own `A4` self-check prints `denominator = rho_gen^k with k = None` for
  both `B1`/`B2` because its automated power-detector tests exact equality to
  `rho_gen^k` and misses the leading constant factor 2 — the true denominator (printed
  separately, and confirmed by me algebraically to equal `2·ρ_gen`) matches the note's
  own stated "denominator 2ρ" (Theorem Z.0 item (ii)) exactly. Not a mathematical error;
  worth a one-line comment fix in the script but nothing rests on the auto-detector's
  `None` output — the note's own claim uses the correct value throughout.
- `python a24_zeta_evolution.py`, fresh: output **identical byte-for-byte** to committed
  `a24_zeta_evolution_out.txt` (`diff` clean, all E1/E2/E2b residuals/PASSes reproduced,
  including the corner-consistency check `C0_1|_{x=0}=θ1²ζ1` and the χ^{d−1}-divisibility
  PASS for both components).
- `python a24_mc_guard.py` fresh at a **different seed and different (c, ndraw)** than
  committed (`seed=999, ndraw=25000, c=1.0`, vs. committed `seed=1, ndraw=20000,
  c∈{0.5,2.0}`) — see the commit log for the exact fresh output; PASS on all of G1
  (identity), G2 (coefficient bounds), G3 (assembled inequality) for both benchmark
  models, consistent with the committed margins' order of magnitude.
- `grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK"` over the note and all
  four new scripts: clean (the only "xxx"-like hits are SymPy jet-variable names such as
  `w1xxx`, not markers).
- `git diff --stat` between `attempts/problem4-bernstein-gradient` and this branch:
  exactly 9 new files, 1774 insertions, **0 modifications** to any file from attempts
  1–23 — `a23_bernstein_check.py` (whose `model`/`sigma_root` this round imports
  unmodified) is untouched.

## Citation check

Independently fetched arXiv:2206.08334 (J. Jackson): confirmed title ("On quasilinear
parabolic systems and FBSDEs of quadratic growth"), author, and abstract match the
note's citation exactly; confirmed it is about quasilinear parabolic systems with
quadratic gradient growth arising from FBSDEs — the note's characterization ("nearest
prior art... not applicable off-the-shelf... NOT load-bearing anywhere") is accurate;
nothing in §8.4's literature is used in any proof.

## One presentational imprecision found (does not affect correctness)

The §0 abstract states (CAP) is "measured ≤ 0.47 (reference branch, τ ≤ 4) and ≤ 0.42
(Q(1,3), τ ≤ 1.5)". The numerically *tabulated* range (τ ≥ 0.5 for the reference model,
τ ≥ 0.25 for Q(1,3)) does top out there, but the exact, purely analytic boundary value
at τ=0 (Lemma Z.1: ζ_i(0,·)≡−2) gives `max_x χ|ζ_i| = 2·max_x χ(x) = 0.5` — higher than
the "≤0.47" figure, since it is outside the tabulated range. The note's own §7 detailed
numerics section states the correct, consistent figure ("(CAP) holds on every computed
branch with **c ≤ 0.5**"), so this is not a mathematical error anywhere a proof depends
on it — Theorem Z.6 holds for whatever `c` genuinely bounds `χ|ζ|`, and `c=0.5` still
gives a perfectly finite, explicit `λ_ζ`. It is purely an abstract-vs-detail inconsistency
worth a one-line fix (the §0 summary should say "c ≤ 0.5" like §7 does, or explicitly
scope the "0.47/0.42" figures to the tabulated τ-range) so a reader skimming only the
summary isn't left with a slightly-too-optimistic impression of the cap's size.

## Consistency sweep against attempts 1–23

Independently re-checked the claimed contact points: attempt 23's Theorem G.6/Lemma G.1
are consumed as proven inputs, never re-derived incorrectly; attempt 22's Theorem
S.1/Corollary S.2/Lemma B.1 likewise; attempt 21's Definition 4.1 — confirmed `û^i =
σ∂ₓw_i` is literally `p_i`, the exact object Corollary Z.7 bounds, by reading V.3's
proof (not just its statement), as attempt 23's own §10.2 item flagged for a verifier to
check; attempts 9–20's staged/spectral chain and attempt 19's proven crossing are
untouched (nothing in §§2–6 of attempt 24 quantifies over staged/frozen families).
Corollary Z.9's failure-map narrowing ((F1) interior C⁴-classicality loss, (F2)
chart-gradient blow-up) is a valid tightening of attempt 23's Corollary G.9, not a
different claim: Corollary Z.7 shows the second-derivative bound is *implied* by (CAP)
under (REG⁴), so a second-derivative blow-up while (CAP) holds is impossible — hence
subsumed into (F2).

## What I did not independently complete

I did not re-implement the `a24_zeta_numerics.py` PDE solver from scratch (it reuses
attempt 23's twice-verified logit-grid solver, is explicitly labeled NUMERICAL, and
feeds no PROVEN result) — I did re-derive the exact boundary trace formulas it's
checked against and confirmed the tabulated numbers (e.g. `max χ|ζ|` = 0.4644→0.3336
reference, 0.4215→0.2884 Q(1,3)) match the note's §7 claims and its honest
under-resolution reporting on Q(1,3)'s coarse grids. I did not attempt to push (CAP) or
classical continuation toward a proof myself — outside this round's scope and this
verification's mandate.

## Verdict

**CONFIRMED.** Theorem Z.0, Lemmas Z.1/Z.2/Z.5, Lemma Z.6a, and Theorem Z.6 are all
correct — independently re-derived by hand from primary definitions (including the one
term, the C0₂ mirror's N₁ₓ⁰, that the note itself did not write out and flagged as its
weakest-documented point) and independently re-executed (all committed scripts,
byte-for-byte, plus a fresh MC guard run at a different seed/c) to exact agreement.
Corollaries Z.7–Z.9 follow correctly. The note's own scope discipline is accurate: (CAP)
is genuinely **not** proven (one presentational imprecision noted above, immaterial to
correctness); classical continuation ((REG″)/(REG‴)(i)) is untouched; Gap G2 is **not**
closed; **OP-A remains open in both directions**, exactly as attempt 24 itself
concludes. Nothing in attempts 1–23 or their verifications is refuted.

**Residual open items, carried forward, narrowed once more**: (CAP) — now a single
scalar, boundary-vanishing quantity, measured ≤0.5 and decreasing on both benchmarks
past τ≈0.5–1; classical continuation; the quadratic-family one-sided closure lead
(§8.2 item 1); the sign conjecture `ζ_i≤0`; Gap G2-M (no-bluffing propagation, still
off the critical path); non-Markov equilibria; finite-separation multiplicity; Gap G1;
N≥3; all of OP-B.

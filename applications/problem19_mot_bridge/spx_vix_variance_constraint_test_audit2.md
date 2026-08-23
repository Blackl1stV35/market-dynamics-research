# Audit 2 — `spx_vix_variance_constraint_test.md` (round 3: VIX-variance chain-cost constraint)

*Independent auditor #2 of 2. Branch `applications/problem19-vix-logcontract-cost`, tip `dea8a08`,
confirmed the current tip via `git fetch --all` and `git branch -a --sort=-committerdate`. This is
a substantive new branch (18 files, 3,744 insertions over `applications/problem19-weekly-calendar`)
— not the earlier `applications/problem19-spx-vix-variance` branch, which carries only two
"nothing to audit" reports from the failed first attempt. All fresh code below is in the session
scratchpad, not committed (per instructions, only this report is added to the branch).*

## Verdict: **CONFIRMED**

Every load-bearing numerical claim I attempted to reproduce came back matching — several bit for
bit via fresh executions of the actual committed library code, others (the raw VIX/SPX moment
extraction) to 1–3% via completely independent from-scratch methods that share no code with the
note's SVI pipeline. The formulation fix (conditional chain-cost, not unconditional marginal) is
correctly identified, correctly attributed to the theory, and correctly implemented. No
overclaiming found; the note is if anything conservative about its own result. One citation is
slightly loose (§6 below) but the underlying mathematics is unaffected.

## 1. The formulation — CONFIRMED against the actual theory text

Checked attempt4's Theorem 6.1 (`notes/problem19_mot_duality/attempt4_mixed_cone_identification_
trichotomy.md:627-629`) and Remark 6.4(b) (`:749-758`) verbatim: for `K = R^p_+ x {0}^q`,
`S_K(mu) = S_{R^d_+}(mu)`, and Remark 6.4(b) states in so many words that "the martingale property
of the VIX-type coordinates adds nothing to the model class once their vanilla curves are quoted."
The note's characterisation of why the stray draft's "add `law(VIX_W)` as an unconditional
mixed-cone marginal" approach is worthless is an accurate paraphrase of this theorem, not a
stretch.

The repair — state `(X_W, Y_W)` at date `W`, tied by `(M)+(L)+(N)` as an exact tower-property
consequence of the CBOE identity — is exactly what the task brief's diagnostic hint asked for
(a path-dependent chain-cost constraint, not a marginal). `p19d_logcontract.py`'s own docstring
(lines 1-70) states this precisely and correctly, and concretely documents the bug this fixes:
"Measured at m=12 the VIX-coordinate route [the stray draft's approach] overstated |mean(nu)| by
35%" (`p19d_vixmarg.py`-derived, `p19d_logcontract.py:94`) — a genuinely useful, quantified
diagnostic of exactly the failure mode the task described.

**Lemma 4.2 (the sandwich)**, proved fresh in this note (§4.2, not imported from the theory
notes), checks out as a correct two-line conditional-Jensen argument: right side is
`E[f(R)] = E[E[f(R)|F_W]] >= E[f(E[R|F_W])] = E[f(Y_W)]` by conditional Jensen on the *finer*
sigma-algebra `F_W`; left side is `E[f(Y_W)] >= E[f(E[Y_W|X_W])] = E[f(m(X_W))]`, conditional
Jensen on the *coarser* `sigma(X_W)`, using `m(X_W) = E[R|X_W] = E[Y_W|X_W]` by the tower property
applied to `sigma(X_W) subset sigma(X_W,Y_W) subset F_W`. Both directions are correct.

## 2. Citation check — CONFIRMED, one minor looseness

Checked attempt7's Definition 2.2, Remark 2.3, and Lemma 2.4(i)
(`notes/problem19_mot_duality/attempt7_statically_dominated_growth_costs.md:199-260`) verbatim.
The note's quote of Remark 2.3 ("a cost with quadratic growth cannot be superhedged by
linear-growth vanillas alone... a variance swap is hedged with a power/log contract") matches the
source exactly. Lemma 2.4(i)'s statement (`E^P[Phi]=||Phi||_mu`, an equality independent of P) is
quoted correctly and the note's application — the mean of the VIX identity is pinned by the two
SPX marginals alone — is the right theorem for the job.

**Minor looseness**: Definition 2.1's growth gauge is `Phi: Omega+ -> [0,infty)`, a sum of
individually **nonnegative** `phi_i`. The note applies Lemma 2.4(i) directly to the *signed*
functional `Phi = +/-(ln x_E - ln x_W)` without stating the (trivial) decomposition into positive
and negative parts that actually licenses this. The underlying claim is unaffected — splitting
`ln x` into `(ln x)+` and `(ln x)-`, each a legitimate growth gauge with `mu(|phi_i|) < infty`
verified in §3, and applying Lemma 2.4(i) linearly to each piece reproduces the note's equation
(2.4i) exactly — but as written the citation slightly overstates how directly Definition 2.1
covers this case. This does not change any number or verdict.

## 3. Independent re-extraction of the VIX and SPX moments — CONFIRMED, different method

Wrote fresh code (`/tmp` scratchpad, no imports from `p19b_*`/`p19d_*`) that:

- Re-parses `data/vix_cboe_raw.json` and `data/spx_cboe_raw.json` by hand with a custom OCC regex
  (not `p19b_inspect.parse_options`).
- Fits forward/discount by unweighted OLS on put-call parity, independently: **VIX `W=2026-09-16`:
  F=17.490403, D=0.997103**, resid rms 0.014582 — matches the note's F=17.4904, D=0.997103, resid
  0.01458 to 5+ significant figures. SPX: **F(SPXW,09-16)=7687.5017, F(SPX,10-16)=7712.8336** —
  match the note's 7687.50 / 7712.83 exactly.
- Computed `E[VIX_W^2]` via the model-free Bakshi-Kapadia-Madan quadratic-payoff replication
  (`E[S^2] = F^2 + (2/D)*integral of OTM(K) dK`, trapezoidal over raw quoted strikes, no SVI, no
  smile fit): **sqrt(E[VIX_W^2]) = 18.43-18.46** across two quote-liveness filters, against the
  note's SVI-fitted 18.5521. This falls inside the note's own documented extrapolation-sensitivity
  envelope (§5.1/§7.6b: 17.78-18.55 across `k_cap` choices) and is close to its `|k|<=3.0` /
  `|k|<=4.0` rows (18.40 / 18.45) — consistent given my raw method truncates at the last quoted
  strike (K up to 200) with no tail extrapolation.
- Computed `E[ln X]` at the same two SPX slices via the standard log-contract OTM-strip
  replication (own derivation from Carr-Madan spanning, not the note's SVI+BL route):
  **E[ln X_W] = -0.00074545, E[ln X_E] = -0.00214342** vs the note's -0.00073264 / -0.00209158 —
  agree to 2-3%, same sign, same order of magnitude.
- Confirmed via `WebSearch`/`WebFetch` (Wikipedia's VIX article) that the continuum model-free
  formula is `VIX = sqrt[(2e^{r*tau}/tau)(integral P(K)/K^2 dK + integral C(K)/K^2 dK)]`, which is
  algebraically the same statement as the note's identity (C): `-2*E[ln(S_T/F)] = e^{r*tau}*
  integral OTM(K)/K^2 dK` is the standard Carr-Madan log-contract replication, matching the
  note's (C)/(C') exactly (up to the discrete `K_0` correction term that CBOE's own discretised
  formula carries and that the note's continuum/SVI route legitimately avoids). I could not fetch
  the CBOE white paper's own PDF text directly (no PDF-text extraction tool available in this
  environment), but the day-count arithmetic (`W=2026-09-16 + 30 calendar days = E=2026-10-16`,
  the standard VIX-monthly-Wednesday-before-SPX-third-Friday placement) checks out by direct
  calendar arithmetic.

This is a genuinely independent (different formula, different data path, no smile-fitting)
confirmation that the note is not fabricating or cherry-picking its central market-implied
numbers.

## 4. Rerunning the actual committed LP code — CONFIRMED bit for bit (n up to 96)

Ran `run_vix_diag.py` fresh end to end: **every V1-V4 number reproduced bit for bit** against the
committed `results/vix_diag_log.txt` (F_vix=17.4904, E[VIX_W^2]=344.1809, E[V_W]=0.00282888,
m_nu=-0.00141444, all four SPX slice moments, the V3 discrepancy of +0.3676 vol points, both V4
context rows).

Drove `p19d_logcontract.py` / `p19d_vixmarg.py` directly (same functions `run_vix_leg.py` and
`run_vix_chain.py` call, executed via my own driver script rather than the full committed runner,
to bound wall-clock risk around the documented HiGHS degeneracy at `n=128`+ — see audit item A13
in the note, which I did not attempt to independently trigger or refute):

- **§7.1 degenerate check** (`leg_lp_vix`, mode `per_l`, one-atom `nu`, n=96): sup diff
  `-1.01e-16`, inf diff `+1.12e-07` — matches the note's `-1.0e-16` / `+1.1e-07` exactly.
- **§6.1/§6.2 leg-`[W,E]` sandwich**, n=48/64/96: bands and tightening percentages (8.254% /
  8.928% / 9.231%) reproduce every reported digit of the committed table.
- **§6.3 4-leg chain**, n=64/96: control/VIX bands, widths, and tightening (1.80% / 1.77%)
  reproduce exactly; calendar-repair violation counts (7 before/0 after at n=64, worst
  `-1.95e-05`; 11/0 at n=96, worst `-1.96e-05`) match the note's C-1 table row for row.
- **§5.1/C3 infeasibility**: independently re-ran the exact (unrescaled) constraint at
  `k_cap in {quoted-only, 2.0, 4.0}`, n=96: **infeasible in all three cases**, exactly as Lemma
  2.4(i) predicts unless `mean(nu)` matches the SPX log moment to machine precision. At
  `k_cap=2.0` I get `delta = mean(nu) - m_disc = -1.419e-06`, matching the note's stated
  `delta = -1.4e-6` for this near-miss case.
- **§6.2b/§6.5 point-mass ceiling**, n=96: band `[-0.00649825, +0.06331864]`, width `0.06981689`,
  tighten **5.409%** — matches the note's `5.41%` exactly.

I did not attempt n=128/160 given the note's own explicit, wall-clock-documented HiGHS
degeneracy warning there (A13: the identical leg-sandwich LP took 55-285s on one pass and had not
finished in 10-15 minutes on another with the same inputs) — reproducing that specific instability
was not necessary to verify the headline claims, which are stable and monotonic in the n=32-96
range I did run, and the note is transparent that those particular rows come from a single
first-pass log rather than the reproducible sweep.

## 5. Overclaiming / underclaiming — none found

The note is careful throughout: every reported number is explicitly labelled an outer bound
(A1), the level-mismatch question is explicitly left open rather than resolved in either direction
(A4, confirmed independently in §3 above — my raw SPX/VIX gap is a similar order of magnitude and
similarly sign-ambiguous under extrapolation choices), the 4-leg dilution (1.41%) is never
conflated with the undiluted leg effect (8.65%), and the three-index exact formulation's
non-delivery (A2) is stated as the note's own largest open gap rather than hidden. If anything the
note underclaims: §7.6 shows the base case (`k_cap=2.0`, 1.77% on the product) is the
*conservative* end of a 1.58%-2.13% range, and reports this plainly rather than picking the
larger number as the headline.

## 6. Housekeeping

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` across all new `.py`/`.md` files: **no
matches**. Credential scan (`api[_-]?key|secret|password|token|bearer|authorization`): only match
is `data/PROVENANCE.md`'s own statement that the CBOE feed is unauthenticated (no key/token used)
— no leaked credentials. `leg_lp_convex_order` (`p19d_logcontract.py:432`) is fully implemented,
claimed in its docstring to be a cross-check equivalent to mode `per_l`, but is never called from
any runner or the note — a harmless piece of unused-but-correct code, not a placeholder.

## Summary of what I could not independently verify

The n=128/160 leg-level rows and the exact three-index `per_il` infeasibility measurement (A2) —
both explicitly flagged by the note itself as reached only once, under solver conditions it
documents as unstable. Nothing I found contradicts either; I simply did not re-run them, for the
reason given in §4.

# Audit 1 — `spx_vix_variance_constraint_test.md` (round 3: VIX-variance chain-cost constraint)

*Independent auditor #1 of 2. Branch `applications/problem19-vix-logcontract-cost`, confirmed
current tip via `git fetch --all && git branch -a --sort=-committerdate` — this is a substantive
new branch (17 new files under `applications/problem19_mot_bridge/`, ~1,700 lines of new code plus
the note), not the stale `applications/problem19-spx-vix-variance` branch. Auditor #2's report
(`spx_vix_variance_constraint_test_audit2.md`) was already on the branch tip when I started; I read
it after forming my own independent checks below, and note where we converge/diverge.*

## Verdict: **CONFIRMED**

## 1. Formulation and citations — sound

Checked the note's central claim — that the failed prior attempt's "add `law(VIX_W)` as an
unconditional mixed-cone marginal" is wrong, and the repair is a conditional chain-cost tied by the
tower property — against the primary texts directly:

- **attempt4's Theorem 6.1** (`notes/problem19_mot_duality/attempt4_mixed_cone_identification_
  trichotomy.md:627-629`) and **Remark 6.4(b)** (`:749-758`): quoted verbatim, matches exactly.
  `S_K(mu)=S_{R^d_+}(mu)` for `K=R^p_+ x {0}^q`, and Remark 6.4(b) says in so many words that "the
  martingale property of the VIX-type coordinates adds nothing to the model class once their
  vanilla curves are quoted." The note's diagnosis of the prior draft's failure mode is not a
  stretch reading — it is the theorem.
- **attempt7's Definition 2.2, Remark 2.3, Lemma 2.4(i)** (`notes/problem19_mot_duality/attempt7_
  statically_dominated_growth_costs.md:199-260`): quoted verbatim, matches. Remark 2.3's own
  words — "a variance swap is hedged with a power/log contract... not a finite book of
  linear-growth payoffs" — are exactly what licenses the log contract as a legal dual instrument
  in `Lambda^T_mu`.
- **One genuine, minor citation looseness**, which I found independently before reading auditor
  2's report and which they also flag: Definition 2.1's growth gauge `Phi` is required
  **nonnegative** (`Phi: Omega+ -> [0,infty)`), but the note applies Lemma 2.4(i) directly to the
  signed `Phi = +/-(ln x_E - ln x_W)`. Checking Lemma 2.4(i)'s own proof line — "`phi_i(X_{s_i})`
  has law `mu_{s_i} o phi_i^{-1}` under every `P`... sum and add `c_0`" — shows the argument never
  actually uses nonnegativity, and the *identical* one-line argument is what Remark 2.3 states
  directly for general (signed) `lambda in Lambda^T_mu`: "for `lambda in Lambda^T_mu` and
  `P in S_K(mu)`, `E^P[lambda(X)] = mu(lambda)`." So the conclusion the note draws is correct and
  provable from the theory as written (via Remark 2.3, or via Lemma 2.4(i)'s proof technique
  applied to the `+`/`-` decomposition), but citing "Lemma 2.4(i)" alone slightly overstates what
  Definition 2.1 as literally stated covers. **No effect on any number or verdict** — this is a
  citation-precision nitpick, not a mathematical error.
- **Lemma 4.2's sandwich proof** (§4.2 of the note) is a correct two-line conditional-Jensen
  argument on nested sigma-algebras (`sigma(X_W) subset sigma(X_W,Y_W) subset F_W`); I traced both
  directions by hand and they check out.

## 2. Independent re-extraction of the VIX-implied quantity — confirmed in the right ballpark

The note uses the **full VIX-option marginal** (not a futures level), correctly per its own §1.4
argument (the forward-variance mean is pinned by the SPX marginals, so all usable information is
in `nu`'s shape). I independently re-extracted with fresh code, without touching the note's SVI/BL
pipeline:

- **Put-call parity** on the raw `data/vix_cboe_raw.json`, `W=2026-09-16` expiry: my own OLS fit on
  54 common-strike pairs gives `D=0.997103`, `F_vix=17.4904`, residual rms `0.014582` — matches the
  note's V1 table to all reported digits.
- **`E[VIX_W^2]`**, via the model-free quadratic-payoff replication `E[Y^2] = F^2 + 2(integral of
  OTM(K) dK)` (Carr-Madan spanning applied to `g(y)=y^2`, `g''=2`) directly on the raw quoted
  strikes, trapezoidal, **no SVI fit at all**: I got `sqrt(E[VIX_W^2]) = 18.41` (truncated at the
  quoted strike range `[13.5,140]`), against the note's SVI-continuum `18.5521`. This is a
  genuinely different method landing inside the note's own documented extrapolation-sensitivity
  envelope (§5.1/§7.6b: `17.78-18.55` across `k_cap` choices), and close to its own `|k|<=3.0`
  row (`18.40`). (My first attempt at this check mistakenly tried applying the *SPX-side* CBOE
  strip formula to VIX-option strikes, which is a category error — VIX options are options on the
  VIX index itself, not an OTM strip on SPX; the quadratic-replication approach above is the
  correct model-free analogue for VIX options and is what auditor 2 independently used too.)

## 3. Rerunning the actual committed code — confirmed bit for bit, further than n=96

I ran the full committed pipeline fresh, further than auditor 2's n<=96 (they stopped short of the
documented n=128 HiGHS-degeneracy risk; on my machine no degeneracy occurred):

- `run_vix_diag.py`: **every V1-V4 number** reproduced bit for bit against `results/vix_diag_log.txt`.
- `run_vix_leg.py` (the full script, unmodified): completed end to end in 189s with **zero HiGHS
  stalls**, reproducing every L0/L1/L2/L3 number in the committed `results/vix_leg_log.txt` bit for
  bit through `n=128` (8.65% leg tightening, the 50% lower-endpoint cut, the `-1.0e-16`/`+1.1e-07`
  degenerate-check diffs). It also **completed L4 and L5**, which the note's own audit A13 says
  never finished on the build machine. L5 (forward-start calls on the same leg, the "undiluted
  measure" the note explicitly lists as not run, §7.7) gave tightening of 6.3%-16.2% across
  strikes `0.96-1.04`, bracketing the leg-band figure — new corroborating evidence, not in the
  note, that does not change any claim. (I reverted my local overwrite of `results/vix_leg_log.txt`
  and deleted the newly-created `results/vix_leg.json` afterward so the branch is unchanged —
  confirmed via `git status`.)
- A lean reimplementation of `run_vix_chain.py`'s `chain()`/`band_at()` (calling the actual
  `p19d_logcontract`/`p19c_repair` functions, just without the full sensitivity sweep) reproduced,
  at `n=128`: control width `0.07477466`, VIX width `0.07372041`, **tightening 1.410%** — matches
  the headline exactly. At `n=96`: tightening `1.766%`, point-mass ceiling `5.409%` — both match.
  The exact (unrescaled) constraint at `k_cap=2.0`, `n=96`: **infeasible**, confirming §5's central
  feasibility claim. The A3 extrapolation-direction check (`k_cap` quoted-only vs `4.0`): tightening
  `2.125%` vs `1.583%` — matches the note's C4(b) row for row, confirming the "conservative
  direction" claim.
- `run_vix_checks.py`: **every K2-K5 number** reproduced bit for bit (duality gaps to `1e-13`, leg-1
  zero width `8.16e-10`, `E[VIX_W]` vs future `-8.69e-05` relative).
- Confirmed **zero diff** between the reused SPX machinery on this branch and on
  `applications/problem19-weekly-calendar` (`p19c_slices.py`, `p19c_repair.py`, `p19b_chain.py`,
  `p19b_svi.py`, `p19b_parity.py`) — the round genuinely reuses, not silently modifies, the
  already-2x-audited SPX pipeline.

## 4. Overclaiming/underclaiming — none found

Consistent with auditor 2's reading. Every bound is explicitly labelled an outer bound (A1); the
level question (§5.1) is left open rather than resolved either way; the 4-leg dilution (1.41%) is
never conflated with the undiluted leg effect (8.65%); the unsolved three-index formulation (A2) is
stated as the round's largest open gap. If anything the note underclaims — §7.6 shows the reported
1.766%/1.41% headline is the *conservative* end of a 1.58%-2.13% sensitivity range on extrapolation
choice, and it reports that plainly.

## 5. Housekeeping

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented|XXX"` over all new `.py`/`.md`: **no matches**.
Credential scan (`api[_-]?key|secret|password|token|bearer|credential`): only doc mentions of "no
credentials used"; zero leaks. One harmless dead-code item (also caught independently by auditor
2): `leg_lp_convex_order` in `p19d_logcontract.py` is fully implemented and correct per its
docstring but is never called by any runner or referenced in the note.

## 6. What I could not independently verify

The A2 diagnostic (`per_il` minimum-slack measurement, `1.45e-5` vs `2.3e-3`) — a `minimise_slack`
LP variant I did not rerun; the note flags this itself as the round's single largest open gap, not
a load-bearing headline number. The `n=160` row and the specific HiGHS-degeneracy timings of A13
(my reruns simply didn't reproduce the degeneracy — consistent with the note's own description of
it as instance/machine-dependent, not a correctness issue).

## Agreement with auditor 2

Independently reached the same verdict, the same citation-looseness finding, and overlapping but
non-identical reproduction paths (they used a from-scratch Bakshi-Kapadia-Madan replication and
stopped at `n=96`; I used a from-scratch OLS parity fit plus a from-scratch quadratic replication,
and pushed the actual committed runners through to `n=128` and L4/L5 without hitting the documented
degeneracy). No contradictions between the two audits.

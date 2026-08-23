# Problem 19 round 3 (SPX+VIX variance constraint) — audit #1

**Verdict: STOP — there is no round to audit.** No note, no results, no commit, and (as of
my first check) no push. The audit brief's premise — "a follow-up applied-bridge round has
just been completed... committed and pushed to a new branch" — does not hold. This report
documents that finding independently (fresh commands, own reasoning) rather than taking
either the brief's premise or auditor #2's report on trust, and adds context from the
required reading that the brief's premise, if it *had* held, would have needed to survive.

## 1. Independent branch/commit verification

`git fetch --all && git branch -a --sort=-committerdate` surfaces
`applications/problem19-spx-vix-variance` as the newest `problem19-*` ref — consistent with
the brief. But on first checkout, `git rev-parse` on it and on
`applications/problem19-weekly-calendar` returned the **identical** commit,
`b748fb4446dede7ac3a75309fb4da182571a70cd` ("Problem 19 round 2 audit 2: independent
verification, CONFIRMED"), and `git diff weekly-calendar..spx-vix-variance --stat` was empty.
`git reflog show applications/problem19-spx-vix-variance` had exactly one entry,
`branch: Created from HEAD` — a bare pointer, no work committed on it.
`git ls-remote --heads origin | grep problem19` (run before any push happened) listed only
`problem19-spx-first-test` and `problem19-weekly-calendar` — the branch named in the brief
did not exist upstream at all at that point.
`git log --all --diff-filter=A -- "*spx_vix_variance*" "*vix_variance_constraint*"` across
**every** branch in the repo returns only auditor #2's own audit file (added after I began
this session) — the primary note `spx_vix_variance_constraint_test.md` has never been
committed anywhere in this repository's history.

The only artifact from this round anywhere is one **untracked, uncommitted** file:
`applications/problem19_mot_bridge/p19d_vixmarg.py` (322 lines, `git status --porcelain`
reports `??`). `results/vix_check.json` / `vix_check_log.txt` predate this round (already
part of round 1/2, per `git log`, commits `a773d9f`/`8640cea`) and are not new output.

While I was working, a second commit landed on this same shared branch/working tree
(`fc85dc9`, auditor #2's own "nothing to audit" report, since pushed). This does not change
anything above — it is independent auditor #2 reaching the same finding by the same
commands on the same evidence, not new round content.

## 2–4. VIX-marginal re-extraction, feasibility, headline number

**N/A — none of these exist to check.** `p19d_vixmarg.py` defines the *inputs* to a
marginal extraction (`vix_options()`, `fit_svi_vix`, `vix_density`, `project_vix`,
`vix_grid`, `vix_density_B`, `V_of_vix`, `vmarg`) but has no `if __name__ == "__main__"`,
no call site, and I confirmed by direct read that it produces no numerical output — it is
never executed by anything in the tree (`grep -rn "p19d_vixmarg" applications/` on the code
tree returns zero hits outside this and auditor #2's own report — nothing imports it). There is
no LP construction joining SPX and VIX, no mixed-cone application, no feasibility claim, no
tightening number — nothing to independently rebuild against. I did not attempt to finish
the module and manufacture a result; per the brief's own process instruction, that would be
fabrication, not audit.

For what it is worth, I did read the module in full. Its D1–D3 steps are a faithful reuse of
already-2x-audited machinery (`p19b_parity` put-call parity, `p19b_svi`'s SVI/Durrleman
objective, `p19b_marginals`'s constrained-least-squares density-B), adapted only in
quote-filter thresholds and the Durrleman window/seed grid to VIX's own tick size and
upside skew — a reasonable, non-alarming adaptation, not a re-derivation that would need
fresh scrutiny.

## 5. Was the "bit-identical collapse" question investigated honestly?

**Not by this round — it never got that far.** But the required reading answers the
question the brief poses (whether VIX-structured-differently avoids round 1's degeneracy),
and it is worth recording since it bears on whether the round was even pointed at a live
question. Round 1 §8.2 traces its SPX-only collapse to a specific mechanism: forward-
normalised `X_t = S_t/F(t)` has `E[X_i] = 1` at *every* extracted date (by construction and
the SPX-side repair step), so the supermartingale drift inequality has equal means at both
ends of every leg and therefore binds a.s. — the mixed cone collapses onto the pure
martingale case with *zero* extra freedom, an authentic empirical instance of attempt 4's
Theorem 6.1 (`𝒮_K(µ) = 𝒮_{R^d_+}(µ)` whenever the marginals are `≤_K`-ordered with equal
means on the martingale coordinates), not a modelling artifact. Round 1 §8.4 is explicit
that the VIX side was *scoped and deliberately not attempted*, for a structural reason: VIX
is not traded, `(VIX_T)_T` is not a martingale in `T`, and the snapshot's own forward curve
`F_vix(T)` runs **16.22 → 22.34** from 4 to 242 days — sharply increasing, not flat. That is
exactly the condition under which Theorem 6.1's collapse mechanism (equal means forcing the
inequality to bind) need *not* trigger, so the premise for round 3 mattering is genuine, not
already refuted by round 1. `p19d_vixmarg.py`'s own docstring independently arrives at a
compatible framing but flags a real difficulty round 1 didn't have to face: a VIX quote is a
statement about a *conditional* law (`E[ln X_E − ln X_W | F_W] = −V_W/2`), not an
unconditional marginal, and Theorem 6.1 is stated for a family of marginal laws
`µ ∈ 𝒫^T_K`. Simply adding "the marginal law of VIX_W" as one more mixed-cone coordinate
does not, by itself, encode that conditional identity — the LP would additionally need a
pathwise constraint tying the VIX_W coordinate to the realised conditional log-return of X,
and nothing in the surviving code reaches that construction. That gap — not a shortage of
time, and not misunderstanding attempt 4 — is the most plausible reason this round stalled
before producing a note: the hard part (a genuine, correctly-typed instance of Theorem 6.1
for a *conditional* constraint) was still unsolved when the file stops.

## 6. Overclaiming/underclaiming check

**N/A.** No claim was made about the tightening magnitude — there is nothing to check for
proportionality.

## 7. Theorem 6.1 citation check

I re-read attempt 4 §6 directly (`notes/problem19_mot_duality/attempt4_mixed_cone_identification_trichotomy.md`,
lines 620–648) rather than trusting either the brief's or the draft's paraphrase. Theorem
6.1 is exactly as summarised above: for `K = R^p_+ × {0}^q` (first `p` coordinates
supermartingale, last `q` martingale, no cross-constraint — "the honest SPX/VIX structure",
per the note's own §6 preamble), `𝒮_K(µ) = 𝒮_{R^d_+}(µ)` once endpoint marginals are quoted
and `≤_K`-ordered. The proof is the equal-means-forces-martingale argument round 1 §8.2
exercises on real data. `p19d_vixmarg.py` does not yet cite or invoke this theorem at all
(it only builds the VIX marginal extraction, step D1–D4, upstream of any mixed-cone LP), so
there is no misapplication to catch — but there is also no genuine instance of the theorem
constructed yet, contrary to what a casual reading of the brief's framing ("injected via
attempt 4's mixed-cone/product-cone theory") might suggest already happened.

## 8. TODO/PLACEHOLDER/FIXME/NotImplemented and credential grep

Ran independently: `grep -niE "TODO|FIXME|PLACEHOLDER|NotImplemented|XXX"` on
`p19d_vixmarg.py` — **no matches** (exit 1). This is consistent with the file being an
honestly-unfinished module rather than one padded with stub markers: it simply stops after
D4, mid-pipeline, with no half-written LP call left dangling.
`grep -niE "api[_-]?key|secret|password|bearer|authorization:|access[_-]?token"` on
`p19d_vixmarg.py` and `data/vix_cboe_raw.json` — **no matches**. No credentials present.

## Conclusion

Every one of the eight checklist items reduces to "there is nothing here to check" once the
central fact is established: the branch is a same-commit pointer with one uncommitted,
never-executed draft file, never pushed as of the audit's start, with no note anywhere in
the repository's history. This matches auditor #2's independent finding
(`spx_vix_variance_constraint_test_audit2.md`, commit `fc85dc9`), reached by the same
public evidence via the same commands, which is corroboration, not circularity — I ran the
git/grep commands myself before reading that file, and only then read it to compare
conclusions. I did **not** run, complete, or extend `p19d_vixmarg.py` to manufacture a
result; doing so would be fabricating the exact "verify it is genuinely new" failure mode
the brief warned against.

The one substantive addition this audit makes beyond auditor #2's report: round 1 §8.2/§8.4
gives a concrete, data-grounded reason to believe the round-3 premise (VIX avoids the flat-
mean degeneracy that swallowed round 1's SPX-only mixed-cone attempt) is live rather than
already dead — `F_vix` is sharply upward-sloping on the same snapshot, unlike `X_t`'s
enforced unit mean — and the draft module's own docstring correctly identifies the harder,
still-unsolved problem (encoding VIX's *conditional* variance identity as a properly-typed
Theorem 6.1 instance, not just adding a VIX marginal) that whoever resumes this work will
need to solve. That framing is sound; nothing about it should be discarded just because the
round did not reach a note.

## Commit / push status

Committed to `applications/problem19-spx-vix-variance` on top of auditor #2's commit
(`fc85dc9`). Push result reported in the calling session's final summary.

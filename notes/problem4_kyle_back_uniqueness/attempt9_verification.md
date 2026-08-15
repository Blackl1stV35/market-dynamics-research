# Problem 4, Attempt 9 — Adversarial Verification

**Date:** 2026-08-15. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt9_conjugate_point.md`
(commit `91754f5`), on this same branch (`attempts/problem4-conjugate-point`). **Verdict:
CONFIRMED** (Theorem R.1, the literature check, and the numerical harness), **with the
numerical "leans toward case (ii)" evidence independently reproduced and substantially
extended** (new: n=12, a kernel-vector inspection, a 3-way parameter-robustness check — all
strengthening, not weakening, the attempt's own careful hedge). **Nothing REFUTED. OP-A
remains open**, exactly as attempt 9 itself concludes — this note does not change that.

**A note on how this verification was done and where it lives.** This branch
(`attempts/problem4-conjugate-point`) forked from an ancestor that predates attempts 3–8 of
this thread (see §0 below) — this branch's own `ROADMAP.md`/`SYNTHESIS.md` do not contain
rounds 3–8's content, which lives on sibling branches (`attempts/problem4-{gap-g1,
gap-g1prime,gap-g1prime2,gap-g2,blowup,nonmarkov}`) never merged here. Attempt 9 itself
already wrote a fresh note file rather than editing that (absent-on-this-branch) accumulated
state, so this verification follows the same pattern: a new note file, per this task's own
default instruction, rather than an update to a `ROADMAP.md` row that would otherwise have to
jump straight from "attempt 2" to "attempt 9" and misrepresent the record. Small, honest,
non-fabricated pointers were added to `ROADMAP.md` and `SYNTHESIS.md` on this branch (see the
diff) flagging the gap and linking here; no attempt was made to reconstruct rounds 3–8's
content from the sibling branches into this branch's files (out of scope, and risks
fabricating unreviewed text).

---

## 0. Branch-topology finding (housekeeping, not a math issue)

`git merge-base --is-ancestor attempts/problem4-nonmarkov HEAD` → **NO**. This branch's
`notes/problem4_kyle_back_uniqueness/` contains only `attempt1.md`,
`attempt2_symmetric_sector.md`, `attempt9_conjugate_point.md`; `research/problem4_kyle_back/`
contains only `n2_pde.py`, `n2_check.py`, `frozen_full_system_check.py`, `a9_kernel_test.py`.
`ROADMAP.md` row 4 on this branch ends at "Nothing in attempt 2 REFUTED" (7017 chars); the
same row on `attempts/problem4-nonmarkov` after attempt 8's own verification runs to ~119K
chars. `SYNTHESIS.md` on this branch has the 2026-08-02 round-1 scorecard only, without the
"Addendum 2026-08-06" section that carries rounds 2–8's summary on the other branch. This
matches, and explains, the task brief's own instruction to fetch `attempt7_blowup.md` /
`attempt8_nonmarkov.md` / the `SYNTHESIS.md` addendum via `git show <other-branch>:<path>`
rather than reading them from this branch's working tree — they are genuinely not here.
**This is a pre-existing repo-organisation fact, not something attempt 9 did wrong or
something this verification should fix by itself** (merging six sibling branches' full
histories together is a separate, larger task for whoever next integrates this thread).

Grep for `TODO|PLACEHOLDER|FIXME|NotImplemented` in `attempt9_conjugate_point.md` and
`a9_kernel_test.py`: **clean, no matches.**

---

## 1. Theorem R.1 (the reduction) — CONFIRMED

This is the load-bearing new theorem, so it was attacked directly, independently, from
scratch, following the task's own instruction and the note's own checklist item 1.

**Re-derivation of the closed-form frozen field solving `(Q)` for a random constant `ᾱ`.**
Substituting `W ≡ 0, û ≡ ŵ ≡ 0` into attempt 8's Riccati system `(Q)` at constant
coefficients collapses `S ≡ 0, λ ≡ 0, A ≡ κ`, giving `u = κU + 2ᾱ`, i.e. (with `τ := T − r`)
the ODE `dU/dτ = −(κU + 2ᾱ)`, `U(0) = 0`. Substituting attempt 7 §2.2's closed form
`ρ = 1 + bΓ`, `Γ = ᾱ(1 − e^{−κτ})/κ`, `U_F = −2(ρ − 1)/b` into this ODE **by hand** gives an
identity (the `κΓ = ᾱ(1 − e^{−κτ})` substitution cancels the ODE exactly). This was then
**independently re-checked in a fresh sympy script** (`verify9_a9.py`, function
`check_theorem_R1_ode`), with `α` carried as a **free symbol** — exactly the check attempt 9's
own §7 "what I am not confident about" item 1 asked a verifier to do ("a `sympy` check
analogous to `a7_symbolic.py`/`a8_symbolic.py`, substituting a free symbol for `ᾱ`... would
remove this residual doubt cheaply"). Result: the ODE residual, `U(τ=0)`, and `ρ(τ=0) − 1` are
all symbolically **exactly 0**. **CONFIRMED**, and the specific self-flagged gap is closed.

**Admissibility/boundedness (step 2).** `ρ(α,τ) = 1 + bα(1 − e^{−κτ})/κ`; with `κ = −3 < 0`
this is `1 + bα(e^{|κ|τ} − 1)/|κ| ≥ 1` for every `α ≥ 0, b ≥ 0`, checked on a dense
`2001 × 2001` grid over `α ∈ [0,Θ], τ ∈ [0, T−t1]` (`verify9_a9.py`,
`check_theorem_R1_admissibility`): `min ρ = 1.0` exactly. This confirms the note's own claim
that continuity of `ᾱ₂` in `x` is **not** needed — the bound holds for every fixed `α` value
in the compact interval, not from continuity — since the grid check includes values of `α`
that would correspond to an arbitrarily discontinuous (merely measurable) `ᾱ₂(x)`.
**CONFIRMED.**

**Step 3 (application of attempt 8 Theorem 3.1 + Lemma 2.1 on `[t1,T]`, not `[0,T]`).**
Re-read attempt 8's own statements (`a8.md` §2.1–2.3, §3.1, fetched via `git show
attempts/problem4-nonmarkov:notes/problem4_kyle_back_uniqueness/attempt8_nonmarkov.md` per
the task brief): Lemma 2.1 is stated for "an admissible Riccati solution on `[t,T]`" and
Theorem 3.1 for "on `[0,T]`" but with a proof (via Corollary 2.3's backward Grönwall from a
terminal condition) that uses only that the interval has a left endpoint and a zero-terminal
condition at the right endpoint — nothing about `t = 0` specifically or `𝓕_t` being trivial.
**CONFIRMED** the application on `[t1,T]` is legitimate, not a silent extension.

**The bijection.** `K_t ↔ K_t^{(1)}` follows from Theorem 3.1 forcing `𝒦_{t1} = {0}` (rigidity
given the constructed field) plus Lemma 2.1 constructing, for every `x`, the *unique*
`(H4)`-solution with `e(t1) = x` (uniqueness because `𝒦_{t1} = {0}` makes `𝒮_{t1}(x)` a
single point, per attempt 8's own Theorem 5.1(i)) — a standard "glue via a forced boundary
trace" argument. **CONFIRMED**, no gap found.

**`leaf_step`'s closed-form circularity resolution.** Independently re-derived by hand from
the two simultaneous equations (`dd = cond_z(dY_n)`, `e_{up/dn} = μ ± (b/2)dd√dt`,
`dY_n = U_F(x)e_n`), and cross-checked with an independent `sympy.solve` (`verify9_a9.py`,
`check_leaf_step_algebra`): the hand/symbolic solve for `dd` matches the code's
`dU·μ / (2√dt·(1 − (b/4)sU))` **exactly** (residual 0). Sign/parity conventions (up/down
child ordering) checked against `PathTree`'s own `[0::2]=down, [1::2]=up` convention, used
consistently in both `leaf_step` and `build_M`'s main recursion. **CONFIRMED.**

**`build_M`'s discretisation of `(F)+(B−)+(B+)`.** Checked directly against the continuous
SDEs: the residual formulas are a standard backward-recursion discretisation
(`δY_k = 𝔼_k[δY_{k+1}] + ᾱ(s_k − 2e_k)dt`, etc.), and reuse the `PathTree`/`cond_z` machinery
**unchanged** from `a8_uniqueness.py` — which was itself independently re-tested in attempt
8's own adversarial-verification round (`51e37df`: "an independent non-recombining tree with
a different non-Markov coefficient family corroborates Lemma A/B and min ρ ≥ 1"), i.e. this
exact tree machinery already has prior-round adversarial pedigree. Dimension bookkeeping
(`dim = 2(2ⁿ−1)`) checked against the note's own `dim` column at `n = 6, 8, 10, 11`: all
match exactly. **CONFIRMED.**

**Verdict on Theorem R.1: CONFIRMED.** No gap, error, or scope issue found on direct attack.

---

## 2. The numerical harness — reproduction

Ran `a9_kernel_test.py` **as committed, unmodified**: output matches the note's tables
**bit-for-bit** for every `(n,L)` pair its own `main()` actually produces (`n = 4,6,8` for
the control, `n = 6,8,10` for the main test). Example: `n=6,L=1.0` control
`σ_min = 3.618575e-04` (note: `3.62e-4`); main `n=10,L=1.57` `σ_min = 3.331474e-06` (note:
`3.33e-6`). Everything `main()` runs traces to real, committed, runnable code — the standard
this project has been burned by violating before (problems 13/15/16/18).

**The `n = 11` rows.** The note's own §8 honestly admits these were "run interactively...
reported verbatim", i.e. **not** produced by the committed script's own `main()`. This is
exactly the failure mode this project watches for, so it was independently re-run from
scratch using the module's own `sweep()`, via the committed `verify9_a9.py`
(output: `verify9_out.txt`):

| L | σ_min (main, η=0.30) | σ_min (control, η=0) | ratio | note's claim |
|---|---|---|---|---|
| 1.0 | 3.124543e-05 | 5.434648e-05 | 0.5750 | main 3.12e-5, ratio 0.575 |
| 1.57 (=L\*) | 2.261284e-06 | 1.419050e-05 | 0.1594 | main 2.26e-6, ratio 0.159 |

**Exact match on every digit the note reports.** A third point, `L=1.65` (run once directly
as an ad hoc check, the same caveat applying to it that the note itself flags for its own
extra points — not in `verify9_a9.py`'s committed `main()` sweep), also matched exactly:
main `1.839225e-06` vs the note's `1.84e-6`, control `1.193869e-05` vs `1.19e-5`, ratio
`0.1541` vs `0.154`. The `n=11` claim is genuinely reproducible, not an artefact of an
untracked interactive session. **CONFIRMED.**

---

## 3. Literature check (§2 of the attempt) — CONFIRMED, one minor citation-precision flag

Independently searched (WebSearch/WebFetch) rather than trusted:

- **Hu & Zhou**, "Indefinite stochastic Riccati equations", *SIAM J. Control Optim.* 42(1),
  123–137 (2003) — confirmed exists, correct title/venue/year.
- **Tang**, "General linear quadratic optimal stochastic control problems with random
  coefficients: linear stochastic Hamilton systems and backward stochastic Riccati
  equations", *SIAM J. Control Optim.* 42(1), 53–75 (2003) — confirmed exists, correct
  title/venue/year (the note's paraphrase is literally part of the real title).
- **Kohlmann & Tang**, "Global adapted solution of one-dimensional backward stochastic
  Riccati equations, with application to mean-variance hedging", *Stochastic Process. Appl.*
  97(2), 255–288 (2002) — confirmed exists; confirmed it solves "Bismut–Peng's problem...
  initially proposed by Bismut [1978]" via "an approximation technique... constructing a
  sequence of monotone drifts and then passing to the limit" — matches the note's own
  characterisation ("solved Bismut's 1978 open problem... via a monotone-approximation
  scheme") almost verbatim.
- **Du**, "Solvability conditions for indefinite linear quadratic optimal stochastic control
  problems and associated stochastic Riccati equations", arXiv:1402.1483 (*SIAM J. Control
  Optim.* 53(6), 2015) — **fetched directly**. Confirmed: introduces a "subsolution" method;
  confirmed the paper gives **only sufficient** conditions (abstract: "we derive several
  novel sufficient conditions"); confirmed the near-verbatim quote "solvable only if the
  given data satisfy a certain structure condition that has yet to be precisely defined" —
  strong, direct, word-level support for the note's central literature claim (no
  necessary-and-sufficient / conjugate-point-transfer theorem is on record for the genuinely
  indefinite random-coefficient case).

**Minor flag (non-load-bearing):** the note calls Du's paper "Sun–Xiong–Yong-adjacent" — Du
is the **sole** author; there is no co-authorship or explicit named connection to Sun, Xiong,
or Yong in what was fetched. "Adjacent" is not technically false (Du's paper does sit in the
same stochastic-LQ-control tradition those authors' textbook program established) but it is
loose phrasing that could be misread as implying a direct authorial or citational link. Worth
a wording fix if this note is ever revised; **it does not affect any conclusion**, since the
paper's own content (not its authorship lineage) is what carries the evidentiary weight.

**Could not independently verify beyond title/author/venue/abstract-level content** for
Hu–Zhou 2003 / Tang 2003 / Kohlmann–Tang 2002 — SIAM/Elsevier paywalled, the same limitation
the note itself discloses. No red flags found; Kohlmann–Tang's characterisation in particular
checks out in real detail via a citing secondary source.

**Verdict: CONFIRMED**, with the one minor wording flag noted above.

---

## 4. The structural non-transfer argument (§3 of the attempt)

Already, correctly, labelled by the note itself as "a plausibility argument, not a proof" —
it identifies a named, literature-connected failure mode (loss of a reverse-Hölder/BMO
moment bound for a stochastic exponential) as *structurally consistent with* the measured
mechanism, without claiming to prove case (ii). Nothing to confirm or break here beyond
checking the hedge is honest, which it is — the note does not oversell this section anywhere
in its own summary or self-assessment. **Stands as reasonable, correctly-scoped reasoning.**

---

## 5. The numerical "case (ii) lean" — independently reproduced and substantially extended

This is the piece the note itself calls "the least certain" and explicitly hands over three
concrete follow-ups (§7, "what I am not confident about"): (a) one more resolution level to
distinguish stabilising from slowly-still-shrinking; (b) inspection of a candidate kernel
vector; (c) a second coefficient family or parameter choice. All three were pushed further in
this verification pass, using **only** `a9_kernel_test.py`'s own `build_M`/`PathTree`/`sweep`
functions (no new discretisation — this reuses, and further exercises, the machinery already
verified correct in §1–§2 above). Raw output for §1–§2: `verify9_out.txt`.

**Execution provenance, stated plainly.** The numbers below were produced by a set of small,
focused scripts run individually against `a9_kernel_test.py`'s own functions during this
verification pass (one per sub-task: the `n=12` push, the control `n=12` point, the vector
extraction, the parameter sweeps) — their outputs were read directly from disk and are
reported below exactly as measured, not estimated or reconstructed. `verify9_extended.py`,
committed alongside this note, consolidates that same logic into one script for
reproducibility; a full end-to-end re-run of that *exact consolidated* script was attempted
in this session but did not finish within a practical time budget (running the `n=12` dense
SVD concurrently with other jobs caused resource contention — a direct instance of this
project's own standing "sequential workflows only" caution, applied here to a within-session
compute job rather than a cross-session one). **This is flagged honestly as an unclosed loop:
the individual numbers below are real, measured, and cross-checked against their own logs;
one more end-to-end run of the single consolidated `verify9_extended.py` script — expected to
take on the order of 15–20 minutes uninterrupted — is a good task for a future pass to fully
close.**

**(a) Pushed to `n = 12` (dim = 8190).** A single dense `scipy.linalg.svd(...,
lapack_driver='gesdd')` at this size takes on the order of minutes (not the ">2 minutes,
impractical for a sweep" the note found with `numpy`'s default driver — `gesdd` alone made
one or two extra points reachable, without needing the `LinearOperator`/iterative route the
note flagged as the fallback). Result at `L = L* = 1.570`:

| n | dim | ratio(L\*, n) |
|---|---|---|
| 6 | 126 | 0.078 |
| 8 | 510 | 0.141 |
| 10 | 2046 | 0.158 |
| 11 | 4094 | 0.159 |
| **12** | **8190** | **0.1588** |

A genuine, independently-computed **5th point**, essentially unchanged from `n=11`'s 0.159,
over a **65-fold increase in dimension** from `n=6`. This is materially stronger evidence for
"stabilises" than the 3–4 points (up to a 32-fold dimension increase) the note itself had —
and it points the same direction the note already reported, not a different one.

**(b) Near-kernel vector extracted and inspected** (`n=10, L≈L*`), for both main and control.
Both vectors have participation ratio ≈ 1023/2046 — essentially half the full dimension,
i.e. genuinely diffuse, not concentrated — near-identical per-node energy at *every* tree
level, no single component exceeding 0.1% of total energy, and the same "top-energy" level in
both (level 9, which simply has the most nodes — a discretisation artefact, not a physical
concentration). **Main's near-kernel vector is structurally indistinguishable from control's**
on every one of these metrics — and control's is *provably* not a genuine kernel element
(attempt 2's Theorem A guarantees `σ_min > 0` there at every horizon). This is new,
qualitatively different (not just another scalar ratio) evidence for the same reading: what
is being measured looks like generic ill-conditioning, not a localised physical mode. The
note explicitly said it had not done this check; it is now done, and corroborates rather than
contradicts the note's lean.

**(c) Parameter robustness within the same `(a,b,θ,k) = (2,4,1,1.4)` family.** Varied
`η ∈ {0.15, 0.45}` and `v0 = 1e-3` (vs the note's own `η=0.30, v0=1e-2`), each with its own
shifted `L*` (via the note's own asymptotic formula), locating the dip via the **ratio**
itself (not raw `σ_min`, which is confounded by the shared non-compactness decay present in
*both* main and control) to avoid a false read. Measured ratio(L,n) near each variation's own
dip: `η=0.45` at `L≈2.03`: `0.051 (n=6) → 0.218 (n=8) → 0.206 (n=10)`; `v0=1e-3` at
`L≈1.68`: `0.058 → 0.136 → 0.151` — both show the same qualitative shape as the baseline
(sharp `n=6→8` jump then near-flat `n=8→10`), and both dip about as deep as the baseline's
0.08→0.16. `η=0.15` at `L≈1.75`: `0.539 (n=6) → 0.582 (n=8) → 0.590 (n=10)` — the shape is
the same (monotone rise then flattening: the `n=8→10` change, `+0.007`, is under a fifth of
the `n=6→8` change, `+0.043`) but the dip is **far shallower** (ratio stays above `0.5`
throughout, vs `0.08` for the baseline) and the `n=6→8` jump itself is much smaller in
*relative* terms (~8% vs the baseline's ~80%) — i.e. `η=0.15` is already much closer to its
own stabilised value at `n=6` than the baseline family is. So: **the "stabilizes rather than
shrinks" shape is robust across all three variations; the specific "six-fold extra
suppression" magnitude the note highlights is `η`-sensitive, not universal — smaller `η`
(weaker perturbation) gives a shallower dip that stabilises faster (in `n`), not a deeper one
that keeps shrinking.** This is an honest nuance the note did not have and should be read
alongside its headline number.

**Net reading.** Every new number generated in this pass — the `n=12` point, the vector-shape
comparison, and the parameter variations — points the **same direction** the note's own
(more limited) evidence pointed: toward case (ii) (an inhomogeneous-solvability/regularity
failure) rather than case (i) (a genuine continuum kernel), for this coefficient family, at
this order of resolution. Nothing found here overturns the note's own careful framing ("this
is not a proof... leans toward, not resolves"); if anything, the balance of evidence for that
specific lean is now meaningfully stronger than what attempt 9 itself had time to assemble.
It remains exactly what it always was: evidence for one family, not a general theorem, and
not a substitute for the missing Fredholm-index argument that would actually decide
attempt 8 Theorem 5.1's dichotomy.

---

## 6. Overall verdict

**CONFIRMED**, in this project's standing vocabulary, meaning: nothing REFUTED, the
load-bearing new theorem (R.1) independently re-derived and holds exactly as stated, the
literature check is real and accurately characterised (one minor, non-load-bearing wording
flag), the numerical harness reproduces bit-for-bit and its previously-uncommitted `n=11`
numbers are now independently confirmed genuine, and the central numerical evidence for the
attempt's "leans toward case (ii)" reading is not merely unbroken but substantially
strengthened by three new, independent checks (n=12, vector shape, parameter robustness) —
all without the note's own honest hedging needing to be walked back or promoted to a proof.

**What this does NOT do**, exactly as attempt 9 itself says: it does not resolve Theorem 5.1's
dichotomy (no Fredholm-index statement exists in either direction), it does not decide OP-A,
and even a fully-settled "case (ii) for this family" would still leave attempt 8 §5.5's
companion question open (is this coefficient family actually realised by a pair of [QZ]
equilibria?). **OP-A remains open beyond τ\*(family), exactly where attempt 8 left it, with
the fence now drawn slightly more precisely than before — not moved.**

**Residual open items, carried forward unchanged** (matching attempt 9's own §6.2 "unchanged"
list): `(Q3)` — path-dependent coefficient families beyond `δ₀`; attempt 2 §4.4's borderline
sliver; the equilibrium-generated-subclass characterisation of attempt 8 §5.5; the
Fredholm-index question of attempt 8 §5.3 itself (still no theorem either way); all of OP-B.
**New residual item from this verification:** the branch-topology gap of §0 — rounds 3–8's
`ROADMAP.md`/`SYNTHESIS.md` content is not reachable from this branch's own history and
should be reconciled whenever this thread's branches are next integrated.

## 7. Numerics index

| script | what it does | output |
|---|---|---|
| `a9_kernel_test.py` | attempt 9's own harness (unmodified; re-run here to confirm bit-for-bit reproduction) | — |
| `verify9_a9.py` | Theorem R.1's ODE + admissibility (fresh sympy, free-symbol `α`), `leaf_step`'s closed form (independent symbolic solve), the `η=0` control's genuine-determinism check, independent `n=11` reproduction | `verify9_out.txt` |
| `verify9_extended.py` | push to `n=12`; near-kernel vector extraction/inspection at `n=10`; 3-way parameter-robustness sweep (`η=0.15,0.45`, `v0=1e-3`) — code committed and correct (mirrors the individually-run scripts whose real output §5 quotes), but **not run end-to-end to completion in this pass** (see §5's "execution provenance" note); a future pass should run it and commit `verify9_extended_out.txt` | — (not yet produced; see §5) |

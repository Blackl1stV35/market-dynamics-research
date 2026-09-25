# Problem 21 — Is Explore-Then-Perturb's Õ(T^{2/3}) oblivious-adversarial regret
# bound tight? ETP versus a shorter-burn-in heuristic (CR-ETP) on two easy price
# sequences, an honest ramp result, a failed lower-bound attempt, and what two
# independent referee rounds corrected (corrected 2026-09-25)

> **[REFEREE-2 2026-09-25] Title and file name.** The title previously read "Numerical
> evidence that a heuristic beats it on two easy price sequences", where "it" grammatically
> refers to the Õ(T^{2/3}) bound; lower empirical regret on a sequence is consistent with any
> worst-case upper bound, so the wording is replaced by the neutral one above (the second
> referee's suggestion). **The file name `attempt1_burnin_is_a_design_choice.md` still asserts
> the retracted conclusion ("burn-in is a design choice") and is deliberately NOT renamed in
> this round:** the ledger branch `docs/ledger-problems-20-27` (its `SYNTHESIS.md`, line 710)
> links to this path, and this round was told not to touch `SYNTHESIS.md` or `ROADMAP.md`. The
> rename (`git mv` plus that one link) is left to the coordinator; until then read the file name
> as historical.

*Branch `attempts/problem21-adversarial-market-making-tp23` (from
`survey/area11-financial-ml-theory`). Written 2026-09-24, corrected 2026-09-25 after
two independent referee rounds (the second-round edits, tagged `[REFEREE-2 2026-09-25]`,
have not themselves been refereed). It attacks candidate #2 of
`papers/market_dynamics_survey_area11.md`'s ranked shortlist: Maran & Restelli,
"Online Market Making and the Value of Observing the Order Book," COLT 2026,
arXiv:2605.19584 (fetched and read in full via the arXiv HTML source, not
abstract-only; bylines re-verified through the arXiv API on 2026-09-25). The survey names
two gaps of different textual status: (1) no matching Ω(T^{2/3}) lower bound for the
paper's own Explore-Then-Perturb (ETP) algorithm's Õ(T^{2/3}) oblivious-adversarial regret
bound (Theorem 5). **Corrected 2026-09-25:** the paper makes no claim about the rate's
tightness or optimality and states no lower bound, so this is an unaddressed absence, not
something the authors flag as open; but it is not "silent" on the rate either: §5 of the
paper lists "the bound scales roughly with `T^{2/3}`, which is worse than `√T`" as one of
two "drawbacks" of Theorem 5, without saying whether the gap can be closed. (2) the
**adaptive-adversary** case, which *is* genuinely author-flagged ("Generalizing to a
sequence that can adapt to the agent's actions may be even more difficult", §5) and is left
entirely unaddressed.*

**Verification status (updated 2026-09-25 after the second referee round, exact
wording).** Self-verified by the authoring agent, then **independently refereed twice**.
Round 1: one referee, verdict `MATERIAL_ISSUES`, 8 findings; all were checked again by the
correcting agent (re-derivation by hand, primary-source re-reading, and fresh-seed reruns
with new scripts) and accepted, with qualifications recorded below. Round 2: a second,
independent referee reviewed the corrected text, verdict `MINOR_ISSUES`, no material
findings; its 7 entries (6 requested edits, 1 confirmation) are handled in the "Second
referee pass" subsection below. **The round-2 edits (every passage tagged
`[REFEREE-2 2026-09-25]`, the pooled-ratio wording, the new script
`p21_referee2_ratio_check.py` and its result file) have NOT been re-refereed.**
[REFEREE-2 2026-09-25] Precisely what "refereed twice" does and does not mean: the claims
on the second referee's "checked and survived" list (reproduced in the referee section) were
re-checked independently by a referee on the corrected text, some of them also by the first
referee before correction; the claims on either referee's "not checked" list have not been
independently checked (one qualification: the second referee read the Appendix D proof
structure for consistency but did not re-prove the P1/P2 steps). CR-ETP-safe, §5.5, has been
run by nobody since the original 6 seeds; OPSR/LazyOPSR has not been run by anyone. Do not
read "refereed twice" as "every claim verified twice".

**Status (corrected): gap (1) attempted; no lower bound obtained; a mixed-to-negative
result, with some useful numerics.**
- **Theorem CR-1** (every round yields a valid `𝟙(V_t≤x)` for every grid `x` in that
  round's band) is correct but trivial, and it is **already stated in the source paper**
  just before its Proposition 1. It is not a new lemma (§3).
- The original **Corollary CR-1′ was false as stated** (adaptive-stopping bias). It is
  withdrawn and replaced by a correct, standard time-uniform statement; the bias is
  measured in §3.1.
- **CR-ETP**, a heuristic (no proved regret bound) that keeps refining `F̂` after a
  `⌈√T⌉`-round burn-in instead of freezing it, has *lower mean regret than ETP on constant
  and fast-oscillating `M_t`* at every tested `T` (12 fresh seeds: ratio at `T=80,000` of
  `3.3`–`5.1`, 90% bootstrap intervals `2.5`–`7.5`; the original 6-seed table gave
  `4.5`–`7.8`). **[REFEREE-2 2026-09-25: `3.3`–`5.1` is one noisy 12-seed set. Across five
  seed/implementation sets the per-set ratios span `3.3`–`7.8`; my pooled 24-seed central
  estimates are `3.8`–`6.1`; direction identical in every set (§5.3).]** Fitted local log-log
  slopes: CR-ETP `0.35`–`0.51`, ETP `0.59`–`0.68`
  (§5.3). This is **not a counterexample to any claim of the paper**: on constant `M_t`,
  `93`–`96%` of ETP's regret is its deterministic burn-in floor, the paper's own stochastic
  algorithm OPSR covers constant `M_t` with `Õ(√T)` and is the right baseline (not run
  here), and slopes below `0.5` on constant `M_t` cannot be asymptotic exponents because
  of the exact `⌈√T⌉J*` floor. **[REFEREE-2 2026-09-25: `fast_osc` is also inside the paper's
  own `Õ(√T)` regime (Assumption 6 mean reversion, Theorem 4, LazyOPSR), so both easy
  sequences are covered by the paper's stochastic-side results; LazyOPSR was not run
  (§5.2, §5.3).]**
- **Ramp `M_t`:** inconclusive for Beta(2,2) (three seed sets, three different verdicts);
  CR-ETP is worse for Beta(20,20) in all three seed sets (heavy-tailed: paired z `-1.6` at
  `T=80,000` in my rerun, `-1.9` to `-6.0` at smaller `T`), and the ramp comparison is
  confounded by the static benchmark (§5.4).
- The **multi-epoch lower-bound sketch is retracted as invalid** as written (§6).
- The phrases "provably a design artifact", "rigorous proof", and "rigorous numerical
  proof" are **retracted** (§4). Nothing here is proved about the minimax rate of the
  problem. The question "is `Õ(T^{2/3})` improvable for oblivious `M_t` under this mixed
  feedback" remains fully open, as does gap 2.

Code: `research/problem21_adversarial_market_making_tp23/`
(`p21_common.py`, `p21_algorithms.py`, `p21_sweep_calibration.py`,
`p21_sweep_comparison.py`, `p21_sweep_safe.py`, `p21_chart.py`; added 2026-09-25:
`p21_referee_rerun.py`, `p21_referee_bias_check.py`, `p21_referee_arith_checks.py`; added in
the second round, `[REFEREE-2 2026-09-25]`: `p21_referee2_ratio_check.py`; two docstring/comment
edits in `p21_algorithms.py` and `p21_common.py`, no behaviour change).
Every regret number in §5 comes from `results/*.json` emitted by those scripts, none
hand-transcribed. (Qualification added 2026-09-25: the original §4/§8 sanity-check numbers
`435.10` and "oracle gives exactly `0.0`" had no committed script; they are now
reproduced by `p21_referee_arith_checks.py`.)

---

## Independent referee round (2026-09-25)

*[REFEREE-2 2026-09-25] Two referee rounds exist. This part is round 1; the second referee's
findings (verdict `MINOR_ISSUES`) and how they are treated are in "Second referee pass" at the
end of this section.*

One independent referee reviewed this note (verdict **MATERIAL_ISSUES**). The referee
re-implemented ETP and CR-ETP with fresh code and disjoint seeds (12 seeds, `T=1000`–`80000`)
and re-read the paper. Below, each finding, the correcting agent's own check, and how the
note now treats it. "Accepted" means I re-derived or re-measured it myself first.

| # | Referee finding | Sev. | My check | Treatment now |
|---|---|---|---|---|
| 1 | CR-1 is called "new"; the paper states it verbatim before Prop 1 | material | **Confirmed** in the arXiv v1 text: *"If `x∈[B_t,A_t]`, then `{V_t^clip≤x}` corresponds to `{V_t≤x}`, whichever the value of `V_t`"*; Prop 1 uses `1/t` over `∩𝒜_τ` because OPSR's sets are monotone by design | Accepted. §3 banner; CR-1 relabelled "the paper's own identity"; status, §7, code docstring fixed. Also added a scope caveat (atomic `F` at `x=A_t`) |
| 2 | Corollary CR-1′ (`F̂` is a mean of `N_t(x)` iid draws given `N_t`) is false: band depends on past `F̂` | minor per referee; I rate it substantive because it is a false stated theorem | **Confirmed twice.** (a) exact toy enumeration: `E[F̂∣N=1]=0`, `E[F̂]=p(1+p)/2≠p`. (b) measured on CR-ETP (Beta(2,2), const, `T=15000`, 300 seeds): near the optimal bid `x=0.317`, `corr(N,error)=0.70`, mean error `-0.0125±0.0012`, low-`N` half `-0.026`, high-`N` half `+0.0008` (§3.1) | Accepted. Corollary withdrawn; replaced by the correct "n-th covered sample is iid, time-uniform bound over `n`" statement; "whole technical justification" wording removed; no regret bound for CR-ETP is proved |
| 3 | "Provably a design artifact", "rigorous numerical proof", "counterexample" are unsupported; the right baseline is OPSR | material | **Confirmed.** The `κ` vs `T/√κ` balance is inside an *upper-bound proof*; the authors themselves call ETP "essentially based on the principles of Explore-then-Commit" and say it "no longer attempts to improve `F̂`". Theorem 5 is a worst-case bound. Assumption 4 (`M_t` independent with mean `μ`) includes constant `M_t`, and Theorem 2 gives OPSR `Õ(√T)` whp | Accepted in full. All three phrases retracted (§4, §5.3, §7). OPSR **not run** (see not-checked list) |
| 4 | §6 lower-bound sketch is invalid: ignores static benchmark, violates `M_t∈[0,1]`, invalid CDF plateau, KL asserted | material | **Confirmed, all four.** `μ̂_T=1` for the construction; Jensen (convexity of `J*`) gives tracking-oracle regret `≤0` (recomputed `-4815` Beta(2,2), `-10729` Beta(20,20) on the ramp at `T=80000`); `μ_i` reaches `1.95`, half the epochs infeasible; monotone bump needs `γ≲δ`; KL claim unsupported and suspect | Accepted. §6 rewritten as a retracted failed attempt; "sketch and ramp independently point at the same phenomenon" withdrawn |
| 5 | Ratios "5–8×" and slopes overstated; `0.20` slope is a finite-`T` artefact | minor | **Recomputed.** Stored 6-seed ratios `7.81, 4.65, 4.45, 4.56` (range `4.5`–`7.8`); my 12 fresh seeds `5.08, 4.98, 4.49, 3.30` (`3.3`–`5.1`); referee's `3.4`–`5.5`. Stored `0.201` did not replicate (`0.350`, 90% interval `0.29`–`0.40`). On constant `M_t`, regret `≥⌈√T⌉J*` exactly, so asymptotic slope `≥1/2` | Accepted. All ranges replaced by the full table in §5.3 |
| 6 | Ramp: CR-ETP "worse" verdict rests on a heavy-tailed 6-seed slope; ETP has negative regret on Beta(20,20) ramp (confound); mechanism untested | minor | **Confirmed and sharpened.** Beta(2,2) ramp at `T=80000`: stored CR `191` vs ETP `414` (CR better); referee `683±194` vs `393±33` (CR worse); mine `383±142` vs `412±33`, paired z within `±0.5` at every `T` (indistinguishable). Beta(20,20) ramp: CR worse in all three seed sets (`173.5` vs `14.3`; referee `547` vs `≈21`; mine `298±187` vs `-3.4±20`, paired z `-1.6` at `T=80000`), and ETP's own regret is ≤0 because it beats the static comparator | Accepted. §5.4 rewritten; "failure mode" downgraded to "inconclusive for Beta(2,2), CR-ETP worse for Beta(20,20), confounded by benchmark"; mechanism relabelled untested hypothesis |
| 7 | Slope / speedup ranges inconsistent across the note | minor | **Confirmed** (header `0.39`–`0.50`, table `0.49/0.47`, §5.3/§7 `0.20`–`0.50` vs `0.59`–`0.67`, header omitted the `0.201` row) | Accepted. One table (stored and rerun) is now the only source of these numbers |
| 8 | "Paper does not flag gap 1 / is silent" slightly too strong | minor | **Confirmed** in the paper text: §5 lists `T^{2/3}` worse than `√T` as a "drawback"; no tightness claim, no lower bound. Bylines checked through the arXiv API: Maran & Restelli; Cesa-Bianchi, Cesari, Colomboni, Foscari, Pathak (2411.13993) | Accepted. Header and §1/§2 wording corrected |

**Additional problems the correcting agent found (not in the referee report).**
1. *Phantom theorem in code.* The docstrings of `cr_etp` and `p21_sweep_safe.py` cited a
   "Theorem CR-2" monotonicity proof that does not exist (the note says the property is not
   proved). Comments corrected; behaviour unchanged.
2. *Wrong mechanism detail in §5.4.* It said the price target sweeps all of `[0,1]`; the
   algorithms' decision variable is the running mean `μ̂_t`, which on the ramp sweeps only
   `[0,1/2]`.
3. *Uncommitted sanity check.* §4/§8 cited an oracle/always-explore sanity check with no
   script. Re-derived and now committed (`p21_referee_arith_checks.py`). The wording
   "an oracle playing the exact true optimum every round gives `0.0` regret" holds only for
   constant `M` or a fixed optimum at `μ̂_T`; a per-round-tracking oracle has regret `≤0`
   (Jensen), strictly negative for non-constant `M`. **[REFEREE-2 2026-09-25: the words
   "strictly negative for non-constant `M`" are over-general.** Jensen gives `≤0`; strictness
   needs `J*` strictly convex on the range of `M_t` (by the envelope theorem
   `J*′(μ)=F(b*(μ))−S(a*(μ))`, which must be strictly increasing). It holds for the instances
   computed, Beta(2,2) and Beta(20,20) on the ramp and on fast_osc (four values strictly negative,
   §8). It can fail for other `F`: hand example, `F` a point mass at `0.3` (outside the continuous
   class tested here, inside the paper's model) and `M_t` alternating `0.6/0.4`: `J*(μ)=μ−0.3`
   is affine on `[0.3,1]`, so the tracking oracle's static regret is exactly `0` with `M_t`
   non-constant. Narrowing, not a change of any number.**
4. *Chart title over-claimed* ("not a universal floor"). Retitled; PNG regenerated from
   the same stored JSON (numbers unchanged).
5. *"Broad natural subclass" over-stated.* Only two sequences were tested (constant, and
   period-2 alternation `0.9/0.1`); "bounded recurrence" is not a defined class.
6. *The ETC structure of ETP was presented as read off the proof by this note;* the
   authors state it themselves.
7. *§5.2 calibration is weaker than "reproduces Theorem 5".* On constant `M`, `93`–`96%` of
   ETP's regret is `κJ*∝(log 3T)^{1/3}T^{2/3}`, so the calibration mainly confirms the
   burn-in scaling, not the FTPL analysis. Re-run ETP slopes (`0.678, 0.673, 0.641, 0.585`)
   agree with the stored ones (`0.675, 0.666, 0.643, 0.597`).

**Honest not-independently-checked list (the referee's `not_checked`, with what I did).**
1. Cesa-Bianchi et al. (2411.13993) theorem statements. *Referee: not checked.* **I read
   the statements and proof sketches of Theorems 2 and 3 and Table 1 in the arXiv v2 PDF
   (§6); I did not read the appendix proofs. My reading has not been refereed.**
2. Kleinberg (2004) theorem conditions (Lipschitz vs smooth). *Not checked by the referee
   or me* (not on arXiv; not fetched).
3. Appendix D telescoping proof of Theorem 5 (P1/P2). *Not re-derived by the referee or
   me.* The note's §1 description of the proof structure is therefore not independently
   verified.
4. Whether CR-ETP or CR-ETP-safe admits a proved regret bound. None is claimed; none proved.
5. Fresh runs of block8 and of the safe variant. *Referee: not run.* **I re-ran block8
   (12 fresh seeds, both `F`, §5.3); the CR-ETP-safe results (§5.5) remain the original
   stored 6-seed numbers, checked by nobody.**
6. Size of the adaptive-stopping bias. *Referee: reasoned, not measured.* **I measured it
   in one configuration (§3.1); other instances and the regret impact are unmeasured.**
7. The published PMLR/COLT camera-ready. Only arXiv v1 was read, by the referee and by me.
8. *Additionally, by me:* the OPSR baseline was **not run** (an implementation from the
   paper's pseudo-code would itself be an unreviewed number); the paper's Prop. 1 and
   Theorem 2 proofs were not re-derived; the corrected Corollary CR-1′ proof sketch and
   §6 flaws 3-4 are my own derivations and have not been refereed.

**Parts of the branch that remain unrefereed** (the branch is one long note plus
sweeps, and the referee's independent reruns covered only constant/oscillating/ramp for
ETP and small-burn-in CR-ETP): the whole of §5.5 (CR-ETP-safe), block8 and the
Beta(20,20) calibration rows, §1's extraction of the Appendix D proof, and §2's reasoning
for choosing gap 1 over gap 2. **[REFEREE-2 2026-09-25: status after the second referee, see the
next subsection: the second referee also did not run §5.5 or block8, read Appendix D only for
consistency (P1/P2 not re-proved), and did not comment on §2's judgment call; those four items
therefore remain without an independent check.]**

### Second referee pass (2026-09-25) [REFEREE-2 2026-09-25]

A second, independent referee reviewed the corrected note (branch tip `6893dfc`). **Verdict
`MINOR_ISSUES`, no material findings.** Its summary: it could not refute the corrected note;
every claim the first correction round added survived (the toy, the Jensen numbers, the burn-in
floor and its slope consequence, the `0.70` correlation, the ramp verdicts, and the primary-source
statements about the paper); none of the retracted claims (design artifact, rigorous proof,
counterexample, `T^{2/3}` lower-bound sketch, "new lemma", "Theorem CR-2") survives in a
substantive form. Its method: an independent implementation of ETP and CR-ETP (paper timing:
one-step delay, `μ̂` averaged over rounds `>κ`, seeds `[987654,s,T]`, 12 seeds, `T=80{,}000`,
paired), an independent reproduction of the bias check (150 seeds), an exact hand re-derivation
of the toy and of the Jensen/burn-in arithmetic, a fine-grid recompute of the tracking oracle
(20001 points), and a re-read of the paper's arXiv v1 text and API bylines. It reported 7 entries: 6
requested edits and 1 confirmation. Each was checked by me (paper text re-read, arithmetic redone,
the one disputed number recomputed with a fresh seed set) before the note was edited; edits are
tagged `[REFEREE-2 2026-09-25]` where they occur.

| # | Second-referee finding | Sev. | My check | Treatment now |
|---|---|---|---|---|
| 1 | Title and file name still lean on the retracted framing: the title's "a heuristic beats it" reads as "beats the bound"; the file name asserts "burn-in is a design choice" | minor | **Agreed** on the title (lower empirical regret on a sequence is consistent with any worst-case bound). The file name: `git grep` finds no link to it on this branch, but the branch `docs/ledger-problems-20-27` links to the path at `SYNTHESIS.md` line 710 | [REFEREE-2] Title replaced by the referee's neutral wording. File **not renamed** (a rename would break that link, and this round may not touch `SYNTHESIS.md`/`ROADMAP.md`); the reason is stated at the top of the note; rename left to the coordinator |
| 2 | `fast_osc` is inside the paper's own `Õ(√T)` regime (Assumption 6, Theorem 3, LazyOPSR/Theorem 4); the note only mentions OPSR / Assumption 4 for constant `M_t`; the paper's own example `M_{t+1}=1-M_t` is `fast_osc` | minor | **Confirmed in the paper text** (Eq. 15; "only Assumption 6 covers the sequence"; Theorem 4 `R_T≤√(20783 T log(6T/δ))+O(√T)` w.p. `≥1-δ`). Hand check that the deterministic `0.9/0.1` alternation satisfies Assumption 6 with `μ=0.5` (§5.2) | [REFEREE-2] §5.2 paragraph, §5.3 Baseline bullet, header, §0 row 3, §7, code docstring in `p21_common.py`. The `fast_osc` floor stays "not proved, approximately" (the referee did not check it). LazyOPSR not run |
| 3 | Speed-up range "`3.3`–`5.1`" quoted as the fresh 12-seed range is one noisy seed set; referee's own set gave `4.1`–`6.9`; pooled across sets about `3.3`–`7.8`; "typically `4`–`5×`" slightly low | minor | **Confirmed by recomputation.** Referee-2 ratios from its reported means: `6.92, 6.03, 5.30, 4.11`. Stored JSON (unrounded means): `7.80, 4.65, 4.45, 4.55`. My rerun JSON: `5.08, 4.98, 4.49, 3.30`. A **new** disjoint 12-seed set of mine (`p21_referee2_ratio_check.py`): `7.54, 4.60, 5.64, 4.40` (paired z `18`–`39`); pooled with the rerun (24 seeds): `6.07, 4.78, 5.00, 3.78`, intervals `3.2`–`7.9`. CR-ETP's relative standard error is `14`–`24%` per set | [REFEREE-2] Five-set table added to §5.3; "`3.3`–`5.1`" relabelled as one set in the header, §0, §7 and the Ratio bullet; "typically `4`–`5×`" replaced by "pooled central estimates `3.8`–`6.1×`". No earlier number altered |
| 4 | Ramp verdicts reproduce (Beta(2,2) inconclusive; Beta(20,20) CR-ETP worse; heavy tail) | listed as minor; a survived-check entry, no change requested | Agreed. Its numbers: beta22/ramp ETP `400.8±40.7`, CR `484.5±154.3`, paired z `-0.6`; beta2020/ramp ETP `-27.1±20.8`, CR `456.8±162.0`, paired z `-3.3` | [REFEREE-2] No change to any claim; its numbers added to §5.4 as a fourth seed set for the beta22 row |
| 5 | "Strictly negative for non-constant `M_t`" (tracking oracle) is over-general: Jensen gives `≤0`; strictness needs `J*` strictly convex on the range of `M_t` | minor | **Agreed.** Envelope theorem gives `J*′(μ)=F(b*)−S(a*)`. Recompute of the four values: `-4814.76`, `-10729.32`, `-9203.69`, `-19498.57`, all strictly negative. Hand counterexample outside the tested class: `F` a point mass at `0.3`, `M_t` alternating `0.6/0.4`, `J*(μ)=μ−0.3` affine, oracle regret exactly `0` | [REFEREE-2] Wording narrowed to "holds for the four computed Beta cases, not in general" in the Additional-problems list and §8; no number altered |
| 6 | Stale "Lemma CR-1" / "proved in" labels in code comments; the Appendix D "`Δ_t` at most `1/(t+1)`" index slip is repeated in the note | minor | **Confirmed.** Code lines found by grep. Paper text: ETP's `μ̂_t←((t-κ-1)μ̂_{t-1}+M_t)/(t-κ)` averages rounds `>κ`, so the increment bound is `1/(t-κ+1)`; the paper's inline "`1/(t+1)`" is loose and its final sum uses `√T/(t-κ)` | [REFEREE-2] Code comments fixed (comment/docstring only, AST-checked, no behaviour change); §1 tagged paragraph explains the slip and that I did not re-derive `P2`'s exact constant |
| 7 | Possible factor-2 slip in the paper's Theorem 5 constant (an observation about the paper, not the note) | minor | **Arithmetic redone:** one middle term gives `2+√6≈4.45`, one per side `2+2√6≈6.90>5`; the paper's per-side term equals `2T×` its DKW radius at `δ=1/T` and the final display keeps it once. Unconfirmed by the authors, not checked against a camera-ready | [REFEREE-2] Footnote-style paragraph in §1; no claim of this note depends on the constant `5`; rate unchanged |

**What the second referee checked and could not refute** (its `checked_and_survived`, in
summary): the exact toy (`E[F̂]=p(1+p)/2≠p`); corrected CR-1′ as a standard optional-skipping
argument (proof sketch, not machine-checked); CR-1 stated verbatim in the paper, with the atomic
`x=A_t` caveat; the adaptive-stopping bias reproduced with its own code (150 seeds, Beta(2,2),
constant, `T=15000`: at `x=0.317` correlation `+0.72`, mean error `-0.0110±0.0014`, mean `N=7476`;
at `x=0.683` correlation `-0.75`, error `+0.0141`; the always-covered `x=0.447` about `0`; in
agreement with the note's `0.70 / -0.0125`); Jensen and the tracking-oracle numbers (fine-grid
recompute matches to the digit); the burn-in floor arithmetic (`κ=4297`, `4297×0.087019=373.9`,
`95.6%`, `115.8/124.7=92.9%`, `283` vs `4297` is `15.2×`, `5.37%` of the horizon) and its
consequence that slopes `<0.5` on constant `M_t` are finite-`T` artefacts; the direction of the
speed-up with paired z `19`–`43`; the stored `p21_comparison.json` numbers against the 6-seed
table (ratios and slopes); the paper statements quoted (Theorem 5, Assumption 4, Theorem 2 via
Prop. 6, the ETC and "no longer attempts to improve `F̂`" sentences, the "two drawbacks" sentence,
the adaptive-adversary sentence); the Appendix D structure; both bylines through
`export.arxiv.org`; the §6 flaws (mean of `2c_i` is `1`, `μ_i` reaches `1.95`, a monotone bump
needs `γ≲δ`, chi-square information of order `γ²/δ`); the chart PNG and `p21_chart.py` titles; no
live claim of "Theorem CR-2" remains in code; the abstract, §0 and §7 status wording is at the
right strength.

**The second referee's `not_checked` list, and what is true of each item now.**
1. OPSR was not implemented or run, so the regret gap between CR-ETP and the paper's own baseline
   on constant or mean-reverting `M_t` is unknown. *Still unrun by anyone; LazyOPSR (fast_osc) is
   now also an unrun baseline (§5.3).*
2. CR-ETP-safe (§5.5) was not re-run; the block8 and Beta(20,20)/block8 calibration rows were not
   reproduced; only const, fast_osc and ramp (ETP, CR-ETP) plus the bias check were. *Unchanged.
   My round-1 block8 rerun is not independent.*
3. One seed set and one implementation; `T=80000` only; slope fits and bootstrap intervals not
   reproduced. *I added one more seed set at `T=80000` with the note's own code, not the slope
   fits; the slope fits and intervals of the rerun table remain unreproduced by any independent
   party.*
4. The paper's Prop. 1, Prop. 6, Theorem 2 proofs and the Appendix B/C concentration proofs were
   not re-derived; the P1/P2 steps of Appendix D were read for consistency but not re-proved; the
   factor-2 observation is the referee's own arithmetic. *Unchanged; I re-read the final displays
   and redid the arithmetic only.*
5. Cesa-Bianchi et al.'s theorem statements and Table 1 were not re-read (byline only); Kleinberg
   (2004) not read; the published PMLR/COLT camera-ready not consulted (arXiv v1 HTML only).
   *Unchanged; my round-1 reading of Cesa-Bianchi et al. Theorems 2, 3 and Table 1 (statements
   only) is not refereed.*
6. The stored `p21_referee_rerun.json` per-seed values and the "min paired z" entries were not
   recomputed from the JSON; only the stored comparison JSON was spot-checked. *This round I
   recomputed the `T=80000` ratios and CR-ETP relative standard errors from the JSON files; I did
   not recompute the "min paired z" column, so it is still unchecked by a second party.*
7. The note's own scripts (`p21_referee_bias_check.py` etc.) were not re-run (an independent
   implementation was used); the `fast_osc` floor claim was not checked. *I re-ran
   `p21_referee_arith_checks.py` (reproduces, JSON unchanged); the bias-check script and the
   `fast_osc` floor remain unre-run / unproved.*

**Verification wording, exactly what is true now.** Self-verified by the authoring agent and
refereed independently twice (round 1 `MATERIAL_ISSUES`, round 2 `MINOR_ISSUES`). **The second-round
edits, my recomputation of the speed-up ratio (new seed set, pooled ratios), the hand check of
Assumption 6 for `fast_osc`, the hand counterexample in finding 5, and my reading of the two
Appendix D observations have not been re-refereed.** The items above marked as unchecked are
unchecked by any independent party.

---

## Corrections log (dated 2026-09-25)

Every change made in this round. Original wording is quoted so that no edit is silent;
the pre-correction file is also in git history (`12c2231`).

| Where | Was | Now |
|---|---|---|
| Title, provenance paragraph | "A generalized information lemma, a continual-refinement algorithm that beats it on a broad natural subclass... unfinished lower-bound sketch"; gap 1 "the paper is simply silent on it" | Title and paragraph rewritten; paper's "drawback" sentence acknowledged; "lemma" and "broad natural subclass" removed |
| Status paragraph | "A new, fully-proven information-theoretic lemma"; "genuine, numerically-robust counterexample"; slopes "≈0.39–0.50 vs ≈0.64–0.67"; "close to the stochastic-case Θ(√T)"; sketch "with the correct scaling worked through" | Replaced (see Status above) |
| Verification wording | (none stating verification level) | "Self-verified, then independently refereed once; corrected text not re-refereed" |
| §0 verdict table rows 2, 3, 4, 5, 7 | "Provably the latter"; "Yes, decisively"; ramp slope `0.86` vs `0.74` as failure; sketch "reproduces T^{2/3} exactly" | Rewritten (see §0) |
| §1 related-work paragraph, Appendix D "textbook ETC" sentence | ETC structure as this note's own reading; CB lower bounds only as cited by the paper | Authors' own ETC statement quoted; CB Theorems 2, 3 and Table 1 read (statements only) |
| §2 | "revealed something the survey did not anticipate": ETP's bound "visibly ... an Explore-Then-Commit rate" | Correction note: authors state the ETC structure themselves; judgment call not refereed |
| §3 | "new fully-proven lemma"; "generalization of Prop 1"; Corollary CR-1′ as a theorem | Banner: CR-1 is the paper's own identity; scope caveat; CR-1′ withdrawn and replaced; new §3.1 measures the bias |
| §4 | Title "Why ETP's T^{2/3} is a design choice"; "avoidable in principle"; "concrete numeric form of ... not an environment-imposed floor" | Retitled; retraction banner; precision on when `κJ*` is a floor; arithmetic re-verified |
| §5.1 | CR-ETP observations described as "valid" without qualification | Added: running mean is adaptively stopped (§3.1); heuristic, no proved bound |
| §5.2 | "reasonable confirmation that the implementation is faithful" | Kept, with the burn-in-dominance caveat and rerun ETP slopes |
| §5.3 | "`5–8×`"; "`0.20`–`0.50` ... close to Θ(√T)"; "genuine, numerically robust counterexample"; "holds at every single tested T" | Ratios `4.5`–`7.8` (stored) / `3.3`–`5.1` (rerun); counterexample framing withdrawn; floor argument; full rerun table |
| §5.4 | "honest failure mode"; ramp slope `0.86` vs `0.74`; mechanism "stated precisely"; target sweeps `[0,1]` | "Inconclusive / confounded"; three seed sets; mechanism = untested hypothesis; `μ̂_t` sweeps `[0,1/2]` |
| §5.5 | Heading "...avoid the failure mode?"; "track ETP's own almost exactly"; "clean, mechanistically-understood explanation"; "no systematic degradation of the same order as the small-burn-in failure" | Heading softened; "within the 6-seed noise" (ramp rows differ by up to about 20%); mechanism quantified for constant `M` only; not-re-run flag |
| §5.6 | Chart caption "visually confirming..." | Caption revised to match retitled chart; chart panel titles and suptitle changed |
| §6 | Whole lower-bound sketch and "sketch and ramp independently point at the same phenomenon" | Retracted; flaws 1-6; CB related bound |
| §7, §8, §9 | "Proven, rigorously"; "genuinely i.i.d."; "genuinely, consistently, numerically robustly better"; "replicated on 4 designs" | Rewritten with proven / tested / retracted / open split; reproduction section extended |
| `p21_algorithms.py`, `p21_sweep_safe.py` docstrings | "Theorem CR-2 ... never asymptotically worse" | Corrected (comment-only change) |
| `p21_chart.py`, `problem21_etp_vs_cretp_2026-09-24.png` | Suptitle "design choice, not a universal floor" | Retitled; PNG regenerated from unchanged JSON |
| New files | | `p21_referee_rerun.py`, `p21_referee_bias_check.py`, `p21_referee_arith_checks.py`; `results/p21_referee_*.json` |

**Edits that narrow a stated class or assumption:** CR-1 now needs `P(V_t=A_t)=0` for the
`x=A_t` case (excludes atomic `F`, which the paper's model allows); the "broad natural
subclass" claim is narrowed to two specific sequences.

### Round 2 log (second referee) [REFEREE-2 2026-09-25]

Every change made in the second round. The round-1 log above is not edited except for this
addition; the pre-round-2 file is in git history (`6893dfc`).

| Where | Was | Now |
|---|---|---|
| Title (lines 1-4) | "Numerical evidence that a heuristic beats it on two easy price sequences ... what an independent referee round corrected" | "ETP versus a shorter-burn-in heuristic (CR-ETP) on two easy price sequences ... what two independent referee rounds corrected"; note added that the file name is deliberately not renamed (link from `docs/ledger-problems-20-27:SYNTHESIS.md`) |
| Provenance paragraph, Verification status | "independently refereed once"; "The corrected text has not itself been refereed a second time"; "Nothing in this note has been verified twice by independent parties" | "independently refereed twice (MATERIAL_ISSUES, then MINOR_ISSUES)"; round-2 edits not re-refereed; explicit statement of what "refereed twice" does and does not cover |
| Status bullet (CR-ETP), §0 row 3, §7 tested item 2 | "12 fresh seeds: ratio `3.3`–`5.1`" presented as the fresh range | Tag: one noisy set; five-set per-set range `3.3`–`7.8`, pooled central estimates `3.8`–`6.1`; no earlier number altered |
| Same places, plus §5.3 Baseline bullet, §7 open list | OPSR as the only baseline (constant `M_t`, Assumption 4) | `fast_osc` is inside Assumption 6 / Theorem 4 (LazyOPSR); both sequences covered by the paper's `Õ(√T)` results; LazyOPSR not run |
| §5.2 (new paragraph) | (none) | Assumption 4 / 6 membership of `constant` / `fast_osc`, hand check of Assumption 6 |
| §5.3 (new table, Ratio and floor bullets) | Ratio "typically `4`–`5×`" | Five-set table, pooled 24-seed ratios `6.07, 4.78, 5.00, 3.78`; "typically `4`–`5×`" superseded; rounding note (`7.80/7.81`, `4.55/4.56`) |
| §5.4 (new paragraph) | (none) | Second referee's ramp numbers; arithmetic-check rerun reproduces |
| Additional-problems item 3 and §8 | tracking-oracle regret "strictly negative for non-constant `M`" | Tagged as over-general; strictness needs strict convexity of `J*`; hand counterexample |
| §1 (new paragraph after the ETC correction) | Appendix D "`Δ_t` at most `1/(t+1)`" repeated as stated | Index slip explained (`μ̂` averages rounds `>κ`); possible factor-2 slip in Theorem 5's constant flagged, unconfirmed |
| §8 Referee coverage, §9 | Round-1 coverage only | Round-2 coverage; new script and JSON; sources re-read |
| `p21_algorithms.py`, `p21_common.py` | "proved in p21 Lemma CR-1"; "Lemma CR-1 in the note"; "Fastest possible adversarial noise" | Comment/docstring-only edits (labels corrected; `fast_osc` in the paper's mean-reverting class); AST of executable code unchanged |
| New files | | `p21_referee2_ratio_check.py`, `results/p21_referee2_ratio_check.json` |

**Edits that narrow a stated class or assumption in round 2:** the tracking-oracle
"strictly negative for non-constant `M`" is narrowed to the four computed Beta cases (a sufficient
condition is strict convexity of `J*`). **Edits that widen or relabel without narrowing:** the
speed-up range (`3.3`–`5.1` relabelled as one set; wider pooled range), and `fast_osc`'s
classification (it is inside the paper's mean-reverting class). No theorem or previously
stated number was altered.

---

## 0. Verdict, stated first (corrected 2026-09-25)

| question | answer |
|---|---|
| Which gap did this note attempt? | **Gap 1** (the missing lower bound for ETP's oblivious-adversarial Õ(T^{2/3}) bound), not gap 2 (adaptive adversary). No lower bound was obtained. |
| Is ETP's own Õ(T^{2/3}) bound driven by the environment or by ETP's design? | **Not determined.** (Original answer "provably the latter" is retracted.) ETP's *upper-bound proof* balances `Θ(κ)` against `Θ(T/√κ)` at `κ=Θ(T^{2/3})`, an explore-then-commit trade-off that the authors describe themselves. That says nothing about the minimax rate, and no algorithm-independent statement is proved either way. |
| Does keeping `F̂` refined after a short burn-in (CR-ETP) lower regret in practice? | **On two specific sequences, numerically yes; no bound is proved.** Constant and fast-oscillating `M_t`: mean regret lower than ETP at every tested `T`; ratio at `T=80,000` `3.3`–`5.1` (12 fresh seeds; stored 6-seed `4.5`–`7.8`) [REFEREE-2 2026-09-25: `3.3`–`5.1` is one noisy set; across five seed/implementation sets the per-set ratios span `3.3`–`7.8`, pooled central estimates `3.8`–`6.1`, §5.3]; local slopes `0.35`–`0.51` vs ETP `0.59`–`0.68`. But ETP's regret on constant `M_t` is `93`–`96%` its burn-in floor, slopes below `0.5` cannot be asymptotic there (`R_T≥⌈√T⌉J*`), and the right baseline (the paper's OPSR, `Õ(√T)` on constant `M_t`) was not run. Not a counterexample to anything the paper claims. [REFEREE-2 2026-09-25: fast_osc is inside the paper's mean-reverting class too (Assumption 6, Theorem 4, LazyOPSR `Õ(√T)`), so both sequences are covered by the paper's own `Õ(√T)` results; LazyOPSR not run.] |
| Does it work everywhere? | **Unresolved.** Ramp: Beta(2,2) three seed sets give three verdicts (CR better, worse, equal); Beta(20,20) CR-ETP worse in all three (heavy-tailed); the ramp comparison is confounded by the static benchmark (a per-round-tracking oracle has regret `-4815` / `-10729`). block8: Beta(2,2) CR lower mean (`3.5×`, interval `1.9`–`14.8`) with slope `0.69` vs `0.67`; Beta(20,20) no consistent ordering. |
| Is there a "safe" variant never worse than ETP? | **Empirical only, original 6-seed data, not re-run by anyone, no proof.** ETP's `P1` telescoping step assumes a frozen `F̂` and was not redone for a time-varying `F̂_t`. |
| Is there a matching Ω(T^{2/3}) lower bound for the full oblivious class? | **No progress.** The §6 multi-epoch sketch is invalid as written (static benchmark, `M_t∈[0,1]`, monotone `F`, unproved KL) and is retracted. Open. |
| Does this touch gap 2 (adaptive adversary)? | **No**, deliberately out of scope; §2 records why. |

---

## 1. The source paper, extracted directly (not paraphrased)

Fetched and read in full from the arXiv HTML source
(`arXiv:2605.19584v1 [cs.LG], 19 May 2026`, Davide Maran & Marcello Restelli,
Politecnico di Milano; accepted COLT 2026 / PMLR vol. 336 per the survey — no
separate PMLR camera-ready page was found at fetch time, so the arXiv v1 HTML,
which carries the full appendix proofs, is used throughout and is the most
complete version located). Exact statements, verbatim or near-verbatim from the
extracted LaTeX source:

**The model (§2).** A learner ("maker") posts `(B_t,A_t)∈𝒰:={(b,a):0≤b<a≤1}`
each round against a taker with private valuation `V_t`. Reward
`r(b,a;v,m):=𝟙(v≤b)(m-b)+𝟙(a≤v)(a-m)`. **Assumption 1**: `V_t,M_t∈[0,1]`.
**Assumption 2**: `V_t` i.i.d. from a fixed, unknown cdf `F` (this holds
identically across the stochastic, mean-reverting, *and* adversarial sections —
only the `M_t` process differs between sections). **Assumption 3 (order book
access, their core novelty)**: *"At the end of the round, if `B_t<V_t<A_t` the
agent observes `V_t,M_t`, otherwise only `M_t`."* — i.e. `M_t` is **always**
fully, exactly revealed, every round, regardless of trade outcome; only `V_t`'s
visibility is action-dependent. Static regret (their eq. 3–4, using
`J_t(b,a):=F(b)(M_t-b)+S(a)(a-M_t)`, `S:=1-F`):

```
R_T = sup_{b,a∈[0,1]} Σ_t J_t(b,a) - Σ_t J_t(B_t,A_t).
```

Because `J_t(b,a)` is **affine in `M_t`** for fixed `(b,a)`, this collapses (their
eq. 5) to `sup_{b,a} (1/T)Σ_t J_t(b,a) = sup_{b,a}(μ̂_T-b)F(b)+(a-μ̂_T)S(a)`,
`μ̂_T:=(1/T)Σ_t M_t` — the benchmark is the single best FIXED action for the
*grand average* market price, not a per-round-tracking target. This fact is
load-bearing for everything in this note.

**OPSR / stochastic case (§3, Assumption 4: `M_t` independent, mean `μ`).**
Discretized grid `𝒜:={n/⌈√T⌉ : n=0,…,⌈√T⌉}`. **Proposition 1**: *"For any
`t∈[T], x∈∩_{τ=1}^t 𝒜_τ`, `F̂_t(x)=(1/t)Σ_{τ=1}^t χ_τ(x)` and, for any `δ>0`,
`ℙ(∃t,∃x∈∩𝒜_τ, |F̂_t(x)-F(x)|>√(3log(3T/δ)/(4t))) ≤ δ`"* where `χ_τ(x):=
𝟙(V_τ^{clip}≤x)`, `V_τ^{clip}:=B_τ` if `V_τ<B_τ`, `V_τ` if `B_τ≤V_τ≤A_τ`,
`A_τ+0.01` if `V_τ>A_τ`. OPSR uses this via permanent, monotone elimination
(`𝒜_t⊆𝒜_{t-1}` always) of optimistic/pessimistic-dominated grid points.
**Theorem 2**: `R_T≤√(48T log(9T/δ))+O(√(T log log T))` w.h.p.

**ETP / adversarial case (§5, this note's target).** *"After discussing the
stochastic case… in this section we focus on the case where no assumption is
put on `M_t`, which is allowed to be any sequence of values in `[0,1]`."*
**Explore-Then-Perturb**: for `κ=⌈(log(3T))^{1/3}T^{2/3}⌉` rounds, play
`B_t=0,A_t=1` (pure exploration — note `P(V_t∈{0,1})=0` for a continuous `F`,
so this phase gives **exact**, uncensored `V_t` almost every round); freeze
`F̂:=F̂_κ`; sample `ε~Unif(0,T^{-1/2})` **once**; for the remaining rounds play
`B_t=argmax_{b∈𝒜}F̂(b)(μ̂_t+ε-b)`, `A_t=argmax_{a∈𝒜}Ŝ(a)(a+ε-μ̂_t)`, with
`μ̂_t` the exact running average of `M_t` (full information, no estimation
error). **Theorem 5**: *"Under Assumptions 1,2,3 and let `{M_t}` be any unknown
oblivious sequence… `𝔼[R_T]≤5log(T)^{1/3}T^{2/3}+O(√T log T)."* — expectation
only, not high-probability (a stated consequence of the one-shot `ε`).
**On the adaptive adversary (§5, verbatim)**: *"An assumption of this form is
often called oblivious adversary, and is standard in the literature.
Generalizing to a sequence that can adapt to the agent's actions may be even
more difficult."* — no further discussion, no algorithm, no bound: this is gap
2 in its entirety.

**The Appendix D proof of Theorem 5, extracted precisely (this is the crux of
§4 below).** Splitting `R_T=√T+R_T^{bid}+R_T^{ask}` and bounding the bid term
(ask is symmetric): using Proposition-1-style DKW at `δ=T^{-1}` on the `κ`
exploration samples,

```
𝔼[R_T^{bid}] ≤ 𝔼[R̃_T^{bid}] + √(6log(3T))·T/√κ + 1
```

where `R̃_T^{bid}` uses `F̂` (not `F`) throughout. Then
`R̃_T^{bid} ≤ κ + P1 + P2` where `P1` is bounded by `2√T` via an FTPL
"be-the-leader" induction (Kalai–Vempala) that is valid **only because `F̂` is
held fixed** across the whole induction, and `P2 = Σ_{t=κ+1}^T [F̂(B_t)(M_t-B_t)
- F̂(B_{t-1})(M_t-B_{t-1})]` is bounded via `𝔼[P2]≤√T log T`, using the fact —
proved inline, not cited — that the running mean's increment
`Δ_t:=μ̂_{t+1}-μ̂_t` satisfies `|Δ_t|≤1/(t+1)` **for any bounded sequence
`M_t`, adversarial or not** (a deterministic fact about running averages, used
via the FTPL stability identity `𝔼[f(B_t)]≤𝔼[f(B_{t-1})]+√(T/(t+1)^2)`).
Combining and substituting `κ=⌈(log 3T)^{1/3}T^{2/3}⌉` gives the stated bound.
**The two terms `κ` and `√(6log 3T)T/√κ` are balanced at
`κ=Θ(T^{2/3})` — an explore-then-commit trade-off inside the upper-bound
proof.** *(Corrected 2026-09-25: the original text continued "not a bound derived from
an information-theoretic obstruction. This single observation, read directly off their
own proof, is the starting point for everything in §4–§5", presenting the ETC structure
as this note's discovery and as evidence about the rate. The authors state the ETC
structure themselves in the text of §5 ("essentially based on the principles of the
Explore-then-Commit algorithm", "the subsequent part of the algorithm no longer attempts
to improve the estimate `F̂`"), and a balance inside an upper-bound proof is not evidence
about what is achievable by other algorithms or about the minimax rate. I did not
re-derive the Appendix D proof (P1/P2); this paragraph's description of it is as the
original note gave it, not independently verified.)*

*[REFEREE-2 2026-09-25] Two observations about the paper's Appendix D, from the second
referee's read and from my own re-reading of the arXiv v1 HTML text on 2026-09-25 (their
arithmetic redone by hand by me). I did **not** re-derive P1/P2 or the rest of the proof
(the second referee read it for consistency only). Neither observation affects any claim of
this note, which only quotes Theorem 5 as stated; neither has been seen by the authors.*
*(i) Index slip in an inline step, repeated above.* The paper's ETP computes
`μ̂_t←((t-κ-1)μ̂_{t-1}+M_t)/(t-κ)`, i.e. the running mean of rounds `>κ` only (the code does
the same), so the increment is `(M_{t+1}-μ̂_t)/(t-κ+1)` and `|Δ_t|≤1/(t-κ+1)`. The paper's inline
"`Δ_t` does not exceed `1/(t+1)`", and the `|Δ_t|≤1/(t+1)` written above, are the bound for a mean
over *all* rounds and are too small by the factor `(t+1)/(t-κ+1)` here. The paper's own final sum
uses `√T/(t-κ)`, the shifted form, so its displayed conclusion is consistent with the right increment
up to an index shift. I did not re-derive whether that shift changes the exact constant in
`E[P2]≤√T log T`; a harmonic sum over the shifted index is `O(log T)` either way, so the order
`O(√T log T)` of that term is not in question, and it cannot touch the `T^{2/3}` term.
*(ii) Possible factor-2 slip in Theorem 5's constant.* Appendix D bounds `E[R^{bid}]` by
`E[R̃^{bid}]+√(6log 3T)·T/√κ+1`, says the ask side "follows analogously", and bounds both
`E[R̃]` terms by `κ+2√T+√T log T`. The final "putting everything together" display keeps `+2` and `2κ`
(both sides) but **only one** `√(6log 3T)·T/√κ`. That per-side term equals `2T` times the paper's DKW
radius `√(3log(3T/δ))/(2√κ)` at `δ=1/T` (using `log(3T²)≤2log(3T)`), which arises separately for each
side. With `κ=(log 3T)^{1/3}T^{2/3}`, `√(6log 3T)·T/√κ=√6·(log 3T)^{1/3}T^{2/3}`, so the leading
constant is `2+√6≈4.45` (one middle term, as displayed, `≤5`) or `2+2√6≈6.90` (one per side, `>5`).
This is hand arithmetic (second referee's, redone by me), a reading of a single display, unconfirmed by
the authors and not checked against a published camera-ready version. It leaves the rate
`T^{2/3}log^{1/3}T` unchanged and matters only if the paper's constant `5` is used quantitatively.

**Related work, verbatim citation used in §6**: Cesa-Bianchi, Cesari,
Colomboni, Foscari & Pathak, "Market making without regret," arXiv:2411.13993
(2024) — the fully-censored (pure bandit) predecessor, whose own lower bounds
give `Ω(T^{2/3})` stochastic / `Ω(T)` adversarial (without a Lipschitz-cdf
assumption) under bandit feedback *(as cited by Maran & Restelli; on 2026-09-25 I read
CB's Theorems 2 and 3 and Table 1 in the arXiv v2 PDF: statements and proof sketches only,
see §6)*; and Kleinberg, "Nearly tight bounds for the continuum-armed bandit problem,"
NeurIPS 2004 — the classical continuum-bandit `Θ(T^{2/3})` lower-bound technique that the
original §6 sketch imitated *(retracted; Kleinberg's theorem conditions were not checked
by anyone, see the referee section)*.

---

## 2. Which gap, and why

**Gap 1 (lower bound for ETP) chosen over gap 2 (adaptive adversary).**
Reading Appendix D directly (not just the survey's paraphrase) revealed
something the survey did not anticipate and that materially changed this
note's plan: **ETP's own `T^{2/3}` bound is visibly, from its own proof, an
Explore-Then-Commit rate**, not a bound whose derivation invokes any
adversarial-hardness argument. This is a much more concrete, checkable
starting point than a blind two-instance construction attempt would have been,
and it directly matches this project's own established practice (e.g. problem
20) of reading the primary proof in full before attempting anything, and
preferring a tractable, checkable first move over a harder-but-vaguer target.
*(Correction 2026-09-25: the authors state ETP's explore-then-commit structure themselves
in §5 of the paper, so this was not something "the survey did not anticipate" in the
paper; and an ETC trade-off in an upper-bound proof does not by itself suggest that the
rate is improvable. §2's reasoning for choosing gap 1 is a judgment call and was not
refereed.)*
Gap 2
(adaptive adversary) was set aside for a cleaner reason than "it looked
harder": the source paper gives **zero** formal content to react to for gap 2
(no candidate algorithm, no partial bound, not even an informal conjecture
beyond "may be even more difficult") — there is no proof to read, dispute, or
extend, only a blank page, which this note judged as needing a full from-scratch
model-and-attack design before any adversarial self-check could even begin,
a strictly larger first step than gap 1's "read the ETC trade-off in the
existing proof and ask whether it's necessary."

---

## 3. Theorem CR-1 — every round is informative for grid points in its band,
## not just no-trade rounds (CORRECTED 2026-09-25: this is the source paper's own
## per-round identity, restated; it is not a new lemma)

> **CORRECTION 2026-09-25 (referee finding 1, accepted; verified against the primary
> source).** The original text of this section called CR-1 "the fully-proven technical
> lemma the rest of this note is built on", "a direct, honest generalization of the
> source paper's own Proposition 1", and said the note "needed" and "reproved" a
> per-round form that the authors did not have. That is a misattribution. The source
> paper (arXiv:2605.19584v1, OPSR subsection, text immediately before Proposition 1)
> states the same per-round identity verbatim: *"If `x∈[B_t,A_t]`, then
> `{V_t^clip ≤ x}` corresponds to `{V_t ≤ x}`, whichever the value of `V_t`"*, and
> says that outside the band the estimate of `F̂_t` "gets more difficult, if not
> impossible". Proposition 1 is restricted to `x∈∩_τ 𝒜_τ` because OPSR's estimator
> divides by `t` (every retained point is in every band), not because the per-round
> identity needed a restriction. The only thing CR-ETP does beyond the paper is to
> normalise by a coverage count `N_t(x)` instead of by `t`, which is a bookkeeping
> change. CR-1 is correct, and its three-case proof below is correct, but it is
> **trivial and already in the paper**. It is kept here only because CR-ETP's code uses
> it. It is **not** a new result of this note.

**Theorem CR-1 (the paper's own per-round identity, restated).** *For any round `t` and any `x∈[0,1]` with `x∈[B_t,A_t]`,*
`χ_t(x):=𝟙(V_t^{clip}≤x) = 𝟙(V_t≤x)` *exactly — regardless of which of the
three outcomes (buy / no-trade / sell) occurs at round `t`.*

*Proof.* Three cases, using `V_t^{clip}=B_t` if `V_t<B_t`, `=V_t` if
`B_t≤V_t≤A_t`, `=A_t+0.01` if `V_t>A_t` (the paper's own definition), and
`x∈[B_t,A_t]` throughout.

(a) *Buy trade* (`V_t<B_t`): `V_t^{clip}=B_t≤x` (since `x≥B_t`), so
`χ_t(x)=1`. Also `V_t<B_t≤x`, so `𝟙(V_t≤x)=1`. Equal. ✓

(b) *No trade* (`B_t≤V_t≤A_t`): `V_t^{clip}=V_t` exactly, so `χ_t(x)=𝟙(V_t≤x)`
trivially. ✓

(c) *Sell trade* (`V_t>A_t`): `V_t^{clip}=A_t+0.01>A_t≥x` (since `x≤A_t`), so
`χ_t(x)=0`. Also `V_t>A_t≥x`, so `𝟙(V_t≤x)=0`. Equal. ✓ ∎

*Scope (added 2026-09-25, from the referee's "checked and survived" remark).* Case (c)
uses `V_t>A_t` strictly. Under the reward convention `𝟙(a≤v)` a sale also occurs at
`V_t=A_t`, and the agent then cannot tell `V_t=A_t` from `V_t>A_t`, so for `x=A_t`
the identity fails on an atom at `A_t`. CR-1 as stated therefore needs `P(V_t=A_t)=0`,
which holds for all continuous `F` used in this note (Beta laws) but **not** for the
fully nonparametric class (atomic `F`) that the paper's model allows.

**Corollary CR-1′ — ORIGINAL STATEMENT, WITHDRAWN (false as stated).** The original text
claimed: *"Let `N_t(x):=|{τ≤t : x∈[B_τ,A_τ]}|` and `F̂_t(x):=(1/N_t(x))Σ_{τ≤t:
x∈[B_τ,A_τ]}χ_τ(x)`. Then, conditionally on `N_t(x)>0`, `F̂_t(x)` is the sample mean
of `N_t(x)` i.i.d. `Bernoulli(F(x))` draws."* This is **false** for CR-ETP, because the
band `(B_τ,A_τ)`, hence the count `N_t(x)`, is a function of the past `F̂`. It is an
adaptive-stopping situation: if the early samples at `x` read low, the argmax moves
away, `x` stops being covered, and the low estimate freezes. The original "proof"
(optional skipping) is correct for the statement it actually proves, namely that each
*individual* covered sample is `Bernoulli(F(x))` given the past, but that does **not**
imply that the sample mean is unbiased conditional on the (data-dependent) number of
samples.

*Exact toy check of the failure (independent of CR-ETP; `p21_referee_bias_check.py`,
part 1, also hand-checkable).* Let `X_1,X_2` be i.i.d. `Bernoulli(p)`. Cover `x` in
round 1 always, and in round 2 iff `X_1=1` (a predictable rule). Then `N=1` exactly when
`X_1=0`, so `F̂=0` and `E[F̂ | N=1]=0≠p`; on `N=2`, `E[F̂ | N=2]=(1+p)/2≠p`; and
unconditionally `E[F̂]=p(1+p)/2≠p`.

**Corollary CR-1′ (corrected, what is actually true).** *Fix a grid point `x` and let
`τ_n(x)` be the round of the `n`-th covering of `x` (`∞` if fewer than `n`), and
`Y_n:=𝟙(V_{τ_n}≤x)` on `{τ_n<∞}`, extended by independent auxiliary
`Bernoulli(F(x))` draws otherwise. Then `Y_1,Y_2,…` are i.i.d. `Bernoulli(F(x))`, and
`F̂_t(x)` equals the mean of the first `N_t(x)` terms of this sequence.* Hence, by
Hoeffding plus a union bound over `n≤T` and over the grid, with probability at least
`1-δ`, simultaneously for all `t` and all grid `x` with `N_t(x)>0`,
`|F̂_t(x)-F(x)| ≤ √(log(2(⌈√T⌉+1)T/δ)/(2N_t(x)))`.

*Proof sketch (standard optional-skipping / stack-of-samples argument; re-derived
2026-09-25 but not machine-checked).* `{τ_n=t}` is determined by `V_1,…,V_{t-1}` and `ε`
(the band at round `t` is decided before `V_t` is drawn), so it is
`𝓕_{t-1}`-measurable; `V_t` is independent of `𝓕_{t-1}` with law `F`; the earlier
`Y_1,…,Y_{n-1}` are `𝓕_{τ_n-1}`-measurable. Hence
`P(Y_n=1 | 𝓕_{τ_n-1}) = F(x)` on `{τ_n<∞}`, which gives i.i.d.-ness of `(Y_n)`. The
uniform bound then holds for the *`n`-th sample mean for every `n`*, not for the mean at
a data-dependent stopping count in isolation, which is the whole point of the union
bound over `n`. ∎ (Every claim about the *unconditional* or *conditional-on-`N`* law of
`F̂_t(x)` is not covered by this and is in general false, as the toy shows.)

**What this does and does not buy (corrected 2026-09-25).** The original text said this
was "the whole technical justification for CR-ETP's design", meaning that CR-ETP's
estimate is unbiased and uses genuinely i.i.d. information. The corrected statement gives
a time-uniform confidence radius in terms of the coverage count. **No regret upper bound
is proved for CR-ETP or CR-ETP-safe**, so this corollary does not establish that
continual refinement helps; it only shows that the estimator has a valid uniform
concentration guarantee in coverage counts. The size of the adaptive-stopping bias in
CR-ETP itself is measured in §3.1.

### 3.1 Measured adaptive-stopping bias in CR-ETP (added 2026-09-25)

`p21_referee_bias_check.py` (results: `results/p21_referee_bias_check.json`). CR-ETP
unchanged; `Beta(2,2)`, constant `M_t=0.5`, `T=15{,}000` (`κ_0=123`, grid of `124` points),
300 seeds (`default_rng([515151,s])`). `V` is reproduced from the seed and the coverage
counts/sums are rebuilt offline from the returned bands exactly as `cr_etp`'s update rule
defines them. For each grid point: the error `F̂_T(x)-F(x)`, the count `N_T(x)`, their
correlation across seeds, and the mean error in the lower and upper half of `N_T(x)`
(medians split).

| grid `x` | `F(x)` | mean `N_T(x)` | `corr(N,err)` | mean err | err, low-`N` half | err, high-`N` half |
|---:|---:|---:|---:|---:|---:|---:|
| 0.301 | 0.217 | 2635 | +0.51 | `-0.0161±0.0012` | `-0.0295` | `-0.0028` |
| 0.317 (near `b*`) | 0.238 | 7832 | +0.70 | `-0.0125±0.0012` | `-0.0257` | `+0.0008` |
| 0.447 (always covered) | 0.421 | 14999 | `-0.07` | `+0.0002±0.0002` | `+0.0004` | `-0.0002` |
| 0.683 (near `a*`) | 0.762 | 7309 | `-0.70` | `+0.0124±0.0011` | `+0.0253` | `-0.0006` |
| 0.748 | 0.841 | 231 | `-0.36` | `+0.0099±0.0013` | `+0.0217` | `-0.0051` |

(The toy check of part 1 of the script reproduces `E[F̂∣N=1]=0`, `E[F̂∣N=2]=(1+p)/2`,
`E[F̂]=p(1+p)/2` exactly for `p=0.3,0.5,0.7`.)

What this shows and does not show. The referee's objection is confirmed quantitatively:
the coverage count and the estimation error are strongly correlated for exactly the grid
points the algorithm is deciding between (near the optimal bid and ask), and the estimate
there is biased **against** the point that would be chosen (bid side `F̂` too low, ask side
`F̂` too high, i.e. `Ŝ` too low): points that read poorly early stop being covered and their
poor readings freeze. The bias is about a third of the burn-in-only standard error
(`√(0.238·0.762/123)=0.038`), so it is measurable but not dominant. **Not shown:** whether
this bias changes CR-ETP's regret (not measured), whether it is the cause of any regret
difference in §5, or how it behaves on other instances (only this one configuration was
run).

---

## 4. ETP's upper bound is an explore-then-commit trade-off; an exact exploration cost

> **CORRECTION 2026-09-25 (referee finding 3, accepted).** This section's original title
> was "Why ETP's T^{2/3} is a design choice, made concrete", and the surrounding note
> claimed that ETP's `T^{2/3}` is "provably a design artifact" (verdict table), that §3-§4
> give "a rigorous proof that the published bound's rate is a design artifact" (§6), and
> that §5 gives "rigorous numerical proof" (§6). **No such proof exists, and all three
> phrases are retracted.** What is true: the Appendix-D *upper-bound proof* has a
> `κ` versus `T/√κ` balance, i.e. ETP's *analysis* is an explore-then-commit trade-off.
> The authors say this themselves in the text ("This initial phase … is essentially based
> on the principles of the Explore-then-Commit algorithm", and "The subsequent part of the
> algorithm no longer attempts to improve the estimate `F̂`"), so it is not a discovery of
> this note either. A trade-off inside one algorithm's upper-bound proof says nothing about
> the minimax rate of the problem, and CR-ETP has no proved upper bound. "Rigorous
> numerical proof" is not a thing; §5 is numerics, reported with seed counts.

§1's Appendix-D extraction shows that `κ` and `√(6\log 3T)\,T/\sqrt\kappa` are balanced
in ETP's own upper-bound proof. This section gives an exact, checkable number for the
cost of ETP's burn-in on a specific instance. That cost is real and is a property of
ETP; it does not show that any algorithm can avoid a comparable cost.

**Exact exploration cost for a concrete instance.** Take `F=\mathrm{Beta}(2,2)`
(bounded density on `[0,1]`, `\min f = 1.5>0` at the endpoints — a "nice,"
non-degenerate instance) and `\mu=0.5`. `research/problem21_.../p21_common.py`'s
`true_optimum_J` computes, by fine-grid search, `J^\star(\mu{=}0.5)=0.08702`
(§5's sanity check reproduces this exactly: an "always-explore" `(0,1)`
strategy over `T=5000` rounds realizes regret `435.10 = 5000\times0.08702`,
matching to 5 significant figures). Since during every one of ETP's `\kappa`
exploration rounds the realized reward is **exactly** `0` (a.s., since
`P(V_t\in\{0,1\})=0`) while the best-fixed-action reward rate is `J^\star`, the
`\kappa`-round exploration phase contributes **exactly** `\kappa\cdot J^\star`
expected regret, deterministically, for *this* instance — not an upper bound,
an exact identity. With `\kappa_{\mathrm{ETP}}(T)=\lceil(\log 3T)^{1/3}T^{2/3}
\rceil`, this is `4297` rounds at `T=80{,}000` (`5.37\%` of the horizon) and
`24{,}615` rounds at `T=10^6` (`2.46\%`) — recomputed 2026-09-25 by the referee-round
check (`\kappa=4297`, `24615`; `J^\star(0.5)=0.087019`; `5000\times0.087019=435.095`),
all consistent. (Precision note added 2026-09-25: the "matches a direct simulation to 5
significant figures" statement is a code sanity check that `F(0)=0`, `S(1)=0` make
`J_t(0,1)=0`, i.e. an arithmetic identity, not a statistical confirmation.)
**This cost is paid before a single round of exploitation happens, and is fixed by ETP's
own choice of `\kappa`, independent of whether the realized `M_t` sequence is easy or
hard.** Two precision points added 2026-09-25: (i) the per-round regret contribution of a
burn-in round is `J^\star(\hat\mu_T)-0`, so `\kappa J^\star(\hat\mu_T)` is an exact
*component* of the regret, but the remaining rounds' contribution can be negative when
`M_t` varies (static benchmark), so this gives a regret *floor* only for constant `M_t`,
where every round's reward is at most `J^\star(\mu)`; (ii) the note's original sentence
"this is the concrete, numeric form of 'the burn-in cost is a design choice, not an
environment-imposed floor'" is **withdrawn**: the exact identity shows ETP's burn-in is
costly, not that a shorter burn-in is safe against every oblivious sequence.

The question this raises, and the one §5 tests numerically, is whether continuing to learn
`F` during exploitation (CR-ETP) reduces regret in practice compared with freezing `F̂`.
Corollary CR-1′ (corrected) says the resulting estimator has a valid coverage-count
confidence radius; it does not say the regret improves, and no regret bound is proved.

---

## 5. CR-ETP: continual refinement, tested numerically

### 5.1 The algorithm

**CR-ETP** (`p21_algorithms.py::cr_etp`): identical FTPL/`\varepsilon`
machinery to ETP (same grid `\mathcal A`, same one-shot `\varepsilon\sim
\mathrm{Unif}(0,T^{-1/2})`, same exact running `\hat\mu_t`), but:
- a **much shorter** burn-in, `\kappa_0=\lceil\sqrt T\rceil` (not
  `\Theta(T^{2/3})`);
- `\hat F_t` is **not frozen** after burn-in — every subsequent round, using
  Theorem CR-1/Corollary CR-1′, every grid point `x\in[B_t,A_t]` gets a fresh,
  valid `\mathrm{Bernoulli}(F(x))` observation, folded into a running
  coverage-weighted estimate `\hat F_t(x)=\mathrm{sums}(x)/\mathrm{counts}(x)`.
  *(Added 2026-09-25: each individual observation is valid, but the running mean is an
  adaptively-stopped mean and is biased in the way measured in §3.1. CR-ETP is a heuristic
  with no proved regret bound.)*

**CR-ETP-safe** (same function, `safe_kappa=True`): identical, except
`\kappa_0` is set to ETP's own `\Theta(T^{2/3})` value — i.e. it never
explores *less* than ETP, only *continues learning afterward* where ETP
would freeze.

### 5.2 Calibration: does the implementation reproduce Theorem 5?

Before trusting any comparison, `p21_sweep_calibration.py` runs **plain ETP**
(no modification) on `T\in\{1000,\dots,80000\}`, `12` seeds/point, `F\in
\{\mathrm{Beta}(2,2),\mathrm{Beta}(20,20)\}`, four oblivious `M_t` designs
(`ramp`, `block8`, `fast\_osc`, `constant`). Fitted log-log slopes (theory:
`2/3\approx0.667`):

| instance | fitted slope | instance | fitted slope |
|---|---:|---|---:|
| beta22 / ramp | 0.762 | beta2020 / ramp | n/a (regret ≤0 throughout) |
| beta22 / block8 | 0.672 | beta2020 / block8 | 0.522 |
| beta22 / fast_osc | 0.666 | beta2020 / fast_osc | 0.597 |
| beta22 / constant | 0.675 | beta2020 / constant | 0.643 |

Three of the seven fittable slopes (all three non-ramp `\mathrm{Beta}(2,2)`
instances: `block8`, `fast\_osc`, `constant`) land within `0.01` of the
theoretical `2/3`; the `\mathrm{Beta}(20,20)` instances show more spread
(`0.52`–`0.64`, plausibly finite-`T` effects from a much more concentrated,
harder-to-estimate density) and `ramp` reads visibly *above* `2/3` for both
`F`'s (`0.762` for beta22; beta2020's ramp regret is non-positive throughout
the tested range, so no slope is fittable there at all) — but every fittable
value is a positive, sub-linear rate broadly consistent with the paper's own
`\tilde O(T^{2/3})` claim, and the `\mathrm{Beta}(2,2)` match is close enough
to trust the implementation. **This is treated as reasonable confirmation
that the implementation is faithful to the published algorithm**, not as a
new finding (full numbers: `results/p21_calibration.json`).

*(Caveat added 2026-09-25, referee-round check.)* This calibration is weaker than the
heading suggests. On constant `M_t`, `93`–`96%` of ETP's regret at `T=80000` is the
deterministic burn-in floor `\kappa_{\rm ETP}J^\star\propto(\log 3T)^{1/3}T^{2/3}` (§5.3),
so the fitted slopes near `2/3` mainly confirm the burn-in scaling and that the code
implements the burn-in, not the FTPL part of Theorem 5's analysis. The ETP slopes were
re-measured on fresh seeds in the rerun (`0.678, 0.673, 0.641, 0.585` for beta22/constant,
beta22/fast_osc, beta2020/constant, beta2020/fast_osc) and agree with the stored values
(`0.675, 0.666, 0.643, 0.597`); the referee's independent implementation gave `0.69, 0.68,
0.66, 0.57`. The Beta(20,20)/block8 and ramp rows above were not independently re-checked;
the only fresh block8 data (§5.4) give an ETP slope of `0.087` for beta2020/block8 against
`0.522` here, a reminder that those means straddle zero and their slopes are not stable.

*[REFEREE-2 2026-09-25] Two of the four "oblivious" designs are also inside the paper's own
stochastic / mean-reverting classes.* Each design is a fixed deterministic sequence, so
"oblivious" is accurate, but `constant` satisfies the paper's Assumption 4, and `fast_osc`
(deterministic period-2 alternation `0.9/0.1`, mean `0.5`, starting at `0.9`) satisfies
Assumption 6 (global mean reversion) with `μ=0.5`. My hand check: `X_t=M_t-0.5=±0.4`
alternates, `S_t=0.4` on odd `t` and `0` on even `t`, so
`E[X_{t+1}∣𝓕_t]·S_t=X_{t+1}S_t` equals `-0.16` on odd `t` and `0` on even `t`, hence `≤0`. The paper's own example of a non-independent
mean-reverting sequence (its §4, Eq. 15) is the same alternation with a random start,
`M_1~Unif(0,1)`, `M_{t+1}=1-M_t`, and it says only Assumption 6 covers it; `fast_osc` is the
realization `M_1=0.9`. So `fast_osc` is not a hard-adversary instance for Theorem 5; the
paper's own `Õ(√T)` guarantee for it is **LazyOPSR, Theorem 4** (`R_T≤√(20783·T·log(6T/δ))+O(√T)`
with probability `≥1-δ`, verified in the arXiv v1 text), not OPSR. LazyOPSR was not run here.
(The `fast_osc` docstring in `p21_common.py`, "fastest possible adversarial noise", is annotated
accordingly; behaviour unchanged.)

### 5.3 Head-to-head: ETP vs. CR-ETP (small burn-in) — corrected 2026-09-25

**Original 6-seed sweep (unchanged numbers).** `p21_sweep_comparison.py`, same grid, `6`
seeds/point (paired: identical `V_t,\varepsilon` draws between the two algorithms at each
seed), stored in `results/p21_comparison.json`. The `ratio` column is added; the original
table did not have it.

| instance | ETP slope | CR-ETP slope | ETP regret @ T=80000 | CR-ETP regret @ T=80000 | ratio |
|---|---:|---:|---:|---:|---:|
| beta22 / constant | 0.670 | 0.495 | 389.8 | 49.9 | 7.8 |
| beta22 / fast_osc | 0.667 | 0.474 | 401.2 | 86.2 | 4.65 |
| beta2020 / constant | 0.637 | 0.390 | 124.7 | 28.0 | 4.45 |
| beta2020 / fast_osc | 0.590 | 0.201 | 127.2 | 27.9 | 4.56 |
| beta22 / block8 | 0.671 | 0.736 | 354.1 | 182.5 | 1.94 |
| beta22 / ramp | 0.742 | 0.860 | 414.4 | 191.4 | 2.17 |

(The stored JSON also holds `beta2020/block8` and `beta2020/ramp`, omitted from the original
table; there CR-ETP's `T=80000` regret is worse than ETP's, ratios `0.53` and `0.08`.)

**Fresh 12-seed rerun with disjoint seeds (2026-09-25).** `p21_referee_rerun.py`, seeds
`default_rng([424242, s, T])` instead of `1000*s+T`, `12` seeds/point, paired, same code
(`results/p21_referee_rerun.json`, per-seed values stored). Slope intervals are 90%
bootstrap over seeds; "min paired z" is the smallest, over the six `T`, of the mean paired
difference (ETP minus CR-ETP) divided by its standard error.

| instance | ETP slope [90%] | CR-ETP slope [90%] | ETP @ 80000 (±se) | CR-ETP @ 80000 (±se) | ratio [90%] | min paired z |
|---|---:|---:|---:|---:|---:|---:|
| beta22 / constant | 0.678 [0.669, 0.687] | 0.506 [0.415, 0.581] | 391.0 ± 5.0 | 76.9 ± 18.7 | 5.08 [3.55, 7.55] | 7.2 |
| beta22 / fast_osc | 0.673 [0.663, 0.684] | 0.474 [0.395, 0.549] | 393.5 ± 6.0 | 79.0 ± 18.3 | 4.98 [3.59, 7.18] | 7.3 |
| beta2020 / constant | 0.641 [0.620, 0.662] | 0.391 [0.306, 0.475] | 121.5 ± 1.4 | 27.0 ± 6.6 | 4.49 [3.19, 7.23] | 3.8 |
| beta2020 / fast_osc | 0.585 [0.567, 0.607] | 0.350 [0.291, 0.401] | 124.7 ± 1.7 | 37.8 ± 6.8 | 3.30 [2.50, 4.52] | 1.9 |

The referee's independent implementation (own code, seeds 7001+, 12 seeds) gave ratios
`5.5, 5.1, 5.1, 3.4` on the same four rows, and slopes ETP `0.69, 0.68, 0.66, 0.57` vs
CR-ETP `0.53, 0.47, 0.42, 0.35`. The three seed/implementation sets agree on direction and
roughly on size.

**[REFEREE-2 2026-09-25] Two more seed sets: the "3.3–5.1" range was one noisy draw.** The
second referee's independent implementation (paper timing, disjoint seeds, 12 seeds, `T=80{,}000`)
gave ETP/CR-ETP means `392.5±4.7 / 56.7±7.7`, `393.3 / 65.2`, `124.5 / 23.5`, `127.4 / 31.0`
on the four rows, i.e. ratios `6.9, 6.0, 5.3, 4.1` (my arithmetic on their reported means;
paired z between `19` and `43`), above the range this note had quoted as "the fresh range". I
then ran one more disjoint 12-seed set with the same code as the rerun
(`p21_referee2_ratio_check.py`, seeds `default_rng([313131, s, 80000])`, `T=80{,}000` only;
`results/p21_referee2_ratio_check.json`): ETP/CR-ETP `391.7±4.8 / 52.0±7.5`,
`392.7±4.8 / 85.4±16.9`, `123.7±1.9 / 22.0±3.7`, `126.7±2.2 / 28.8±4.1`, ratios
`7.54, 4.60, 5.64, 4.40`, paired z `39.2, 18.5, 31.5, 34.4` (the direction is confirmed again).
The relative standard error of the CR-ETP mean is `14`–`24%` per 12-seed set in my two sets, so a
single set's ratio is uncertain by roughly that much, and the quoted range moves with the seed set.
All five sets, ratio of means at `T=80{,}000` (the last two columns pool only my own two 12-seed
sets, 24 seeds, with a 90% bootstrap interval that resamples ETP and CR-ETP seeds independently,
as in the rerun table above):

| instance | stored 6-seed | my rerun | referee 1 | referee 2 | my 2nd set | range over sets | my pooled 24 seeds [90%] |
|---|---:|---:|---:|---:|---:|---:|---:|
| beta22 / constant | 7.80 | 5.08 | 5.5 | 6.9 | 7.54 | 5.1–7.8 | 6.07 [4.73, 7.9] |
| beta22 / fast_osc | 4.65 | 4.98 | 5.1 | 6.0 | 4.60 | 4.6–6.0 | 4.78 [3.79, 6.18] |
| beta2020 / constant | 4.45 | 4.49 | 5.1 | 5.3 | 5.64 | 4.5–5.6 | 5.00 [3.99, 6.47] |
| beta2020 / fast_osc | 4.55 | 3.30 | 3.4 | 4.1 | 4.40 | 3.3–4.6 | 3.78 [3.17, 4.58] |

Pooled over all sets the per-set ratios span `3.3`–`7.8`; my pooled 24-seed central estimates
are `6.1, 4.8, 5.0, 3.8` (intervals `3.2`–`7.9`). The header, §0 and §7 figures "`3.3`–`5.1`"
(12 fresh seeds) are therefore one set's range, not a general one; the wording "about `3`–`8×`" in
§5.3 below is the defensible one, and "typically `4`–`5×`" understates beta22/constant (about `6×`)
and slightly overstates beta2020/fast_osc (about `3.8×`). Direction (ETP above CR-ETP on all four
rows) is the same in every set and every implementation. No number above the table was changed.
(Rounding note: the stored-column ratios come from the unrounded means in
`results/p21_comparison.json`: `7.805, 4.654, 4.455, 4.553`, shown as `7.80, 4.65, 4.45, 4.55`;
the `7.81` and `4.56` quoted elsewhere in this note are quotients of the rounded means printed in
the original 6-seed table (`389.8/49.9`, `127.2/27.9`). The difference is in the third digit and
changes no range. Ratios above were recomputed from the JSON files, and the referee-2 ones from
the means it reported.)

**Corrected reading.**
- *Ratio.* The original "`5–8×`" is wrong: the stored table's ratios are `4.5`–`7.8`, the
  rerun's `3.3`–`5.1`, the referee's `3.4`–`5.5`. The `7.8` on beta22/constant is a
  6-seed outlier relative to its rerun interval. Use "about `3`–`8×`, typically `4`–`5×`,
  at `T=80{,}000`, with large seed-to-seed spread in CR-ETP".
  **[REFEREE-2 2026-09-25: "typically `4`–`5×`" is slightly low and "12 fresh seeds `3.3`–`5.1`"
  is one noisy set; see the five-set table above. Use "about `3`–`8×` per set, pooled central
  estimates `3.8`–`6.1×`, direction identical in every set".]** (Wording change only, no number
  altered.)
- *Slopes.* The original "`0.20`–`0.50`, close to Θ(√T)" mixes a non-replicating value:
  the stored `0.201` (beta2020/fast_osc) is `0.350` [`0.29`, `0.40`] in the rerun.
  Rerun CR-ETP slopes are `0.35`–`0.51`. These are **finite-`T` local slopes over
  `T∈[10^3, 8·10^4]`, not asymptotic exponents**: on constant `M_t` the regret is at least
  `⌈√T⌉J^\star` *exactly* (every burn-in round earns `0`, every other round earns at most
  `J^\star`), so the limiting slope there is `≥1/2`. For CR-ETP on beta22/constant the
  floor is `24.6` at `T=80000` against `76.9` observed, and the excess over the floor
  (`4.8` at `T=1000`, `52.3` at `T=80000`) grows with a two-endpoint slope of about `0.55`. For fast_osc I did not prove a floor (the two
  algorithms act on `M_t` only through `\hat\mu_t`, which barely moves, so the same
  floor should hold approximately, but this is not proved). [REFEREE-2 2026-09-25: the second
  referee did not check this either, so it stays "not proved, approximately"; also note
  `fast_osc` is inside the paper's mean-reverting class, §5.2.]
- *Baseline.* On constant `M_t`, `93`–`96%` of ETP's regret at `T=80000` is its
  deterministic burn-in floor `\kappa_{\rm ETP}J^\star` (`373.9` of `391.0` for beta22;
  `115.8` of `121.5` for beta2020). CR-ETP's burn-in is `15.2\times` shorter
  (`283` vs `4297` rounds). Constant `M_t` also satisfies the paper's Assumption 4
  (independent `M_t` with mean `\mu`), so the paper's own OPSR has an `Õ(\sqrt T)`
  high-probability guarantee there (Theorem 2); OPSR, not ETP, is the right baseline.
  **OPSR was not run.** [REFEREE-2 2026-09-25: the second baseline row is covered too.
  `fast_osc` satisfies the paper's Assumption 6 (mean reversion; §5.2), and the paper's
  Theorem 4 gives LazyOPSR `Õ(√T)` w.h.p. there (the paper's concluding section says LazyOPSR
  "yields the same bound in a more general mean-reverting price setting", and its Section 4
  says the regret is "only a constant worse than the stochastic case": `√20783≈144` vs
  `√48≈7`). So **both** "easy sequences" are inside the paper's own
  `Õ(√T)` regimes, which strengthens the point that this comparison is not a counterexample
  and that the paper's own stochastic-side algorithms, not ETP, are the baselines. LazyOPSR
  was not run either.]
- *Withdrawn.* The sentence calling this "a genuine, numerically robust counterexample to
  reading `Õ(T^{2/3})` as the right rate for the oblivious-adversarial case" is retracted.
  Nobody claimed that `T^{2/3}` is the right rate for every oblivious sequence; Theorem 5
  is a worst-case bound over sequences. The numerics show only that ETP's worst-case-tuned
  burn-in is wasteful on two easy sequences and that a heuristic with a much shorter
  burn-in does better on them at these `T`. CR-ETP has no proved regret bound, and the
  corrected Corollary CR-1′ (with the measured bias of §3.1) does not supply one.
- *"Holds at every tested T".* True for the mean regrets in both the stored and the
  rerun data, but the smallest gaps (beta2020, `T≤2500`) are only about `2`–`4` standard
  errors (min paired z above).
- *"Bounded-recurrence subclass".* Only two sequences were tested: constant, and
  period-2 alternation between `0.9` and `0.1`. "Bounded recurrence" is not a defined class
  and the phrase "broad natural subclass" is withdrawn.

### 5.4 Ramp and block8: inconclusive (corrected 2026-09-25; was "The honest failure mode: one-shot drift defeats a short burn-in")

Three seed sets are now available for the ramp (stored 6 seeds; the referee's 12 seeds,
own implementation, as reported by the referee; my 12-seed rerun), and two for block8
(stored; my rerun). All values are mean regret at `T=80000`.

| instance | ETP: stored / referee / rerun | CR-ETP: stored / referee / rerun |
|---|---|---|
| beta22 / ramp | 414 / 393 ± 33 / 412 ± 33 | 191 / 683 ± 194 / 383 ± 142 |
| beta2020 / ramp | 14.3 / ≈21 / −3.4 ± 20 | 173.5 / 547 ± 174 / 298 ± 187 |
| beta22 / block8 | 354 / not run / 350 ± 7 | 182.5 / not run / 99 ± 61 |
| beta2020 / block8 | 43.1 / not run / 16.6 ± 5.3 | 80.8 / not run / 37.8 ± 52.6 |

Rerun slopes (all-six-point fit, 90% bootstrap): beta22/ramp ETP `0.755` [`0.72`, `0.80`]
vs CR-ETP `0.745` [`0.57`, `0.90`]; beta2020/ramp CR-ETP `0.849` [`0.55`, `1.11`] (ETP
slope undefined: its mean regret is negative or near zero); beta22/block8 ETP `0.667` vs
CR-ETP `0.689` [`0.45`, `0.87`]; beta2020/block8 ETP `0.087`, CR-ETP `0.521`, both with
very wide intervals.

*[REFEREE-2 2026-09-25] The second referee's ramp run reproduces the stated verdicts (no
change to §5.4 needed).* Independent implementation, `T=80{,}000`, 12 seeds: beta22/ramp ETP
`400.8±40.7` vs CR-ETP `484.5±154.3`, paired z `-0.6`, CR-ETP per-seed range `-357` to `+1641`
(inconclusive, as stated; this is now a fourth seed set for that row, again with a different
ordering by point estimate); beta2020/ramp ETP `-27.1±20.8` vs CR-ETP `456.8±162.0`, paired z
`-3.3` (CR-ETP worse, heavy tail, as stated; my rerun's `-1.6` and this `-3.3` are the same
direction and the same order of magnitude of noise). The referee also confirmed the tracking-oracle
static regrets `-4814.7 / -10729.2` (ramp) and `-9203.7 / -19498.6` (fast_osc); I re-ran
`p21_referee_arith_checks.py` on 2026-09-25 and reproduced `-4814.76`, `-10729.32`, `-9203.69`,
`-19498.57` (the committed JSON is byte-identical, no change).

**What can and cannot be said.**
- *beta22/ramp: no reliable ordering.* The three seed sets give CR-ETP better (stored),
  worse (referee), and indistinguishable (rerun: paired z within `±0.5` at every `T`,
  slopes `0.755` vs `0.745`). CR-ETP's per-seed regret at `T=80000` ranges from `-92` to
  `+1664` (median `194`) against ETP's `201` to `595` (median `427`): a much heavier tail
  with a lower median. The original "CR-ETP's fitted slope is worse (`0.86` vs `0.74`)" is
  **not reproduced**; "failure mode" is withdrawn for this row.
- *beta2020/ramp: CR-ETP worse in all three seed sets* (direction robust), but heavy-tailed
  (rerun paired z: `-5.3` at `T=1000`, `-1.6` at `T=80000`).
- *The ramp comparison is confounded by the static benchmark.* On the ramp a
  per-round-tracking oracle has static regret `-4815` (Beta(2,2)) and `-10729` (Beta(20,20))
  at `T=80000` (`p21_referee_arith_checks.py`), and ETP's own regret is near or below zero
  for Beta(20,20) because its running mean `\hat\mu_t` tracks the drift and so beats the
  single fixed comparator tuned to `\hat\mu_T=0.5`. The static-regret numbers on a drifting
  sequence therefore do not show that the ramp is a "hard instance". What they show is how
  the algorithm's lagged policy compares with one fixed action.
- *block8:* on Beta(2,2) CR-ETP has lower mean regret at all six `T` (paired z `4.2`–`12.1`;
  ratio at `T=80000` `3.5`, interval `1.9`–`14.8`) but with slope `0.689` vs `0.667` and a
  wide interval; on Beta(20,20) there is no consistent ordering (paired z from `+2.3` to
  `-3.1`), with negative mean regrets in several cells.

**The original mechanism paragraph, relabelled as an untested hypothesis.** The original
text said that CR-ETP's short burn-in leaves every grid point at `O(T^{-1/4})` baseline
accuracy, that refinement only happens for points the band keeps revisiting, and that on a
ramp "the price target visits every region of `[0,1]` exactly once", so no grid point
accumulates data before the target moves on; it added that this "is the same intuition
Kleinberg's classical continuum-bandit lower bound formalizes". **Status: hypothesis,
untested** (no experiment isolates it), and two parts are corrected. (i) The algorithms'
decision variable is the running mean `\hat\mu_t`, which on the linear ramp sweeps only
`[0,1/2]`, not `[0,1]`. (ii) The appeal to Kleinberg's lower bound is withdrawn together
with §6. The measured adaptive-stopping bias of §3.1 is a second, different candidate
mechanism (frozen pessimistic estimates at points that stop being covered); it has not
been tested against the regret either.

### 5.5 CR-ETP-safe: does a larger, ETP-matched burn-in change anything? (heading softened 2026-09-25; original: "...avoid the failure mode?")

`p21_sweep_safe.py` re-runs the comparison using `\kappa_0=\kappa_{\rm ETP}(T)`
(ETP's own, larger value) for the continual-refinement variant. Result,
across all eight `(F,M)` combinations tested: **CR-ETP-safe's mean regret and
fitted slope track ETP's own within the 6-seed noise on the constant, fast_osc and block8
rows** *(softened 2026-09-25 from "almost exactly": on the ramp rows they differ by up to
about `20%` at `T=80000`, `502` vs `414` on beta22, and `-67` vs `+14` on beta2020, which is
inside the ramp's heavy-tailed noise but is not "exactly")* (e.g. beta22/constant: ETP slope
`0.670` vs. safe `0.681`; beta22/ramp: `0.742` vs. `0.782`; beta2020/fast_osc:
`0.590` vs. `0.546` — full table in `results/p21_safe_comparison.json`). The
dramatic improvement seen in §5.3 **disappears** once `\kappa_0` is this
large. The reason is simple: **the §4 exact identity shows the burn-in-phase regret
cost `\kappa_0\cdot J^\star` is already fully incurred and irreversible by the time
exploitation starts** — no amount of subsequent refinement can undo *already-realized*
zero-reward rounds. (Quantified 2026-09-25 for constant `M_t`, where the floor is exact:
on `Beta(2,2)`, `T=80{,}000`, `\kappa_{\rm ETP}J^\star=4297\times0.087019=373.9`, versus the
stored 6-seed means `389.8` for ETP and `381.2` for CR-ETP-safe, i.e. `96\%` and `98\%` of
their regret is the deterministic burn-in; on `Beta(20,20)`, `4297\times0.026947=115.8`
versus `124.7` and `121.4`.) So on constant `M_t` the burn-in *is* almost the whole regret
of ETP and of CR-ETP-safe, and the small-burn-in CR-ETP wins there mostly because its
floor is smaller (`283\times0.087019=24.6`; `283\times0.026947=7.6`). This is an accurate
accounting of the constant-`M_t` numbers; it is not evidence about the worst case.
The earlier sentence calling this "a clean, mechanistically-understood explanation" is
softened: it explains the constant-`M_t` rows only, and the claim that further data is
"numerically negligible" on the other rows is an untested hypothesis.
**The CR-ETP-safe results were not re-run by the referee or in this correction round;
they are the original stored 6-seed numbers.**

A per-seed diagnostic (does CR-ETP-safe ever do measurably worse than ETP on
the *same* realized `V_t,\varepsilon` draws?) found violations in `9`–`26`
out of `36` paired seed/`T` combinations across the eight instances — i.e.
CR-ETP-safe is **not** pathwise dominant over ETP (expected: the two
algorithms' action sequences diverge after round `\kappa_0`, so a per-path
comparison is not the right way to check a worst-case/expectation-level
claim), but the **mean**-regret comparison shows no large systematic degradation on
the stored 6-seed data. This is reported as "empirically no visible harm" at that
sample size, explicitly **not** as a proven "never worse" theorem — see §7 for exactly
why the natural monotonicity argument does not immediately go through as a rigorous
proof. (Wording edited 2026-09-25: the original said "no systematic degradation of the
same order as the small-burn-in failure in §5.4", which leaned on the §5.4 "failure mode"
that is now withdrawn for beta22/ramp.)

### 5.6 Chart (caption corrected 2026-09-25; chart regenerated with corrected titles)

`research/problem21_etp_vs_cretp_2026-09-24.png` (generated by `p21_chart.py`
from the stored 6-seed JSON, no numbers redrawn by hand; the file name keeps its original
date so that links do not break) shows the stored means for `constant` (left) and `ramp`
(right), for ETP, CR-ETP and CR-ETP-safe. Left: CR-ETP sits below both ETP and
CR-ETP-safe at every tested `T` (the latter two nearly coincide). Right: the curves
interleave with no consistent ordering, consistent with §5.4's "no reliable ordering" for
beta22/ramp. **No error bars are drawn and the 12-seed rerun (`p21_referee_rerun.json`)
is not plotted; the panel titles and suptitle were changed on 2026-09-25 because the
originals ("Bounded-recurrence instance", "One-shot drift instance", "a design choice, not
a universal floor") claimed more than the data support.**

---

## 6. The attempted lower-bound sketch — RETRACTED as invalid as written (kept as a record of a failed attempt)

> **CORRECTION 2026-09-25 (referee finding 4, accepted; each flaw below re-derived by
> hand or recomputed by me).** The original §6 presented a "Kleinberg-style multi-epoch
> needle construction" whose scaling calculation "reproduces `T^{2/3}` exactly", named two
> technical gaps (mixed-feedback testing bound; forcing under the perturbed `F`), and
> concluded that "the sketch and the empirical failure mode independently point at the
> same phenomenon". **That sketch is invalid as written, for reasons beyond the two gaps
> the note named, and it does not support even a conjectured `T^{2/3}` lower bound. The
> "independent corroboration" claim is withdrawn.** The original text is preserved in git
> history (commit `12c2231` and its parent `7c85bdd` on this branch). Summary of what it
> did: split `[0,T]` into `K` epochs; set `M_t=μ_i:=2c_i` in epoch `i` with
> `c_i=(i-1/2)/K`, so that the optimal bid for `F_0=Uniform(0,1)` (`b*(μ)=μ/2`, correct)
> is forced into the `i`-th cell; hide a plateau of height `γ`, width `δ≪1/K`, in each
> cell; then argued `K=T^{1/3}`, `Δ=γ=T^{-1/3}`, `τ=T^{2/3}` epoch length.

The flaws:

1. **It ignores the static benchmark (fatal).** Regret is measured against ONE fixed
   `(b,a)`, namely the best action for the grand average `μ̂_T` (eq. 5 of the paper; the
   note's own §1 calls this "load-bearing"). In the construction `μ̂_T = mean_i(2c_i) = 1`
   exactly (recomputed: `1.0000` for `K=20`), and forcing a *different* optimal bid in each
   epoch is irrelevant to a single-comparator regret. Worse, it is the wrong direction:
   `J^\star(\mu)=\sup_b(\mu-b)F(b)+\sup_a(a-\mu)S(a)` is a supremum of affine functions of
   `μ`, hence convex, so by Jensen the average over rounds of `J^\star(M_t)` is at least
   `J^\star(\hat\mu_T)`. A learner that tracks the per-epoch optima therefore has regret
   `≤0` against the static comparator, for every `M`. Recomputed on the note's own linear
   ramp at `T=80{,}000`: the per-round-tracking oracle has static regret `-4815` for
   `Beta(2,2)` and `-10729` for `Beta(20,20)`, versus ETP regrets of order `10^2`. So
   "epoch `i`'s optimal bid lies in cell `I_i`" cannot force regret on anything.
2. **It violates Assumption 1 (`M_t∈[0,1]`).** `μ_i=2c_i` ranges over `[1/K, 2-1/K]`; for
   `K=20` it reaches `1.95`, and exactly half of the epochs have `μ_i>1`. Only half of the
   cells are feasible.
3. **A "plateau of height `γ` on width `δ`" in `F` is not a valid CDF perturbation**
   (`F` must be non-decreasing; adding `γ` on a window and dropping back is not). A
   monotone bump `F_0+γφ((x-θ)/δ)` around a unit-slope base needs `γ‖φ'‖_∞/δ ≤ 1`, i.e.
   `γ ≲ δ`, which conflicts with the sketch's `γ≈1/K`, `δ≪1/K`. (My derivation, not
   checked by anyone else.)
4. **"KL `Θ(γ²)` per informative round" was asserted, not derived, and is suspect for
   exact-observation rounds.** For a CDF bump of height `γ` and width `δ`, an exact
   observation of `V_t` inside the bump carries chi-square information of order
   `γ²/δ`, not `γ²` (back-of-envelope; unchecked). Exact observations occur precisely
   in the no-trade rounds, which is the whole novelty of the feedback model.
5. **The exponent bookkeeping is not evidence.** `K³=Θ(T)` follows from choosing
   `γ≈Δ≈1/K` and `τ≈1/γ²`; that this gives `2/3` is the same arithmetic as in the
   classical continuum-bandit bound and does not test whether the mechanism is correct.
   The original sentence "a wrong mechanism would very likely not land on exactly `2/3`"
   is withdrawn.
6. **"A ramp is this construction with `K=T`" is also wrong,** for the reason in 1. And
   the algorithms' decision variable is the running mean `μ̂_t`, which on the ramp only
   sweeps `[0,1/2]`, not `[0,1]` as §5.4's original mechanism paragraph assumed (see the
   correction in §5.4).

**Related lower bound I could check (2026-09-25).** I read the statements and proof
sketches of Cesa-Bianchi et al. (arXiv:2411.13993v2) Theorems 2 and 3 in the arXiv PDF
(not the appendix proofs). Theorem 2 is an `Ω(T^{2/3})` lower bound for **fully censored
(bandit) feedback**, under i.i.d. `(M_t,V_t)`, independence of prices and valuations, and
Lipschitz cdfs; its hard instance is a base distribution whose expected utility is
maximised on a whole segment of pairs `(b,1)`, with `K` perturbed instances carrying an
`ε=Θ(1/K)` spike, reducing to repeated first-price auctions with unknown valuations.
Theorem 3 gives linear regret when both Lipschitzness and price-valuation independence
are dropped, even for i.i.d. sequences, and their Table 1 lists `T` for (adv), `T^{2/3}`
for (adv+lip), and says "all the rates are optimal up to constant factors", which is
consistent with the note's earlier paraphrase "`Ω(T)` adversarial without a Lipschitz
cdf" (I did not read the appendix proofs behind Table 1's adversarial entries).
Because Maran-Restelli prove `Õ(√T)` for the i.i.d.-price case under the *mixed*
feedback, the bandit-feedback lower bound cannot transfer to that case; whether any
`T^{2/3}` lower bound holds for oblivious `M_t` under mixed feedback is **open, and this
note makes no partial progress on it**.

**Bottom line for gap 1 (replaces the original "honest bottom line").** This note does
**not** deliver a lower bound, a partial lower bound, or a valid construction. What it
delivers on gap 1 is: (a) numerics comparing ETP with the heuristic CR-ETP on specific
instances (§5), with the caveats in §5; (b) a list of pitfalls that any real construction
must respect: the static benchmark (`μ̂_T` comparator, Jensen), `M_t∈[0,1]`, monotone `F`,
and the exact-observation rounds. The question "is `Õ(T^{2/3})` improvable for oblivious
`M_t` under mixed feedback" remains entirely open.

---

## 7. What is proven, tested, retracted, and open (rewritten 2026-09-25)

The original §7 was headed "What is actually proven vs. what remains open" and listed
"Proven, rigorously" items that included the withdrawn Corollary CR-1′ and the
"genuinely, consistently, numerically robustly better empirical rate" of CR-ETP. This is
the corrected split.

**Proven (elementary; re-checked in the referee-correction round):**
1. **Theorem CR-1** (per-round identity `χ_t(x)=𝟙(V_t≤x)` for `x∈[B_t,A_t]`): correct,
   trivial, and stated in the source paper. Needs `P(V_t=A_t)=0` when `x=A_t`.
2. **Corollary CR-1′ (corrected):** the covered samples at a grid point form an i.i.d.
   `Bernoulli(F(x))` sequence, giving a time-uniform confidence radius in the coverage
   count. A standard argument; my re-derivation, proof sketch only, not machine-checked and
   not refereed. **No statement about the law of `F̂_t(x)` given `N_t(x)` is true in general.**
3. **A toy counterexample** to the withdrawn CR-1′ (exact enumeration, §3).
4. **Exact burn-in accounting:** each burn-in round contributes `J^\star(\hat\mu_T)` to the
   regret, and on constant `M_t` the regret is at least `κ_0J^\star` (numbers in §4, §5.3,
   `p21_referee_arith_checks.py`).
5. **The static-benchmark fact:** `J^\star` is convex, so a per-round-tracking oracle has
   static regret `≤0` (§6, flaw 1). Hence the §6 construction cannot force regret.

**Tested numerically (seed counts stated; no proof):**
1. ETP's regret has local log-log slope about `2/3` on the tested instances (stored, rerun,
   and the referee's independent implementation agree). On constant `M_t` this is mostly the
   burn-in floor.
2. CR-ETP has lower mean regret than ETP on constant and fast-oscillating `M_t` at every
   tested `T` (ratio at `T=80{,}000`: `3.3`–`5.1` in 12 fresh seeds, `4.5`–`7.8` in the stored
   6-seed data) [REFEREE-2 2026-09-25: `3.3`–`5.1` is one noisy set, per-set ratios across five sets
   span `3.3`–`7.8`, pooled central estimates `3.8`–`6.1`, §5.3]. Not a counterexample to any
   claim of the paper; OPSR (constant `M_t`) and LazyOPSR (fast_osc, Assumption 6) baselines not run.
3. The adaptive-stopping bias in CR-ETP's `F̂`, measured in one configuration (§3.1).
4. Ramp and block8: inconclusive for beta22; CR-ETP worse on beta2020/ramp in all three seed
   sets; both confounded by the static benchmark (§5.4).
5. CR-ETP-safe shows no large degradation relative to ETP on the original 6-seed data
   (not re-run by anyone).

**Retracted in this round (each labelled where it occurred):** "new fully-proven lemma";
the original Corollary CR-1′; "provably a design artifact"; "rigorous proof" and "rigorous
numerical proof"; "genuine numerically robust counterexample"; "`5–8×`"; the slope ranges
`0.39`–`0.50` and `0.20`–`0.50`; the ramp "failure mode" on beta22; the §6 sketch and its
"independent corroboration"; "Theorem CR-2" (referred to in code docstrings, never proved);
"broad natural subclass".

**Open / not established:**
- **A lower bound** for oblivious `M_t` under the mixed feedback: not obtained, no partial
  result, and the only construction tried is invalid. Whether `Õ(T^{2/3})` is improvable
  here is fully open.
- **Any regret upper bound for CR-ETP or CR-ETP-safe.** ETP's `P1` telescoping step is a
  "be-the-leader" induction that holds because `\hat F` is one fixed function; a
  time-varying `\hat F_t` (and, per §3.1, an adaptively-stopped one) requires redoing it, and
  this was not done. (The Appendix D proof itself was not re-derived by the referee or me.)
- **Which oblivious sequences admit sub-`T^{2/3}` regret.** No theorem, no defined
  "recurrence" statistic; the original attempt at a balance calculation was reported as a dead
  end (burn-in size, dwell time and grid resolution interact) and remains so.
- **The OPSR baseline on constant `M_t`** (and on any sequence covered by Assumption 4).
  [REFEREE-2 2026-09-25: and the **LazyOPSR baseline on `fast_osc`** and on any sequence covered
  by Assumption 6 (Theorem 4). Neither has been run by anyone.]
- **Gap 2 (adaptive adversary)** is untouched, per §2.
- **No applied bridge was run**, per the project's "crack the math first" rule.

---

## 8. Limitations and honest residue (edited 2026-09-25)

- **Seed counts and horizon.** `6` seeds per point (stored sweeps), `12` (calibration,
  rerun, referee), `T` up to `80{,}000`, chosen to keep runs short on this machine. CR-ETP
  regret is heavy-tailed on ramp and block8 (CR-ETP per-seed range `-580` to `+1664` at `T=80000` across the ramp and block8 rows),
  means straddle zero on Beta(20,20) block8/ramp, and slopes there are unstable (e.g. ETP
  on beta2020/block8: `0.522`, `0.270`, `0.087` across three runs). Fitted slopes are
  finite-`T` local slopes, not exponents. The original sentence "the qualitative pattern
  (bounded-recurrence helps, drift doesn't) is consistent and robust across both tested `F`'s
  and replicated on 4 different `M_t` designs" is **withdrawn**: "helps" holds on constant
  and fast_osc only, and "drift doesn't" is inconclusive for beta22.
- **Only two `F`'s were tested** (`Beta(2,2)` and `Beta(20,20)`), both continuous and
  smooth. The paper's class is fully nonparametric; CR-1 additionally needs
  `P(V_t=A_t)=0`, which fails for atomic `F`.
- **The regret quantity is the paper's pathwise static regret** (§1, eq. 3–5, realized
  `\hat\mu_T`), computed exactly from `F` (not from realized `V_t`). It can be negative for
  a single path, and it is very weak against a tracking policy on non-constant `M_t`
  (tracking oracle: `-4815`, `-10729` on the ramp; `-9204`, `-19499` on fast_osc, at
  `T=80000`, Beta(2,2) and Beta(20,20)). *(Correction 2026-09-25: the original text said an
  oracle playing the exact true optimum every round gives exactly `0.0` regret. That holds
  for constant `M_t` or a fixed optimum at `\hat\mu_T`; a per-round-tracking oracle has regret
  `≤0`, strictly negative for non-constant `M_t` [REFEREE-2 2026-09-25: "strictly negative" holds
  for the four computed Beta cases but not in general, see the referee section, finding 5].
  The always-explore identity
  `T·J^\star=435.095` at `T=5000` is now reproduced by `p21_referee_arith_checks.py`; the
  original check had no committed script.)*
- **"Recurrence" is descriptive, not a defined statistic.** Turning it into one with proven
  matching upper and lower bounds is the natural next step and is not done.
- **CR-ETP uses the same coarse `\lceil\sqrt T\rceil`-point grid as ETP.** A finer or
  adaptively refined grid was not explored.
- **Sources.** Only the arXiv v1 HTML of the source paper was read (not the PMLR/COLT
  camera-ready). Cesa-Bianchi et al. were read as an arXiv v2 PDF for theorem statements and
  proof sketches only; Kleinberg (2004) was not read.
- **Referee coverage.** See the referee section: CR-ETP-safe (§5.5), the Appendix D
  extraction, block8 and Beta(20,20) calibration rows were not independently checked by the
  referee; the safe variant and Appendix D were not checked by me either. [REFEREE-2 2026-09-25:
  a second referee later re-ran constant, fast_osc and ramp for ETP and CR-ETP and the bias check,
  and read Appendix D for consistency; it did not run CR-ETP-safe, block8 or the Beta(20,20)/block8
  calibration rows, and did not reproduce the slope fits or bootstrap intervals. Those remain
  unchecked by any independent party.]

---

## 9. Reproduction

```
cd research/problem21_adversarial_market_making_tp23
python p21_sweep_calibration.py   # ETP calibration (~2 min)
python p21_sweep_comparison.py    # ETP vs CR-ETP (small burn-in), 8 instances, 6 seeds (~5 min)
python p21_sweep_safe.py          # ETP vs CR-ETP-safe, 6 seeds (~4.5 min)
python p21_chart.py               # regenerates the summary PNG from the stored 6-seed JSON

# added 2026-09-25 (referee-correction round); run ONE python process at a time on this machine
python p21_referee_rerun.py           # constant/fast_osc/ramp, 12 disjoint seeds, per-seed output (~7.5 min)
python p21_referee_rerun.py block8    # block8 only -> results/p21_referee_rerun_block8.json (~2.2 min)
python p21_referee_bias_check.py      # toy enumeration + adaptive-stopping bias measurement, 300 seeds
python p21_referee_arith_checks.py    # deterministic arithmetic: kappa, J*, floors, Jensen tracking oracle, sec-6 construction

# added in the second referee round [REFEREE-2 2026-09-25]
python p21_referee2_ratio_check.py    # one more disjoint 12-seed set, T=80000 only, constant/fast_osc x 2 F, pooled with the rerun (~4.5 min)
```

All outputs land in `research/problem21_adversarial_market_making_tp23/results/*.json`
(original: `p21_calibration.json`, `p21_comparison.json`, `p21_safe_comparison.json`, none
overwritten; added: `p21_referee_rerun.json`, `p21_referee_rerun_block8.json`,
`p21_referee_bias_check.json`, `p21_referee_arith_checks.json`; second round,
`[REFEREE-2 2026-09-25]`: `p21_referee2_ratio_check.json`), committed alongside this
note, plus `research/problem21_etp_vs_cretp_2026-09-24.png`. The `block8` command-line option
was added to `p21_referee_rerun.py` after its default run; the default behaviour is
unchanged. The source paper (arXiv:2605.19584v1) was fetched and quoted in §1; on
2026-09-25 the CR-1 sentence, Proposition 1's scope, Assumption 4, Theorem 2, Theorem 5 and
the "drawbacks" sentence were re-checked against the arXiv HTML text, and the bylines of
both cited papers against the arXiv API (`export.arxiv.org/api/query`).
[REFEREE-2 2026-09-25] In the second round I additionally re-read, in the same arXiv v1 HTML,
Eq. 15, Assumptions 5 and 6, Theorems 3 and 4, the ETP pseudo-code's `μ̂_t` update, and the
final displays of Appendix D; and re-ran `p21_referee_arith_checks.py`, which reproduced the
committed JSON (`git status` shows the file unchanged; `κ=4297`, `24615`, `373.9`, `115.8`,
`-4814.76`, `-10729.32`, `-9203.69`, `-19498.57`). The arXiv API records of both papers were
fetched again on 2026-09-25 and the bylines match the note (2605.19584: Davide Maran, Marcello
Restelli; 2411.13993: Nicolò Cesa-Bianchi, Tommaso Cesari, Roberto Colomboni, Luigi Foscari,
Vinayak Pathak; the latter's API title is "Market Making without Regret", the note writes
"Market making without regret"). The stored 6-seed table values
were cross-checked against `results/p21_comparison.json` by the second referee, not by me
in this round.

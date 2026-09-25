# Problem 28, attempt 1: the uniform-loss prediction-market AMM (Moallemi-Robinson-Zhu) -- what is true about Theorem 10, and the 1-D classification

Branch `attempts/problem28-prediction-market-uniform-loss-boundary` (from `survey/area12-frontier-financial-paradigms`, survey rank 1).
Date 2026-09-25. Code and JSON: `research/problem28_prediction_market_uniform_loss_boundary/`.
Pure math. No data (see section 9). No trading claim of any kind.

STATUS OF THIS NOTE [REFEREE 2026-09-25: wording updated]: **self-verified, then independently refereed once; the corrections have not been re-refereed** (referee verdict
MINOR_ISSUES, 2026-09-25; the "corrections" are the edits made in response to that referee, tagged below). The results were written by one author; two adversarial rounds by the same author are recorded in section 7; one
independent referee round is recorded in the next section. Earlier problems in this programme had material errors found by independent referees after the authors'
own multi-round checks (ledger `docs/ledger-problems-20-27`), so every weak step is flagged inline with `[WEAK]` and collected in section 8. Every edit made in
response to the referee is tagged `[REFEREE 2026-09-25]` at the place it was made; original wording that was replaced is quoted in the tag, never silently removed.
(Before the referee round this paragraph read: "It has NOT been refereed.")

---------------------------------------------------------------------------------------------------------------------------------

## Independent referee round (2026-09-25)

One independent referee reviewed this note against the paper's v2 HTML. **Verdict: MINOR_ISSUES; no material findings.** The referee could not refute any stated theorem,
number or conclusion. Nothing in sections 0-8 below was changed in a theorem statement or in a reported number; the edits are precision, scope and labelling
edits, each tagged `[REFEREE 2026-09-25]`. New material added in response is un-refereed (see the last list of this section).

**What the referee reports having confirmed** (from the referee's summary, not re-verified here except where noted in "Recomputed"): their copy of the paper has the same
SHA-256 as the raw download in `source/`; the printed Theorem 10 (Definition 9, Theorems 10-11, Assumptions 3 and 5, Propositions 6-7, Theorem 13, Lemma 16, Appendix
B.5-B.6 were re-read) is false on its own printed class, with `V_a = p^a q^(1-a)` re-derived by hand (`G^2 V_a'' = -a(1-a) V_a`) and `x^a y^(1-a)` confirmed to meet
Assumption 5; the printed theorem is internally inconsistent (it implies eigenvalue uniqueness); the B.5 exponent slip and the B.6 boundary term (`V V' -> +-1/2` for
`sqrt(pq)`) are real; and the referee's own re-derivations of this note's Lemma 1, Theorem 1 (all three regimes), Theorem 2(a) (the `W(0+)=0` step), Theorem 3(a-b),
Theorem 4 (including the logit `U''/U` argument) and the K1, K2 and K3' arguments found them sound.

**Findings and how the note now treats each** (`F1`-`F5`; all rated `minor` by the referee):

| # | referee finding | how the note now treats it | where edited | does the edit narrow a class or claim? |
|---|---|---|---|---|
| F1 | Printed Theorem 10 is false on the printed class (confirmed; NOT a finding against the note). Extra elementary competitors: sine profile `V = (sin pi p)^s`, sup ratio exactly `s`, below `b* = 1/4` for `s < 1/4`; Gaussian score `V = (1+z^2)^(-b/2)`, sup ratio `b`. | Confirmed and added as an explicit sine-profile counterexample (the note previously had the sine-profile failure only through Theorem 2(b) and the special-function family `sqrt(sin) P^{-mu}_{-1/2}` of 3.8, not as an elementary competitor). Gaussian competitor already in 3.8, 6.3; exact ratio formula added. **The referee's parenthetical figures "0.09 at s=0.1, 0.16 at s=0.2" are `s(1-s)`, the value at the ends, not the sup; the sup is `s = 0.1, 0.2`** (recomputed). | 0 item 1; 3.2 P1 | no (adds a counterexample) |
| F2 | The note lists absorbed BM (`G = 1`) as a printed-class case where Theorem 10 is true, without noting that `G = 1_{0<p<1}` violates Assumption 3. | Accepted, with one precision: the violated item is Assumption 3(i) (continuity on `[0,1]`: `G(0) = 0` but `G(0+) = 1`); 3(iii) holds (`liminf G/p = +inf > 0`). The note's proofs use only the two consequences listed in (A1), which `G = 1` has, so the results hold for it under (A1), but it is not in the paper's Assumption 3 class. In-class regular-regular instances: Wright-Fisher and any Assumption-3 `G` with `G >= c sqrt(p)`, `G >= c sqrt(1-p)` near the ends. Flagged with a dagger in the table and at each mention. | 2.2 (A1); 0 item 3; 3.5; 3.8 table; 3.10 | yes, scope only: "absorbed BM is in the printed class" is withdrawn; the theorems are unchanged (they hold under (A1)) |
| F3 | "finite reserves cannot be the intended class" (3.2 P5, section 0, 8.2(b)) is imprecise: the argument only shows that no uniform pool of a Hardy-type profile has finite reserves; it does not exclude finite reserves as a class for the competitors `V` alone. | Accepted. The inference "cannot be the intended class" is withdrawn as unproved. New Remark 3.6b (short proofs from Theorem 3(a), Lemma 1(a)): for `V in C^1[0,1]` the inequality `rho(V) >= b*` holds, and equality is never attained on a profile with a Hardy end, so finite reserves for the competitors is a **third repair** of the inequality half of Theorem 10, next to finite energy and domination. Under it the "equality iff V is a multiple of V*" clause is vacuous (V* has unbounded reserves). | 0 item 3; 3.2 P1, P5; new 3.6b; 5 rows 19, 21; 8.2(b) | yes: a previously asserted exclusion is withdrawn; a third repair is added |
| F4 | The label "Hardy-type end" is applied to any end with `E_0 = inf`, including the Gaussian score, where `p^2 w -> 0` (local Hardy constant 0). | Accepted as terminology only; the mathematics was already correct (3.11, script 04 Part B). "Hardy-type" in this note means **`E_0 = inf`** and does not mean Hardy-critical (`p^2 w -> c > 0`). Definition made explicit in 2.1. Recomputed: the Gaussian end integral is `E_0 = int Phi(z)/phi(z) dz ~ int dz/abs(z)` (log-divergent in `z`, i.e. loglog in `1/p`). The referee's displayed integral `int dz/phi(z)` is `int w dp`, not `int p w dp`; the conclusion (divergence) is unaffected. | 2.1; 0 item 3 | no |
| F5 | Some reference values in the numerics tables (6.4) are finite-truncation upper bounds, not exact values; the `b* = 1/4` entry for the mixed profile `w = 1/(p^2 q)` rests on a numerical positivity test, and `1/(p^2 q) = 1/p^2 + 1/(pq)` has an extra positive term, so `b* < 1/4` is not excluded by the local Hardy constant alone. | Accepted. The 6.4 caveat is extended to say which "reference" entries have a proof and which are only the local-Hardy upper bound. For the mixed profile a hand proof of `b* = 1/4` is now given (un-refereed): `V = sqrt(p) (1-p)^(1/4)` is a positive supersolution, `-V''/V = w/4 + 3/(16 q^2)`, so Picone gives `b* >= 1/4`; the local Hardy constant gives `<= 1/4`. Also, the H6 row at `b = 0.2505` is a window artefact (`0.2505 > 1/4 >= b*`, first zero at `ln p = -139.7`, outside the `-80` window). The non-symmetric row's `1/4` is only the upper bound, equality not proved here. | 6.4 (after "Reading"); 7 H6; 8.1 item 8; 5 row 20 | no |

**Recomputed by me for this round** (script `p28_09_referee_round_checks.py`, results `results/09_referee_round_checks.json`, mpmath 50 digits and one scipy integration; single process, `OMP_NUM_THREADS=1`, BelowNormal priority):
* (A) Sine profile: `-G^2 V''/V = s(1-s) + s^2 sin^2(pi p)` for `V = (sin pi p)^s` (max relative residual `1.9e-49` at 28 points); sup `= s` at `p = 1/2` (`0.1, 0.2, 0.24, 0.3` for `s = 0.1, 0.2, 0.24, 0.3`), end value `s(1-s)` (`0.09, 0.16, 0.1824, 0.21` to the printed digits at `p = 0.001`). So the sup is below `b* = 1/4` for `s < 1/4`; the referee's counterexample is right and their quoted figures are the end values.
* (B) Gaussian competitor `V = (1+z^2)^(-b/2)`, derivatives taken in `p`: `-G^2 V''/V = b - b(b+2) z^2/(1+z^2)^2` (max relative residual `3.8e-50`), sup `= b` at `z = 0`.
* (C) Mixed profile `w = 1/(p^2 q)`: `-V''/V - w/4 = 3/(16 q^2)` for `V = sqrt(p) q^(1/4)` (relative residual `2.8e-33` at seven points; also `1/(p^2 q) = 1/p^2 + 1/(pq)` exactly).
* (D) Gaussian end integral: `int_1^T Phi(-t)/phi(t) dt - ln T = -0.2618, -0.26668, -0.26673, -0.26673` at `T = 10, 100, 1000, 10000` (log divergence).
* (E) Mixed profile, `b = 0.2505`: first zero of the solution vanishing at `p = 1` at `ln p = -139.73` (half-period `pi/sqrt(b - 1/4) = 140.5`), outside the script-08 window `ln p >= -80`; `b = 0.26, 0.3`: first zeros `-30.64, -13.27` (script 08 gave `-30.66, -13.27`; the difference is the grid spacing, `0.01` here versus `0.02`); `b = 0.25`: no zero to `ln p = -400`.
* Also checked by hand: `G^2 V_a'' = -a(1-a) V_a` (the referee's quoted `0.21` at `a = 0.3` and `0.0475` at `a = 0.05` equal `a(1-a)`; no new computation was needed).

**Not independently checked** (honest list). *Provenance:* the referee output handed to this edit round contains a verdict, a summary and five findings but **no explicit `not_checked`
field**; the list below is therefore reconstructed by me from what the referee's summary says it did check, and everything not named there is treated as not independently
checked. If the coordinator holds the referee's original `not_checked` list it should replace this one.
* Theorem 3(c) and hypothesis (H) for general `G` (the referee only remarks that the note already labels it; verified only for logistic and sine by the author).
* The black boxes BB1-BB4 (Hardy/compact embedding, standard nonoscillation facts, Widder's theorem, parabolic-cylinder / Ferrers-Legendre special functions), in particular Widder's theorem against its source (8.1 item 7) and the exact positive cone in H-H (BB2).
* Everything about `K >= 4`, Proposition K2(4) (grid concavity tests) and the K2/K3 numerics (script 05, 07 H4/H4b/H5) as numerics; the referee is reported to have checked the K1, K2, K3' *arguments* only.
* Numerics of scripts 04, 06, 07, 08 (Riccati, FEM, hostile-shape hunts, mixed and Wright-Fisher scans) beyond the counterexample values the referee recomputed; the table in 6.4 as a whole.
* The claim that the paper's Proposition 8, Theorems 13-14 and Corollaries 12, 15 are unaffected (the referee read Theorem 13 and Propositions 6-7 only).
* Citation integrity: bylines and arXiv ids (1), the adjacent papers, the Crossref items, the Paradigm blog reading, and the completeness of the follow-up literature search (1). As I read the referee's summary, its SHA-256 match covers the paper's v2 HTML only.
* Section 3.9 (interpretation, not a theorem), the economic reading of the liquidity schedule, and section 9 (data).
* **All new material added in this round**: Remark 3.6b (finite reserves), the hand proof of `b* = 1/4` for `w = 1/(p^2 q)`, the sine-profile counterexample as an explicit statement, the (A1) precision for `G = 1`, and script 09. These have had the author's own hand derivation plus the script-09 numerics and nothing more.

---------------------------------------------------------------------------------------------------------------------------------

## 0. Verdict in one page

Source: C. C. Moallemi, D. Robinson, B. Zhu, "Uniform-Loss Automated Market Making for Prediction Markets", arXiv:2607.17428v2 (23 Jul 2026)
(byline and id checked through the arXiv API, section 1). For a volatility profile `G` the uniformity problem is
`G^2 V'' + b V = 0`, `V(0)=V(1)=0`, `V>0` (their Definition 9); their Theorem 10 says `sup_p(-G^2 V''/V) >= b` for every admissible `V`, with equality iff `V`
is a multiple of the eigenfunction; Theorem 11 says a pair `(b,V)` exists.

1. **The survey's premise is right, and it is stronger than the survey said.** Theorem 10 as printed is false for the paper's own logistic example
   `G = p(1-p)` (and for their Gaussian-score and most-exciting-game examples), by an exact elementary family, `V_a = p^a (1-p)^(1-a)`, `0<a<1`, which
   satisfies `G^2 V_a'' = -a(1-a) V_a` *exactly* and lies in the printed class of competitors (it is even concave, and is the pool value of the weighted geometric-mean pool `x^a y^(1-a)`, a valid AMM under the paper's own Assumption 5). The survey's `cosh(kx)/cosh(x/2)`
   is `V_{1/2-k} + V_{1/2+k}`. Verified in exact rational arithmetic (section 6.1). [REFEREE 2026-09-25] The referee also gives an elementary competitor for the sine profile `G = sin(pi p)/pi`: `V = (sin pi p)^s` has `-G^2 V''/V = s(1-s) + s^2 sin^2(pi p)`, so `sup = s < 1/4 = b*` for `s < 1/4` (recomputed, script 09 A; the referee's quoted `0.09, 0.16` are the end values `s(1-s)`). Independently of any counterexample, the printed Theorem 10 already
   implies that the eigenvalue is unique, which the authors' own remark after Theorem 11 (a "family of admissible eigenpairs") and their own
   Theorem 13 (applied to `V_a`) contradict.
2. **The survey's diagnosis of the proof is right, and there is one more error the survey did not list.** The Appendix B.5 exponent slip is real
   (`(1 +- sqrt(1+4c))/2` should be `(1 +- sqrt(1-4c))/2`); the B.6 integration by parts fails; and Lemma 16's "critical form, unique ground state" fails for
   the paper's own most-exciting-game profile (subcritical at the top of the spectrum).
3. **What is true (proved, section 3).** Let `E_0 = int_0 p/G^2`, `E_1 = int^1 (1-p)/G^2`.
   * If `E_0, E_1 < inf` (Wright-Fisher, and absorbed Brownian motion under the weaker hypothesis (A1) of 2.2; [REFEREE 2026-09-25] `G = 1_{0<p<1}` is NOT in the paper's Assumption 3, item (i), see F2): Theorem 10 is TRUE on the whole printed class of competitors, no energy assumption; the eigenpair is unique.
   * If `E_0 = inf` or `E_1 = inf` ("Hardy-type" end; covers the logistic, Gaussian-score and most-exciting-game examples; [REFEREE 2026-09-25] "Hardy-type" here means only `E = inf`, not Hardy-critical: for the Gaussian score `p^2 w -> 0`, see 2.1): the Dirichlet condition `V(0)=0`
     is void; the admissible eigenvalues fill exactly `(0, b*]`, `b*` the bottom of the Rayleigh quotient; Theorem 10 is false for every eigenpair;
     `inf` over the printed class is `0`, not attained; every uniform pool has unbounded reserves, so finite reserves cannot be the class in which the eigenfunction `V*` itself lies [REFEREE 2026-09-25: this replaces the original "so \"finite reserves\" cannot be the intended class", which was not proved; finite reserves for the competitors only is a legitimate third repair, see the next bullet and Remark 3.6b].
   * Two repairs make a minimax theorem true [REFEREE 2026-09-25: a third, (c), is added at the end of this bullet]: (a) finite Dirichlet energy: `rho(V) >= b*`, equality iff `V` is the `H^1_0` ground state, which exists iff
     `b*` is attained (Gaussian score: yes, `b*=1`, `V = phi(Phi^-1(p))`; logistic and most-exciting game: no); (b) domination by a ground state: if `phi`
     is principal at both ends then `rho(V) >= b*` on `{V/phi bounded}` with equality iff `V = c phi` (the CPMM is the exact minimiser of the logistic profile in
     `{V <= C sqrt(p(1-p))}`). The two classes give two different verdicts for the logistic profile (not attained versus attained), and nothing in the paper says which is meant. [REFEREE 2026-09-25] (c) finite reserves for the competitors, `V in C^1[0,1]` (so `V = O(p)`; `V*` is not required to lie in the class): then `rho(V) >= b*` by (a), since `C^1[0,1] subset {finite energy}`, and equality is never attained on a profile with a Hardy end (`V*` has unbounded reserves), so under (c) the "equality iff V is a multiple of V*" clause is vacuous (Remark 3.6b).
4. **K outcomes: partial.** (i) A K>=3-outcome win-martingale cannot live on a `C^2` curve, so the survey's item (iv) ("ordered buckets reduce to a 1-D
   Sturm-Liouville problem") is false as stated; (ii) for Gaussian ladders the uniformity equation on the reachable surface is a *heat equation* (Widder cone), with
   the concrete concave uniform pools `sum_j m_j phi(Phi^-1(p_1+...+p_j))`, `m_j>0`; (iii) for neutral Wright-Fisher `A = diag(p) - pp^T`,
   `V = sum c_ij p_i p_j` are uniform with `b=2` (concavity cone explicit), so uniqueness up to scale FAILS for K>=3 unless exchangeability is imposed; for K=3 these are ALL the concave `C^2(closed triangle)` uniform pools and `b=2` is forced (Theorem K3', elementary barrier proof);
   `rho >= 2` holds for concave `C^2(closed simplex)` pools with a nonzero edge trace, by reduction to the edges. K>=4 and everything for Hardy-type K-outcome diffusions: open.

Nothing here touches the paper's Theorems 13, 14, Corollaries 12, 15 or Proposition 8: their proofs use only that `V` is bounded, continuous, `C^2` and solves the ODE.

---------------------------------------------------------------------------------------------------------------------------------

## 1. Sources and citation integrity

| item | how checked | result |
|---|---|---|
| arXiv:2607.17428 | arXiv API (`export.arxiv.org/api/query?id_list=...`); `api_2607.17428.xml` | "Uniform-Loss Automated Market Making for Prediction Markets", Ciamac C. Moallemi, Dan Robinson, Brian Zhu; v1 2026-07-19, v2 2026-07-23; no journal ref. `arxiv.org/abs/2607.17428v3` returns 404 (no v3 as of 2026-09-25). |
| theorem statements | v2 PDF text (`pdftotext`) AND v2 HTML with LaTeX alt-text (`source/p_v2.txt`, `source/p_v2_html.txt`); SHA-256 of the raw downloads in `source/SHA256_raw_downloads.txt` | Definition 9, Theorems 10, 11, 13, 14, Lemma 16 and appendices B.5, B.6 read directly. The PDF text loses the glyphs `>=` and `sqrt`; the HTML alt-text restores them (Theorem 10 reads `\sup ... \geq \beta`; Lemma 16 exponents read `p^{(1\pm\sqrt{1+4c})/2}`; most-exciting-game `V = \sqrt{\sin(\pi p)}[\mathcal P_{-1/2}(\cos\pi p)+\mathcal P_{-1/2}(-\cos\pi p)]`). |
| Paradigm blog "pm-AMM" (Moallemi, Robinson, 2024-11-05) | fetched (`source/paradigm_pmamm.txt`), read for the Gaussian-score example only | derives `V = phi(Phi^-1(p))` for `b=1`; no classification of other `b`. Not read beyond the introduction and derivation summary. |
| adjacent papers | arXiv API bylines | 2609.20017 (Zang, Andrade, Nakajima), 2609.14038 (Chen et al.), 2608.12291 and 2607.20373 (Campbell, Engelund), 2607.12365 (Brigo, Vrins), 1110.0032 (Epstein, Mazzeo), 1508.01482 (Epstein, Wilkening), 2412.01995 (Backhoff, Wang, Zhang), 2305.14037 (Backhoff-Veraguas, Beiglboeck), 2404.19672 (Backhoff-Veraguas, Zhang), 2208.06046v6 (Milionis, Moallemi, Roughgarden, Zhang): bylines match the survey. None was read at theorem level except as stated in the survey. |
| follow-up search | arXiv API keyword queries: `"pm-AMM"`, `"uniform LVR"`, `"uniform AMM"`, `"win-martingale" AND "market maker"`, `"prediction market" AND "loss-versus-rebalancing"`, `"Kimura" AND "prediction market"` | only 2607.17428 itself is returned; no follow-up, erratum or multi-outcome uniform-LVR paper found. Not exhaustive (SSRN, journals not searched). |
| Widder (1944), Pinchover (1990), Devyver-Fraas-Pinchover (2014), Zettl (2005), Hartman (ODE) | Crossref bibliographic queries | Confirmed as bibliographic items: D. V. Widder, "Positive Temperatures on an Infinite Rod", Trans. AMS, 1944 (DOI 10.2307/1990141); Y. Pinchover, "On criticality and ground states of second order elliptic equations, II", J. Differential Equations, 1990 (DOI 10.1016/0022-0396(90)90007-C); B. Devyver, M. Fraas, Y. Pinchover, "Optimal Hardy weight for second-order elliptic operator: An answer to a problem of Agmon", J. Funct. Anal., 2014 (DOI 10.1016/j.jfa.2014.01.017); A. Zettl, "Sturm-Liouville Theory", Math. Surveys and Monographs 121 (DOI 10.1090/surv/121; Crossref dates the online edition 2010, the paper cites 2005). Hartman's book was found only through two SIAM Review reviews (1965, 1975), not the book record. **Theorem contents were NOT re-read from any of these sources**; they are used as black boxes only where flagged (BB1-BB4, section 2.3) and theorem numbers are deliberately not quoted. |

What I could not check: the Paradigm post beyond its text; anything behind a paywall; whether the authors have circulated a corrected version off arXiv.

---------------------------------------------------------------------------------------------------------------------------------

## 2. Setting, assumptions added, black boxes

### 2.1 Notation
`w = 1/G^2`, `q = 1-p`. Equation `(E_b)`: `V'' + b w V = 0` on `(0,1)`. `rho(V) = sup_p (-G^2 V''/V) in (0, inf]` (`> 0` for every admissible `V`: `rho <= 0` would make `V` convex,
positive, zero at both ends). `E_0 = int_0^{1/2} p w dp`, `E_1 = int_{1/2}^1 (1-p) w dp`, each in `(0, inf]`.
[REFEREE 2026-09-25] Terminology: an end is called "Hardy-type" throughout this note exactly when its `E` is infinite (`E_0 = inf` at 0, `E_1 = inf` at 1), and "regular" when `E < inf`. "Hardy-type" does NOT mean Hardy-critical (`p^2 w -> c > 0`, local Hardy constant `1/(4c)`): the Gaussian score has `p^2 w -> 0` (local constant 0) and is Hardy-type only because `E_0 = int Phi(z)/phi(z) dz ~ int dz/|z| = inf` (log divergence in `z`, loglog in `1/p`; recomputed, script 09 D; section 3.11 and script 04 Part B already treat it correctly). The dichotomy that matters is `E = inf` versus `E < inf`.
`b* = inf { int phi'^2 / int w phi^2 : phi in C_c^inf(0,1)\{0} }`. Classes:
`A_all = {V in C[0,1] cap C^2(0,1): V(0)=V(1)=0, V>0}` (printed in Theorem 10); `A_E = A_all cap {int V'^2 < inf}` (`= H^1_0 cap C^2`, positive).
The paper's `b` is free in Definition 9 (an "eigenpair problem in `(b,V)`"). `b > 0` is forced by the definition itself.

### 2.2 Assumptions I add (all of them)
* (A1) `G` satisfies the paper's Assumption 3 (i)-(iii). I use it only through: `w` continuous and positive on `(0,1)`, and `p^2 w`, `(1-p)^2 w` bounded near the respective ends
  (so Hardy's inequality applies). Local Lipschitz continuity is not used.
  [REFEREE 2026-09-25] Absorbed Brownian motion `G = 1_{0<p<1}` (the paper's Section 2.2) is not in the paper's Assumption 3: item (i) requires `G` continuous on `[0,1]` with `G(0)=G(1)=0`, and `G(0+) = 1`; (iii) does hold (`liminf G/p = +inf > 0`). It does have the two properties listed in the previous line (`w = 1`), which are all that the theorems below use, so every theorem of this note holds for it under (A1), but it is not an instance of "`G` satisfies Assumption 3". Regular-regular instances that ARE in the paper's class: Wright-Fisher, and any `G` satisfying Assumption 3 with `G >= c sqrt(p)` and `G >= c sqrt(1-p)` near the respective ends (then `p w <= 1/c^2`, so `E_0, E_1 < inf`). This is a scope clarification; no theorem is changed.
* (A2) The admissible classes `A_E` (finite energy) and `A_dom(phi) = {V in A_all : V/phi bounded}` are MY definitions; the paper states neither.
* (A3) Hypothesis (H), used only in Theorem 3(c): there is a positive solution `psi` of `(E_{b*})` vanishing at both ends with `int psi^{2d} psi'^2 < inf` for some `d > 0`.
* (A4) K outcomes: the K-token pool value `V(p)`, its LVR `-tr(A Hess V)/(2h^2)` and "uniform" `-tr(A Hess V) = b V` are MY definitions, transported from the binary case by Ito's formula.
  The paper has no multi-outcome theory (its own conclusion lists it as future work).

### 2.3 Black boxes (not re-proved here)
* BB1 Hardy's inequality `int_0^1 f^2/p^2 <= 4 int f'^2` for `f(0)=0`; compact embedding `H^1_0 -> L^2(w)` when `E_0, E_1 < inf`; existence of a Rayleigh minimiser by compactness.
* BB2 Standard nonoscillation / principal-solution facts (Hartman, ODE, ch. XI) appear ONLY in the *remark* that the positive cone of `(E_b)`, `b<b*`, is exactly the cone spanned by the two principal
  solutions. Nothing else in the theorems depends on it (the 2-dimensionality needed in Theorem 1 is proved directly, section 3.4).
* BB3 Widder's representation of positive solutions of the heat equation on a strip (section 4.2 only).
* BB4 Parabolic-cylinder and Ferrers/Legendre special-function facts: used only for explicit formulas, each verified numerically at 60 digits (script 02), not proved.

---------------------------------------------------------------------------------------------------------------------------------

## 3. Premise check of the source paper, then the theory

### 3.1 What the paper states, quoted from the v2 text
* Definition 9: "the eigenpair problem in `(b,V)` such that `G(p)^2 V''(p) + b V(p) = 0`, for all `p in (0,1)`, with endpoint and interior conditions `V(0) = V(1) = 0`, `V(p) > 0`."
* Theorem 10 (Minimax optimality of uniform LVR): "Let `G` satisfy Assumption 3 and let `(b, V*)` solve the uniformity BVP. For any `V in C([0,1]) cap C^2((0,1))` with `V(0)=V(1)=0` and `V(p)>0` for `p in (0,1)`,
  `sup_p (-V''(p) G(p)^2 / V(p)) >= b`, with equality if and only if `V` is a positive multiple of `V*`."
* Theorem 11: existence of `(b,V)`, `b>0`, `V` continuous, concave, unimodal; "The theorem asserts existence, not uniqueness, of a solution; some volatility profiles can have a family of admissible eigenpairs.
  Further regularity conditions on `G` or truncated boundary conditions ... can guarantee uniqueness; we leave these characterizations outside the scope of this paper."
* Examples: absorbed BM `G=1`, `V=sin(pi p)`, `b=pi^2`; Wright-Fisher `G^2=p(1-p)`, `V=p(1-p)`, `b=2`; logistic `G=p(1-p)`, `V=2 sqrt(p(1-p))`, `b=1/4` (CPMM); Gaussian score `G=phi(Phi^-1(p))`, `V=phi(Phi^-1(p))`, `b=1`;
  most exciting game `G=sin(pi p)/pi`, `V=sqrt(sin pi p)[P_{-1/2}(cos pi p) + P_{-1/2}(-cos pi p)]`, `b=1/4`.

### 3.2 Findings on the source (each verified; numbers in section 6)
* **P1 (the printed Theorem 10 is false).** For `G=p(1-p)` and any `a in (0,1)`: `V_a = p^a q^(1-a)` is in `A_all` and concave, and `G^2 V_a'' = -a(1-a) V_a` exactly (proof: for `V = p^a q^b`, `a+b=1`,
  `G^2 V''/V = a(a-1) q^2 - 2ab pq + b(b-1) p^2 = -ab (p+q)^2 = -ab`). So `rho(V_a) = a(1-a) < 1/4 = b` for the paper's own eigenpair `(1/4, 2 sqrt(pq))`, `a != 1/2`; `inf_{A_all} rho = 0` (`a -> 0`), not attained.
  Exact rational check: with `p = t^n/(1+t^n)`, `V_{m/n} = t^m/(1+t^n)` is a rational function of `t` and the ratio equals `(m/n)(1-m/n)` identically (`m/n = 3/10`: `21/100`; `1/4`: `3/16`; `1/2`: `1/4`).
  The survey's family `cosh(kx)/cosh(x/2) = V_{1/2-k} + V_{1/2+k}` (each monomial has ratio `k^2 - 1/4` in the sense `G^2V''/V`), constant ratio `1/4 - k^2`; the survey's `0.16` at `k=0.3` reproduced (60 digits, residual `2e-62`).
  **Does the printed class exclude the competitors?** No. The class in the statement is only `C[0,1] cap C^2(0,1)`, `V(0)=V(1)=0`, `V>0`. `V_a` satisfies all of it and is concave. Normalisation is irrelevant (`rho` is scale invariant).
  Integrability and reserves are not in the statement, and are not the intended fix either (P5, P6). [REFEREE 2026-09-25: the words "and are not the intended fix either" are withdrawn for reserves as unproved (F3); what stands is that neither condition is in the printed statement and that no uniform pool itself has finite reserves; see P5 and Remark 3.6b.]
  **Nor does "admissible pool-value function" (the phrase in the sentence before Theorem 10) exclude them.** By the paper's Proposition 7 the demands of `V_a` are `X = a (q/p)^(1-a)`, `Y = (1-a)(p/q)^a`, so the invariant is the weighted geometric-mean pool
  `x^a y^(1-a) = a^a (1-a)^(1-a) L` (a Balancer-type weighted pool; `a = 1/2` is the CPMM). It satisfies the paper's Assumption 5: the curvature term `F_y^2 F_xx - 2F_xF_yF_xy + F_x^2F_yy = -a(1-a)/(x^2 y^2) < 0` for `F = a ln x + (1-a) ln y`, `F_x/F_y -> inf` as `x -> 0`, `inf y = inf x = 0` (script 01, block H).
  The survey's `k = 0.3` competitor is the sum of the 80/20 and 20/80 weighted pools (`a = 0.2, 0.8`, `b = 0.16`). So the competitors are legitimate AMM pool-value functions, not artefacts of a loose class.
  **[REFEREE 2026-09-25] Two more elementary competitors (referee finding F1; recomputed by me, script 09 A, B).** (i) Sine profile `G = sin(pi p)/pi` (paper's most exciting game, `b = 1/4 = b*`): `V = (sin pi p)^s`, `0 < s`, is in `A_all` and
  `-G^2 V''/V = s(1-s) + s^2 sin^2(pi p)` (hand: `V'' = s pi^2 sin^(s-2)[(s-1)cos^2 - sin^2]`), so `rho(V) = sup = s` (attained at `p = 1/2`; `0.1` at `s = 0.1`, `0.2` at `s = 0.2`), below `1/4` for every `s < 1/4`; the ratio ranges over `[s(1-s), s]`, the lower end being the value near `p = 0, 1` (`0.09, 0.16` for `s = 0.1, 0.2`: these are the figures the referee quoted as "the sup", which they are not). (ii) Gaussian score: `V = (1+z^2)^(-b/2)`, `z = Phi^-1(p)`: `-G^2 V''/V = b - b(b+2) z^2/(1+z^2)^2 <= b`, sup `= b` at `z = 0`, for every `b`, so it beats the paper's `b = 1` for any `b < 1`; `V -> 0` only like `|z|^-b` at both ends, the same rate as the nonprincipal end of the positive eigenfunctions with `b < 1` (3.8), so it lies in the printed class `A_all`; it lies in neither the energy class nor the domination class (`int V_p^2 dp = int V_z^2/phi dz = inf`, `V/phi -> inf`), consistent with Theorems 3(a) and 4. Neither (i) nor (ii) is an eigenfunction, so both are direct competitors rather than members of the families of 3.8.
* **P2 (internal inconsistencies).** (i) Theorem 10 as printed implies eigenvalue uniqueness (if `(b_1,V_1)`, `(b_2,V_2)` are eigenpairs then `b_2 = rho(V_2) >= b_1` and symmetrically), contradicting the remark after Theorem 11.
  (ii) Theorem 13 applied to `V_a` with `b = a(1-a)` returns `G^2 = b V/(-V'') = p^2 q^2` for every `a` (symbolic check), i.e. the same logistic process makes every `V_a` uniform, while Theorem 10 with `V* = 2sqrt(pq)` says only the CPMM is.
* **P3 (Appendix B.5 sign slip, confirmed).** For `-V'' = (c/p^2) V`, `V = p^s` gives `s(1-s) = c`, so `s = (1 +- sqrt(1-4c))/2`. The printed `(1 +- sqrt(1+4c))/2` solves `+V'' = (c/p^2) V`. For `0 < c <= 1/4` **both** exponents are positive:
  "V(0)=0" does not select the principal solution. The printed exponents make `V(0)=0` look selective (one exponent negative), which is exactly the false uniqueness mechanism.
* **P4 (Appendix B.6 proof gaps).** (i) `int(-V'')V = int V'^2` needs `V V' -> 0` at both ends. For the CPMM `V = sqrt(pq)`, `V V' = (1-2p)/2 -> +-1/2`, and numerically `int_eps^{1-eps}(-V'')V - int_eps^{1-eps}V'^2 = 1 - 2 eps -> 1` (script 01, both integrals diverge logarithmically).
  (ii) It needs `V in H^1_0`; `V_a' ~ a p^(a-1)` at 0 and `~ -(1-a)(1-p)^(-a)` at 1, so `int V_a'^2 = inf` for EVERY `a in (0,1)`, including `a=1/2`. No uniform pool of the logistic profile has finite Dirichlet energy.
  (iii) "The eigenfunction realises the `H^1_0` Rayleigh infimum" is false there: `b*=1/4` is not attained (Theorem 3).
* **P5 (no uniform pool of a Hardy-type profile has finite reserves).** [REFEREE 2026-09-25: heading was "finite reserves cannot be the intended class"; that inference is withdrawn as unproved, F3.] By Lemma 1(a) below, every uniform pool of a Hardy-type profile has `V'(0+) = +inf`, i.e. `X(p) = V + (1-p)V' -> inf`. CPMM, Gaussian-score and most-exciting-game pools all have unbounded reserves.
  What this does NOT exclude: the reading in which only the *competitors* `V` are required to have finite reserves (`V in C^1[0,1]`) and `V*` need not lie in the class. Under that reading the inequality `sup >= b*` is true (Remark 3.6b), so finite reserves for the competitors is a third repair of the inequality half, listed with the energy and domination repairs; equality is then never attained for a profile with a Hardy end. Whether the authors intend this reading is unknown (19 in section 5).
* **P6 (Lemma 16).** Its statement (a positive `C[0,1]` solution vanishing at both ends exists) is true (Theorem 1). Its proof invokes the ground-state alternative for a *critical* form. For the most-exciting-game profile `Q_{b*}` is subcritical
  (no solution is principal at both ends; positive solutions at `b*=1/4` form the 2-dim cone `sqrt(sin)[A P_{-1/2}(cos) + B P_{-1/2}(-cos)]`, and the paper's `V*` is the `A=B` element, of size `sqrt(p) ln(1/p)` at both ends: nonprincipal).
  So Lemma 16's mechanism fails on the paper's own example even though its conclusion holds.
* **What is NOT affected.** Proposition 8, Theorems 13 and 14, Corollaries 12 and 15 (their proofs use only that `V` is bounded, continuous, `C^2` and solves the ODE), and Theorem 11's conclusion.

### 3.3 Lemma 1 (endpoint dichotomy)
Let `w` be continuous and positive on `(0,1)`, `b > 0`, and `V > 0` a solution of `(E_b)` on some `(0,eps)`. Then `V` is concave, and `V(0+)` exists in `[0,inf)`.
(a) If `E_0 = inf`: `V(0+) = 0` and `V'(0+) = +inf`, for every such `V`. (b) If `E_0 < inf`: there is a solution `y_0` with `y_0 = p(1+o(1))`, `y_0'(0+)=1`; a solution vanishes at 0 iff it is a multiple of `y_0`; every independent solution tends to a nonzero limit.
The same at `1` with `E_1`.

*Proof.* `V'' = -bwV < 0`, so `V` is concave; a positive concave function is bounded above near 0 (tangent line), hence monotone near 0, hence has a finite limit `L >= 0`.
(a) Suppose `L > 0`; then `V >= L/2` on `(0,e_1)`. From `V'(p) = V'(e_1) + b int_p^{e_1} wV`, integrating,
`V(e_1) - V(q) >= V'(e_1)(e_1 - q) + b(L/2) int_q^{e_1}(s-q) w(s) ds`, and the last integral tends to `int_0^{e_1} s w = inf` as `q -> 0` (Tonelli), forcing `V(q) -> -inf`: contradiction. So `L=0`.
Concavity and `V(0)=0` give `V(s) >= (V(e)/e) s` on `(0,e)`, so `V'(p) >= V'(e) + b (V(e)/e) int_p^e s w -> inf`. (b) `u = y/p` solves a Volterra equation with kernel bounded by `b s w(s) in L^1`, so `y_0` exists;
`y_2 = y_0 int_p^{1/2} y_0^-2` satisfies `y_2 -> 1` (l'Hopital: `1/y_0'(0+)`), and `V = a y_0 + b y_2` has `V(0+) = b`. `QED`.

### 3.4 Theorem 1 (classification of admissible pairs)
Under (A1): `0 < b* < inf`, and every admissible `(b,V)` has `0 < b <= b*` (Picone: for `phi in C_c^inf`, `int phi'^2 - b int w phi^2 = int V^2 ((phi/V)')^2 >= 0`).
* **(R-R) `E_0, E_1 < inf`.** There is exactly one admissible pair up to scale: `b = b*` (the first Dirichlet eigenvalue), `V = phi_1 in H^1_0`, `V ~ p`, `~ (1-p)`.
  *Proof.* `H^1_0 -> L^2(w)` is compact (`|f(p)| <= sqrt(p) ||f'||`, so `int_0^d w f^2 <= ||f'||^2 int_0^d p w`), hence a Rayleigh minimiser exists; `|f|` is also a minimiser, so it is a positive `C^2` solution. Conversely an admissible `V` is `O(p)` at 0 by Lemma 1(b),
  so `V in H^1_0` and `Rayleigh(V) = b`, hence `b >= b*`; with Picone `b = b*`. Uniqueness up to scale: solutions vanishing at 0 form a line (Lemma 1(b)).
* **(mixed) exactly one of `E_0, E_1` infinite (say `E_0 = inf`, `E_1 < inf`).** The admissible eigenvalues are exactly `(0, b*]`; for each `b` there is a single ray, the solution `y_1^b` vanishing at 1; `V'(0+) = +inf`.
  *Proof.* Let `y_1^b` be the Lemma 1(b) solution at 1. If it had a first zero `z in (0,1)` (going left), `phi = y_1 1_{[z,1]}` is in `H^1_0` with `Rayleigh(phi) = b`, so `b >= b*`: impossible for `b < b*`, and for `b = b*` `phi` would be a Rayleigh minimiser vanishing on `[0,z]`, which the Euler-Lagrange ODE forbids. Hence `y_1^b > 0` for all `b <= b*`.
  It vanishes at 0 by Lemma 1(a). Beyond `b*` nothing is positive (Picone).
* **(H-H) `E_0 = E_1 = inf`.** The admissible eigenvalues are exactly `(0, b*]`, and **every** positive solution of `(E_b)`, `b <= b*`, is admissible (Lemma 1(a)). For `b < b*` there are two independent positive solutions, so the admissible set is not a ray.
  *Proof.* Existence for `b < b*`: `Q_b >= (1 - b/b*) int phi'^2`. Let `u_a` solve `(E_b)` with `u_a(a) = 0`, `u_a'(a) = 1`; if `u_a` vanished again at `z`, then `phi = u_a 1_{[a,z]}` would give `Rayleigh = b < b*`; so `u_a > 0` on `(a,1)`, and normalised `u_a(1/2) = 1` the concave family is locally bounded above and below, so a subsequence
  converges in `C^2_loc` to a nonnegative solution with value 1 at `1/2`, hence positive (a nonnegative solution touching zero is zero). Call it `u_L`; mirror to get `u_R`. At `b = b*` take `b -> b*` limits (same compactness).
  Independence for `b < b*`: pick `b' in (b,b*)` and a positive solution `Psi` of `(E_{b'})`. Then `Wr_a = u_a' Psi - u_a Psi'` has `Wr_a' = (b'-b) w u_a Psi > 0` and `Wr_a(a) = u_a'(a)Psi(a) > 0`, so `(u_a/Psi)' > 0`: `u_L/Psi` is nondecreasing; mirrored, `u_R/Psi` is nonincreasing. If `u_L = u_R` then `u_L/Psi` is constant, so `Psi` solves `(E_b)`: contradiction with `b' != b`.
  `[WEAK]` That the positive cone is *exactly* the cone spanned by `u_L, u_R` is BB2 (principal solutions), not proved here.
  At `b = b*` both a single ray and a 2-dim cone occur (section 3.8).
* Consequences: **no admissible pair for `b > b*`**; in the mixed and H-H cases the eigenvalue is never unique; `V'(end) = +inf` at every Hardy end (Lemma 1(a)), so every pool has unbounded reserves there.

Remark (L^2 versus pointwise eigenproblem). The paper's BVP is pointwise. As an eigenproblem in `L^2(w)`: for the logistic profile the substitution `V = U/cosh(x/2)`, `x = logit p`, turns the Rayleigh quotient into `1/4 + int U'^2 / int U^2` on the line (exact, by integrating by parts)
(spectrum `[1/4, inf)`, purely continuous, **no eigenvalue at all**); for the Gaussian score it is exactly the harmonic oscillator (`f = e^{z^2/4}V`: `Rayleigh = (int f'^2 + z^2f^2/4 + f^2/2)/int f^2`), eigenvalues `b_n = n+1`, eigenfunctions `He_n(z) phi(z)`, and only `n=0` is positive.
The classical pointwise BVP has, in addition, the continuum `b in (0,1)` of slowly decaying positive solutions. Numerical check: script 06.

### 3.5 Theorem 2 (where the printed Theorem 10 is true)
(a) If `E_0, E_1 < inf`, then for **every** `V in A_all`, `rho(V) >= b*`, with equality iff `V` is a multiple of `phi_1` (so the printed theorem is true on the whole printed class; absorbed BM, Wright-Fisher).
(b) If `E_0 = inf` or `E_1 = inf`, the printed theorem is false for every eigenpair `(b, V*)` (there are eigenpairs with `b' < b`, `rho = b' < b`), and `inf_{A_all} rho = 0`, not attained.

*Proof of (a).* Let `M = rho(V) < inf` (else nothing to prove) and `phi = phi_1` (`phi'' = -b*w phi`, `phi ~ p`, `phi' (0+) in (0,inf)`; mirrored at 1). Put `W = V' phi - V phi'`. Then `W' = phi (V'' + b* w V) >= (b* - M) w V phi`.
*Claim: `W(0+) = W(1-) = 0`.* Put `g = pV' - V`; `g' = pV'' >= -M ||V||_inf p w in L^1(0,1/2)`, so `g` has a limit at `0+` in `[-inf,inf)`, and `pV' = g + V` has the same limit `l`. If `l < 0` (including `-inf`), `V' <= l/(2p)` near 0, so `V(p) >= V(p_1) + (|l|/2) ln(p_1/p) -> inf`, contradicting `V(0)=0`.
If `l > 0`, `V' >= l/(2p)` and `V(p) -> -inf`. So `l = 0`, hence `W(0+) = lim (p V')(phi/p) - V phi' = 0`; the same at 1. If `M <= b*`, `W' >= 0` and `int_0^1 W' = W(1-) - W(0+) = 0` force `W' = 0` when `M = b*` (then `V'' = -b* w V`: `V` is a Dirichlet solution, so `V = c phi_1`), and `(b* - M) int wV phi = 0` is impossible when `M < b*`. `QED`.
*Proof of (b).* Theorem 1: eigenpairs exist for every `b' in (0,b*]`; `V_{b'}` in `A_all` with `rho = b'`. `QED`.

Note what (a) does NOT need: no concavity, no energy, no finiteness of reserves. So for absorbed BM and Wright-Fisher the paper's theorem is correct as printed. [REFEREE 2026-09-25: for absorbed BM this holds under (A1) of 2.2; `G = 1_{0<p<1}` is not in the paper's Assumption 3(i) (discontinuous at the endpoints), so "as printed" is exact for Wright-Fisher (and for any Assumption-3 profile with `G >= c sqrt(p)`, `c sqrt(1-p)` near the ends) and holds for absorbed BM in the sense that the note's proof covers it.]

### 3.6 Theorem 3 (repair 1: finite Dirichlet energy)
(a) For every `V in A_E`: `rho(V) >= b*`. (b) Equality holds iff `V` is a positive `H^1_0` eigenfunction at `b*` (the ground state), unique up to scale; such a `V` exists iff `b*` is attained in `H^1_0`.
Attained: absorbed BM, Wright-Fisher, Gaussian score (`V = phi(Phi^-1(p))`, `int V'^2 = int z^2 phi = 1`; `rho(V) = 1 >= b*` by (a) and `b* >= 1` by Picone, hence `b* = 1`). Not attained: logistic and most exciting game (every positive solution at `b*=1/4` has size at least `sqrt(p)` at each end, and `int p^-1 = inf`).
(c) Under (H): `inf_{A_E} rho = b*`. Verified for the logistic profile (`V_s = (pq)^s`, `s > 1/2`: in `A_E`, `rho = s/2`) and for the sine profile (script 07, H3). `[WEAK]` (H) is not proved for general `G`; without it I only have `inf >= b*`.

*Proof of (a).* Let `M = rho(V) < inf`. For `0 < a < b < 1`: `int_a^b V'^2 = [V V']_a^b - int_a^b V V'' <= [V V']_a^b + M int_a^b w V^2`. Since `int V'^2 < inf`, `liminf a V'(a)^2 = 0`, and `|V(a)| <= sqrt(a) ||V'||_{L^2(0,a)}`, so `|V(a_n) V'(a_n)| <= ||V'||_{L^2(0,a_n)} sqrt(a_n)|V'(a_n)| -> 0`
along a sequence `a_n -> 0`; likewise at 1. Hence `int V'^2 <= M int w V^2` (finite by Hardy), so `M >= Rayleigh(V) >= b*`.
(b) `M = b*` forces `Rayleigh(V) = b*`, so `V` minimises; the Euler-Lagrange equation and `V in C^2` give `V'' = -b* w V`. Two positive `H^1_0` solutions have a constant Wronskian that tends to 0 along the sequences above, so they are proportional.
(c) `V = psi^{1+d}` has `-V''/(wV) = (1+d) b* - (1+d) d psi'^2/(w psi^2) <= (1+d) b*`, vanishes at both ends, and lies in `H^1_0` iff `int psi^{2d} psi'^2 < inf`. `QED`

### 3.6b Remark (third repair: finite reserves for the competitors) [REFEREE 2026-09-25, referee finding F3; un-refereed addition]
Let `A_res = {V in A_all : V' bounded on (0,1)}` (this contains `C^1[0,1] cap A_all`; by the paper's Proposition 7 the demands are `X = V + (1-p)V'`, `Y = V - pV'`, so finite reserves is exactly bounded `V'`).
(a) `A_res subset A_E` (`int V'^2 <= sup V'^2 < inf`), so `rho(V) >= b*` for every `V in A_res` by Theorem 3(a). (Second route, when a solution `phi` principal at both ends exists: `V = O(p)` at 0 and `phi(p) >= (phi(e)/e) p` by concavity, so `V/phi` is bounded and Theorem 4 applies. Neither route needs `V*` to be in `A_res`.)
(b) Equality: `rho(V) = b*` with `V in A_res subset A_E` forces, by Theorem 3(b), `V'' = -b* w V` with `V` a positive `H^1_0` solution; on a profile with at least one Hardy-type end Lemma 1(a) then gives `|V'| -> inf` at that end, contradicting `V' bounded`. Hence on every profile with a Hardy-type end, `rho(V) > b*` for all `V in A_res` (strict), `V*` is not in `A_res`, and the printed clause "equality iff `V` is a positive multiple of `V*`" is vacuous on `A_res`. On regular-regular profiles nothing changes: Theorem 2(a) already covers all of `A_all`, and `phi_1` has finite `phi_1'(0+), phi_1'(1-)` (Lemma 1(b)), so it is in `A_res` and is the minimiser.
Consistency check with 6.3: logistic `V_s = (pq)^s` has `V' = s (pq)^(s-1)(1-2p)`, bounded iff `s >= 1`, and `rho = s/2 >= 1/2 > 1/4 = b*`.
Not addressed: whether `inf_{A_res} rho = b*` on Hardy profiles (the (H)-type competitors `psi^{1+d}` of Theorem 3(c) have unbounded `V'` at a Hardy end, so 3.6(c) does not transfer as written). So this is a legitimate reading of the paper's inequality, not a claim that it is the authors' intended one (19 in section 5).

### 3.7 Theorem 4 (repair 2: domination by a ground state)
Let `phi > 0` solve `(E_c)` with `int^0 phi^-2 = int^1 phi^-2 = inf` (principal at both ends). Then `c = b*`, and for every `V in A_all` with `V/phi` bounded, `rho(V) >= b*` with equality iff `V = const * phi`.
*Proof.* `W = V'phi - V phi'`, `W' >= (c - M) w V phi`, `(V/phi)' = W/phi^2`. If `M < c`, `W' > 0`. Case `W(p_1) > 0` for some `p_1`: `V/phi >= (V/phi)(p_1) + W(p_1) int_{p_1}^p phi^-2 -> inf` at 1, contradicting boundedness. Case `W <= 0` everywhere: `W` is strictly increasing, so for any `p_2` and all `p < p_2`, `W(p) < W(p_2) <= 0`; hence `(V/phi)' <= W(p_2)/phi^2 < 0` there and `V/phi -> inf` at 0 (principal). So `M >= c`;
equality forces `W >= 0` and `W <= 0`, so `W = 0` and `V = c' phi`. `c = b*`: the cutoffs `phi chi_n` (`chi_n` slowly varying in the coordinate `tau = int phi^-2`) have `Q_c[phi chi_n] = int phi^2 chi_n'^2 -> 0` while `int w phi^2 chi_n^2` stays bounded below, so `b* <= c`; Picone gives `c <= b*`. `QED`
**Logistic profile:** `phi = sqrt(pq)` (`-phi'' = phi/(4 p^2 q^2)`), so the CPMM `V = 2 sqrt(pq)` *is* the exact minimiser of `rho` over `{V in A_all : V <= C sqrt(pq)}` (`rho = 1/4`). In logit coordinates this is one line: `rho(V) = 1/4 - inf_x U''/U`, `U = cosh(x/2)V` (identity verified at 50 digits, script 03),
and a bounded positive `U` has `inf U''/U <= 0` (else `U'' >= eps U` makes `U` convex, positive, bounded on the line, hence constant, hence `U'' = 0`).
Also `A_E subset {V <= C sqrt(pq)}` for this profile (`V in H^1_0` forces `V = o(sqrt p)`), so the domination class contains the energy class and adds the ground state itself: **the same profile gives "minimum attained" or "not attained" depending on the class.**

### 3.8 Explicit families (each verified at 60 digits in the `p` coordinate, scripts 01-02)
* **Logistic `G = p(1-p)`**, `b* = 1/4`: `V = A p^a q^(1-a) + B p^(1-a) q^a`, `b = a(1-a)`, `a in (0,1/2]`, `A, B >= 0` (positive cone; a negative coefficient fails positivity at one end). At `b = b*` (`a = 1/2`) a single ray (`U = A + Bx` is positive on the line iff `B = 0`). No `H^1_0` member.
  Complete list of ALL solutions of `G^2 V'' + bV = 0` for this profile, `x = logit p`: `b < 1/4`: `V = A p^a q^(1-a) + B p^(1-a) q^a`, `a = (1 - sqrt(1-4b))/2 in (0,1/2)`; `b = 1/4`: `V = sqrt(pq)(A + B x)`; `b > 1/4`: `V = sqrt(pq)(A cos(nu x) + B sin(nu x))`, `nu = sqrt(b - 1/4)` (every nonzero solution changes sign). Positive and vanishing at both ends: `0 < b <= 1/4`, `A, B >= 0` not both 0 (`b < 1/4`), `B = 0 < A` (`b = 1/4`).
* **Gaussian score `G = phi(Phi^-1(p))`**, `z = Phi^-1(p)`: the ODE is `V_zz + z V_z + b V = 0`. Solutions `V = e^{-z^2/4}[A D_{b-1}(z) + B D_{b-1}(-z)]` (`D` = parabolic cylinder), `A, B >= 0`, `b in (0,1]`; `b = 1` gives `V = e^{-z^2/2}`.
  For `b < 1` the principal end decays like `z^{b-1} e^{-z^2/2}` and the other end like `C|z|^-b`, `C = sqrt(2 pi)/Gamma(1-b)`, i.e. `V(p) ~ C (2 ln(1/p))^{-b/2}`: **the pool value vanishes at the end, but only logarithmically** (`b=1/2`: `V = 0.23` at `p = 1e-300`).
  Second derivation (Widder / heat kernel): `V = (1/Gamma(1-b)) int_0^inf e^{-(z+t)^2/2} t^{-b} dt`; the two constructions agree to `1e-45` (script 02).
  So the paper's flagship pm-AMM (`b=1`) is the top of a continuum, and the printed Theorem 10 fails for it in `A_all` (competitor `V = (1+z^2)^{-b/2}` has `rho = b` for every `b`, script 03).
* **Most exciting game `G = sin(pi p)/pi`**, `b* = 1/4`: with `theta = pi p`, `V = sqrt(sin theta) P^{-mu}_{-1/2}(+-cos theta)`, `mu = sqrt(1/4 - b)`; `P_{-1/2}(cos theta) = (2/pi) K(sin(theta/2))`, so the paper's `V* = (2/pi) sqrt(sin pi p)[K(sin(pi p/2)) + K(cos(pi p/2))]` (checked against the Ferrers form to 12 digits).
  At `b = b* = 1/4` the two solutions `sqrt(sin) P_{-1/2}(+-cos)` are independent, positive, and vanish at both ends: a 2-dim cone at the top of the spectrum, `V*` being the symmetric element; no solution is principal at both ends. Local exponents `1/2 +- mu` confirmed numerically.
* Regular ends: absorbed BM (`b = pi^2`, `sin(pi p)`), Wright-Fisher (`b = 2`, `p(1-p)`): unique (Theorem 1).

**The paper's five profiles at a glance** (`R` = regular end, `E < inf`; `H` = Hardy-type end, `E = inf`):

| profile `G` | ends | `b*` | `b*` attained in `H^1_0`? | admissible `b` | printed Thm 10 on `A_all` | class `A_E` | domination class (Thm 4) |
|---|---|---|---|---|---|---|---|
| absorbed BM, `G = 1` (dagger) | R, R | `pi^2` | yes (`sin pi p`) | `{pi^2}` | TRUE | min `pi^2` | not needed |
| Wright-Fisher, `G^2 = p(1-p)` | R, R | `2` | yes (`p(1-p)`) | `{2}` | TRUE | min `2` | not needed |
| logistic, `G = p(1-p)` | H, H | `1/4` | no | `(0, 1/4]` | FALSE | inf `1/4`, not attained | min `1/4`, attained by the CPMM |
| Gaussian score, `G = phi(Phi^-1 p)` | H, H | `1` | yes (`phi(Phi^-1 p)`) | `(0, 1]` | FALSE | min `1`, attained | applies (`phi` principal: `int phi^-2 = inf`), same minimiser |
| most exciting, `G = sin(pi p)/pi` | H, H | `1/4` | no | `(0, 1/4]` | FALSE | inf `1/4` (under (H), verified), not attained | not applicable: no solution of minimal growth at both ends |

[REFEREE 2026-09-25] (dagger) `G = 1_{0<p<1}` is outside the paper's Assumption 3(i) (continuity on `[0,1]`); the row is computed under (A1) of 2.2, which it satisfies. The other four rows are in the paper's class. The domination and energy columns are w.r.t. the printed classes `A_E`, `A_dom` only; the finite-reserves class of Remark 3.6b (third repair) is not tabulated: it gives `rho >= b*` with equality never attained on the three Hardy-type rows, and behaves as `A_all` on the two regular rows.

### 3.9 Economic reading `[interpretation only, not a theorem]`
Relative LVR `b/(2h^2)` is the same at every price for each member of a family, so each member is "uniform"; smaller `b` means a slower relative loss rate. Theorem 14's liquidity schedule `L_t = 2 w_0 h^2 exp(int b/(2h^2)) D'(t)/(b V(p_0))` depends on `(b, V(p_0))`, so the
non-uniqueness is a genuine design freedom (the family is not a nuisance): e.g. for the logistic profile the symmetric members `V_k = cosh(kx)/cosh(x/2)` all equal 1 at `p = 1/2` (as does the CPMM `2 sqrt(pq)`), exceed it elsewhere (ratio `cosh(kx) >= 1`, i.e. more pool value at extreme prices) and have a smaller relative loss rate `b = 1/4 - k^2`.
A designer who wants uniqueness must add a rule; the two natural ones, both matching the "Friedrichs / principal solution" language of the paper's Appendix B.5, are minimal growth at the ends (equivalently `b = b*`, the tightest pool) and finite energy. Neither is in the paper.

### 3.10 Corrected statements, in the paper's own language (what I would send the authors)
* **Theorem 10 (regular ends).** If `int_0 p/G^2 < inf` and `int^1 (1-p)/G^2 < inf` (Wright-Fisher, any Assumption-3 profile with `G` bounded below by `c sqrt(p)`, `c sqrt(1-p)` near the ends, and absorbed BM under (A1) [REFEREE 2026-09-25: `G = 1_{0<p<1}` violates the paper's Assumption 3(i), so it is a case of the statement only if Assumption 3 is weakened to (A1)]) the printed statement is true as written and the eigenpair is unique (Theorems 1, 2(a)).
* **Theorem 10' (general profiles).** Say the uniform pool `psi` has *minimal growth* at an end if `int psi^-2 = inf` there. If a uniform pool `psi` has minimal growth at both ends (then `b = b*`), then `sup_p(-G^2 V''/V) >= b*` for every positive `V in C[0,1] cap C^2(0,1)` with `V(0)=V(1)=0` and `V = O(psi)`, with equality iff `V` is a multiple of `psi`.
  Alternatively, for `V` of finite Dirichlet energy the same inequality holds with equality iff `V` is the `H^1_0` ground state, and there may be none (logistic, most exciting game).
* **Theorem 11'.** The set of `b` for which the uniformity BVP has a solution is `{b*}` when both ends are regular and `(0, b*]` otherwise; in the latter case solutions for `b < b*` are never unique up to scale when both ends are Hardy-type. The proof via a "critical form with unique ground state" is valid only when a solution of minimal growth at both ends exists.
* **Lemma 16.** The exponents at an end where `w ~ c/p^2` are `(1 +- sqrt(1-4c))/2`; for `0 < c <= 1/4` both are positive, so vanishing at the end does not distinguish principal from nonprincipal solutions.

### 3.11 Remark: the same dichotomy in the log coordinate (an independent re-derivation, adversarial round 1)
Near `p = 0` put `s = ln p`, `k(s) = p^2 w`. `(E_b)` becomes `V_ss - V_s + b k(s) V = 0`, and `V = e^{s/2} u` gives the Schrodinger form `u_ss = (1/4 - b k(s)) u`. Then `E_0 = int_{-inf} k(s) ds`.
* `int k < inf` (short-range potential): Levinson-type behaviour, `u ~ e^{+-s/2}`, i.e. `V ~ p` or `V ~ 1`: the Dirichlet condition selects one solution (Lemma 1b).
* `k -> c > 0`: exponents `1/2 +- sqrt(1/4 - b c)`; both positive iff `0 < b c <= 1/4`; oscillation iff `b c > 1/4` (so `b* <= 1/(4c)`, the local Hardy constant).
* `k(s) ~ 1/(2|s|)` (Gaussian score): not integrable, so `E_0 = inf` even though `p^2 w -> 0`; `V ~ |s|^{-b/2}`, matching `V ~ (2 ln 1/p)^{-b/2}` found from the parabolic-cylinder solution.
The threshold `b c = 1/4` is the bottom of the essential spectrum, which is why the Hardy-critical ends (logistic, sine) have `b*` not attained. Numerical check of the three regimes: script 04, Part B.

---------------------------------------------------------------------------------------------------------------------------------

## 4. K outcomes (partial; my definitions, section 2.2 (A4))

Setup: `P_t` in the open simplex, `dP = h^-1 S(P) dW`, `A = S S^T` (annihilates `1`), pool value `V` concave on the closed simplex with `V(e_k) = 0`, LVR `= -tr(A Hess V)/(2h^2)`, uniform iff `-tr(A Hess V) = b V`.

### 4.1 Proposition K1 (no K>=3 win-martingale lives on a curve)
If a continuous martingale `P` in the simplex `Delta^{K-1}`, `K >= 3`, with `P_T in {e_1,...,e_K}` and at least three atoms, satisfies `P_t in gamma(I)` for a `C^2` embedded regular curve `gamma`, we get a contradiction.
*Proof.* Locally `X = gamma^{-1}(P)` is a `C^2` function of a coordinate of `P`, hence a semimartingale, and `dP = gamma'(X) dX + (1/2) gamma''(X) d<X>`. The finite-variation part must vanish, so `gamma''(X_t) || gamma'(X_t)` for `d<X>`-a.e. `t`. If the path crossed an open set where `gamma'' not|| gamma'`, `X` would move through it, so `<X>` would increase there: impossible.
So the visited arc has `gamma'' || gamma'` everywhere, i.e. it is a straight segment containing `P_0` and every atom of `P_T` (`P` is continuous, so `P_T` lies in the closure of the visited arc); but three vertices are never collinear. `QED`
Consequence: the survey's item (iv) (buckets of one underlying reduce to a 1-D Sturm-Liouville problem) is false as stated. The bucket process has **rank-1** diffusion matrix but explores a `>= 2`-dimensional set (below).

### 4.2 Proposition K2 (Gaussian ladders)
Take `S` Brownian motion (`sigma = 1`), thresholds `c_1 < ... < c_{K-1}`, `pi_j(s,t) = Phi((c_j - s)/sqrt(T-t))`, `p_k = pi_k - pi_{k-1}`. Then `pi_j` is a martingale (`d_t pi + (1/2) d_ss pi = 0`, residual `< 1e-30`), `A = v v^T` with
`v_k = phi(a_{k-1}) - phi(a_k)`, `a_j = Phi^-1(p_1+...+p_j)`, `h^2 = T - t`; the reachable set `{pi(s,t)}` is 2-dimensional for `K >= 3`.
1. (Reduction, elementary.) For `V~(s,t) = V(pi(s,t))`, LVR `= -(V~_t + V~_ss/2)`, so uniformity on the reachable set is `V~_t + V~_ss/2 = -b V~/(2(T-t))`, i.e. `V~ = (T-t)^{b/2} U` with `U_t + U_ss/2 = 0` (backward heat equation).
2. (BB3) Positive solutions `U` are `U(s,t) = int K_{T-t}(s-y) nu(dy)`, `nu >= 0`. So uniform pools on the reachable set are parametrised by positive measures `nu`, `V = tau^{b/2} (K_tau * nu)`, `tau = T - t`.
   For `K = 2`, `V` must be a function of `p` alone, which forces `nu(dy) = |y-c|^{-b}(A 1_{y>c} + B 1_{y<c}) dy` (`b < 1`) or `nu = delta_c` (`b = 1`); no positive `nu` exists for `b > 1`. This reproduces the Gaussian-score family and `b* = 1` independently of the Hermite ODE.
3. (Concrete concave uniform pools, `b = 1`.) `V = sum_{j=1}^{K-1} m_j g(c_j)`, `c_j = p_1+...+p_j`, `g(x) = phi(Phi^-1(x))`, `m_j > 0`: concave (composition of the binary pm-AMM with linear maps), positive, vanishing at all vertices, face-consistent (restriction to a face merges thresholds).
   Hand proof, valid on the WHOLE simplex: `g'' = -1/g`, `Hess g(c_j) = g''(c_j) grad c_j grad c_j^T`, and `v^T grad c_j = sum_{k<=j}(g(c_{k-1}) - g(c_k)) = -g(c_j)` (telescoping, `g(c_0) = 0`), so `-v^T Hess V v = sum_j m_j g(c_j)^2/g(c_j) = V`. Also verified at 40 digits with the dynamic definition (K=4, script 05).
   Hence **uniqueness fails by a `(K-1)`-parameter cone already at `b=1`**, before any non-atomic `nu`.
4. `[WEAK/exploratory]` Which non-atomic or interior-atom `nu` give concave `V` on the whole simplex with `V(e_k) = 0`: grid tests only (script 05, section 6.5). An atom of `nu` strictly inside a bucket gives `V` not vanishing at that bucket's vertex when `b = 1`.

### 4.3 Proposition K3 and Theorem K3' (neutral Wright-Fisher, `A = diag(p) - p p^T`)
1. `A = sum_{i<j} p_i p_j (e_i - e_j)(e_i - e_j)^T`; `-tr(A Hess V) = 2V` for `V = sum_{i<j} c_ij p_i p_j` **identically in ambient coordinates** (sympy, K = 3, 4, 5), for every symmetric `c`.
2. For `K = 3`: `V` is concave iff `sqrt(c_12), sqrt(c_13), sqrt(c_23)` satisfy the triangle inequalities (20000 random triples, script 05 reports the mismatch count). So the uniform pools form a cone of dimension `>= K(K-1)/2`: **uniqueness up to scale fails for `K >= 3`** unless exchangeability
   (`c_ij` all equal, `V = 1 - sum p_i^2`, `b = 2`, the survey's test case) is imposed. `K = 2` recovers `V = 2p(1-p)`, `b = 2`.
3. On an edge `{p_k = 0, k != i,j}`, `A = p_i p_j (e_i-e_j)(e_i-e_j)^T`, so `tr(A Hess V) = t(1-t) V_e''` with `V_e(t)` the trace: the edge problem is the 1-D Wright-Fisher problem (regular ends), for which Theorem 2(a) holds. Hence for every concave `V in C^2(closed simplex)`, `V > 0` inside, with a not-identically-zero edge trace,
   `sup_{interior} (-tr(A Hess V)/V) >= 2`, equality attained by `1 - sum p_i^2` and by every `sum c_ij p_i p_j`. (`V_e` concave, `>= 0`, zero at both ends, not `0`, hence positive inside.) Random concave `C^2` pools (script 07 H4) all have `rho >= 2`.
   **The "equality iff" clause of Theorem 2(a) does not transfer to `K = 3`:** `V = 1 - sum p_i^2 - eps p_1p_2p_3` (small `eps`) is concave and NOT uniform, yet `rho(V) = 2`: since `-tr(A Hess (p_1p_2p_3)) = 6 p_1p_2p_3`, `-tr(A Hess V) = 2V - 4 eps p_1p_2p_3 <= 2V`, so `rho <= 2`, and `rho >= 2` from the edges (where `p_1p_2p_3 = 0`). So for `K >= 3` uniform pools are minimax-optimal but the optimiser set is strictly larger than the uniform set (script 07, H4b).
4. **Theorem K3' (K = 3, classification; proved, POST-FREEZE addition).** Let `V in C^2(closed triangle)` be concave, `V > 0` in the interior, `V(e_k) = 0`, and `-tr(A Hess V) = b V` in the interior for some `b > 0`. Then `b = 2` and `V = sum_{i<j} c_ij p_i p_j` with `c_ij >= 0` (not all 0) and `sqrt(c_ij)` obeying the triangle inequalities. Conversely each such `V` is a uniform pool.
   *Proof.* (a) Not all edge traces vanish. If `V = 0` on all three edges: at an interior edge point `V_tt = 0` (tangential), and the tangent Hessian is negative semidefinite, so the mixed derivative `V_{t n}` vanishes: `d_n V` is constant along the open edge, `c_e >= 0`. At a vertex `V` vanishes along two independent directions, so `grad V(e_k) = 0`, hence `c_e = 0`. A concave function of one variable along the inward normal with `g(0) = 0`, `g'(0) = 0` is `<= 0`; so `V <= 0`, contradiction.
   (b) An edge trace `V_e` is concave, `>= 0`, zero at both ends, not `0`, hence `> 0` inside; by continuity of second derivatives it solves `p(1-p) V_e'' + b V_e = 0`; Theorem 1 (R-R) for `G^2 = p(1-p)` gives `b = 2`, `V_e = c_e p(1-p)`; the other traces are nonnegative solutions of the same equation vanishing at 0, so also `c_e p(1-p)`, `c_e >= 0`.
   (c) `V_c = sum c_ij p_i p_j` has the same traces. `U = V - V_c in C^2(closed triangle)` solves the same equation, `U = 0` on the boundary, so `|U| <= C dist(p, boundary)`.
   (d) Barrier. Put `h = sqrt(p_1 p_2 p_3)`. Exactly (symbolic, script 05): `-tr(A Hess h)/h = (1/4) sum 1/p_i + 3/4 >= 3`, `(A grad ln h)_i = (1/2)(1 - 3p_i)`, and for `psi = -sum ln p_i`, `L psi = 3` where `L = (1/2) tr(A Hess .) + (A grad ln h).grad`.
   `|U| <= C dist <= C' h` (near an edge `dist ~ p_3 <= sqrt(p_3)`, near a vertex `min(p_2,p_3) <= sqrt(p_2 p_3)`), so `Z = U/h` is bounded, and `L Z = (lambda/2) Z` with `lambda = -tr(A Hess h)/h - b >= 3 - 2 = 1`.
   For `eps > 0`, `Z - eps psi` attains its maximum at an interior point `p_eps` (`psi -> inf` at the boundary); there `L(Z - eps psi) <= 0`, so `(lambda/2) Z(p_eps) <= 3 eps`, hence `Z(p_eps) <= 6 eps`, and for every `q`: `Z(q) <= eps(psi(q) + 6)`. Let `eps -> 0`: `Z <= 0`; the same for `-Z`. So `U = 0`. `QED`
   `[WEAK]` I checked the identities symbolically and re-derived each step twice by hand, but this proof was not in the frozen claims and has had only my own two rounds of checking. [REFEREE 2026-09-25: the referee reports having re-derived the K3' argument and found it sound; it has not been checked by anyone else, and the round's own edits are not re-refereed.]
5. **`[OPEN]` for `K >= 4`.** The same scheme needs `h = (prod p_i)^s` with `s <= 1/(K-1)` (so that `|U| <= C dist` implies `|U| <= C h`), which makes the drift coefficient of `L` at a face `s < 1/2`: the `h`-process can reach the boundary and the barrier `psi = -sum ln p_i` has `L psi -> +inf` there.
   With `s >= 1/2` one needs `U` to vanish to higher order at lower-dimensional faces (more regularity plus an induction over faces), which I did not carry out. Also open: any theory for Hardy-type K-outcome diffusions (e.g. a logistic-type `A = A_WF (.) A_WF`), and whether `b = 2` is the only admissible eigenvalue for non-`C^2` (at the boundary) pools.

---------------------------------------------------------------------------------------------------------------------------------

## 5. Table: proved / conjectured / tested-and-failed / open

| # | statement | status |
|---|---|---|
| 1 | Printed Theorem 10 is false on the printed class for logistic (`V_a`), Gaussian score, most exciting game | PROVED (exact rational identity, 60-digit numerics); [REFEREE 2026-09-25] independently re-derived by the referee (`V_a`), and an elementary sine-profile competitor `(sin pi p)^s` added (script 09 A) |
| 2 | Printed Theorem 10 implies eigenvalue uniqueness; contradicts the paper's remark and Theorem 13 | PROVED (logic + symbolic) |
| 3 | B.5 exponent sign slip; B.6 boundary term and `H^1_0` gap; Lemma 16 criticality claim fails for the sine profile | PROVED / verified numerically |
| 4 | Lemma 1 (endpoint dichotomy `E_0 = inf` vs `< inf`) | PROVED |
| 5 | Theorem 1 classification (R-R unique; mixed and H-H: eigenvalues exactly `(0,b*]`; `b* < inf`; no pair above `b*`) | PROVED, except: positive cone is *exactly* cone(`u_L,u_R`) (BB2, standard) |
| 6 | Theorem 2: printed Theorem 10 TRUE on `A_all` iff no Hardy end | (a) PROVED; (b) PROVED |
| 7 | Theorem 3: `rho >= b*` on `A_E`, equality iff `H^1_0` ground state; attained iff `b*` attained | PROVED |
| 8 | Theorem 3(c): `inf_{A_E} rho = b*` for every `G` | CONDITIONAL on (H); verified for logistic (exact) and sine (numerics); general case OPEN |
| 9 | Theorem 4: `rho >= b*` on `{V/phi bounded}`, CPMM exact minimiser of the logistic profile | PROVED |
| 10 | Explicit families: logistic monomials, Gaussian parabolic-cylinder / Widder, sine-profile Legendre | PROVED (logistic); verified at 60 digits (others) |
| 11 | At `b = b*` the cone may be a ray (logistic) or 2-dim (sine profile) | PROVED for these two (explicit) |
| 12 | Every uniform pool of a Hardy profile has unbounded reserves | PROVED (Lemma 1a) |
| 13 | K1: no K>=3 win-martingale on a `C^2` curve | PROVED |
| 14 | K2(1)-(3): heat-equation reduction; concave cone `sum m_j phi(Phi^-1(cum_j))` | PROVED (reduction, concavity); Widder representation via BB3 |
| 15 | K2(4): which general `nu` give concave pools | exploratory only (grid) |
| 16 | K3(1)-(3): WF quadratic uniform pools, concavity cone, edge bound `rho >= 2` | PROVED |
| 17 | Theorem K3': for K=3, concave `C^2(closed triangle)` uniform pools are exactly `sum c_ij p_i p_j`, `b = 2` (post-freeze addition) | PROVED (own two rounds); [REFEREE 2026-09-25] the referee re-derived the K3' argument and found it sound; the corrections of that round are not re-refereed |
| 18 | K >= 4 analogue of K3'; Hardy-type K-outcome diffusions; non-`C^2`-at-the-boundary pools | OPEN |
| 19 | The paper's intended class for Theorem 10 | UNKNOWN (three repairs given [REFEREE 2026-09-25: third = finite reserves for the competitors, row 21; was "two repairs"]; no v3/erratum found) |
| 20 | [REFEREE 2026-09-25 addition, un-refereed] Mixed profile `w = 1/(p^2 q)`: `b* = 1/4` exactly (upper bound: local Hardy constant; lower bound: supersolution `sqrt(p) (1-p)^(1/4)` + Picone) | PROVED by hand (6.4 note); script 09 C checks the identity to `2.8e-33` |
| 21 | [REFEREE 2026-09-25 addition, un-refereed] Finite reserves for the competitors (`V'` bounded): `rho >= b*`; strict on every profile with a Hardy-type end; the clause "equality iff multiple of V*" is vacuous there | PROVED (Remark 3.6b, from Theorem 3(a-b) and Lemma 1(a)); whether `inf = b*` there: OPEN |

Tested and failed (my own attempts): (i) using finite reserves as a repair for the class in which the eigenfunction `V*` itself lies (impossible, P5) [REFEREE 2026-09-25: the original read "using finite reserves as a repair (impossible, P5)"; finite reserves for the competitors only is NOT impossible, it is the third repair, Remark 3.6b]; (ii) using Lemma 16's "critical" mechanism to get a unique ground state in general (false for the sine profile, P6); (iii) a general proof of `inf_{A_E} rho = b*` (not obtained; needs (H));
(iv) my first plan for `K = 3` uniqueness (Feynman-Kac, needing exponential moments of the boundary exit time) was abandoned in favour of the elementary barrier argument of Theorem K3'; the same barrier does not extend to `K >= 4` (section 4.3 item 5).

---------------------------------------------------------------------------------------------------------------------------------

## 6. Numerics (what was run; all small, sequential, single-threaded)

All runs: one Python process at a time, `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1`, BelowNormal priority, started only with >= 600 MB free RAM, small memory (< 150 MB each). Claims were written down first (`CLAIMS_FROZEN_BEFORE_CODE.md`, committed before any script ran);
the K=3 uniqueness theorem (Theorem K3') was added after that freeze; only its symbolic identities and the discrete Dirichlet spectrum it uses (script 07, H5) were checked by code.

### 6.1 Premise check in exact arithmetic (script 01, `results/01_premise_exact.json`)
* Symbolic: for `V = p^a q^(1-a)` and `G = p(1-p)`, `G^2 V''/V = a^2 - a` identically (sympy, `V''/V = f'' + f'^2` for `f = ln V`). For the survey's `V_k` the two monomials `a = 1/2 -+ k` give the same value `k^2 - 1/4`; `cosh(kx)/cosh(x/2)` equals the sum of the two monomials (checked at 50 digits at two points).
* Exact rational arithmetic (`p = t^n/(1+t^n)`, `V = t^m/(1+t^n)` rational in `t`; no floating point): `rho = a(1-a)` for `m/n` in `{1/2, 1/4, 3/10, 1/10, 1/20, 2/5, 9/20}`, i.e. `1/4, 3/16, 21/100, 9/100, 19/400, 6/25, 99/400`, at every tested rational `t` (1/3, 7/5, 3) and as a symbolic identity in `t`.
* 60 digits (mpmath, fresh code): survey's `k = 0.3` gives ratio `0.16` at all seven points `p in {0.001, 0.05, 0.2, 0.5, 0.77, 0.95, 0.999}`, max residual `1.9e-62`; the paper's CPMM `2 sqrt(pq)` gives `0.25` at the same points.
* Appendix B.5: `sp.solve(-s(s-1) = c)` returns `(1 -+ sqrt(1-4c))/2`; the printed exponents satisfy `s(s-1) = +c`; at `c = 1/5`: correct `0.2764, 0.7236` (both positive), printed `1.1708, -0.1708`.
* Appendix B.6: for `V = sqrt(pq)`: `int_eps^{1-eps} V'^2 = 1.3176, 3.6053, 5.9078` and `int(-V'')V = 2.2976, 4.6051, 6.9078` at `eps = 1e-2, 1e-4, 1e-6` (both diverge like `ln(1/eps)`); the difference is `0.98, 0.9998, 0.999998 = 1 - 2 eps`, equal to the boundary term `-[V V']`.
* Theorem 13 applied to `V_a` (`b = a(1-a)`) returns `G^2 = p^4 - 2p^3 + p^2 = p^2 q^2` for symbolic `a`. `X(p) = V + (1-p)V' -> inf` at `p -> 0` for `V_{3/10}` and for the CPMM.

### 6.2 Explicit families (script 02, `results/02_examples_classification.json`)
* Gaussian score, `V_b(z) = e^{-z^2/4} D_{b-1}(z)`: `-G^2 V_pp/V = b` to 15 digits at six `z in [-6, 3]` for `b in {0.3, 0.5, 0.9, 1}`, max relative residual `<= 1e-54` (differentiation in the `p` coordinate); positive; `b = 1` equals `e^{-z^2/2}` exactly.
  Widder integral vs parabolic-cylinder function: max relative difference `8.6e-57, 1.4e-56, 3.3e-45` for `b = 0.3, 0.5, 0.9`.
  Nonprincipal end: `V |z|^b / C -> 1` (`b = 0.5`: `1.0166, 1.0038, 1.0009` at `z = -5, -10, -20`). Value at tiny `p` for `b = 0.5`: `V = 0.66, 0.54, 0.37, 0.23` at `p = 1e-6, 1e-12, 1e-50, 1e-300` (`(2 ln 1/p)^(-1/4) = 0.44, 0.37, 0.26, 0.16`): the pool value vanishes only logarithmically.
* Most exciting game: the paper's `V*` (Ferrers form) equals the elliptic-integral form to 12 digits at five points and gives ratio `0.25` (15 digits); `V*/(sqrt(p) ln(1/p))` at `p = 1e-3, 1e-6, 1e-12, 1e-24` is `1.538, 1.333, 1.231, 1.180` (limit `2/sqrt(pi) = 1.128`): nonprincipal. The associated-Legendre family `sqrt(sin) P^{-mu}_{-1/2}(+-cos)` has ratio `b = 1/4 - mu^2` (max relative residual `<= 1.5e-60` for `b = 0.10, 0.20, 0.24`, both signs), positive, with local exponents `1/2 +- mu` at the two ends.
* Logistic positive cone `U = A e^{kx} + B e^{-kx}`: positive at test points for `A, B >= 0`, negative for `(A,B) = (1,-0.2)` (min `-0.025`).

### 6.3 Attempts to beat the bounds (script 03, `results/03_minimax_attack.json`)
Softmin annealing plus L-BFGS from random starts, fixed seeds. Logistic profile in logit coordinates (identity `rho = 1/4 - inf U''/U` checked against direct differentiation in `p`, max error `6.7e-52`):

| class | best `rho` found | claim |
|---|---|---|
| all (`V in A_all`) | `0.00045` (tail slopes at the class boundary `-+ 1/2`, i.e. `V -> const`) | inf `= 0`, not attained |
| dom (`U` bounded) | `0.2500006` | min `= 1/4` (at `U` const) |
| energy (`U -> 0` exponentially) | `0.2500058` | `>= 1/4`, not attained |

Power family `V_s = (pq)^s`: grid sup equals `s/2` for `s >= 1/2` and `s(1-s)` for `s <= 1/2` at `s in {0.05, 0.3, 0.45, 0.5, 0.505, 0.55, 0.75}` (e.g. `0.2525` at `s = 0.505`).
Gaussian score, energy class (tail curvature `c > 1/2`, Gaussian bumps): best `rho = 1.00012` at `c = 1.005` (ground state `phi(z)`: exactly `1`); the printed-class competitor `V = (1+z^2)^(-b/2)` has `rho = b = 0.5, 0.1, 0.01`.
Wright-Fisher, `V = pq e^h` with Chebyshev `h` (7 coefficients, 12 restarts): best `rho = 2.00008`; wild competitors `(pq)^{1.5}, (pq)^2, pq(1 + 0.2 sin 15p), pq(1+0.05 sin 60p), p(1-p)^2, sin(pi p)` give `3.00, 4.00, 11.36, 44.18, 3.996, 2.467`, all `>= 2`.
No attack found a violation of any claim.

### 6.4 Classification numerics (script 04, `results/04_general_profiles.json`)
Independent of every closed form: Riccati shooting in the logit coordinate (`y = V_x/V`, `y' = -y^2 + (1-2p) y - b kappa`, `kappa = (pq)^2/G^2`), positive cone `y_0 in [y_R, y_L]` on `(-45, 45)`, `b*(45) = sup{b : y_L >= y_R}` by bisection.
`b*(45)` is the first Dirichlet eigenvalue on `(-45,45)`, an upper bound for `b*` (finite-`X` effect); "width" `= y_L - y_R` at `b = 0.5, 0.9, 0.99 b*(45)`.

| profile | `b*(45)` bracket | reference | width at `0.5 / 0.9 / 0.99 b*` | critical? (width -> 0) | attained? (FEM `X`-dependence, script 06) |
|---|---|---|---|---|---|
| absorbed BM | `[9.869603, 9.869609]` | `pi^2 = 9.869604` | `0.550 / 0.120 / 0.0123` | yes | yes (regular ends) |
| Wright-Fisher | `[1.999996, 2.000001]` | `2` | `0.567 / 0.129 / 0.0133` | yes | yes |
| logistic | `[0.251216, 0.251221]` | `1/4 + pi^2/(4X^2) = 0.251218` | `0.705 / 0.309 / 0.078` (exact infinite-`X` value `2 sqrt(1/4 - b)`: `0.707 / 0.316 / 0.100`) | yes (unique ray at `b*`) | **no** (`1/X^2`, exact formula) |
| Gaussian score | `[0.999996, 1.000002]` | `1` | `0.599 / 0.147 / 0.0156` | yes | yes (`lambda_1` independent of `X`) |
| sine (most exciting) | `[0.254374, 0.254380]` | `1/4` | `0.796 / 0.531 / 0.342` | **no** (subcritical: 2-dim cone at `b*`) | no (`~9/X^2`) |
| mixed, `w = 1/(p^2 q)` (Hardy at 0, regular at 1) | `[0.254706, 0.254712]` | `1/4 = 1/(4 c_0)`, `c_0 = 1` | `0.857 / 0.682 / 0.560` | no | no |
| mixed, `w = 1/p^2 + 20/(pq)` | `[0.089998, 0.090004]` | `< 1/4` | `0.576 / 0.134 / 0.0140` | yes | yes (`0.09004` at `X = 30, 45, 60`) |
| non-symmetric, `G = pq(1+p/2)` | `[0.254637, 0.254643]` | `1/4` (left end) | `0.811 / 0.590 / 0.453` | no | no |
| oscillating Hardy constant, `G = pq(1.5 + 0.5 sin x)` | `[0.448956, 0.448962]` | edge value `~0.447` (FEM `0.4514, 0.4490, 0.4481` at `X = 30, 45, 60`, `~4/X^2` drift) | `0.722 / 0.322 / 0.083` | yes | **no** (edge, like the logistic) |

Reading (this table corrected my first reading of it, see section 7): "width -> 0 as `b -> b*`" means *critical* (a unique positive solution at `b*`, of minimal growth at both ends); it does **not** mean "attained in `H^1_0`". Attainment is read from the `X`-dependence of the Dirichlet eigenvalue: exponentially small when an `H^1_0` ground state exists, `~ c/X^2` at an edge of the essential spectrum.
All four combinations allowed by theory occur except "subcritical and attained" (attained implies critical): critical and attained (BM, WF, Gaussian, `mixed_attained`); critical and not attained (logistic, oscillating profile); subcritical and not attained (sine, the mixed-edge profile and the non-symmetric profile).
Every profile has a positive cone of positive width for `b < b*` (Theorem 1: a family, not a ray, when both ends are Hardy-type). The upward `1/X^2` shift of `b*(X)` at edge cases (`0.2544` versus `1/4`) is a finite-`X` effect, not evidence against `b* = 1/4`: the exact values come from Hardy's constant (`c_0 = 1`) and Picone. [REFEREE 2026-09-25: this sentence is too broad; the next paragraph says which reference values have a proof.]

[REFEREE 2026-09-25, finding F5] **What the "bracket" and "reference" columns are.** The bracket (and the FEM values of 7, round 1) is `b*(45)`, the first Dirichlet eigenvalue on the truncated interval `(-45,45)`: a finite-truncation UPPER bound for `b*`, exceeding `b*` by `~ c/X^2` at edge cases. The reference column is exact only where a proof exists:
* absorbed BM, Wright-Fisher, Gaussian score: closed forms (`pi^2`, `2`, `1`; Theorems 1, 3).
* logistic `1/4`: Theorem 4 with `phi = sqrt(pq)`.
* sine `1/4`: `<= 1/4` from the local Hardy constant (`p^2 w -> 1`), and `>= 1/4` because the paper's `V*` is a positive solution of `(E_{1/4})` (Theorem 1: every admissible `b` is `<= b*`).
* mixed `w = 1/(p^2 q)`, `1/4`: NOT settled by the local Hardy constant alone, because `1/(p^2 q) = 1/p^2 + 1/(pq)` has an extra positive term (so `b* < 1/4` was not excluded by that argument, and the positivity runs of script 08 cannot decide it, see the H6 note in 7). Hand proof of `b* = 1/4` (un-refereed addition): upper bound `b* <= 1/4` by the local Hardy constant `c_0 = 1` (Sturm oscillation, 3.11); lower bound: `V = sqrt(p) q^(1/4)` is a positive `C^2` function on `(0,1)` and `-V''/V = 1/(4p^2) + 1/(4pq) + 3/(16 q^2) = w/4 + 3/(16 q^2) >= w/4` (for `V = p^(1/2) q^c`, `V''/V = -1/(4p^2) - c/(pq) + (c^2-c)/q^2`, take `c = 1/4`, and use `w = 1/p^2 + 1/(pq)`); the Picone identity `int phi'^2 - int (-V''/V) phi^2 = int V^2 ((phi/V)')^2 >= 0`, `phi in C_c^inf(0,1)`, gives `int phi'^2 >= (1/4) int w phi^2`, i.e. `b* >= 1/4`. Script 09 C: `-V''/V - w/4 = 3/(16 q^2)` to relative `2.8e-33` at seven points.
* non-symmetric `G = pq(1+p/2)`: `1/4` is only the upper bound from the left end's local Hardy constant; equality `b* = 1/4` is NOT proved here (the bracket `0.254637-0.254643` is consistent with it, nothing more).
* oscillating `G = pq(1.5 + 0.5 sin x)`: `~0.447` is a numerical edge value (FEM drift `~4/X^2`), not exact.
* mixed attained `w = 1/p^2 + 20/(pq)`: `b* < 1/4`, `~0.09`, numerical.
The critical/attained reading of the table ("Reading" above) rests on the `X`-dependence and on Theorems 1-4, not on these reference values; the `b*` used in every theorem is the abstract Rayleigh infimum.

Lemma 1 directly (Part B; `V_ss - V_s + b k(s) V = 0`, `s = ln p`, three initial data each, integrated from `s = -2` to `s = -400`):
* `w = p^-1.5` (`E_0 < inf`): every solution tends to a nonzero constant (`0.424`, `-0.167`, `0.602` at `s = -400`) with `V_s/V -> 0`; the second of them (initial slope `+1`) changes sign, as it must (only one solution, the `V ~ p` one, vanishes).
* `w = 1/(p^2 ln^2(1/p))` (`E_0 < inf` although `p^2 w -> 0`): solutions tend to nonzero constants (slowly: `0.5902`, `-0.1022`, `0.7979`).
* `w = 1/(2 p^2 ln(1/p))` (`E_0 = inf` although `p^2 w -> 0`; Gaussian-like): every solution tends to 0, slowly: `V = 0.290, 0.163, 0.102, 0.062` at `s = -20, -60, -150, -400`, ratio `V(-400)/V(-150) = 0.61` versus `(150/400)^{1/2} = 0.61` (`b = 1`); for `b = 0.5` the ratio is `0.7815` versus `(150/400)^{1/4} = 0.7826`. (`V ~ |s|^{-b/2}` as predicted.)
* `w = 0.2/p^2`, `b = 1`: `V_s/V -> 0.2764 = (1 - sqrt(1-0.8))/2` (the nonprincipal exponent), `V` decays like `p^{0.2764}` (values below the solver's absolute tolerance are noise).

### 6.5 K-outcome checks (script 05 `results/05_koutcome.json`; script 07 H4, H4b, H5)
* Exact (sympy): `-tr(A Hess V) - 2V = 0` as an ambient identity for `V = sum c_ij p_i p_j`, symbolic `c`, `K = 3, 4, 5`. `A 1 = 0` and `A = sum_{i<j} p_i p_j (e_i-e_j)(e_i-e_j)^T` hold **on the simplex** (`sum p = 1`); as ambient identities they are false (`A 1 = p(1 - sum p)`). The first run of the script reported these two as `False`; the checks were wrong (they omitted the constraint), not the statements; fixed.
* Concavity cone, `K = 3`: 0 mismatches in 20000 random `(c_12, c_13, c_23)` between "`P C P` has no positive eigenvalue on `1^perp`" and "`sqrt(c_ij)` obey the triangle inequalities".
* Theorem K3' barrier identities, symbolic: `-tr(A Hess h)/h - [(1/4) sum 1/p_i + 3/4] = 0`, `(A grad ln h)_i = (1/2)(1 - 3p_i)` on `sum p = 1`, `L psi = 3`; grid minimum of `(1/4) sum 1/p_i + 3/4` is `3.0000`.
* Independent check of the spectral fact behind Theorem K3' (script 07, H5): the lattice discretisation of `-tr(A Hess .)` on the triangle with `U = 0` on the boundary (`N = 24, 40, 60`, barycentric step `1/N`; the lattice contains all three edge directions, so the discrete operator is `sum_{i<j} p_i p_j d^2_{ij}`) has smallest eigenvalues `6, 12, 12, 20, 20` to 12 digits at every `N`, i.e. `b = 6 + n(n+5)` (`n = 0, 1, 2`: multiplicities 1, 2, 3), the Dirichlet spectrum of Wright-Fisher with mutation `theta = (2,2,2)`. So `b = 2` is far below the Dirichlet ground state `6`, as the proof uses.
* Gaussian ladder, `K = 4` (thresholds `-1, 0.3, 1.5`, `sigma = 1`, `T = 1`, weights `0.7, 1.3, 0.4`): `pi_j` satisfy `d_t pi + d_ss pi/2 = 0` to working precision (40 digits); at four `(s,t)` points, `-v^T Hess V v / V = 1.0000...` and `LVR * 2(T-t)/V = 1.0000...` (20 printed digits), i.e. uniform with `b = 1` in both the simplex and the dynamic definitions.
* Concavity exploration on the `K = 3` simplex (thresholds `-1, 1`, grid of 136 interior points, float64, Hessian eigenvalue tolerance `1e-7`); `V = tau^{b/2}(K_tau * nu)` pulled back to the simplex:

| `nu` | `b` | max Hessian eigenvalue | concave on grid? |
|---|---|---|---|
| `delta_{c_1}` | 1 | `5.6e-9` (rank one, `phi(Phi^-1(p_1))`) | yes (weakly) |
| `delta_{c_1} + delta_{c_2}` | 1 | `-0.958` | yes, strictly (proved) |
| `delta_0` (atom inside the middle bucket) | 1 | `+0.556` (15 of 136 points) | **no**; also `V` near the middle-bucket vertex is `0.399`, not `0` |
| `N(0,1)` density | 1 | `-0.207` | yes |
| `N(0,0.3^2)` density | 1 | `-0.045` | yes |
| Cauchy(0,1) density | 1 | `+0.479` (75 of 136) | no |
| `delta_{c_1} + delta_{c_2}` | 2 | `+4.7e4` (136 of 136) | no |
| `N(0,1)` density | 2 | `+2.4e4` (135 of 136) | no |

  So concave uniform ladder pools are not confined to atoms at thresholds (a Gaussian `nu` also gives one at `b = 1`), interior atoms and heavy-tailed `nu` fail, and none of the tested `b = 2` pools is concave. `[WEAK]` grid evidence only, in float64 with second differences; no claim beyond "on this grid".
  The Gaussian-density pools tend to zero at the vertices only like `sqrt(tau) ~ (ln 1/eps)^{-1/2}` (value `0.13` at `p_2 = 0.996`).
* Random concave `C^2` pools on the `K = 3` simplex (script 07 H4; 40 pools with `c_12, c_13, c_23 in [0.3,1.5]` plus cubic and quartic perturbations, concavity and nonnegativity checked on a 41x41 grid): `sup rho` in `[2.094, 5.172]` (median `3.606`), never below 2.
  Non-uniform minimax optimisers (H4b): `V = 1 - sum p_i^2 - eps p_1p_2p_3`, `eps = 0.2, 0.5, 1.0`: concave, nonnegative, `sup rho = 2.0000000000000027` over the closed simplex (attained on the edges), interior sup `1.9967, 1.9917, 1.9834`.

## 7. Adversarial rounds (mine; fresh notation, fresh code, fresh seeds)

### Round 1: an independent method (script 06), plus fresh hand derivations
Nothing in script 06 imports scripts 01-05; it uses a different algorithm (P1 finite elements for the Rayleigh quotient, coordinates adapted to the type of each end) instead of Riccati shooting.
* **Riccati bracket equals FEM eigenvalue** for all nine profiles (Dirichlet problem on `(-45,45)`): abs BM `9.869592` vs `[9.869603, 9.869609]` (FEM step error `5e-5`), WF `2.000000000` vs `[1.999996, 2.000001]`, logistic `0.251221` vs `[0.251216, 0.251221]` and the exact `1/4 + pi^2/(4X^2) = 0.251218`, Gaussian `0.999998` vs `[0.999996, 1.000002]`, sine `0.254381` vs `[0.254374, 0.254380]`, mixed edge `0.254714` vs `[0.254706, 0.254712]`, mixed attained `0.090009` vs `[0.089998, 0.090004]`, non-symmetric `0.254643` vs `[0.254637, 0.254643]`, oscillating `0.448961` vs `[0.448956, 0.448962]`.
* **Logistic exactness:** FEM `lambda_1(X) = 0.274676, 0.256171, 0.251221` at `X = 10, 20, 45` vs `1/4 + pi^2/(4X^2) = 0.274674, 0.256169, 0.251218`; the truncated ground state `sqrt(pq) cos(pi x/(2L))` has Rayleigh quotient `0.348696, 0.274674, 0.256169, 0.251542, 0.250386` at `L = 5, 10, 20, 40, 80`, equal to the prediction `1/4 + pi^2/(4L^2)` to `3e-9`: the infimum `1/4` is approached and never attained.
* **Gaussian score = harmonic oscillator:** FEM eigenvalues `1.00004, 2.00077, 3.0071, 4.038, 5.137, 6.363` (truncated at `|z| ~ 5`; higher modes drift as expected) vs `n + 1`; ground state equals `e^{-z^2/2}` to `2.8e-5`.
* **Attained versus edge** is read from the `X`-dependence (exponentially flat for Gaussian and `mixed_attained`; `~c/X^2` for logistic, sine, `mixed_edge`, non-symmetric, oscillating).
* **Fresh hand derivations** (each re-derived in different notation from the proofs of section 3): (i) the logistic minimax in the `U` variable via a maximum principle (section 3.7); (ii) the log-coordinate Schrodinger form of Lemma 1 (section 3.11); (iii) the Gaussian Rayleigh quotient as a harmonic oscillator (section 3.4 remark); (iv) the Wronskian claim `W(0+) = 0` via `g = pV' - V` (section 3.5), which is not the argument I first tried (a direct estimate of `V'`, which needs a bound on `int w` that Assumption 3 does not give).
* **What round 1 found (and fixed):**
  (a) The first FEM implementation used the logit coordinate for every profile; for regular ends the stiffness entries reach `1e19` against mass weights of order 1, and the smallest eigenvalue came out negative (`-1.5e26`, `-5e5`) for abs BM, WF and the two mixed profiles. A Rayleigh quotient cannot be negative; an assertion was added and the script now uses `t = p` (regular-regular), `t = ln p` (Hardy-regular) and `x = logit p` (Hardy-Hardy). The garbage numbers were never used.
  (b) I had read "width -> 0" in the Riccati table as "attained in `H^1_0`" and marked the oscillating profile "critical, attained"; the FEM `X`-dependence shows it is critical but not attained (edge), like the logistic profile. Section 6.4 now separates the two properties.
  (c) Script 04 had a 20x slowdown from scalar scipy calls inside the ODE right-hand side (now a tabulated `kappa`); no result changed.

### Round 2: hunting for counterexamples (script 07 and by hand)
* **H1, hostile shapes for Theorem 2(a).** `V = pq L(p)^-e0 L(q)^-e1 e^h`, `L(x) = 1 - ln x` (so `V/p -> 0` and `V'(0) = 0`, a shape for which a proof that assumes `V ~ p` would not apply), Chebyshev `h`, 14 restarts: best `sup rho = 2.0014` (limit `2` as `e0, e1, h -> 0`); a hand-made instance `pq/L(p)^0.3` at both ends: `2.145`. Consistent with `rho >= 2`; the proof covers this case because it uses only `V'' >= -MwV`, hence `p V'(p) -> 0` and `W(0+) = 0`.
* **H2, "every positive solution vanishes at a Hardy end".** Integrating `V` itself (not Riccati) across the positive cone found in script 04 at `b = 0.5 b*` for the non-symmetric, oscillating and Gaussian profiles: every solution with `y_0` inside the cone is positive and small at both `x = +-45` (`3e-5` to `0.12` for the first two; `0.0039` to `0.38` for the Gaussian profile, whose nonprincipal end decays only like `|z|^{-b}`), while every solution with `y_0` just outside the cone changes sign (minimum `-0.05` to `-0.07`). No positive solution with a nonzero limit at a Hardy end was found.
* **H3, hypothesis (H) for the sine profile.** `V = psi^{1+d}`, `psi` the paper's `V*`: `max rho = (1+d)/4` exactly at the test points (`0.275`, `0.255`); `V'^2 p^{1-d}/ln^{2+2d}(1/p)` tends to a constant (`0.438, 0.416, 0.405, 0.400` for `d = 0.1` at `p = 1e-6, 1e-12, 1e-24, 1e-48`; predicted limit `(1+d)^2 (2/sqrt(pi))^{2d}/pi = 0.395`), so `V'^2 ~ p^{d-1} ln^{2+2d}` is integrable at 0 and `V in H^1_0`. Partial energy sums are useless here (for `d = 0.1` they read `95, 414, 793, 1107` at `eps = 1e-4, 1e-8, 1e-12, 1e-16` because the tail is `~ eps^d ln^{2.2}`); the first version of the script printed them and I replaced them by the asymptotic-form test.
* **H4/H4b, K = 3 minimax.** Random concave pools all have `rho >= 2`, and the "equality iff" clause of Theorem 2(a) does NOT carry over: `1 - sum p_i^2 - eps p_1p_2p_3` is concave, non-uniform, with `rho = 2` (section 4.3 item 3). I first assumed the clause transferred; working out `-tr(A Hess (p_1p_2p_3)) = 6 p_1p_2p_3` showed it could not, and the check confirmed it.
* **H5, discrete Dirichlet spectrum** `6, 12, 12, 20, 20` (section 6.5): the number Theorem K3' needs (`b = 2 < 6`).
* **H6 (script 08), Theorem 1 in the mixed regime and in the regular-regular regime, by direct integration.** Mixed profile `w = 1/(p^2 q)`: the solution vanishing at `p = 1` (start `V = 1e-9`, `V' = -1` at `p = 1 - 1e-9`) stays positive down to `p = e^-80` for `b = 0.05, 0.1, 0.2, 0.24, 0.25, 0.2505`, vanishes at 0 with local exponent `d ln V/d ln p = 0.05279, 0.11270, 0.27639, 0.39999` for `b = 0.05, 0.1, 0.2, 0.24` (theory `(1 - sqrt(1-4b))/2 = 0.05279, 0.11270, 0.27639, 0.40000`) and `V'(p) -> inf`;
  for `b = 0.26` and `0.3` it has a zero at `ln p = -30.7` and `-13.3` (oscillation half-periods `pi/sqrt(b - 1/4) = 31.4, 14.0`). So the admissible set is `(0, 1/4]`, one solution per `b`, exactly as Theorem 1 (mixed) says.
  [REFEREE 2026-09-25, finding F5] Precision on how much this run shows: `b = 0.2505` is ABOVE `1/4 >= b*`, so no positive solution exists on `(0,1)` at that `b`; its positivity down to `p = e^-80` is a window artefact. Its half-period is `pi/sqrt(0.0005) = 140.5` and the first zero is at `ln p = -139.73` (script 09 E), outside the `-80` window; the local exponent `d ln V/d ln p = 0.5054 > 1/2` at `ln p = -80` (script 08 output) is already the onset of that oscillation. So the runs at `b = 0.25` and `0.2505` do NOT discriminate `b* = 1/4` from `b* > 1/4`; they show the solution's behaviour on a finite window. The value `b* = 1/4` for this profile rests on the local Hardy constant (upper bound) and the supersolution proof of 6.4 (lower bound), and the mixed classification (admissible set `(0,b*]`) on Theorem 1, not on this scan. (`b = 0.25`: no zero to `ln p = -400`, script 09 E.)
  Wright-Fisher (regular-regular), `V ~ p` at 0, scan `b in [0.5, 13.5]`: `V(1-) = 0` only at `b = 2, 6, 12`, with `0, 1, 2` interior zeros, so `b = 2` is the only admissible (positive) eigenvalue.
* **Hand attacks that did not break anything:** (i) `p^2 w -> 0` (Gaussian) yet `E_0 = inf` (numerics in section 6.4, Part B); (ii) `p^2 w -> 0` and `E_0 < inf` (`w = 1/(p^2 ln^2(1/p))`, same table); (iii) `b = b*` exactly (handled in Theorem 1 by limits); (iv) `V` with huge positive second derivative (allowed, since only `-V''/(wV)` is bounded above; the Wronskian proof uses only the one-sided bound); (v) whether Theorem 4 needs `V` bounded: it needs only `V/phi` bounded.
* **What round 2 found (and fixed):** the K=3 equality-clause failure above; the K1 script false negatives (section 6.5); the H3 partial-sum display; two wrong section cross-references and one wrong normalisation remark (`V_a(1/2) = 1/2`, not 1, and single monomials are asymmetric) in this note.
* **What neither round tested:** an independent referee's reading of Theorem 1 (H-H) and Theorem K3'; the general validity of hypothesis (H); anything about `K >= 4`; Widder's theorem against its source. [REFEREE 2026-09-25: the referee has since re-derived Theorem 1 (all three regimes) and the K1, K2, K3' arguments and reports them sound; still untested by anyone but the author: hypothesis (H) in general, `K >= 4`, Widder's theorem against its source.]

## 8. Weak steps, corrections, and what a referee should look at first

### 8.1 Weak steps (ranked by how much of the result hangs on them)
1. **Theorem 2(a)'s claim `W(0+) = 0`** (section 3.5). Elementary (`g = pV' - V`, `g' >= -M||V||_inf p w in L^1`), and the failure of the claim for the Hardy case is exactly what breaks the printed proof, so I would look at this step first. It uses `E_0 < inf` twice (integrability of `p w`; `phi'(0+)` finite). [REFEREE 2026-09-25: re-derived by the referee, no error found.]
2. **Theorem 1 (H-H) independence for `b < b*`.** The argument `u_a/Psi` increasing, mirrored, uses a strict supersolution `Psi` at `b' in (b,b*)` and the limit `a -> 0` of monotone ratios. I re-derived it twice; a referee should recheck the normalisation `u_a(1/2) = Psi(1/2) = 1` and that the limit of nondecreasing functions is nondecreasing (fine) but not automatically strictly monotone (not needed). [REFEREE 2026-09-25: the referee reports re-deriving Theorem 1 in all three regimes without finding an error.]
3. **Hypothesis (H)** for `inf_{A_E} rho = b*` (Theorem 3(c)): only verified for the logistic (exact) and sine (numerics) profiles. Without it the inequality `>= b*` and the attainment criterion still hold. [REFEREE 2026-09-25: the referee lists (H), with the black boxes, as the main hedges; it is labelled here and not independently checked.]
4. **The exact positive cone in H-H** is stated via BB2 only in a remark; Theorem 1 needs only "at least two independent positive admissible solutions".
5. **Proposition K1** (no curve confinement): the "crossing" step (`X` moving through an open set forces `<X>` to increase) is sketched at the level of the standard fact that the finite-variation part of `X` is absolutely continuous with respect to `<X>` here; measure-theoretic details not written out. [REFEREE 2026-09-25: the referee re-derived the K1 argument and reports it sound; the measure-theoretic details are still not written out.]
6. **Theorem K3'** was found after the claims were frozen; checked symbolically (identities) and by hand twice, not numerically against an independent PDE solve. [REFEREE 2026-09-25: re-derived by the referee, no error found; still no independent numerical PDE solve.]
7. **Proposition K2(2)** relies on Widder's theorem (BB3) whose statement I recalled from memory, not from the source. [REFEREE 2026-09-25: the referee reports checking the K2 argument; whether Widder's statement was checked against its source is not stated, so treat it as unchecked.]
8. **Finite-`X` numerics.** Riccati and FEM eigenvalues are Dirichlet problems on `(-X, X)`, upper bounds for `b*` converging like `1/X^2` at Hardy-critical ends: they cannot distinguish `b* = 1/4` exactly from `1/4 + O(1/X^2)`; the exact statements come from the proofs. [REFEREE 2026-09-25, finding F5: the same holds for the "reference" column of 6.4, whose entries have a proof only for some rows; see the paragraph after "Reading" in 6.4, and the H6 note in 7.]
9. **Section 3.9** is interpretation, not a theorem.
   **Novelty caution.** The refutation of the printed Theorem 10 is elementary and checkable. The classification uses classical Sturm-Liouville / Hardy / Picone methods and is probably known in that literature (I did not search it); what I claim is its application to this statement, with the corrections. The K-outcome statements were not searched against the Kimura-operator literature beyond the survey's list (Epstein-Mazzeo 1110.0032, Epstein-Wilkening 1508.01482, bylines only). That weighted geometric-mean pools are uniform under the logistic diffusion is a one-line consequence of the paper's Theorem 13; I do not claim it as new.
10. **Scope.** `G` is only assumed to satisfy Assumption 3; every statement about a specific example was checked only for that example's closed form.

### 8.2 Corrections (dated 2026-09-25, none silent)
* **To the survey (rank 1 entry):** (a) the counterexample is right, and can be written far more simply (`p^a q^(1-a)`, exact rational check); (b) "finite reserves `V in C^1[0,1]`" cannot be the class in which the uniform pool `V*` lies: every uniform pool of a Hardy-type profile has `V'(0+) = +inf` (Lemma 1a) [REFEREE 2026-09-25: the original text said "cannot be the intended class"; that is withdrawn as unproved. Finite reserves for the competitors only is a legitimate third repair (Remark 3.6b), so the survey's suggestion is not refuted by this argument, only its reading with `V*` in the class]; (c) the "limit-point / limit-circle" language is not the right dichotomy: what decides whether `V(0)=0` selects a solution is `int p/G^2`
  (`G ~ p^(3/4)` is limit-point in `L^2(1/G^2)` yet regular for the boundary condition); (d) item (iv) ("buckets of one underlying reduce to a 1-D Sturm-Liouville problem") is false as stated (Proposition K1, K2); (e) "`beta* = sup{lambda : Q_lambda >= 0} = 1/4`" for the logistic profile: right, but the survey's suggestion that `sqrt(p(1-p))` is "the critical (Friedrichs-type) solution of their Theorem 11 construction" is only half right: it is the ground state of minimal growth (principal at both ends) but not in `H^1_0` (no Friedrichs/Dirichlet eigenfunction exists).
* **To my own frozen claims:** none retracted. Two additions after the freeze: Theorem K3' and the remark that positive cone dimension for `b < b*` is proved without BB2 (the freeze listed BB1 for it).
* **To the source paper (would-be errata):** Theorem 10 (class), Appendix B.5 (exponents), B.6 (integration by parts, `H^1_0`), Lemma 16 (criticality); Theorem 11's statement is fine.
* **Found by my own rounds (section 7), all fixed before this version:** (i) the FEM round-off failure for regular ends (negative Rayleigh eigenvalues, discarded); (ii) "critical" was conflated with "attained" in a first reading of the Riccati table (the oscillating profile is critical but not attained); (iii) the "equality iff" clause of Theorem 2(a) does not transfer to `K = 3` (H4b);
  (iv) two K1 script checks (`A 1 = 0`, `A = sum p_i p_j (e_i-e_j)(e_i-e_j)^T`) were stated as ambient identities but hold only on the simplex; (v) partial energy sums for the sine profile were uninformative and were replaced by an asymptotic-form test; (vi) wrong cross-references (3.7 -> 3.8, 3.2 -> 3.4) and the wrong `V_a(1/2) = 1` remark.
* **Not corrected because not found by me, and what would most likely be found by a referee:** a gap in Theorem 1 (H-H) (the two-solutions argument), in Theorem K3' (the barrier step), or a misstatement of Widder's theorem; a case of hypothesis (H) failing; or an error in my reading of the paper's Assumption 5 when I call `x^a y^(1-a)` admissible (I checked the three listed conditions, not the paper's Proposition 6 proof). [REFEREE 2026-09-25: the referee found none of these wrong: Theorem 1 (all regimes) and K3' were re-derived and reported sound, and the weighted pool `x^a y^(1-a)` was confirmed to meet Assumption 5 (curvature term `-a(1-a)/(x^2 y^2) < 0`, Inada limits hold). Not stated as checked by the referee: Widder's statement, hypothesis (H) in general, the paper's Proposition 6 proof.]
* **[REFEREE 2026-09-25] Corrections made in the referee round (all labelled at the place of the edit; no theorem statement or reported number altered):** (F1) added the elementary sine-profile competitor and the exact Gaussian-competitor ratio (3.2 P1); the referee's parenthetical `0.09, 0.16` corrected to the end values `s(1-s)` versus the sup `s`. (F2) `G = 1_{0<p<1}` is outside the paper's Assumption 3(i); the note's theorems hold for it under (A1) (2.2, 0, 3.5, 3.8, 3.10). (F3) the unproved inference "finite reserves cannot be the intended class" is withdrawn in 0, 3.2 P1, P5 and 8.2(b); a third repair added (3.6b; sections 0, 5). (F4) "Hardy-type" defined as `E = inf` (2.1). (F5) 6.4 says which reference values are proved, gives a hand proof for the mixed profile, and 7 H6 records that `b = 0.2505` is a window artefact.
* **[REFEREE 2026-09-25] Slips in the referee's own evidence text, found while recomputing (conclusions unaffected):** (i) the quoted sine-profile figures `0.09, 0.16` are the end values, not the sup (F1); (ii) the displayed Gaussian end integral `int p/G^2 dp = int dz/phi(z)` should read `int Phi(z)/phi(z) dz` (F4). Neither changes any verdict; both are recorded so that nobody quotes them.


## 9. Data

No prediction-market data exist in this environment (no local Polymarket/Kalshi ticks, no bucket-contract history). BTC/ETH bars could only test misspecification of a win-martingale model, not adverse selection or the AMM claims here, and every result above is a theorem about
an ODE or a numerical check of a closed form. I did not fabricate or proxy data; there is no empirical claim.

## 10. Reproduction

`research/problem28_prediction_market_uniform_loss_boundary/`: `CLAIMS_FROZEN_BEFORE_CODE.md` (claims written before any code), `p28_01`..`p28_08` scripts, `p28_09_referee_round_checks.py` [REFEREE 2026-09-25: the referee-round recomputation, results `results/09_referee_round_checks.json`; claims were not frozen before it, it only recomputes the referee's and my derived numbers], `results/*.json`, `source/` (paper text extracts, API XML, hashes of raw downloads).
Each script is single-process; run one at a time (`OMP_NUM_THREADS=1`, BelowNormal priority, >= 600 MB free RAM).

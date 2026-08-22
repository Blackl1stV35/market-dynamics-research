# Problem 19, attempt 7 — independent adversarial verification #2

**Verdict: CONFIRMED**, with two small in-note fixes applied directly (both cosmetic/citation,
neither touching the theorem's conclusions). Branch confirmed genuinely new:
`attempts/problem19-statically-dominated-growth`, 9 commits ahead of
`attempts/problem19-uniqueness-gauge-rigidity` (tip `adb7f3d`), with no `attempt7_verification1.md`
present when I started — I worked as an independent, first-pass verifier rather than cross-checking
a prior report.

## Method

Read all six prior notes plus their twelve verification reports for the exact facts the brief
asked for (attempt 2's four boundedness uses, attempt 1's Cor. 5.2, attempt 3's `d/R` barrier +
knife-edge patch, attempt 4's cone machinery, attempt 5's `(FM)`/Theorem D/Theorem E, attempt 6's
chain-cost theorems) and grepped attempt 7's own citations of each against the cited line numbers
— every one checked out except the single fix noted below. Independently re-fetched BDN
(arXiv:2212.14174) and CKPS (arXiv:1904.04644) from ar5iv (not the note's restatements) and
compared verbatim. Hand-rederived every non-trivial inequality in §§2–8. Reran the committed code
fresh in an isolated directory and additionally wrote a from-scratch independent LP (different
formulation, no shared code) as a second check.

## Citation checks — independently fetched, verbatim confirmed

- **BDN**, via ar5iv (`html/2212.14174`): `C(x) := ½∫c_yy(x_t,x_t)d[x]^c_t + Σc(x_{t-},x_t)`
  (Def. before (2.4)); Assumption 2.2 `c(x,x)=c_y(x,x)=0, c_xyy<0, c_xy>0`; the one-period
  hypothesis `|c(x,y)| ≤ a_0(x)+a_1(y)`, `a_i` `µ_i`-integrable (§2.1); `Λ(µ):={λ∈Λ:µ(|λ|)<∞}`;
  `H:={H∈H_0:H≥0, H·X a P-supermartingale ∀P∈S_∞}`; and Lemma 2.3's Föllmer-limit statement
  (`Σc(x_{t_k},x_{t_{k+1}}) → C(x)` along mesh-vanishing partitions of paths with finite QV, "following
  Hobson–Klimmek"). Every one of attempt 7's §1.3/§8 quotes matches exactly.
- **CKPS**, via ar5iv (`html/1904.04644`): `B_p(Ω)`, `U_p(Ω)`, `C_{q,p}(Ω)` definitions;
  Assumption 2.2 (`|X_T|^q ≤ c_q+ξ_q`); the Doob-derived `c*_q := sup_Q E_Q[X_*^q] < ∞`; the
  truncation estimate `|σ(ξ)−σ(ξ^c)| ≤ c_0^{q/p}c^*_q/c^{q/p-1}`. All match attempt 7's §1.4 quotes
  exactly.
- Attempts 1–6's cited items (attempt 2's Lemma 5.1/Cor. 5.2/Rmk 5.5; attempt 1's Cor. 5.2; attempt
  3's Lemma 7.3/Rmk 7.3′/Cor. 7.4; attempt 4's Prop. 5.1/5.3/5.6, Thm 6.1, Cor. 6.2; attempt 5's
  Def. 7.1/(FM)/Thm A/D/E; attempt 6's Thm N1/N2, Prop. 8.1, the chain-cost definition (3.1) —
  which explicitly lists "realized variance `Σ(ω_{t+1}−ω_t)²`" as a chain cost, matching attempt 7's
  §9(d)) all checked out against the primary text.
- **One misattribution found and fixed**: §2's Definition 2.2 cited "attempt 4's Lemma 8.1(i)" for
  `𝒮_K(µ)=𝒮_K⁺(µ)`. Attempt 4 has no numbered Lemma 8.1; the fact is attempt 3's Lemma 8.1(i),
  reused for general cone `K` inside attempt 4's proof of Corollary 6.2(iii). Fixed in place with an
  explicit note (the underlying claim was never in doubt — I re-derived it directly:
  `X_s − E^P[X_1|F_s] ∈ K ⊆ R^d_+` forces `X_s ≥ 0`).

## Mathematics re-derived by hand

- **Prop. 3.4(i)** (double-or-nothing ladder): recomputed `E[‖X‖] = Σ_n 2^n·P(N=n) = Σ_n ½ = ∞`
  directly from `P(N=n)=2^{-n-1}`; confirmed the process is genuinely a `{0}`-cone (super)martingale
  on `[0,1)` and drops to `0` at `1`, matching `µ_0=δ_1,µ_1=δ_0`.
- **Prop. 3.4(ii)** (single-jump family): recomputed `E^{P^K}[(∫X dt)^q] ≥ K^{q-1}/2^q → ∞`.
- **Rmk 3.5** (Doob `L^q` gap): reconfirmed conditional Jensen only gives
  `E[X_t^q|F_s]≥(E[X_t|F_s])^q`, which combined with the supermartingale inequality `E[X_t|F_s]≤X_s`
  yields no ordering of `E[X_t^q|F_s]` vs. `X_s^q` — correctly explains why `X^q` is not a
  submartingale for nonnegative supermartingales, unlike martingales.
- **Prop. 3.6(b)** (escaping mass at an unquoted time): reconstructed the single-jump witness
  (`X_u=R` w.p. `1/R`) giving `E[X_u 1_{‖X‖≥R}] = 1` exactly, and the matching upper bound
  `E[X_u 1_A] ≤ E[X_u] ≤ X_0 = 1` — sharp both ways.
- **Lemma 2.4(ii)**: reverified `Σ(a_i−θ)^+ ≥ (Σa_i−A)^+` (super-additivity of the positive part) and
  the resulting `(Φ−M)^+ ≤ Ψ_M` pointwise bound.
- **Lemma 4.4** (two-scale split): reverified both cases (`‖ω‖≤R` and `‖ω‖>R`) of the pointwise
  inequality directly.
- **Theorem 7.1** (rate): rederived the Markov-type bound
  `2a|x|^p ≤ (2a)^{q/p}|x|^qθ^{1-q/p}` on `{2a|x|^p>θ}`, the resulting `η_{2Φ}(M) ≲ M^{1-q/p}`, and
  the calculus-of-variations optimum `M*≍R^{p/q}`, value `≍R^{p/q-1}` — matches the stated theorem.
- **Prop. 8.2** (QV not statically dominated): recomputed the alternating-jump family's quadratic
  variation `[ω^n]_1 = ε²+(n-1)(2ε)² → ∞` while every `λ∈Λ` (BDN's own larger class) is uniformly
  bounded on the family's common compact value range `[1-ε,1+ε]` — correct and, per the note's own
  self-verification history (commit `7aaf56a`), a real repair of an earlier smooth-path draft that
  would have had zero QV.
- **Minor fix**: Lemma 4.5(i)'s stated bound `B_R := c_0+Σφ_i((R+1)·1)` (evaluating each `φ_i` at the
  box's corner) silently assumes componentwise-nondecreasing `φ_i`; true for every gauge the round
  actually uses (`x`, `4x²`, `a|x|^p`) but not guaranteed by Definition 2.1's bare continuity
  hypothesis. Fixed to `B_R := c_0+Σ sup_{[0,R+1]^d}φ_i`, which is what compactness+continuity
  actually deliver and is all the rest of the proof (which never uses `B_R`'s numeric value) needs.

## Numerics — independently rerun and independently reimplemented

Fresh isolated-directory run of `p19_growth_lp.py` (scipy 1.17.1/numpy 2.5.2/HiGHS,
`python p19_growth_lp.py`, wall time 23.12s vs. committed 23.92s): every printed number in W1–W5
matches the committed `results/p19_growth_results.json` / `p19_growth_run_log.txt` exactly,
including the duality gaps `0.0` and `-5.551e-16` (note rounds to `-5.6e-16`). Beyond rerunning the
existing code, I wrote a **from-scratch independent LP** (`indep_check_W1.py`, no shared code,
manual path/constraint construction) for the W1 grid-max-4 instance and got
`P[(mean x)^2] = 0.77777...` — exact match to the note's `0.7778`, cross-validating the primal LP
engine itself rather than just its reproducibility. Grepped note + code +
results/log for TODO/PLACEHOLDER/FIXME/NotImplemented: none found.

## Scope discipline and honesty (tasks 5, 7)

§0's explicit out-of-scope list and §12's forward-looking "what step 2 needs" discussion are the
only places real-market-data/engine-scaling/P19.5-a/P19.6-a-c/K-shaving are mentioned, and only as
pointers — grepped for "P19.5", "P19.6", "K-shav": zero hits in the note body. Partial-progress
honesty is good: Corollary 3.7/§11/§9(g) explicitly flag "linear growth at an unquoted date" (P19.7-a)
and "sup-norm growth at a full continuum" (P19.7-b) as OPEN rather than folding them into the
headline, and §9(e)'s knock-out example explicitly flags that Assumption 3.12 is *not* verified
there — an honest admission the brief specifically asked me to check for.

## Summary against the checklist

1. Truncation error rate genuinely controlled and summable: **yes** (Theorem 7.1, rederived by hand
   and confirmed numerically to 3 digits over 5 decades, W4).
2. Integrability condition correctly balanced: **yes** — the gauge condition is exactly BDN's own
   one-period hypothesis (independently confirmed against their §2.1), imposes no moment hypothesis
   at all on single-maturity/chain-linear costs (§9a–c), and a finite second moment only for
   quadratic-growth costs (§9d) — a checkable market condition, not an artificial restriction.
3. BDN reconciliation: **correct** — Prop. 8.2 is a real theorem (one direction, rigorously proved
   and independently re-derived here); the "genuinely complementary" characterization is honestly
   scoped to that one rigorous direction plus a documented (not over-claimed) observation about
   BDN's heavier machinery.
4. Worked examples genuinely satisfy the hypotheses: **yes**, checked each of §9(a)–(e) by hand
   against Definition 2.1/2.2.
5. Honest about partial progress: **yes**, see above.
6. Citations: **all independently verified**, one misattribution found and fixed.
7. Scope discipline: **confirmed**.

## Commit / push

Applied two direct fixes to `attempt7_statically_dominated_growth_costs.md` (the Lemma 8.1(i)
misattribution; the Lemma 4.5(i) `B_R` formula). Committed this report plus those fixes on
`attempts/problem19-statically-dominated-growth`. Pushed to origin.

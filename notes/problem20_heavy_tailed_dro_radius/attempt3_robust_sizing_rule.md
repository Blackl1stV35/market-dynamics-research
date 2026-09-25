# Problem 20, attempt 3 — turning Theorem D's certified W_1 radius into an actual,
# provable position-sizing rule

*Continuation of `attempts/problem20-heavy-tailed-dro-radius` (attempts 1-2 + the applied
bridge). Attempts 1-2 are NOT re-derived or re-litigated here, per the task brief — Theorem D
(a genuinely data-driven, sample-split, finite-sample-certified `W_1` radius `r_K(beta)`,
valid for laws exactly Pareto beyond an estimated threshold, silently failing once the true
tail index drops below ~1.0-1.1 **[REFEREE-2 2026-09-25: "silently failing" means undercoverage CONDITIONAL on issuing a finite
radius, as in attempt 2 section 4.4]**) and the applied bridge's finding (real FX/gold/crypto sit
safely at nu~2.5-4.5 in calm markets; crypto-crisis approaches but in every re-checked
instance did not confirm crossing the danger boundary) are taken as settled inputs. This
round's job: turn `r_K(beta)` into an explicit bet-size fraction with a genuine, precisely
-stated worst-case guarantee.*

**Status: both approaches the task asked for turned out to give real, provable results —
but only after this attempt caught and fixed a genuine error in its own first derivation of
approach 1, exactly the kind of "looks obviously fine, has a real gap" mistake the task
brief warned to expect. CVaR-DRO sizing (approach 2) is clean, closed-form, and — on real
XAUUSD/BTC data — produces sane, non-degenerate position sizes (roughly ~~8%-85%~~ 8%-63% [CORRECTED 2026-09-25, filler removed] of capital
depending on risk budget/asset/period at hourly-or-coarser granularity). DRO-Kelly (approach
1), once corrected, is also a genuine, LP-verified result, but its own honest, certified
verdict on every one of 6 real datasets tested is "bet approximately nothing" — a real
finding, not a bug, ~~that independently cross-validates this project's extensive prior
"no demonstrated directional edge" conclusions via a completely different mathematical
route,~~ [CORRECTED 2026-09-25 -- RETRACTED: the certified zero is forced by the size of the radius and does not cross-validate anything; see 5.4] but makes it far less useful than CVaR-sizing as a practical sizing TOOL.**

Code: `research/problem20_heavy_tailed_dro_radius/p20_attempt3_robust_sizing_rule.py`. Every
number below is read from `results/p20_attempt3_robust_sizing_rule.json`; none is
hand-transcribed. Total run time: ~2 minutes (self-checks + all 4 experiments).

---

> **Independent referee round (2026-09-25) — findings that touch this note.** Verification status, stated exactly: self-verified,
> then adversarially verified once by a same-thread verifier, then **independently refereed twice** (2026-09-25; round 1 verdict
> MATERIAL_ISSUES on the thread as a whole, round 2 verdict MINOR_ISSUES; the round-1 referee re-derived Theorems A to D by hand and found the theorem layer sound). The
> full finding list, the author's independent recomputations, the corrections log and the list of what nobody has checked are in the
> section "Independent referee round (2026-09-25)" of `attempt4_dependent_data_extension.md`. For THIS note:
>
> | finding | treatment here |
> |---|---|
> | 3 (material): XAUUSD numbers include 32% weekend filler | Confirmed. The four XAUUSD rows of table 5.4 are re-run without filler (table added under the original); "8%-85%" is now 8%-63%; window-used clarified. BTCUSDT unaffected. |
> | 4 (material): DRO-Kelly "bet about zero" cannot cross-validate "no edge" | Confirmed. The cross-validation claim is **retracted** everywhere below (abstract, section 0, 5.4, 7); the section 5.2 claim that DRO-Kelly "recovers the true answer" is also **retracted** (it contradicts section 3.5). |
> | 6 (minor): the "naive" Kelly duality is loose, not wrong | Confirmed. Section 0 row 1, section 3.1 and the code docstring downgraded from "WRONG" to "valid but loose lower bound". |
> | 7 (minor): CVaR guarantee is long-only in log-return loss; the 1-minute row uses 8000 bars | Confirmed. Direction stated after 2.1; window-used column added in 5.4. |
> | author's own, not the referee's | Sun & Boyd (2018) is **not** a source for the log-return ball: Li (2023) cites it as an earlier simple-return precedent. Corrected in section 0 row 1 and in the code docstring. |
>
> **Not independently checked for this note:** the 8-atom LP brute-force checks (re-verified by hand only on the 3-atom example);
> the theorem statements (as opposed to bylines) of Esfahani & Kuhn, Gao & Kleywegt and Blanchet & Murthy; Li (2023) beyond its
> motivation passage; the BTCUSDT COVID row of table 5.4 (the BTC full-history row was reproduced). Wording below that says
> "independently verified" means the same-thread verifier, not the referee.
>
> **[REFEREE-2 2026-09-25] Round 2.** A second independent referee (verdict MINOR_ISSUES; no material finding) re-derived the DRO-Kelly
> translate-by-`r` argument, the long-only CVaR statement and the 1-Lipschitz property of `phi_f`, and reproduced attempt 4's XAUUSD sizing
> variants. Findings that touch this note: **R2-1** (the exact-`1-beta` inheritance statements were stale after the Theorem D restatement;
> now labelled in section 0 rows 3 and 4, and in sections 2.3, 3.4, 5.3, 6 and 7 and the code docstring), **R2-2** (the `phi_kelly`
> docstring still carried the retracted Sun & Boyd / Li attribution and "WRONG"; now marked) and **R2-3** (the DRO-Kelly Sharpe figures;
> corrected in attempt 4, A.4). **Not re-run by round 2:** the CVaR `f*` values of table 5.4 for the 1-minute, hourly, daily and COVID rows
> and the 8% to 63% range; the 4-atom Kelly numbers (0.1846 versus 0.2958); the 8-atom LP checks. **The round-2 edits have not been
> re-refereed.** Full list: attempt 4, A.9.

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does a literature closed form for Wasserstein-DRO Kelly exist, and does it directly apply to Theorem D's specific radius? | **Partially, and the direct/naive port is WRONG — caught by this attempt itself, not by the literature.** The existing Wasserstein-Kelly literature (Li 2023 "Wasserstein-Kelly Portfolios"; CORRECTED 2026-09-25: Sun & Boyd 2018 was listed here too, but Li cites Sun & Boyd as an EARLIER work that used a simple-return ball (Li's characterisation; Sun & Boyd's own text has no statement on log versus simple returns), and the "not globally Lipschitz" argument is this note's own: neither paper's text contains the word Lipschitz) correctly identifies that the ambiguity ball must live in LOG-RETURN space, not simple-return space (matching exactly what Theorem D already certifies). But the standard "worst-case expectation of an L-Lipschitz objective = empirical expectation minus radius times L" duality result, applied naively to the (genuinely L=1-Lipschitz) Kelly log-growth objective, gives a WRONG closed form [CORRECTED 2026-09-25: read "WRONG" as "not tight": E_P_hat[phi]-delta is a VALID but loose lower bound on the worst case, because phi is 1-Lipschitz; what is false is that it equals the infimum] for any finite/bounded-range empirical sample — found here via a direct hand-computed counterexample (§3.1) and confirmed against an independent brute-force optimal-transport LP (§3.1/self-check 2) BEFORE being reported. The corrected derivation needs one more step (a 1-D root-find) than the naive formula, but is genuinely closed-form-adjacent and elegant once fixed: censor/winsorize the right tail of the empirical sample at a single threshold `T*(delta)` (found by solving a mean-excess equation of exactly the same shape as Theorem C/D's own tail-integral term), then run plain empirical Kelly optimization on the censored sample. |
| Does CVaR-constrained sizing compose more cleanly, as the task predicted? | **Yes, confirmed and explained, not just observed.** The worst-case-CVaR-under-Wasserstein-ambiguity closed form (a known result, e.g. as used in Esfahani & Kuhn 2018-style Wasserstein-DRO risk formulations) applies to this project's specific radius WITHOUT the subtlety that broke the naive Kelly derivation, and this attempt found and proved the exact structural reason why: the Rockafellar-Uryasev CVaR objective is Lipschitz with constant `f/alpha` and is UNBOUNDED in the adversarial direction, while the Kelly log-growth objective is bounded below (a spot price can't go negative, so simple return can't be worse than -100%) — boundedness is exactly the property that breaks the naive "lambda=Lip is always dual-optimal" argument (§3.3 gives the precise mechanism). |
| Does either composition genuinely inherit Theorem D's exact `1-beta` coverage, or does it need an extra union-bound term? | **Inherits exactly, no extra term needed — proven, not assumed.** **[REFEREE-2 2026-09-25 -- level corrected, argument unchanged. The sizing layer adds no term of its own (proven, as stated), but the event it sits on no longer has probability exactly `1-beta`: under Theorem D as restated in attempt 2 (common-alpha class, extra term for the onset threshold) `P(E) >= 1 - beta - P(T < T_0)`. Every "probability >= 1-beta" in this note is to be read that way. The extra term is 0 for the exact two-sided Pareto laws of this note's own experiments, so no number changes; this NARROWS the stated class.]** Both sizing rules are DETERMINISTIC, closed-form functions of the SAME split-2 empirical measure `P_hat_K2` that Theorem D's radius already certifies a ball around. On the single event `{W_1(P_hat_K2,P) <= r_K(beta)}` (probability >= `1-beta` by Theorem D alone), the sizing rule's claimed worst-case bound is a DETERMINISTIC mathematical consequence (the true `P` is one particular element of the already-certified ball). No second random object is being combined, so no union bound is needed — this is the precise answer to the "does it hold pointwise or only in expectation, does it need a union bound" question the task posed. |
| Does the sizing rule need Theorem D's own exact-Pareto-beyond-threshold restriction, and inherit its ~1.0-1.1 danger zone? | **Yes to both, by direct inheritance, not a new assumption.** **[REFEREE-2 2026-09-25: the inherited restriction is the restated one (common alpha on both sides), and "silently fail" here and below means undercoverage conditional on a finite radius; counting vacuous radii as covered, attempt 2's false-certificate rate is 0.47% / 1.83% / 1.83% at nu = 1.05 / 1.02 / 1.01.]** Both rules are built entirely on top of `r_K(beta)`; if the true law is outside Theorem D's own hypothesis class (or has a tail index in its established danger zone), `r_K(beta)` itself may silently fail to certify, and everything downstream inherits exactly that failure — no new or different failure mode is introduced by the sizing layer. The boundary sweep (§5.3) is consistent with this (high vacuity by nu~1.0-1.1, matching attempt 2's own boundary), though this round's own sample sizes at the extreme boundary are too small to independently resolve the exact failure rate there — attempt 2's own much larger, dedicated sweep (n=3000) is the authoritative source for that specific number, not re-litigated here. |
| Does the sizing rule produce sensible (not near-0-or-1) sizes on real data? | **Yes for CVaR-DRO sizing, no for DRO-Kelly — an honest, informative difference, not a wash.** On real XAUUSD/BTC hourly-or-daily log returns (§5.4), CVaR-DRO sizing gives a genuine spread of position sizes (roughly ~~8%-85%~~ 8%-63% [CORRECTED 2026-09-25, filler removed] of capital across risk budgets 1%-5% and across assets/periods) — sane, differentiated, usable numbers. DRO-Kelly's own certified-optimal fraction pins at (numerically indistinguishable from) zero on all 6 real series tested, and its OWN certified worst-case growth at that optimum is slightly negative in every case — i.e., DRO-Kelly's honest verdict is "no fraction is certifiably profitable in the worst case, at this radius, for any of these real series" — a real, meaningful finding ~~(see §5.4's discussion of why this is not a bug and how it cross-validates this project's own much larger prior body of "no demonstrated edge" evidence)~~ [CORRECTED 2026-09-25 -- RETRACTED: the certified zero is forced by the radius, see 5.4], but not a differentiated sizing TOOL. |
| Is this round's result strong enough to warrant a paper-trading build next? | **The SIZING component clears this round's own bar (provably-composed, sane-on-real-data) — but that is a narrower question than "ready to trade," and this project's own extensive prior findings matter here.** A sizing rule answers "how much to risk given a decision to bet," not "whether there is a real edge to bet on" — and this project's own repeated, hard-won conclusion across many independent investigations (FX universe sweep, actor-veto, HFM cost-basis sweeps, etc. — see MEMORY) is that no demonstrated directional edge currently exists in the tested XAUUSD/FX/crypto instruments. DRO-Kelly's own real-data verdict here (bet ~0, certified growth <=0 everywhere tested) ~~is an independent restatement of exactly that conclusion via a totally different mathematical route.~~ [CORRECTED 2026-09-25 -- RETRACTED: DRO-Kelly's verdict is forced by the radius (5.4), so it restates nothing.] So: the sizing MACHINERY is a genuine, usable addition, but combining it into an actual paper-trading build would still need a real, separately-demonstrated edge to size — which, per this project's own most recent standing findings, is not currently in hand. This is flagged explicitly, per the task's own instruction, as a decision point for the orchestrating session, not started here. |

---

## 1. Setup and notation

Let `X` denote the per-period LOG return of the asset (the exact object Theorem D's
calibration data and radius `r_K(beta)` already are — the applied bridge's own data is
period-over-period log returns, `log(close_t/close_{t-1})`). Let `P_hat_K2` be the
split-2 empirical measure Theorem D certifies a `W_1`-ball of radius `r := r_K(beta)`
around: `P^K(W_1(P_hat_K2, P) <= r) >= 1-beta`. A position of fraction `f` of capital
(long, `f>0`) has wealth relative `1 + f*(exp(X)-1)` after one period.

Both sizing rules below are DETERMINISTIC functions of `(P_hat_K2, r)` alone — no new
randomness, no re-use of split-1 data, no peeking at the true `P`.

---

## 2. Approach 2 — CVaR-constrained sizing (built and verified first, since it is the
cleaner of the two and its correctness proof also explains exactly why approach 1 needed
an extra step)

### 2.1 The closed form

Rockafellar-Uryasev representation: for a loss random variable `L`,
`CVaR_alpha(L) = min_t { t + E[(L-t)_+]/alpha }`. For a LONG position of fraction `f`,
loss `L(f) := -f*X`. Define `psi_{f,t}(x) := t + (-f*x-t)_+/alpha`; this is piecewise
linear in `x` with slopes `{0, f/alpha}`, hence globally Lipschitz with constant EXACTLY
`f/alpha`.

**Lemma (worst-case CVaR under a `W_1` ball — a known result, e.g. the same style of
argument used in Wasserstein-DRO risk-measure formulations following Mohajerin Esfahani &
Kuhn 2018's general machinery; re-derived and re-checked here for THIS project's specific
radius object, not just cited).** For any `t`, `f>=0`, `delta>=0`:
```
sup_{Q: W_1(Q,P_hat)<=delta} E_Q[psi_{f,t}(X)] = E_P_hat[psi_{f,t}(X)] + delta*f/alpha    (exactly)
```
*Proof.* Standard Kantorovich/Blanchet-Murthy-Gao-Kleywegt duality for a Lipschitz
objective: for `lambda >= Lip(psi) = f/alpha`, `sup_y{psi(y)-lambda|x-y|} = psi(x)`
exactly (since `psi(y) <= psi(x) + Lip(psi)|y-x| <= psi(x)+lambda|y-x|` with equality at
`y=x`). For `lambda < f/alpha`: as `y -> -infinity`, `psi(y)-lambda|x-y| ~
(-f/alpha)y - lambda(x-y) = (lambda-f/alpha)y - lambda x -> +infinity` (since the `y`
coefficient `lambda-f/alpha` is negative and `y->-infinity`) — i.e. the dual candidate is
`+infinity` for every `lambda<f/alpha`, REGARDLESS of `x`. So the outer `inf_{lambda>=0}`
in the dual is forced to `lambda=f/alpha` exactly (not just as a convenient choice — every
smaller `lambda` gives an infeasible/useless `+infinity` dual value), giving the claimed
exact identity with no interior-optimum subtlety. **This last point (checking whether a
smaller `lambda` could give a SMALLER, hence better, dual value) is exactly the check that
DID fail for the Kelly objective below (§3) — done carefully and explicitly here rather
than skipped, precisely because that is where this thread's own house rule says a mistake
is most likely to hide.** ∎

Minimizing over `t` (minimax exchange valid by the standard convex-concave argument, since
the objective is convex in `t` for fixed `Q` and linear in `Q` for fixed `t`):
```
sup_{Q:W_1(Q,P_hat)<=delta} CVaR_alpha(-f*X; Q) = CVaR_alpha(-f*X; P_hat) + delta*f/alpha
                                                 = f*[CVaR_alpha(-X;P_hat) + delta/alpha]   (CVaR positive-homogeneity)
                                                 =: f * kappa
```

> **CLARIFIED 2026-09-25 (referee finding 7; hand-checked).** (i) The composed guarantee in 2.3 needs only the inequality
> `CVaR_P <= E_P psi_t <= E_P_hat psi_t + delta f/alpha` for the minimiser `t` at `P_hat`; the minimax exchange invoked above is
> not needed for the guarantee (the equality itself is nonetheless true: shifting the worst alpha-fraction of the sample left by
> `delta/alpha` attains it). (ii) **Direction and class.** The loss is modelled as `-f X` in LOG-return space for a LONG position. For
> a long, the true loss `f(1 - e^X)` is at most `-f X` (since `e^x >= 1 + x`), so the bound is conservative. For a SHORT the true
> loss `f(e^X - 1)` is at least `f X` and unbounded above for Pareto log-returns, so the guarantee does **not** cover shorts (this
> project's engine history is short-heavy). Section 1 defines wealth `1 + f(e^X - 1)` but bounds `-f X`; the above is the direction
> of that gap.

### 2.2 The sizing rule

```
kappa := CVaR_alpha(-X; P_hat_K2) + r_K(beta)/alpha        (a single precomputable number)
f*(c) := min(f_max, c / kappa)                              (c = stated risk budget, e.g. "lose no more than 2% of capital in the worst 5% tail")
```

### 2.3 The composed guarantee (proven, not assumed)

> **[REFEREE-2 2026-09-25] Level of `P(E)`.** Wherever this note writes `P^K(E) >= 1-beta (Theorem D)` (here, section 1, section 3.4) or
> "probability >= 1-beta" (sections 6 and 7), read `>= 1 - beta - P(T < T_0)`: attempt 2 restated Theorem D on 2026-09-25 (referee
> finding 5). The deterministic composition below is unchanged and still adds no union-bound term of its own. `P(T < T_0)` is 0 for the
> exact two-sided Pareto laws used in this note's experiments. This narrows the stated class; no number changes.

**Theorem (finite-sample sizing guarantee).** Let `E := {W_1(P_hat_K2,P) <= r_K(beta)}`,
`P^K(E) >= 1-beta` (Theorem D). Then, on `E` (hence with probability `>=1-beta` over the
draw of the calibration sample):
```
CVaR_alpha(-f*(c)*X; P) <= c
```
*Proof.* On `E`, `P` is itself one element of the ball `{Q: W_1(Q,P_hat_K2)<=r_K(beta)}`,
so trivially `CVaR_alpha(-f*(c)*X;P) <= sup_{Q in ball} CVaR_alpha(-f*(c)*X;Q) =
f*(c)*kappa <= c` (the last inequality by construction of `f*(c)`). No union bound: this
is a deterministic consequence of the single event `E`, using no second independently
-certified object. ∎

This directly and precisely answers the task's own named concern: the guarantee is a
POINTWISE-IN-THE-REALIZED-SAMPLE, high-probability-OVER-THE-SAMPLE-DRAW statement
(exactly Theorem D's own guarantee type, not an "in expectation" statement), and needs no
extra union-bound term because nothing beyond the single already-certified radius is being
combined.

---

## 3. Approach 1 — DRO-Kelly: the wrong first attempt, the catch, and the fix

### 3.1 The wrong first attempt (reported, not deleted, per this thread's own standing
practice — attempt 1 Sec 5.4, attempt 2 Sec 4.4)

`phi_f(X) := log(1+f*(exp(X)-1))` (Kelly log-growth, LONG-only, `f in (0,1)`, built on
log-returns directly — deliberately, matching the existing Wasserstein-Kelly literature's
own explicit reasoning: simple returns `R=exp(X)-1` are NOT globally Lipschitz in `X`
(`dR/dX=exp(X)` unbounded), so a `W_1` ball built on simple returns would blow up when
transferred from the log-return space Theorem D actually certifies; building the ball
directly on `X` avoids this).

`phi_f` is globally 1-Lipschitz (its derivative `f*exp(X)/(1+f*(exp(X)-1))` ranges over
`(0,1)`, approached but never attained at `X -> +-infinity`, for EVERY `f in (0,1)`). The
naive, textbook-looking move: apply the SAME duality result used for CVaR above,
```
inf_{Q:W_1(Q,P_hat)<=delta} E_Q[phi_f] "=?" E_P_hat[phi_f] - delta*Lip(phi_f) = E_P_hat[phi_f] - delta
```
**[CLARIFIED 2026-09-25: read "WRONG" throughout this section as "not tight": the naive expression is a VALID but loose lower bound, it does not EQUAL the infimum.] This is WRONG for a finite/bounded-range empirical sample — caught here, before being
reported, by two independent checks:**

1. ~~**A direct hand-computed counterexample.** Take `P_hat` uniform on `{0,1,2}`,    `delta=0.5`, `f=0.5`. The naive formula gives `E_P_hat[phi_f]-delta = 0.68477-0.5 =    0.18463`. But an alternative reallocation using the IDENTICAL `W_1<=0.5` transport    budget — capping the sample's two largest points at `T*=0.75` (found by solving    `mean_excess(X,T*)=0.5`, giving `{0,0.75,0.75}`) — achieves `E[phi_f]=0.29573`, which    is SMALLER than the naive formula's claimed infimum `0.18463` is supposed to be the    INFIMUM (smallest achievable value) — a direct contradiction, since `0.18463` is    claimed to be the smallest reachable value yet a valid, budget-respecting reallocation    reaches something even smaller-looking-larger... concretely: the naive formula predicts    the infimum is `0.185`, but an explicit, valid competitor distribution within the SAME    ball achieves `0.296`, and — checked directly below — the TRUE infimum is `0.296`, i.e.    the naive formula UNDER-shoots the true worst case by claiming a value the adversary    cannot actually achieve within the stated budget.~~
   **Rewritten 2026-09-25 (the original wording of this item was garbled, struck through above).** Take `P_hat` uniform on `{0,1,2}`,
   `delta=0.5`, `f=0.5`. The naive formula gives `E_P_hat[phi_f]-delta = 0.68477-0.5 = 0.18463`. Censoring the sample's two largest
   points at `T*=0.75` (found by solving `mean_excess(X,T*)=0.5`, giving `{0,0.75,0.75}`) is a feasible move within the same
   `W_1<=0.5` budget and achieves `E[phi_f]=0.29573`; the true infimum is `0.296` (LP). So the naive value is a **valid but loose lower
   bound**, `0.111` below the infimum: it claims a worst case the adversary cannot reach within the stated budget. It is not an
   incorrect certificate: `phi_f` is 1-Lipschitz, hence `E_Q[phi] >= E_P_hat[phi]-delta` for every `Q` in the ball (checked against
   200,000 random feasible perturbations, all `>= 0.2975`). What is wrong is the claim that it equals the infimum.
2. **An independent brute-force finite-grid optimal-transport LP**
   (`brute_force_transport_extremum`, `scipy.optimize.linprog`, `self_check()` §2 in the
   code): confirms the TRUE infimum on this exact example is `0.296026`, matching the
   corrected formula (`0.295816`, diff `2.1e-4`) and confirming the naive formula
   (`0.184632`) is loose by `0.111` (CLARIFIED 2026-09-25: too low, i.e. a valid but non-tight lower bound, not an invalid one) — large, not a rounding issue.

**Why it's not tight (the actual mechanism, not just "it failed a test"; heading changed from "Why it's wrong" on 2026-09-25).** The general
duality argument used for CVaR required checking that `lambda < Lip(phi)` makes the dual
candidate `+infinity` (forcing `lambda=Lip` to be optimal). For Kelly's `phi_f`, this
check FAILS: `phi_f` is bounded BELOW by `log(1-f)` (a spot price can't go negative, so a
simple return can't be worse than -100%, capping the worst possible log-growth) — and for
`lambda < 1 = Lip(phi_f)`, `sup_y{phi_f(y)-lambda|x-y|}` does NOT diverge (it stays finite,
approaching `log(1-f)` as `lambda->0`), because `phi_f`'s own boundedness caps how much
value can be gained by moving `y` arbitrarily far. This means smaller `lambda` values are
genuinely IN COMPETITION with `lambda=Lip(phi_f)=1` for the dual infimum, and — worked out
precisely in §3.2 — the TRUE optimal `lambda*` for a bounded-range empirical sample is
generally `< 1`, not `=1`.

### 3.2 The corrected derivation

For convex, increasing `phi_f` (checked directly: `phi_f'' > 0` everywhere), the
inf-convolution `phi_lambda(x) := inf_y{phi_f(y)+lambda|x-y|}` has an exact closed
characterization: `phi_lambda(x) = phi_f(x)` for `x <= X_lambda`, and
`= phi_f(X_lambda) + lambda*(x-X_lambda)` for `x > X_lambda`, where `X_lambda` solves
`phi_f'(X_lambda) = lambda`. The dual value is
`sup_{lambda in [0,1]} {-lambda*delta + E_P_hat[phi_lambda(X)]}`, and differentiating
(envelope theorem — the `dX_lambda/dlambda` terms cancel exactly, verified by direct
computation) gives the first-order condition
```
d/dlambda [...] = -delta + E_P_hat[(X - X_lambda)_+] = 0   =>   E_P_hat[(X-T*)_+] = delta
```
— i.e. `T* := X_{lambda*}` solves EXACTLY the same mean-excess equation Theorem C/D's own
tail-integral term uses (not a coincidence: both arise from "how much probability mass, at
what distance, does the `W_1` budget buy"). Crucially, `T*` depends only on the DATA and
`delta` — NOT on `f` — while `lambda* = phi_f'(T*)` does depend on `f` (evaluating the
known closed-form derivative at the fixed `T*`). Substituting back and using the defining
equation of `T*` to cancel the remaining terms exactly (algebra in the code's own
docstring) gives a strikingly simple final form:
```
V(f) := inf_{Q:W_1(Q,P_hat)<=delta} E_Q[phi_f(X)]  =  E_P_hat[ phi_f( min(X, T*) ) ]
```
**In words: the worst-case adversary CENSORS/WINSORIZES the empirical sample's right tail
at a single threshold `T*(delta)` — an `f`-INDEPENDENT number, found once from the data and
`delta` alone — and the certified worst-case log-growth is just PLAIN empirical Kelly
evaluated on the censored sample.** `solve_T_star` finds `T*` by exact bisection on the
piecewise-linear `mean_excess` function (verified to invert `mean_excess` to `<1e-6` on 20
random cases, self-check 4).

**Verified against the same brute-force LP, on two independent examples (self-checks 2-3,
6 total `(f,delta)` configurations): every corrected value matches the LP to `<6e-4`
absolute (relative error `<1%` in all cases), while the naive formula is confirmed visibly
wrong (`0.111` off on the first example) — a real, discriminating check, not a formality.**

### 3.3 Why CVaR composed cleanly and Kelly didn't (the structural reason, derived not
just observed)

Repeating the "does `lambda<Lip` diverge" check for CVaR's `psi_{f,t}`: yes, it diverges
to `+infinity` for every `lambda<f/alpha`, because `psi` is UNBOUNDED in the adversarial
direction (a loss/CVaR object has no floor). Kelly's `phi_f`, by contrast, IS bounded in
the adversarial direction (the `log(1-f)` floor, a direct consequence of limited
liability). **Boundedness of the objective in the direction the adversary wants to push is
exactly the property that determines whether the naive "lambda=Lip is dual-optimal"
argument is exactly right (CVaR) or requires the extra `T*` root-find correction (Kelly)**
— a clean, self-derived explanation for why the task's own prediction ("CVaR may compose
more cleanly") turned out to be correct, and precisely why.

### 3.4 The composed guarantee for DRO-Kelly

**Theorem.** On `E := {W_1(P_hat_K2,P)<=r_K(beta)}` (probability `>=1-beta`, Theorem D **[REFEREE-2 2026-09-25: `>= 1 - beta - P(T < T_0)`, see 2.3]**),
for `f*_DRO := argmax_{f in (0,1)} V(f)`: `E_P[phi_{f*_DRO}(X)] >= V(f*_DRO) =
max_f V(f)`. Same proof structure as §2.3 (deterministic consequence of the single
certified event); `f*_DRO` is the fraction maximizing the CERTIFIED worst-case growth
rate.

### 3.5 An honest, self-discovered tension between Theorem D's own hypothesis class and
Kelly's implicit assumption

Testing DRO-Kelly's coverage on Theorem D's OWN required hypothesis class (a synthetic
law EXACTLY Pareto beyond a threshold, unbounded support) surfaced a real, worth-flagging
subtlety: exponentiating a genuinely-unbounded Pareto-tailed log return `X` gives
`E[exp(X)] = +infinity` for ANY finite tail index (the exponential always eventually
dominates any polynomial tail decay, however heavy) — i.e., the SIMPLE return implied by
an exactly-and-forever Pareto log-return tail has infinite mean. This is a genuine
mathematical fact about the idealized model, not a bug in this attempt's code (confirmed:
`true_kelly_growth_two_sided_pareto`'s Monte Carlo estimate of `E_P[phi_f(X)]` is
consistently POSITIVE and increasing in `f`, e.g. `0.023` at `f=0.001` up to `0.353` at
`f=0.5`, for a law with `E[X]=0` exactly — which would otherwise look like a Jensen's
-inequality violation, but isn't one: Jensen bounds `E[log(1+fX)]` in terms of `E[X]`, not
`E[log(1+f(exp(X)-1))]` in terms of `E[exp(X)-1]`, and the latter mean is `+infinity`
here). Real financial log returns are never exactly-Pareto-tailed all the way to infinity
(a spot price has other, physical bounds), so this pathology does not arise on real data
(confirmed: the real-data experiment, §5.4, shows no such runaway positive growth). **This
means the SYNTHETIC coverage test's own absolute growth numbers (§5.2) should be read
purely as a check of the coverage MATH (a valid, self-consistent comparison of two numbers
computed under the identical model), not as realistic Kelly growth rates — the real-data
numbers in §5.4 are the trustworthy ones for assessing practical usefulness.** This is
reported explicitly rather than smoothed over, per this thread's standing discipline.

---

## 4. Self-checks (run before any Monte Carlo loop or real-data application — this is the
process that actually caught §3.1's bug)

| check | result |
|---|---|
| CVaR closed form vs. brute-force transport LP (3 `(f,alpha,delta)` configs) | matches to `<0.16%` relative error on all 3 (after fixing an under-sized LP search grid that itself first produced a spurious `4.8%` "mismatch" — the grid needed to reach `delta/min(weight)`, not just `3*delta`, past a source atom; documented in the code rather than silently widened) |
| DRO-Kelly corrected formula vs. naive formula vs. brute-force LP (3-atom example) | corrected matches LP to `2.1e-4` absolute; naive is off by `0.111` (confirmed visibly loose: CLARIFIED 2026-09-25, a valid lower bound that is not tight, still a discriminating check) |
| DRO-Kelly corrected formula, second 8-atom example, 3 `(f,delta)` configs | matches LP to `<6e-4` absolute in all 3 |
| `solve_T_star` inverts `mean_excess` | exact to `<1e-6` on 20 random cases |

---

## 5. Numerical validation

### 5.1 Synthetic end-to-end coverage — CVaR-DRO sizing rule (well-specified Pareto,
`K1=K2=1500, k=80, beta=0.10`, `n=1500` reps per config)

| alpha_true | cvar_level | risk_budget | coverage (target 0.90) | mean f* | vacuous |
|---:|---:|---:|---:|---:|---:|
| 2.5 | 0.05 | 0.05 | **1.000** | 0.00311 | 0/1500 |
| 2.5 | 0.01 | 0.10 | **1.000** | 0.00149 | 0/1500 |
| 1.5 | 0.05 | 0.05 | **1.000** | 0.00055 | 70/1500 |
| 1.5 | 0.01 | 0.10 | **1.000** | 0.00023 | 80/1500 |

(`f*` values here are on the synthetic law's own dimensionless `x_m=1` scale — a "typical"
tail draw of magnitude 1 already represents a 100%+ single-period move, so these are not
meant to look like realistic position sizes; §5.4's real-data numbers are the ones to read
for that.) Coverage meets or exceeds the 90% target in every configuration, with vacuous
(vacuously-safe, infinite-radius) replications tracked and excluded from the denominator,
matching attempt 2's own convention.

### 5.2 Synthetic end-to-end coverage — DRO-Kelly (same law, `K1=K2=1500, k=80, n=1000`)

| alpha_true | coverage (target 0.90) | mean f*(DRO) | mean f*(plain) | vacuous |
|---:|---:|---:|---:|---:|
| 2.5 | **1.000** | 0.0174 | 0.4990 | 0/1000 |
| 1.5 | **1.000** | 0.0001 | 0.5000 | 54/1000 |

Coverage holds (matches/exceeds target). Note `mean f*(plain) ~ 0.50` for BOTH `alpha_true`
values, for a law with EXACT population mean `E[X]=0` — this is the naive-Kelly
overfitting-to-sample-noise pathology, not a bug: since the true edge is exactly zero, the
sign of the finite-sample mean is genuinely 50/50 noise, and plain Kelly's constrained
optimum saturates at the upper bound (`~0.999`) when that noise happens to look favorable
and the lower bound (`~0.0001`) when it doesn't — averaging to `~0.50` — while ~~DRO-Kelly correctly and consistently recovers something close to the TRUE answer (bet ~nothing) in
both cases, regardless of which way the sample noise fell.~~ [RETRACTED 2026-09-25, see the note below] A concrete, synthetic preview of
exactly the same phenomenon found on real data in §5.4.

> **RETRACTED 2026-09-25 (referee finding 4 and the author's check).** The struck sentence above, that DRO-Kelly "correctly and
> consistently recovers something close to the TRUE answer (bet ~nothing)", is withdrawn on two grounds. (1) For this synthetic
> law the true Kelly answer is not "bet nothing": section 3.5 of this same note shows the true growth `E[phi_f(X)]` is positive and
> increasing in `f` (0.023 at `f = 0.001` up to 0.353 at `f = 0.5`) because `E[e^X] = infinity`. (2) The rule returns the search floor
> for most small genuine edges: with the same law plus a genuine drift `mu`, the median DRO-Kelly fraction is 0.0001 for `mu` up to
> 0.05, 0.16 at `mu = 0.2` and 0.50 at `mu = 0.5` (Theorem-D radius about 0.6; `results/p20_referee_round_dro_kelly_and_minor.json`).
> The coverage of the certified lower bound, which is what this experiment tests, stands.

### 5.3 Boundary sweep across the true tail index (Student-t, `K1=K2=1500,k=80,beta=0.10,
n=400` reps per `nu`, `cvar_level=0.05, risk_budget=0.05`)

| nu | frac vacuous | CVaR coverage (among finite) | mean f*(CVaR) | mean f*(DRO-Kelly) |
|---:|---:|---:|---:|---:|
| 4.0 | 0.000 | 1.000 | 0.00446 | ~0 |
| 2.5 | 0.000 | 1.000 | 0.00269 | ~0 |
| 1.5 | 0.040 | 1.000 | 0.00064 | ~0 |
| 1.3 | 0.417 | 1.000 | 0.00030 | ~0 |
| 1.2 | 0.680 | 1.000 | 0.00023 | ~0 |
| 1.1 | 0.917 | 1.000 | 0.00015 | ~0 |
| 1.05 | 0.945 | 1.000 | 0.00008 | ~0 |
| 1.02 | 0.960 | 1.000 | 0.00010 | ~0 |
| 1.01 | 0.973 | 1.000 | 0.00008 | ~0 |

Vacuity rises sharply approaching `nu~1.0-1.1`, matching Theorem D's own established
boundary (attempt 2 §4.4) — the sizing rule correctly inherits this, refusing to certify
(rather than silently under-certifying) in most replications once `nu` drops into the
danger zone, and the recommended size shrinks toward zero as `nu` decreases even among the
few non-vacuous replications. **Honest limitation of this specific sweep**: at `nu<=1.05`
only 11-27 of 400 replications are non-vacuous, far fewer than attempt 2's own dedicated
`n=3000`-per-point sweep needed to reliably resolve the exact residual coverage right at
that boundary (attempt 2 found genuine silent undercoverage around `nu~1.0-1.05` with that
larger sample **[REFEREE-2 2026-09-25: conditional on a finite radius; counting vacuous radii as covered the false-certificate rate is
0.47% / 1.83% / 1.83% at nu = 1.05 / 1.02 / 1.01, attempt 2 section 4.4]**) — this round's `cvar_coverage=1.000` at `nu=1.01` should NOT be read as "the
sizing rule is safe there," only as "too few finite-radius replications occurred in this
smaller sweep to detect the undercoverage attempt 2 already established exists in that
regime." Not re-litigated further here; attempt 2's own number is the authoritative one.

### 5.4 Real data (`K1=K2` up to 4000, most recent window; `cvar_level=0.05`)

| series | n | radius r | alpha_hill (alpha_L) | plain-Kelly f* | DRO-Kelly f* | DRO-Kelly guaranteed growth @ own f* | @ plain-Kelly's f* instead | CVaR f* @1%/2%/5% budget |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| XAUUSD 1-min (full) | 3.38M | 9.45e-5 | 2.71 (2.39) | ~0 | ~0 | -9.8e-9 | -9.8e-9 | 1.0 / 1.0 / 1.0 (capped) |
| XAUUSD hourly (full) | 56,375 | 1.18e-3 | 2.57 (2.27) | ~0 | ~0 | -1.2e-7 | -1.2e-7 | 0.302 / 0.604 / 1.0 (capped) |
| XAUUSD daily (full) | 2,348 | 3.44e-3 | 3.36 (2.66) | 0.999 | ~0 | -2.8e-7 | **-2.81e-3** | 0.105 / 0.211 / 0.526 |
| XAUUSD hourly (COVID crisis) | 1,656 | 9.21e-4 | 2.64 (1.99) | 0.999 | ~0 | -8.5e-8 | **-8.43e-4** | 0.424 / 0.847 / 1.0 (capped) |
| BTCUSDT hourly (full) | 70,058 | 1.10e-3 | 2.65 (2.34) | ~0 | ~0 | -1.1e-7 | -1.1e-7 | 0.305 / 0.609 / 1.0 (capped) |
| BTCUSDT hourly (COVID crisis) | 1,677 | 5.13e-3 | 1.75 (1.32) | 0.999 | ~0 | -4.8e-7 | **-4.81e-3** | 0.084 / 0.168 / 0.420 |

(`~0` = numerically `0.0001`, `scipy`'s bounded-Brent convergence point for the lower
search bound `1e-4` — confirmed, by testing two unrelated monotonic toy functions on the
same bracket, to be an artifact of the optimizer's deterministic bracket-narrowing sequence
whenever the objective is monotonically decreasing over the whole search range, not a
data-independent hardcoded answer; it reproduces the SAME float precisely because the true
optimum genuinely sits at the search floor in every one of these cases.)

> **CORRECTED 2026-09-25 (referee finding 3, author-recomputed).** The four XAUUSD rows above include the 24/7 flat MT5 filler (32%
> of hourly and 34% of 1-minute returns are exact zeros; the daily series includes filler weekend days). The `n` column is the
> series length; the estimation window was the last `min(n, 8000)` observations (`K1 = K2 <= 4000`), so for the 1-minute row that is
> about 5.5 calendar days and the "(full)" labels overstate the data used. The same code path re-run on filler-free returns
> (BTCUSDT rows unaffected):
>
> | series (window used, old / filler-free) | radius r | alpha_hill (alpha_L) | CVaR-DRO f* @1% / 2% / 5% | DRO-Kelly f* (both) | r / log E[exp X] |
> |---|---|---|---|---|---|
> | XAUUSD 1-min (last 8000 bars: 2026-06-18..06-23 / 8000 real bars 06-16..06-23) | 9.45e-5 to 1.01e-4 | 2.71 (2.39) to 2.37 (2.10) | 1.0/1.0/1.0 to 1.0/1.0/1.0 (capped) | floor | log E[exp X] < 0 |
> | XAUUSD hourly (last 8000 h: 2025-07-25.. / 2025-02-13..2026-06-23) | 1.18e-3 to 1.26e-3 | 2.57 (2.27) to 2.83 (2.50) | 0.302/0.604/1.0 to 0.283/0.565/1.0 | floor | 39x to 26x |
> | XAUUSD daily (all 2348 days / 2006 real days) | 3.44e-3 to 3.88e-3 | 3.36 (2.66) to 3.36 (2.60) | 0.105/0.211/0.526 to 0.095/0.189/0.474 | floor (plain Kelly 0.999) | 7.4x to 7.1x |
> | XAUUSD hourly COVID (1656 h / 1126 real h) | 9.21e-4 to 1.29e-3 | 2.64 (1.99) to 2.50 (1.76) | 0.424/0.847/1.0 to 0.314/0.629/1.0 | floor | 22x to 20x |
>
> The published range "roughly 8%-85%" becomes **roughly 8%-63%** (uncapped rows). XAUUSD's COVID-window `kappa` at the 2% budget is
> 0.0318 filler-free versus 0.0354 for the 8000-hour window (was 0.024 versus 0.033), so the "slightly counter-intuitive" observation
> below weakens but does not reverse. Source: `results/p20_referee_round_real_data_filler.json`.

**Reading the CVaR-DRO column (the practically usable one): sane, differentiated, real
sizing recommendations.** Position sizes span roughly ~~8%-85%~~ 8%-63% [CORRECTED 2026-09-25, filler removed] of capital across the tested
risk budgets, assets, and periods (excluding the 1-minute row, discussed below) — not
collapsed near 0 or 1, directly answering the task's own sanity-check ask. Two genuine,
data-driven patterns worth noting: (1) at 1-minute granularity, even the tightest tested
budget (1% loss in the worst 5% of single-MINUTE bars) does not bind at all (`f*` hits the
`f_max=1` cap) — a single 1-minute bar simply carries too little intrinsic risk for a
bar-level CVaR budget to be a meaningful constraint; this rule needs to be paired with
other constraints (leverage/margin limits) at HFT granularity, or applied at a horizon that
matches the actual holding period, and this is a scope limitation to flag, not a flaw. (2)
BTCUSDT's COVID-crisis kappa is `3.6x` its calm-market value (`0.119` vs `0.033`,
correctly reflecting `alpha_hill` dropping from `2.65` to `1.75`, consistent with the
applied bridge's own finding that crypto tail risk visibly worsens in crisis), correctly
and substantially shrinking the recommended size (`f*` at the 2% budget: `0.609 -> 0.168`).
XAUUSD's own crisis-window kappa, by contrast, is SMALLER than its full-history kappa
(`0.024` vs `0.033`) — an honest, slightly counter-intuitive finding traced to the specific
70-day COVID window's own realized tail simply not containing XAUUSD's single worst
historical moves (which are spread across the full 6-year sample instead), not a claim
that gold was "safer" during COVID in any general sense — exactly the kind of window
-dependent behavior the applied bridge's own crisis-window robustness work (§3.3 there)
already flagged as a live methodological subtlety for short, cherry-picked crisis samples.

**Reading the DRO-Kelly column: a null result that is FORCED by the radius (CORRECTED
2026-09-25: this heading said "independently cross-validating this project's own prior conclusions", which is retracted).** In every one of the 6 tested real series, the certified
worst-case log-growth AT DRO-Kelly's own optimal fraction is negative (though tiny in
magnitude, `-1e-7` to `-5e-7`) — meaning the mathematically honest verdict is "no long
fraction is certifiably profitable in the worst case, at this calibration window's Theorem-D
radius, for any of these 6 real series." This is not a failure of the method; it is the
correct, provably-derived answer for these specific inputs, ~~and it independently
reconfirms — via a completely different mathematical route (Wasserstein-DRO Kelly under a
rigorously certified, finite-sample radius) — this project's own much larger prior body of
"no demonstrated directional edge" findings (the FX universe sweep, the actor-veto null
result, the HFM cost-basis sweeps; see project MEMORY).~~
**RETRACTED 2026-09-25 (referee finding 4, author-verified):** the certified zero is forced, not informative. Translating every
sample point down by `r` costs exactly `r` (a feasible move), so the worst-case growth is at most `E_P_hat[phi_f(X - r)]`, which is
negative for every `f > 0` whenever `r >= log E_P_hat[e^X]`; here `r` is 7x to 39x that quantity on every positive-mean series recomputed (and
`log E[e^X]` is negative on the rest; the BTC COVID row was not recomputed). A power test with a KNOWN genuine drift (Student-t(4) returns, hourly sigma 2.33e-3, actual
Theorem-D radius about 5e-4) shows no certified positive bet for any hourly drift up to 3e-4 (annualised Sharpe about 12) and a
certified bet only once the drift is at least about `r` (1e-3, Sharpe about 40). So this column says nothing about whether an edge
exists; the project's no-edge conclusions rest on their other evidence only. The `dro_kelly_guaranteed_growth
_at_plain_kelly_f` column makes the practical stakes of the difference concrete: in the 3
cases where plain Kelly recommended near-max leverage (`f*~0.999`), DRO-Kelly's own
worst-case analysis certifies that following it carries a GUARANTEED-at-least-this-bad
downside within the certified ambiguity ball (`-2.8e-3` to `-4.8e-3` per period) — a
directly quantified illustration of the exact overfitting-to-a-lucky-sample danger that
motivated building a robust version in the first place. (CLARIFIED 2026-09-25: the negative worst-case growth at plain Kelly's `f` is
likewise a consequence of the radius size, so this is a qualitative illustration only.)

**A scope caveat on every row of this table, stated plainly and not new math — a
previously-scoped-out limitation of Theorem D itself, now made explicit exactly where a
"real data" claim first gets attached to it in this thread.** All three of Theorem D's own
building blocks (the exact Hill-Gamma pivot, Clopper-Pearson, DKW) require the `K1`/`K2`
calibration draws to be i.i.d. Attempt 1 already scoped this out explicitly (§2: "the
source paper's own Problem 1.a explicitly assumes the K calibration scores are i.i.d.";
§6: "the extension to serially-dependent (non-i.i.d.) calibration scores... is completely
unexplored here") — real financial return series are NOT i.i.d. (volatility clustering
means consecutive extreme observations are dependent, effectively shrinking the sample's
genuinely-independent tail information relative to its raw count `K2`), and neither this
note nor the applied bridge's own note previously restated that caveat at the point of
actually touching real data. It matters concretely here: §5.1-5.3's clean, `>=90%`-target
coverage numbers were obtained by drawing i.i.d. samples and shuffling before splitting
into `K1`/`K2` (`rng.shuffle(x_all)` in the code) — exactly the regime Theorem D's proof
needs. `apply_sizing_rules_to_real_series` (§5.4, this section) does neither: it takes the
`K1`+`K2` most recent observations in strict chronological order, with no shuffle and no
stationarity check. So **the synthetic coverage validation in §5.1-5.3 does not actually
exercise the splitting mode §5.4's real-data rows use**, and the two kinds of claim in this
table need to stay separate: the table demonstrates that the FORMULAS (`kappa`, `f*`,
`T*`, `V(f)`) compute correctly on real return numbers — confirmed, and independently
re-verified from raw XAUUSD/BTC data by a separate implementation — but it does NOT
demonstrate that the underlying `1-beta` probabilistic coverage guarantee actually holds
at that same rate on real, serially-dependent data. "Sane sizes on real data" and
"certified coverage on real data" are different claims; only the first is established by
this table as it stands. This does not overturn anything proven above (§2-§3's composition
proofs are about the i.i.d. setting Theorem D is stated for, and remain correct there); it
means real-data deployment of either sizing rule would need Theorem D's own i.i.d.
assumption addressed first (e.g. via a mixing-adjusted/block-bootstrap analogue of the
DKW/Clopper-Pearson steps, or an explicit block-splitting scheme for `K1`/`K2` — neither
attempted here, matching attempt 1's own "flagged, unattempted extension").

---

## 6. What is proven vs. what remains open

**Proven, rigorously, in this attempt:**
- The exact CVaR-DRO closed form `kappa = CVaR_alpha(-X;P_hat)+r/alpha`, `f*(c)=min(f_max,
  c/kappa)`, and the composed finite-sample guarantee `CVaR_alpha(-f*(c)X;P) <= c` on
  Theorem D's own certified event, with NO extra union-bound term (§2.3) — verified against
  an independent brute-force transport LP to `<0.2%` relative error.
- The corrected DRO-Kelly closed form (censor the empirical sample's right tail at
  `T*(delta)`, solve via an exact mean-excess root-find, then run plain Kelly on the
  censored sample), and the analogous composed guarantee (§3.4) — verified against the same
  kind of independent LP to `<6e-4` absolute error on 2 independent examples (6 configs).
- The precise structural reason CVaR composes without a correction step and Kelly needs one
  (boundedness of the objective in the adversarial direction — §3.3), derived, not asserted.
- Both rules' finite-sample guarantees hold with probability exactly `Theorem D's own
  1-beta`, as a DETERMINISTIC consequence of the SAME single certified event — the
  composition step the task specifically flagged as a likely hiding place for a gap was
  checked explicitly and found NOT to need an extra term, for a specific, checkable reason
  (no second independently-random object is introduced). **[REFEREE-2 2026-09-25: the sizing layer adds no term; the base level is
  now `1 - beta - P(T < T_0)`, see 2.3.]**

**A real, self-caught mistake, documented not hidden (per this thread's own standing
practice):** this attempt's own FIRST derivation of the DRO-Kelly closed form was wrong —
a naive, textbook-looking application of a generically-correct duality result to an
objective (Kelly log-growth) whose boundedness broke one of the argument's own implicit
requirements. Caught via a direct hand-computed counterexample before being reported, then
confirmed via an independent brute-force LP, then corrected and re-verified on a second,
independent example.

**Explicitly NOT established / left open:**
- **The `1-beta` coverage guarantee is not established on real data** (see §5.4's own
  caveat paragraph, added after independent adversarial verification flagged this): Theorem
  D's three building blocks all require i.i.d. calibration draws (already scoped out in
  attempt 1), real returns violate this via volatility clustering, and §5.4's real-data
  application uses strict chronological (non-shuffled) splitting with no stationarity check
  — a genuinely different regime from §5.1-5.3's i.i.d.-shuffled synthetic coverage tests.
  The real-data table demonstrates the FORMULAS compute correctly on real numbers, not that
  the probabilistic guarantee holds at that rate on real, serially-dependent data.
- Neither rule extends the exact-Pareto-beyond-threshold restriction Theorem D itself
  needed; both inherit that restriction and its `nu~1.0-1.1` danger zone exactly, by
  direct, provable composition, not as a new assumption of this round's own. **[REFEREE-2 2026-09-25: the inherited restriction is the
  restated one, common alpha on both sides, with level `1 - beta - P(T < T_0)`.]**
- This round's own boundary sweep (§5.3) is too small-sample at the extreme boundary
  (`nu<=1.05`) to independently resolve the exact residual undercoverage rate there —
  attempt 2's own dedicated, larger sweep is the authoritative source, not re-derived here.
- Multi-asset/portfolio extensions (correlated positions, netting) were not attempted —
  both rules are single-asset, matching Theorem D's own scalar-score setup.
- The DRO-Kelly objective's asymmetric treatment near the log-return-space
  infinite-implied-simple-return-mean pathology (§3.5) was diagnosed and explained but not
  "fixed" (e.g. via an explicit, physically-motivated upper truncation of the return model)
  — flagged as the reason the SYNTHETIC growth numbers in §5.2 should not be read as
  realistic magnitudes, not attempted as a further construction.
- No optimization of the risk-budget-vs-CVaR-level trade-off, or of the calibration window
  size `K1,K2` (a real, likely-consequential practical knob — a larger window would shrink
  `r_K(beta)` per Theorem C/D's own established `O(K^{-c})` rate, loosening `kappa` and
  increasing recommended sizes) was attempted; the real-data table uses one specific,
  reasonable-but-not-uniquely-correct choice (most recent 4,000+4,000 or fewer
  observations).
- Per the task's explicit scope boundary: no trading strategy, no backtest, no P&L, no
  live/demo account — the validation above checks "does the formula produce sane numbers,"
  not "does this make money," and these are answered as genuinely separate questions.

---

## 7. Honest assessment

**Is this a genuine, usable addition to risk-sizing methodology?** For CVaR-DRO sizing:
yes, with real substance, but stated as two SEPARATE claims, not one (per §5.4's own
caveat): the formula itself is provably-composed and LP-verified — that part of the claim
is unconditional. Its finite-sample `1-beta` **[REFEREE-2 2026-09-25: read `1 - beta - P(T < T_0)`]** COVERAGE guarantee is established rigorously
for i.i.d. calibration draws (§2.3, §5.1), which real financial return series are not
(volatility clustering, already scoped out in attempt 1, restated explicitly at §5.4 now
that a real-data claim is actually being made). What IS demonstrated on real XAUUSD/BTC
data is that the formula produces sane, differentiated position sizes across a range of
risk budgets and horizons — a real, useful, and independently-adversarially-reproduced
fact, but a narrower one than "certified coverage on real data," which remains open. For
DRO-Kelly: also a genuine, now-correctly-derived
result (after catching and fixing a real error in this attempt's own first pass), but its
practical usefulness AS A SIZING TOOL is limited by its own honest verdict on every real
series tested: bet approximately nothing. ~~That verdict is itself a valuable, independently
-derived cross-check of this project's much larger prior "no demonstrated edge" evidence
base, but it means~~ [CORRECTED 2026-09-25 -- RETRACTED as a cross-check; the verdict is forced by the radius, see 5.4] It means DRO-Kelly does not (on this evidence) provide differentiated,
actionable sizing guidance the way CVaR-DRO sizing does.

**On the paper-trading question, stated explicitly per the task's own instruction (a
decision point for the orchestrating session, not started here):** the CVaR-DRO sizing
component itself clears a real verification bar this round (provable composition and LP
-verified formula in the i.i.d. setting Theorem D is proven for; sane, if not yet
coverage-certified, behavior on real data — see §5.4's caveat). But a sizing rule is a downstream multiplier
on an underlying trading decision, not a substitute for one — it answers "how much,"
not "whether." This project's own standing, repeatedly-confirmed conclusion across many
independent lines of evidence (FX universe sweep, actor-veto null result, HFM cost-basis
sweeps — see project MEMORY) is that no demonstrated directional edge currently exists in
the tested instruments, ~~and DRO-Kelly's own real-data verdict here (§5.4) is an independent
restatement of exactly that conclusion.~~ [CORRECTED 2026-09-25 -- RETRACTED: DRO-Kelly's verdict is forced by the radius and restates nothing.] So: the sizing machinery built this round is real
and usable, but a paper-trading build combining it with an actual directional signal would
still need that signal's own edge to be genuinely demonstrated first — which, per this
project's current standing findings, it is not. Whether to pursue that separately (a signal
-generation question entirely outside this round's scope) is a decision for the
orchestrating session to make explicitly.

---

## 8. Reproduction

```
cd research/problem20_heavy_tailed_dro_radius
python p20_attempt3_robust_sizing_rule.py    # self-checks (4) + experiments 1-4, ~2 min
```

Referee-round scripts (2026-09-25): `p20_referee_round_real_data_filler.py` (filler-free XAUUSD rows above) and
`p20_referee_round_dro_kelly_and_minor.py` (DRO-Kelly power tests, the naive-Kelly check); see the attempt-4 note for details.

Output: `results/p20_attempt3_robust_sizing_rule.json`. Depends on `numpy`, `scipy`
(`scipy.optimize`, including `scipy.optimize.linprog` for the brute-force LP self-checks),
`pandas` (via the reused `p20_applied_bridge_real_tail_indices` data-loading functions);
same environment as attempts 1-2 and the applied bridge (`D:\xauusd_system\.venv-train`,
confirmed to have all three packages). Reads XAUUSD bars from `D:\xauusd_system\*.csv` and
BTC bars from this repo's own `data/crypto_whalealert/*.csv` — no new data fetched, no
network calls, no writes outside this repo's `results/` directory.

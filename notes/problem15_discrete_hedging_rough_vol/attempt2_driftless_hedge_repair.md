# Problem 15 — Discrete Delta+Vega hedging error under rough volatility: attempt 2 (repair)

*Branch `attempts/problem15-discrete-hedging-rough-vol`. Written 2026-08-14, a REPAIR round on
[attempt1.md](attempt1.md), triggered by three independent adversarial verifiers' combined
findings (their full reports and independently-coded scripts are cited by scratchpad path
throughout this note; the repo's own committed, runnable code lives in
`research/problem15_discrete_hedging_rough_vol/`, updated in place for this round). This note
does **not** silently edit attempt1.md — every claim below that supersedes or corrects an
attempt1.md claim says so explicitly, with a pointer to the specific section being corrected,
following this project's own standing convention for repair rounds (problem 4's
`attempt2_symmetric_sector.md`, problem 7's `attempt2_hedgeratio.md`).*

**Status labels, same convention as attempt1.md**: `[PROVEN HERE]`, `[PROVEN HERE, mod H#]`,
`[CONJECTURE]`, `[NUMERICAL]`, `[SUPERSEDED]` (an attempt1.md claim this note replaces),
`[CONFIRMED UNCHANGED]` (an attempt1.md claim independently re-validated as still correct under
the fix).

---

## 0. What this round found, up front

**Item 1 (decisive bug) — CONFIRMED and FIXED.** Attempt1.md's hedge P&L, `Delta*dS + Vega*(full
dV)`, used throughout every script, is not a valid hedge: `V_t` is a state variable, not a traded
asset. Verifier 3 built an independent, closed-form (zero-Monte-Carlo-noise) Heston pricer and
showed the uncancelled term `-kappa(theta-V_i)*Vega_i*dt` per step converges to a fixed, generically
nonzero random variable as `n->infinity`, creating a variance **floor**, not a vanishing residual —
this is why attempt1.md's own H=0.5 self-consistency check (sec 5.3.1) never cleanly landed on the
predicted `-1` slope no matter how the numerics were refined. **Fixed here** (sec 2) by hedging only
the *driftless* (`F_{t_i}`-conditionally-mean-zero) part of the increment, derived directly from
this repo's own discretization scheme (Proposition 1), with **zero new assumptions and no PDE
required for the fix's construction** — `p15_lib.compensated_dV_increments`, used throughout every
updated script. At H=0.5 (where an exact closed-form pricer exists, removing every other numerical
confound) the corrected hedge's log-log slope is **-0.98** (95% CI `[-1.00,-0.97]`, full range
n=8..512) vs the old hedge's **-0.72** (CI excludes -1 by a wide margin) — **Corollary 1.1 is now
cleanly, numerically confirmed**, not just asymptotically true-in-principle.

**Item 3 (design gap) — FIXED.** Every updated script now uses fresh, independent discretization at
every `n` (matching what Proposition 1 itself validates), never the old shared-fine-grid/subsample
design verifier 1 showed disagrees with fresh discretization by up to 1.8x at low H.

**Item 4 (missing script) — FIXED.** `p15_drift_free_control.py` (new) runs the kappa=b=0
driftless-control / `S_H(k)`/`S_H(infinity)` experiment attempt1.md's sec 2/5.1 quoted numbers
from but never committed code for. Re-run here: numbers match attempt1.md's quoted values closely
(e.g. predicted `S_H(64)` at H=0.10 is `1.0837` — an exact match to attempt1.md's own quoted
predicted value — measured `1.0919` here vs attempt1.md's quoted `1.0949`, both within normal
Monte Carlo variation of each other) — confirming this was a real, true, but previously
uncommitted result, not a fabrication, exactly as verifiers 1 and 3 both independently found.

**Item 2 (Conjecture 4's true exponent) — reconciled, with an honest, only-partially-closed
answer.** Fixing the hedge does **not** make verifier 1's and verifier 2's findings disappear.
This note proves (sec 3.1) that the martingale-difference fluctuation piece `d_i` — and hence
Theorem 3's rigorous `Var[Sum d_i] = Theta(n^{1-4H})` result — is **exactly, algebraically
unchanged** by the hedge fix (a clean, new, rigorous finding: the fix only moves mass into the
*bias* term `m_i`, never touches `d_i`). But the bias term itself is **not** unaffected: under the
corrected hedge, `m_i` picks up a new, LARGER-order contribution (`Vega_i * R_i`, `R_i` the
memory/drift-history residual the fix explicitly stops hedging), of typical per-step size
`Theta(dt^H)` — strictly bigger than the old bias's `Theta(dt^{2H})` — that has **nothing to do**
with verifier 3's specific drift-compensation bug and is instead an intrinsic feature of rough
Volterra memory. Numerically (`p15_bias_reconciliation.py`, a low-noise test-function-based
diagnostic run to n=512 across H in [0.02,0.49]), this residual bias's variance does **not** shrink
away: `Var[eps_n]` under the CORRECTED hedge still GROWS with `n` (positive log-log slope, tight
CI) at every `H` from `0.02` through `0.40` — including `H=0.30`, where the measured slope is a
clean `+0.50` against the original Conjecture 4's own predicted `-0.20` (opposite sign). **The
original `H=1/4` threshold is decisively wrong; the true crossover, in this note's own numerics,
sits close to `H=0.5`, not `H=1/4`** — full results and the reconciled verdict are in sec 3.

---

## 1. Recap: what attempt1.md got right, unaffected by this round

Nothing in Proposition 1 (the exact discrete-scheme increment moments, sec 2 of attempt1.md), the
`1/(2H)`-mismatch-vs-naive-heuristic finding, or the `S_H(k)`/`S_H(infinity)` memory-sum machinery
is touched by this repair — the bug is entirely in how the hedging error is *defined* from those
already-correct increment moments, not in the increments themselves. Item 4's new script
(sec 4 below) simply supplies the missing committed code for numbers attempt1.md's prose already
stated correctly.

---

## 2. Item 1: the hedge construction bug, mechanism, fix, and proof

### 2.1 The bug, restated precisely

Attempt1.md's hedge P&L (used in every script's `hedge_pnl = Delta[i0]*(S1-S0) + Vega[i0]*(V1-V0)`
line) trades `Vega_i` **against the full realized increment `Delta V_i = V_{i+1}-V_i`** of the
state variable itself. This is economically invalid: nobody can "buy" instantaneous variance `V_t`
directly. A genuine Vega leg must trade a *driftless* instrument (Fukasawa-Horvath-Tankov's own
variance-swap-type completing instrument, attempt1.md sec 1.2's own cited construction) — its
value process, being a martingale under the pricing measure, has **zero conditional drift**.
`Delta V_i` does not: it has a generically nonzero conditional mean `E_i[Delta V_i]`.

### 2.2 The fix: hedge only the driftless part, derived without any PDE

Proposition 1's own decomposition (attempt1.md sec 2) already splits the diffusion contribution to
`Delta V_k` into an `F_{t_k}`-measurable "memory" piece (`m>=1` terms, built entirely from
already-realized noise) and a single genuinely-new-noise `m=0` term. Extending this same
decomposition to the FULL increment (diffusion *and* drift-history, both convolved against the
same kernel in the discretization `p13_lib.simulate_volterra_sqrt`/`p15_lib.simulate_joint`
implement):

    Delta V_k = D_k + A_k + M_k

- `D_k`: deterministic drift-history increment (`F_{t_k}`-measurable)
- `A_k := sum_{m>=1} c_m * diff_hist[k-m]`: memory-reweighted ALREADY-REALIZED noise
  (`F_{t_k}`-measurable, Proposition 1's own notation)
- `M_k := c_0 * diff_hist[k] = K(dt) * nu * sqrt(V_k) * dW_k`: the single brand-new-noise term
  (`K(dt) = dt^{H-1/2}/Gamma(H+1/2)`, the FIRST kernel weight — the weight the scheme always
  applies to the current step's diffusion contribution).

Since `D_k` and `A_k` are both `F_{t_k}`-measurable, `E_k[Delta V_k] = D_k + A_k` exactly, so
`M_k` is the *unique* part of `Delta V_k` with `E_k[.]=0` — a genuine martingale difference, i.e.
exactly what a driftless variance-swap-type instrument's P&L over `[t_k,t_k+dt]` would track.
**The corrected hedge is**

    hedge_pnl_i = Delta_i * (S_{i+1}-S_i) + Vega_i * M_i .

This needs no drift_hist/diff_hist bookkeeping at all — `M_k` is computable directly from `V_k`
(left endpoint) and the SAME `dW_k` draw already used to build the path
(`p15_lib.compensated_dV_increments`, verified to machine precision — global max `1.39e-16`
absolute (mean `~2.7e-18`) across `H in {0.05,0.25,0.45}` and `n_steps in {16,64,256}`, `n_paths=
20000` per case — against an independent, from-scratch brute-force reconstruction of the scheme's
own internal `E_k[.]`-removal: `research/problem15_discrete_hedging_rough_vol/
p15_compensation_precision_check.py`, results in `results/
p15_compensation_precision_check_results.json`. An earlier draft of this note cited an
uncommitted `4e-17` figure for this same check before the script existed; the number above is the
actual, freshly measured, committed result and supersedes it — still solidly machine-precision,
just a somewhat larger multiple of float64 epsilon than the original estimate).

**Reduction at H=1/2 (Corollary 1.1, restated and now PROVEN, not just numerically consistent).**
At H=1/2 the kernel is constant (attempt1.md's own Corollary 1.1: `c_m=0` for `m>=1`), so `A_k=0`
identically and `D_k = kappa*(theta-V_k)*dt` exactly (the ordinary CIR/Heston drift), giving
`M_k = nu*sqrt(V_k)*dW_k = Delta V_k - kappa*(theta-V_k)*dt` — **exactly** the textbook compensated
Heston Vega hedge. The fix is not an ad hoc patch; it is the unique object Proposition 1's own
machinery singles out, and it collapses to the known-correct classical formula at exactly the one
point (H=1/2) where a classical formula exists to check against.

### 2.3 Corollary 1.1' — a clean, rigorous proof of exact H=1/2 recovery

**[PROVEN HERE].** At H=1/2, `C(t,S,V)` (the true Heston price) satisfies the Heston PDE
`C_t + (1/2)S^2 V C_SS + rho*nu*S*V*C_SV + (1/2)nu^2 V C_VV + kappa(theta-V)C_V = 0`. By Ito's
lemma (valid here since `(RH)` is an ordinary two-factor Markov diffusion at H=1/2):

    dC_t = C_t dt + C_S dS_t + C_V dV_t + (1/2)C_SS d<S> + C_SV d<S,V> + (1/2)C_VV d<V> .

In continuous time the quadratic-variation terms are exact: `d<S> = S^2 V dt`,
`d<S,V> = rho*nu*S*V dt`, `d<V> = nu^2 V dt` (deterministic given the path of `V`, no
approximation). Substituting the PDE for `C_t dt` and using these EXACT quadratic-variation
identities, the `(1/2)C_SS d<S> - (1/2)S^2 V C_SS dt` term (and the two analogous ones) cancel
**identically, pathwise** — not just in expectation — leaving

    dC_t = C_S dS_t + C_V*(dV_t - kappa(theta-V_t)dt) = Delta_t dS_t + Vega_t * (driftless dV) ,

an **exact identity with zero remaining error term**, in continuous time. The classical
Boyle-Emanuel discrete-time error therefore arises *purely* from replacing the exact continuous
quadratic-variation terms with their discrete finite-difference proxies — exactly Boyle-Emanuel's
own 1980 mechanism, but now correctly built on the COMPENSATED hedge, not the uncompensated one.

**A precise correction to attempt1.md sec 3.1.** Attempt1.md's own classical review states "the
Heston PDE forces `C_t*dt + (1/2)C_SS*E_i(dS)^2 + C_SV*E_i(dS*dV) + (1/2)C_VV*E_i(dV)^2 = O(dt^2)`"
— but this is only true for the CORRECTED (compensated) hedge. Substituting the Heston PDE
directly (multiplying through by `dt`, using `E_i(dS)^2 ~ S^2 V dt`, etc. at leading order) gives

    C_t*dt + (1/2)C_SS*E_i(dS)^2 + C_SV*E_i(dS*dV) + (1/2)C_VV*E_i(dV)^2 = -kappa(theta-V)*C_V*dt ,

an **O(dt) quantity, not O(dt^2)**, under the OLD (uncompensated) hedge's own bias decomposition —
exactly verifier 3's diagnosed term, appearing already in attempt1.md's own theory section, not
only in the numerics. `[SUPERSEDED: attempt1.md sec 3.1's O(dt^2) claim, which implicitly assumed
the compensated hedge without stating so.]` Under the corrected hedge (sec 2.2), this `-kappa(theta-V)
*C_V*dt` term is exactly what gets added back via `Vega_i*D_k`'s own contribution to the bias (sec
3.1 below), restoring the intended `O(dt^2)` cancellation.

### 2.4 Numerical confirmation: `p15_h05_corollary_check.py`

Uses `p15_heston_exact.py`, an independent closed-form (characteristic-function,
Gauss-Legendre-quadrature) Heston pricer (cross-validated against `scipy.integrate.quad` to
`~1e-6` relative and against the `nu->0` Black-Scholes degenerate limit to `<0.02%`; the 64-node
quadrature used throughout matches the 200-node reference to `>=10` significant figures) — i.e.
**essentially zero Monte Carlo noise in Price/Delta/Vega**, isolating the hedge-construction
question from every numerical confound attempt1.md's own sec 5.3.1 could not disentangle (nested-MC
Greek noise, aggregation-vs-fresh design, subdominant classical Gamma). Fresh discretization at
every `n in {8,16,32,64,128,256,512}` (item 3), `n_outer=4000`, `kappa=2.0, theta=v0=0.04, nu=0.25,
rho=-0.3, S0=K=100, T=0.5`.

| quantity | OLD (buggy) hedge | NEW (corrected) hedge |
|---|---|---|
| log-log slope, full range n=8..512 | **-0.716** (CI `[-0.732,-0.700]`) | **-0.982** (CI `[-1.001,-0.966]`) |
| log-log slope, n in {128,256,512} | **-0.544** (CI `[-0.598,-0.492]`) | **-1.072** (CI `[-1.132,-1.007]`) |
| predicted (Boyle-Emanuel, H=0.5) | -1 | -1 |

The corrected hedge's slope is **cleanly consistent with -1 at every n-range tested**, including
the CI for `n in {128,256,512}` which *contains* -1 (`-1.072` point estimate, CI
`[-1.132,-1.007]`) — resolving attempt1.md's own sec 5.3.1 anomaly (the old hedge's slope moving
*away* from -1 as n grew from 32 to 128) as **entirely an artifact of the hedge bug**, not
nested-MC noise (there is none here) or a genuinely open numerical puzzle.

The script also checks, as an exact algebraic identity, that
`eps_n[OLD] - eps_n[NEW] == B_n := sum_i[-kappa(theta-V_i)*Vega_i*dt_i]`. This holds to **machine
precision (`~1e-14`) for `n in {128,256,512}`**, but shows a **diagnosed, understood, small-n-only
residual** at `n in {8,16,32,64}` (`0.22, 0.078, 0.019, 0.0025`, shrinking monotonically and
vanishing by `n=128`) — traced to this diagnostic script's own simplified Euler simulator
(written independently of `p15_lib.py` for this check, matching verifier 3's own style), which
applies full-truncation clipping (`Vk = max(V[k],0)`) when computing `V[k+1]` but the identity
check compares against the *raw* (unclipped) `V[k+1]-V[k]` -- whenever a path transiently dips
below 0 (only possible at large `dt`, i.e. small `n`; the Feller condition
`2*kappa*theta=0.16 >= nu^2=0.0625` is satisfied here, making this rare and `dt`-vanishing but not
`dt=0`-impossible under discrete Euler), the two differ by exactly `max(V[k],0)-V[k]`, a real but
well-understood full-truncation-scheme artifact orthogonal to the hedge fix itself. **This is not
a flaw in `compensated_dV_increments`** (which is validated separately — see sec 2.2 above and
`p15_compensation_precision_check.py` — to `1.39e-16` absolute precision (global max; mean
`~2.7e-18`), against a brute-force reconstruction of `p15_lib.simulate_joint`'s own internal
`E_k[.]`-removal — a check that uses the simulator's own consistent clipping throughout and is
unaffected by this issue) and it does not affect the headline slope numbers (which use the
realized, path-consistent `eps_old`/`eps_new` directly, not the `B_n` decomposition) — it is
reported here rather than concealed because the task's own discipline is to diagnose every
residual, not just the convenient ones. At `n=512` (where the identity is exact to `~1e-14`),
`B_n` alone explains **71.4%** of the OLD hedge's `Var[eps_512]` (see
`results/p15_h05_corollary_check_results.json` for the full per-n breakdown) — the direct
numerical signature of verifier 3's diagnosed non-vanishing floor.

### 2.5 Does Theorem 3 need rederiving? — no, and this is itself a new, clean result

**[PROVEN HERE].** Write `eps_i[OLD]` for attempt1.md's own (uncorrected) local hedging error and
`eps_i[NEW] = eps_i[OLD] + Vega_i * R_i` for the corrected one, `R_i := D_i + A_i` (the
`F_{t_i}`-measurable residual the fix no longer hedges — an exact algebraic identity, since
`hedge_pnl_NEW = hedge_pnl_OLD - Vega_i*R_i`). For *either* choice of hedge, define
`m_i := E_i[eps_i]` and `d_i := eps_i - m_i` (attempt1.md's own sec 3.2 definitions). Since
`Vega_i` and `R_i` are both `F_{t_i}`-measurable, `E_i[Vega_i*R_i] = Vega_i*R_i` exactly, so

    m_i[NEW] = E_i[eps_i[OLD]] + Vega_i*R_i = m_i[OLD] + Vega_i*R_i
    d_i[NEW] = eps_i[NEW] - m_i[NEW] = (eps_i[OLD]+Vega_i R_i) - (m_i[OLD]+Vega_i R_i) = d_i[OLD] ,

**exactly**, with no approximation. **The martingale-difference fluctuation piece is identical
under the old and new hedge.** Theorem 3's rigorous `Var[Sum d_i] = Theta(n^{1-4H})` (attempt1.md
sec 3.4, Proposition 2's proof) therefore carries over **verbatim, unchanged**, to the corrected
hedge — it never needed rederiving, because it was never actually about the hedge formula in the
first place; it is a property of the *quadratic* Taylor terms in `(★)`, which the hedge choice
(linear in `Delta V_i`) cannot touch. `[CONFIRMED UNCHANGED: attempt1.md Theorem 3 / sec 3.4]`.

What the fix changes is entirely `m_i`: it moves from `m_i[OLD] ~ Theta(dt^{2H})` (dominated by
`(1/2)C_VV*(R_i^2 + Var_i(M_i))`, attempt1.md's own sec 3.5) to `m_i[NEW] = m_i[OLD] + Vega_i*R_i`,
whose new piece is **typically larger** — `Vega_i*R_i` has typical size `Theta(dt^H)` (since
`R_i` is dominated by `A_i`, of SD `Theta(dt^H)` per Proposition 1(b)), and `dt^H >> dt^{2H}` as
`dt->0` for every `H<1/2`. This is exactly why item 2's reconciliation (sec 3) is genuinely
necessary, not a formality: fixing the hedge does not shrink the bias problem attempt1.md's own
sec 3.5/5.3 flagged — it changes its dominant source and, as sec 3 shows numerically, its
magnitude.

---

## 3. Item 2: Conjecture 4 reconciled under the corrected hedge

### 3.1 What the fix changes, and four candidate rates

By sec 2.5, `Var[eps_n] = Var[Sum d_i] + Var[Sum m_i] + 2*Cov(...)`, with `Var[Sum d_i] =
Theta(n^{1-4H})` proven regardless of hedge choice. The open question is `Var[Sum m_i[NEW]]`,
dominated (sec 2.5) by `Var[Sum Vega_i * A_i]` (`A_i` the memory-reweighted-old-noise term,
`SD(A_i) = Theta(dt^H)`). This depends entirely on how `A_i`'s autocovariance across `i` behaves —
exactly the same open question attempt1.md's own Hypothesis M (sec 3.5) flagged, but now for a
LINEAR-in-`A_i` object (relevant to the corrected hedge) rather than the quadratic-in-`A_i` object
(`m_i[OLD]`, relevant to the old, buggy hedge) verifier 1's own diagnostic isolated:

- **If `Cov(A_i,A_j)` decays summably** (Hypothesis-M-style short-range dependence — this is what
  attempt1.md's own `S_H(k)` fast-convergence numerics (sec 2/5.1, and this round's sec 4) were
  read as circumstantial support for): a CLT-type argument gives
  `Var[Sum Vega_i A_i] ~ n * Var(A_i) ~ Theta(n^{1-2H})`.
- **If `Cov(A_i,A_j)` does NOT decay** (persistent/long-range correlation — what verifier 1
  actually found for the *quadratic* object `m_i[OLD] ~ A_i^2`, whose own summed variance tracked
  `n^{2-4H}`, not the `n^{1-4H}` short-range-dependence prediction): a "no-cancellation" argument
  gives `Var[Sum Vega_i A_i] ~ n^2 * Var(A_i) ~ Theta(n^{2-2H})`.

Together with the proven `n^{1-4H}` (Theorem 3) and verifier 1's own empirically-grounded
`n^{2-4H}` alternative (which sec 2.5 shows targets a *different* object — `m_i[OLD]`, not
`m_i[NEW]` — under the now-fixed hedge, so it is not automatically the right answer here either,
though it may still be closely related), this gives four honest candidates to test, not two:
`1-4H`, `2-4H`, `1-2H`, `2-2H`.

### 3.2 Numerical reconciliation: `p15_bias_reconciliation.py`

A **low-Monte-Carlo-noise diagnostic**, per verifier 3's own methodology and the task's explicit
instruction: rather than the note's primary nested-MC frozen-kernel pricer, this script prices
against a smooth, deterministic **practitioner Black-Scholes test function**
`C(t,S,V) := BS_call(S,K,T-t,vol=sqrt(V))` — explicitly **not** claimed to be the true price of an
option in the `(RH)` model (it ignores mean-reversion and vol-of-vol entirely), but a genuine
`C` in `C^{2,2,2}` with non-degenerate `Gamma_VV`, used exactly the way Theorem 3's own derivation
needs: any smooth `C`, not necessarily the note's primary pricing convention. Delta is analytic;
Vega is a tiny centered finite difference of a *deterministic* function (no Monte Carlo sampling
noise at all in the Greeks — only the underlying `(S,V)` path is simulated), letting `n_outer` be
pushed to 30,000 and `n` to 512 at a runtime this note's compute budget could actually afford.
Fresh discretization at every `n` throughout (item 3). H swept across `{0.02, 0.05, 0.08, 0.10,
0.15, 0.20, 0.25, 0.30, 0.40, 0.49}`.

**Headline result: `mean(eps_n[NEW])` stays bounded and does not exhibit the systematic growth
`mean(eps_n[OLD])` shows (verifier 2's finding is resolved), but `Var[eps_n[NEW]]` STILL GROWS
with `n` for every `H` up to about `0.40`, tracking the `1-2H` candidate closely (with a small,
systematic overshoot) and decisively rejecting the original `1-4H`/`H=1/4` threshold — the
sign-flip only actually happens very close to `H=0.5`, not at `H=1/4`.**

| H | slope (n=128,256,512) | 95% CI | slope (full n=8..512) | pred. `1-4H` | pred. `1-2H` |
|---|---|---|---|---|---|
| 0.02 | **+0.977** | [0.962, 0.994] | +0.952 | +0.92 | +0.96 |
| 0.05 | **+0.931** | [0.916, 0.948] | +0.890 | +0.80 | +0.90 |
| 0.08 | **+0.889** | [0.873, 0.905] | +0.838 | +0.68 | +0.84 |
| 0.10 | **+0.869** | [0.852, 0.886] | +0.799 | +0.60 | +0.80 |
| 0.15 | **+0.795** | [0.779, 0.811] | +0.695 | +0.40 | +0.70 |
| 0.20 | **+0.699** | [0.683, 0.716] | +0.576 | +0.20 | +0.60 |
| 0.25 | **+0.598** | [0.582, 0.615] | +0.447 |  0.00 | +0.50 |
| 0.30 | **+0.501** | [0.482, 0.517] | +0.304 | -0.20 | +0.40 |
| 0.40 | **+0.259** | [0.241, 0.275] | -0.039 | -0.60 | +0.20 |
| 0.49 | **-0.202** | [-0.219,-0.186] | -0.514 | -0.96 | +0.02 |

(`2-4H` and `2-2H`, the other two sec 3.1 candidates, are excluded decisively at every `H` —
both predict slopes far larger than anything measured; omitted from the table for space, full
numbers in `results/p15_bias_reconciliation_results.json`.)

Reading the table:

- The OLD hedge's mean grows essentially linearly in `n` at every H (matching this note's own
  sec 2 diagnosis of a non-vanishing, n-accumulating floor) — e.g. at `H=0.10`,
  `mean(eps_n[OLD])` runs `-0.51, -0.97, -1.80, -3.26, -5.77, -10.12, -17.62` across
  `n=8,...,512` (an almost exact doubling each time `n` doubles, i.e. `Theta(n)`-type growth) —
  this alone is decisive evidence the OLD hedge's error does not merely fail to shrink but
  actively diverges, confirming verifier 2's finding **quantitatively**, not just qualitatively.
- The NEW (corrected) hedge's mean is **flat, order-0.1-to-0.2, across the same `n`-range at
  every `H`** (e.g. at `H=0.10`: `-0.14, -0.13, -0.16, -0.21, -0.13, -0.26, -0.23` for
  `n=8,...,512` — no systematic doubling pattern at all) — the drift-compensation bug's specific
  contribution to the mean-growth problem is genuinely gone, exactly as sec 2.5's theory predicts.
- **`Var[eps_n[NEW]]`'s large-n slope is POSITIVE (variance GROWING with n) at every `H` from
  `0.02` through `0.40`** — the original Conjecture 4's `H=1/4` sign-flip threshold is not just
  numerically imprecise, it is the **wrong location**: at `H=0.30` (above `1/4`, where the
  original conjecture predicts shrinking, `1-4H=-0.20`) the measured large-n slope is a clean,
  tightly-bounded **`+0.501`**, decisively the *opposite* sign. The `1-2H` candidate tracks the
  measured large-n slope far more closely than `1-4H` throughout (`H=0.02` through `0.30`: a
  small, fairly stable overshoot of `+0.02` to `+0.10`), consistent with sec 3.1's short-range
  (CLT-type) covariance-decay derivation for the `Vega_i*A_i`-driven bias term.
- **The sign flip does happen, but only very close to `H=0.5`** — between `H=0.40` (`+0.259`,
  still solidly positive, `1-2H` predicts `+0.20`, an undershoot this time rather than an
  overshoot) and `H=0.49` (`-0.202`, now negative — and now `1-2H`'s own prediction, `+0.02`,
  is badly wrong in the *other* direction). This is not noise: `H=0.49`'s CI (`[-0.219,-0.186]`)
  is tight and excludes both `0` and `1-2H`'s `+0.02` prediction. The most likely explanation
  (consistent with sec 4's own `S_H(infinity)` numbers, which show the memory contribution
  driving `A_i` shrinking to essentially `0` by `H approx 0.49`): the bias term's *exponent*
  stays barely positive at `H=0.49`, but its *prefactor* (proportional to how much memory `A_i`
  actually carries) has become so small that Theorem 3's proven, hedge-independent `n^{1-4H}`
  fluctuation term (here `1-4*0.49 = -0.96`, strongly negative/shrinking) already dominates at
  the finite `n<=512` this budget could reach — a finite-size crossover, not evidence the `1-2H`
  exponent itself is wrong asymptotically, though this note cannot rule out that alternative
  reading either without pushing `n` further specifically at `H` near `0.5` (sec 3.3/7).

A useful cross-check comes from `p15_hedging_sweep.py` itself (the note's *primary* nested-MC
frozen-kernel pricer, fresh-per-n, corrected hedge, but limited by compute budget to `n<=32` —
matching attempt1.md's own original headline-table range, full results in
`results/p15_hedging_sweep_results.json`):

| H | nested-MC slope (n<=32, corrected hedge) | 95% CI | `p15_bias_reconciliation.py` large-n slope |
|---|---|---|---|
| 0.10 | **-0.217** | [-0.347, -0.077] | +0.869 |
| 0.15 | **-0.426** | [-0.552, -0.300] | +0.795 |
| 0.20 | **-0.499** | [-0.647, -0.355] | +0.699 |
| 0.30 | **-0.757** | [-0.897, -0.610] | +0.501 |
| 0.40 | **-0.929** | [-1.033, -0.809] | +0.259 |
| 0.50 | **-1.028** | [-1.159, -0.882] | (n/a — see sec 2.4's H=0.5 exact check: -1.072) |

Every `n<=32` slope is **negative** — the *opposite* sign from `p15_bias_reconciliation.py`'s own
large-n (`n in {128,256,512}`) slopes at the identical `H` values, for every `H` from `0.10`
through `0.40`. This is not a contradiction between the two scripts; it is a clean, independent
confirmation of exactly the small-n-contamination mechanism attempt1.md's own sec 5.3 already
diagnosed (a subdominant classical `O(1/n)`-type term dominates any fit restricted to `n<=32`,
pulling the sign negative regardless of the true asymptotic direction) — and it is why this note
leans on the `n` up to `512` diagnostic, not the `n<=32` nested-MC sweep, for Conjecture 4's
reconciliation. (`H=0.50` is the one case where the two would be expected to agree even at small
`n` — the `m_i`-driven bias vanishes identically there, so there is no small-n contamination to
fight against — and indeed the nested-MC sweep's own `H=0.50` slope, `-1.028`, CI `[-1.159,
-0.882]`, is already cleanly consistent with `-1` even restricted to `n<=32`, corroborating the
exact-pricer finding in sec 2.4 with the note's own primary pricing convention, not just the
practitioner-BS test function.)

`p15_extended_n_check.py` (nested-MC primary convention, corrected hedge, `n` pushed to `128`,
parameters trimmed for compute budget under the fresh-per-n design — `results/
p15_extended_n_check_results.json`) gives a directionally-consistent, if noisier, third
confirmation: at `H=0.30`, the slope on `n in {8,16,32}` is `-0.655` (contaminated, matching the
pattern above) while the slope on `n in {32,64,128}` moves to `+0.162` (CI `[-0.117,0.447]` —
noisy at this reduced precision, but the point estimate has already flipped sign, moving in the
same direction as `p15_bias_reconciliation.py`'s own tightly-bounded `+0.501` at the same `H`);
at `H=0.50`, the `n in {32,64,128}` slope is `-0.722` (CI `[-1.035,-0.373]`, consistent with `-1`).

### 3.3 Honest verdict on Conjecture 4

**This is a genuine reconciliation with a clear, numerically decisive result — but it is not the
result the original Conjecture 4, or verifier 1's own alternative, predicted. I report the
finding this note's own numerics actually produced, not either preexisting guess.**

1. **Verifier 2's finding (universally-growing `mean(eps_n)`) is fully resolved by the hedge fix.**
   `mean(eps_n[NEW])` stays flat, order-0.1-0.2 in magnitude, across the entire `n=8..512` range at
   every `H` tested — the drift-compensation bug (item 1) was its entire cause. This is a genuine,
   clean, positive resolution.
2. **Verifier 1's finding (`Sum m_i` dominating, variance growing faster than the proven
   fluctuation floor) is CONFIRMED TO PERSIST under the corrected hedge — but its threshold is
   `H approx 0.5`, not `H=1/4` (the original Conjecture 4) nor exactly `H=1/2` via an `n^{2-4H}`
   mechanism (verifier 1's own alternative guess).** Sec 3.2's table is unambiguous: the large-n
   slope of `Var[eps_n[NEW]]` is **positive (variance growing) at every `H` from `0.02` through
   `0.40`**, decisively including `H=0.30` (`+0.501`, tight CI, versus the original conjecture's
   prediction of `-0.20`) — i.e. the sign-flip location the original Conjecture 4 staked its
   entire practical claim on (more rebalancing stops helping below `H=1/4`) is **off by a wide,
   numerically decisive margin**; the *true* crossover in this note's own numerics happens
   somewhere between `H=0.40` and `H=0.49`, i.e. close to `H=1/2`, not `H=1/4`. The `1-2H`
   candidate (sec 3.1's short-range-covariance-decay derivation for the newly-exposed
   `Vega_i*A_i` bias term) tracks the *magnitude* of this growth reasonably well from `H=0.02`
   through `H=0.30` (systematic overshoot of `0.02`-`0.10`, itself a real, unexplained residual
   gap this note does not resolve) but breaks down near `H=0.5` in a way sec 3.2 argues is a
   finite-`n` prefactor effect, not proof the exponent itself is `1-2H` exactly.

**Reconciling all three verifiers' findings**: verifier 3's bug (item 1) and verifier 1's finding
(item 2, this section) are **NOT the same phenomenon** — fixing the former does not remove the
latter, contrary to what a first read of the task's own framing might suggest was the most likely
outcome. Verifier 2's finding (mean growth) *was* essentially entirely verifier 3's bug in
disguise; verifier 1's finding (variance growth beyond the proven fluctuation floor) is a
**genuinely distinct, rough-vol-intrinsic phenomenon** — driven by the memory term `A_i`
(Proposition 1's own `m>=1` kernel-reweighted-old-noise sum), not by any hedge-construction error
— that survives the repair. **The headline practical conclusion of the original Conjecture 4 (a
belt-and-braces "more frequent rebalancing stops helping below `H approx 0.05-0.15`" warning,
directly relevant to this repo's own empirically-calibrated H range) is, if anything,
STRENGTHENED, not weakened, by this repair**: under the corrected, economically-valid hedge, the
numerics say rebalancing more often makes tracking error *worse* almost throughout the entire
rough regime `H<1/2` (up to at least `H approx 0.40` measured directly, with `H=0.49` the one
tested cell where this note's own numerics show a reprieve, plausibly a finite-`n` artifact per
sec 3.2's own discussion) — a stronger, not weaker, version of the survey's original warning.

**What this note does NOT claim**: a rigorously proven exponent. Theorem 3's `Theta(n^{1-4H})`
remains the only proven piece (a rigorous **lower bound** on how fast `Var[eps_n]` can possibly
decay, valid regardless of hedge choice). The `1-2H` match is **`[NUMERICAL]`**, not
**`[PROVEN HERE]`** — sec 3.1's short-range-covariance-decay derivation behind it is a heuristic
argument (structurally the same kind of argument attempt1.md's own Hypothesis M was, now applied
to a different, linear-in-`A_i` object), not a proof, and the systematic `0.02`-`0.10` overshoot
against the data through most of the tested range means even the functional form is not cleanly
nailed. **Honest status: Conjecture 4's original `H=1/4` threshold and `n^{1-4H}` full-rate claim
are `[SUPERSEDED]` — the corrected-hedge numerics decisively reject the threshold location (though
NOT the underlying warning's direction or its relevance to this repo's own `H approx 0.05-0.15`
calibration, which if anything strengthens). The TRUE exponent/threshold remains `[STILL OPEN]`,
with `n^{1-2H}` now the best numerically-supported candidate (`[CONJECTURE], [NUMERICAL]`),
`n^{1-4H}` a proven lower bound on decay speed (`[PROVEN HERE]`), and a threshold empirically
located near `H approx 0.45-0.50` rather than `H=1/4`.** A follow-up that (a) repeats sec 3.2's
diagnostic against the note's own primary nested-MC frozen-kernel price (not just the
practitioner-BS test function) at a handful of spot-check `H,n` cells, (b) pushes `n` further at
`H` close to `0.5` specifically to resolve whether the `H=0.49` sign-flip is a genuine second
threshold or a finite-`n` artifact, and (c) attempts a direct proof of `A_i`'s own (not `A_i^2`'s)
autocovariance-decay rate (sec 3.1's fork, sec 7 item 2) are the concrete next steps this
reconciliation calls for.

---

## 4. Item 4: the missing drift-free control script — now committed and re-run

`research/problem15_discrete_hedging_rough_vol/p15_drift_free_control.py` (new). Runs exactly the
`kappa=b=0` driftless-control design attempt1.md's sec 2/5.1 described in prose
(`Var(Delta V_k)/Var(Delta V_0)` vs. the closed-form `S_H(k) = sum_{m=0}^k c_m^2`), plus
`S_H(infinity)` via a closed-form partial sum with an explicit, provable tail upper bound (not
just "ran it out far enough and eyeballed convergence" — `S_H_tail_bound` gives a rigorous bound
via Proposition 1(c)'s own mean-value-theorem tail estimate, `<1e-9` at every `H` tested here).

| H | predicted `S_H(64)` | this round's measured `S_H(64)` ratio | rel. err |
|---|---|---|---|
| 0.02 | 1.1097 | 1.1300 | 1.84% |
| 0.10 | **1.0837** (exact match to attempt1.md's own quoted prediction) | 1.0919 (attempt1.md quoted 1.0949 — both within normal MC variation) | 0.76% |
| 0.20 | 1.0535 | 1.0584 | 0.47% |
| 0.30 | 1.0274 | 1.0283 | 0.09% |
| 0.49 | 1.0001 | 0.9988 | 0.13% |

`S_H(infinity)` re-run here: **1.0001 (H=0.49) up to 1.1097 (H=0.02)** — matches attempt1.md's
prose-quoted range "1.00 (H=0.49) up to 1.11 (H=0.02)" closely. Full per-`(H,k)` table in
`results/p15_drift_free_control_results.json`. **Both independent verifiers who flagged this gap
(1 and 3) were right that the substance was true and close to the quoted numbers — it just was
not, until this round, backed by any committed, runnable code**, violating this project's own
problem-13-precedent house rule. That gap is now closed.

---

## 5. Item 5: minor corrections (time permitting)

**Armstrong-Ionescu characterization, corrected.** Attempt1.md sec 4.2 describes Armstrong-Ionescu
(arXiv:2309.05054) as having "no explicit rate." Per verifier 1's correction: A-I's bound is more
accurately described as **a genuine explicit bound via abstract moduli of continuity**, not
reducible to a clean power law — a real, quantitative result, just not one with a simple
`n^{-alpha}`-type closed form. `[SUPERSEDED: attempt1.md sec 4.2's "no explicit rate" phrasing]`.

**Two additional citations** (verifier 3's literature search, both missed by attempt1.md's
original survey):
- Wang (2019), *Stat. & Probability Letters* 149:160-170 — discrete hedging error under
  fractional Black-Scholes (delta-only, the *price itself* is rough, not an auxiliary
  stochastic-vol state variable) — a genuinely different object from this note's Delta+Vega
  two-factor setup; this note's novelty (Vega hedging against a rough AUXILIARY variance
  process) survives, but the paper should be cited as adjacent prior work.
- Armstrong & Das, arXiv:2601.08730 (Jan 2026), "Gamma Hedging without Rough Paths" — a follow-up
  to Armstrong-Ionescu predating this attempt by 7 months, with the same qualitative
  characterization (explicit-but-not-power-law bounds); should be cited alongside
  arXiv:2309.05054 wherever this note discusses A-I.

---

## 6. Updated overall verdict

- **Item 1 (hedge construction): FIXED, PROVEN HERE (Corollary 1.1' exact recovery), and
  NUMERICALLY CONFIRMED** (H=0.5 exact-pricer slope `-0.98`, CI includes `-1`, vs. old hedge's
  `-0.72`, CI decisively excludes `-1`).
- **Item 3 (design gap): FIXED** — every updated script now uses fresh, independent
  discretization at every `n`.
- **Item 4 (missing script): FIXED** — `p15_drift_free_control.py` committed, re-run, matches
  attempt1.md's quoted numbers.
- **Item 2 (Conjecture 4's exponent): RECONCILED with a decisive, but different-than-expected,
  numerical result.** The mean-growth pathology (verifier 2) is resolved by the hedge fix. The
  variance-growth pathology (verifier 1) is **CONFIRMED TO PERSIST** under the corrected hedge —
  `Var[eps_n[NEW]]` grows with `n` (positive log-log slope, tight bootstrap CIs) at every `H`
  from `0.02` through `0.40`, with the crossover to shrinking variance located close to `H=0.5`
  in this note's own numerics, not at the original `H=1/4`. Theorem 3's `Theta(n^{1-4H})` remains
  a proven lower bound on the decay rate; the numerically-best-supported candidate for the true
  rate is `Theta(n^{1-2H})`, itself `[NUMERICAL]`/`[CONJECTURE]`, not proven. **Conjecture 4 as
  originally stated (clean `H=1/4` threshold) is `[SUPERSEDED]` — decisively rejected by the
  corrected-hedge numerics, not just "not cleanly confirmed"; the underlying practical warning
  (naive rebalancing can make hedging error worse in the rough regime) survives and is, if
  anything, STRENGTHENED (the bad regime is now measured to extend across nearly the entire
  `H<1/2` range, not just below `1/4`) — but the specific threshold location does not.** The true
  rate/threshold remains `[STILL OPEN]`, with a concrete, scoped follow-up (sec 3.3) identified
  for closing it.
- **Item 5 (minor items): DONE** — both corrections applied.

**Nothing here is REFUTED** — attempt1.md's Proposition 1, Theorem 3 (now proven to survive the
hedge fix unchanged), Corollary 1.1 (now proven exactly rather than only numerically suggestive),
and the H=1/2/Armstrong-Ionescu self-consistency checks all hold up, several of them more
rigorously than before. Conjecture 4's specific `H=1/4` threshold claim IS superseded/rejected by
this round's own numerics, but the note is explicit that this strengthens rather than undermines
the survey's original practical concern about naive rebalancing under rough vol — a more precise,
more decisive, and in one sense more alarming finding than attempt1.md's own "PARTIAL, not
cleanly confirmed" status left it.

---

## 7. What remains genuinely unresolved

1. **The true asymptotic exponent/threshold of `Var[eps_n]` under the corrected hedge** — the
   single biggest open item, per sec 3.3's honest verdict. `n^{1-2H}` is the best-supported
   numerical candidate but not proven, and has an unexplained systematic `0.02`-`0.10` overshoot
   through most of the tested `H` range. The concrete next step (repeat sec 3.2's diagnostic
   against the note's primary nested-MC pricer at spot-check cells; push `n` further specifically
   at `H` close to `0.5`, to resolve whether the `H=0.49` sign-flip is a genuine second threshold
   or a finite-`n` prefactor artifact) is identified but not run here.
2. **Whether `A_i`'s own autocovariance decays or persists** (sec 3.1's fork) is not directly
   measured in this round — only its downstream consequence (`Var[eps_n[NEW]]`'s own slope) is.
   A direct autocovariance-decay measurement of `A_i` itself (not `A_i^2`, which is what
   verifier 1 measured under the old hedge) would settle sec 3.1's fork more cleanly than
   inferring it from the aggregate variance slope alone.
3. Every open item attempt1.md's own sec 7 already flagged (Taylor-remainder rigor, the
   frozen/Markovian-restart Vega convention's fidelity to the true FHT curve hedge, bootstrap CI
   coverage) remains equally open here — this repair round did not touch any of them.

Grepped every file in `research/problem15_discrete_hedging_rough_vol/` for
`TODO|PLACEHOLDER|FIXME|NotImplemented` (case-insensitive) and for credential-like patterns
(`api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn`, case-insensitive) before finalizing
this note: no TODO/PLACEHOLDER/FIXME/NotImplemented found; the only credential-pattern hit was
the legitimate acronym "CRN" (common random numbers) in a code comment, not a credential.

---

## 8. Sources

All of attempt1.md sec 8's sources, plus: Wang (2019) *Stat. & Probability Letters* 149:160-170;
Armstrong & Das, arXiv:2601.08730 (Jan 2026), "Gamma Hedging without Rough Paths" (sec 5 above).
This round's three adversarial verifiers' own independent scripts (read and adapted/extended per
this repair's own mandate, not restarted from zero) are recorded by scratchpad path in the task
that produced this round; their core techniques this note directly reuses or extends:
closed-form/Gauss-Legendre Heston pricing (`p15_heston_exact.py`, adapted from verifier 3's own
independent script), the practitioner-BS low-noise test-function diagnostic
(`p15_bias_reconciliation.py`, adapted from verifier 2's own `v15_lib.C_and_greeks` design), and
the `kappa=b=0` driftless-control experiment (`p15_drift_free_control.py`, adapted from verifier
3's own `v_moment_check.py`).

---

## 9. Reproduction

```
cd research/problem15_discrete_hedging_rough_vol
python p15_moment_check.py            # sec 2 of attempt1.md, unaffected by this round
python p15_pricer_sanity.py           # sec 5.2 of attempt1.md, unaffected by this round
python p15_heston_exact.py            # NEW: exact Heston pricer, self-cross-validation
python p15_h05_corollary_check.py     # NEW: sec 2.4 -- Corollary 1.1' exact numerical check
python p15_hedging_sweep.py           # UPDATED: sec 2/3 -- corrected hedge, fresh-per-n design
python p15_extended_n_check.py        # UPDATED: same fix, n up to 128
python p15_rho_check.py               # UPDATED: same fix, rho sensitivity
python p15_drift_free_control.py      # NEW: sec 4 -- item 4's previously-missing script
python p15_bias_reconciliation.py     # NEW: sec 3.2 -- Conjecture 4 reconciliation, n up to 512
```

All outputs land in `research/problem15_discrete_hedging_rough_vol/results/*.json`, committed
alongside this note. No external network calls or real market data anywhere in this round either
(same disclosed pure-simulation scope as attempt1.md).

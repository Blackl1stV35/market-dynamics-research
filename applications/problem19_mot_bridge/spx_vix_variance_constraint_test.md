# Problem 19, applied bridge — round 3: does a real VIX quote tighten the SPX cliquet bound?

**Status: IN PROGRESS (skeleton committed early, per the round's output-management brief).**

Branch `applications/problem19-vix-logcontract-cost`, off round 2's
`applications/problem19-weekly-calendar` (tip `b748fb4`).

---

## 0. What this round does, in outline

Round 1 priced a 4-leg monthly SPX cliquet model-free from four real SPX marginals and got
`[-1.246%, +6.682%]` of notional — 9.06× a naive Black–Scholes estimate. Round 2 **refuted** the
hypothesis that more SPX marginals narrow that: the width grows like `sqrt(n_legs)` and a
confound-free refinement test found adding SPX slices changes the cliquet bound by `0`, with
forward-variance-type payoffs the single exception (`~4%`). Round 2's own closing recommendation
was therefore to test a **different kind** of information. This round does that, with real CBOE
VIX option quotes.

Sections filled in as the round proceeds:

1. §1 The identity, exactly, and the formulation decision (the piece the previous attempt got wrong)
2. §2 Date alignment: which VIX expiry, which SPX legs
3. §3 The VIX-implied law of the conditional log-contract
4. §4 The LP with the auxiliary state coordinate
5. §5 Feasibility: is the joint SPX/VIX problem solvable at all?
6. §6 The bound, side by side with rounds 1–2
7. §7 Sanity checks
8. §8 Honest audit
9. §9 Verdict

---

## 1. The identity, exactly, and the formulation decision

### 1.1 The CBOE identity, with its own day count

CBOE's VIX is, by construction, a strike-discretised replication of the 30-day **log contract** on
SPX. Writing `V_W := VIX_W/100` and `tau := 30/365`, the replication identity behind the published
formula is

>     E^Q[ ln( S_E / F_{W,E} ) | F_W ]  =  -(1/2) V_W^2 tau ,      E := W + 30 calendar days.   (C)

Three points, each of which the round depends on:

- **The day count is exactly `30/365`.** CBOE's own formula uses `T = N_T / N_365` with `N_T` the
  *minutes* to expiry and `N_365 = 525,600`. On a **VIX monthly expiration date** the near-term SPX
  series has exactly 30 calendar days = 43,200 minutes left, so `T = 43200/525600 = 30/365` exactly
  and *no interpolation between two SPX series occurs at all*. That is not an approximation; it is
  why the VIX monthly expiry is placed on the Wednesday 30 days before an SPX third-Friday expiry.
- **It is a log-contract identity, not a realised-variance identity.** (C) holds for any
  semimartingale, jumps included, because the right-hand side is literally what the OTM SPX strip
  prices. The familiar reading `V^2 tau = E_W[∫σ² ]` is (C) **plus** an assumption that `S` is
  continuous. Nothing below assumes continuity.
- **It is CONDITIONAL.** An SPX marginal at `W` fixes `law(S_W)`; an SPX marginal at `E` fixes
  `law(S_E)`; neither says anything about the conditional law of `S_E` given `F_W`, which is all (C)
  reads.

In this bridge's forward-normalised coordinates `X_t := S_t / F(t)` (rounds 1–2 throughout), and
with deterministic rates/dividends so that `F_{W,E} = X_W · F(E)`, (C) becomes

>     E^Q[ ln X_E − ln X_W | F_W ]  =  −(1/2) V_W^2 tau  =:  Y_W .                             (C′)

### 1.2 Why "add VIX_W as another mixed-cone marginal" is the wrong move — provably

The interrupted previous attempt tried to add `law(VIX_W)` as an extra **unconditional coordinate**
in attempt 4's mixed cone `K = R^p_+ × {0}^q`. That is worthless here, and the theory says so twice:

- **attempt 4, Theorem 6.1 (the collapse theorem).** For `K = R^p_+ × {0}^q` and any `µ ∈ 𝒫^T_K`,
  `𝒮_K(µ) = 𝒮_{R^d_+}(µ)`. Attempt 4's own Remark 6.4(b) spells out the financial content: *"the
  martingale property of the VIX-type coordinates adds nothing to the model class once their vanilla
  curves are quoted."* Round 1 §8.2 then observed the collapse bit-identically on this very SPX data.
  Adding a second *marginal-constrained* coordinate is exactly the operation Theorem 6.1 says is
  free.
- **the object is the wrong type.** (C′) constrains a conditional expectation given `F_W`. An
  unconditional marginal of a new coordinate is a statement about `law(VIX_W)` in isolation and
  carries no coupling to `S_E | F_W` whatsoever. Bolting one onto the cone system encodes *none* of
  (C′).

### 1.3 The chosen formulation: an auxiliary state coordinate at `W`, tied by the chain cost

The repair keeps `VIX_W` but attaches it through (C′) instead of through a cone. **At date `W` the
state is the pair `(X_W, Y_W)`.** Since `σ(X_W, Y_W) ⊆ F_W`, taking `E[ · | X_W, Y_W]` of (C′) and
of the martingale property gives, for *every* model consistent with the quotes,

>     (M)  E[ X_E | X_W, Y_W ]           =  X_W
>     (L)  E[ ln(X_E / X_W) | X_W, Y_W ] =  Y_W
>     (N)  law(Y_W)                      =  ν   :=  the VIX-option marginal, pushed through v ↦ −(1/2)(v/100)² tau

**These are exact, not relaxations** — they are consequences of (C′) by the tower property, with no
Markov, continuity, or completeness assumption. All three are **linear** in the joint law of
`(X_W, Y_W, X_E)`, so the problem stays an LP. This is option (a) of the brief — a path-dependent
*chain cost* constraint, in this thread's own language — not option "another marginal".

**Why the log contract is a legal object in the proven theory.** `g(x_W, x_E) := ln x_E − ln x_W` is
a two-time-point chain cost that happens to split into single-maturity legs, i.e. it is a member of
**attempt 7's enlarged static class `Λ^T_µ`** (Definition 2.2: `λ_{t_i} ∈ C(R^d_+;R)` with
`µ_{t_i}(|λ_{t_i}|) < ∞` — no linear-growth requirement). Attempt 7's Remark 2.3 enlarged `Λ^T` to
`Λ^T_µ` for *precisely* this reason:

> *"A cost with quadratic growth cannot be superhedged by linear-growth vanillas alone… Financially
> this is the familiar statement that a variance swap is hedged with a power/log contract, i.e. a
> continuum of strikes (Carr–Madan), not with a finite book of linear-growth payoffs."*

So the dual instrument this round adds to the static book — a log contract at `W` and one at `E` — is
exactly the instrument `Λ^T_µ` was built to admit. Its price is finite here:
`µ_W(|ln|)` and `µ_E(|ln|)` are finite (§3), which is Definition 2.2's own admissibility test.

### 1.4 The one theorem that decides feasibility before any LP is solved

**Attempt 7, Lemma 2.4(i)** — *"a growth gauge is priced identically by every feasible model":*
`E^P[Φ] = ‖Φ‖_µ`, an **equality**, independent of `P`. Apply it to the gauge
`Φ = ±(ln x_E − ln x_W)`, whose maturities `W, E` are both in `T`:

>     E^P[ ln X_E − ln X_W ]  =  µ_E(ln) − µ_W(ln)   for EVERY P ∈ 𝒮(µ).                       (2.4i)

Now take unconditional expectations in (C′). The left side is (2.4i)'s left side; the right side is
`E[Y_W] = mean(ν)`. Therefore:

> **The mean of the VIX constraint carries exactly zero information about the transport plan.**
> It is not a constraint at all — it is a hard *consistency condition between two markets*,
> `mean(ν) = µ_E(ln) − µ_W(ln)`, which either holds or makes the joint problem infeasible.

This is the precise, theorem-backed version of the intuition that a VIX *future* alone cannot narrow
an SPX bound. It also tells us in advance where all of VIX's usable information must live: in the
**dispersion of `Y_W`**, i.e. in the shape of `ν` beyond its first moment — which is reachable only
through the auxiliary coordinate of §1.3, never through the mean.

It is worth noting the structural rhyme with round 1 §8.2. There, forward normalisation equalised
the marginal *means* and the supermartingale drift inequality was forced to bind, collapsing the
mixed cone onto the martingale cone. Here, the same normalisation makes the log-contract's
*unconditional* price a static-book object, and (2.4i) forces the mean of the VIX identity to bind.
Both are the same phenomenon at different levels: **anything the marginals already price cannot
constrain the plan.**

### 1.5 Two constraint modes, and one provable equivalence

Discretised, (M)+(L)+(N) are imposed in two nested strengths (`p19d_logcontract.py`):

| mode | log rows imposed | status |
|---|---|---|
| `per_l` | `E[ln(X_E/X_W) | Y_W] = Y_W` (one row per `ν`-atom) | exact (coarser conditioning); free of grid artefacts |
| `per_il` | additionally `E[ln(X_E/X_W) | X_W, Y_W] = Y_W` per cell, wherever the discrete grid can represent it | strictly stronger; the exact σ(X_W,Y_W) statement |

**Lemma 4.2 (below) shows `per_l` has the same value as the plain convex-order relaxation**
`ν ≤_cx law(ln(X_E/X_W))` on an `n_W·n_E`-variable LP — which is used as an independent cross-check
in §7. Both modes only ever impose a **subset** of the true constraints, so every number reported is
a valid **outer** bound on the true VIX-constrained band: any tightening found is a *lower* bound on
the true tightening.

## 2. Date alignment: the one exactly-alignable window in this snapshot

VIX monthly expiries sit 30 days before SPX third-Fridays, so the aligned pairs `(W, E = W+30d)` in
the committed 2026-08-22 snapshot are:

| VIX expiry `W` | `W + 30d` | is `E` an SPX slice used in round 1? | is `W` itself a quoted SPX expiry? |
|---|---|---|---|
| 2026-09-16 | **2026-10-16** | **yes — round 1's `T₂`** | **yes — `SPXW`, 270 live two-sided quotes** |
| 2026-10-21 | 2026-11-20 | no | no |
| **2026-11-18** | **2026-12-18** | **yes — round 1's `T₃`** | no |
| 2026-12-16 | 2027-01-15 | no | no |
| 2027-01-20 | 2027-02-19 | no | no |
| **2027-02-17** | **2027-03-19** | **yes — round 1's `T₄`** | no |
| 2027-03-17 | 2027-04-16 | no | no |
| 2027-04-21 | 2027-05-21 | no | no |

Three of round 1's own four cliquet dates are the far end of a VIX 30-day window. But (C′) needs an
SPX marginal at **both** ends, and this snapshot quotes SPX only out to ~a month of weeklies (round
2's 23 weekly slices), so only the **first** window is usable: `W = 2026-09-16`, `E = 2026-10-16`.
The other two are reported for context in §3.4 and are a concrete, quantified statement of what a
richer snapshot would buy.

### 2.1 The product, and how it compares to round 1

Round 1's cliquet observes `2026-09-18 / 2026-10-16 / 2026-12-18 / 2027-03-19`. This round moves the
**first observation two days earlier**, to `W = 2026-09-16`, and changes nothing else:

> **The product.** 4-period locally capped/floored cliquet,
> `Σ_{i=1..4} min(+5%, max(−5%, S(T_i)/S(T_{i−1}) − 1))`, on
> `2026-09-16 / 2026-10-16 / 2026-12-18 / 2027-03-19`.

Leg 2 is then exactly the CBOE 30-day window `[W, E]`, so the VIX constraint sits on a **single
adjacent chain link** and the chain decomposition applies with no cross-leg coupling. Everything is
reported against a **matched control**: the identical product, identical grids, identical solver,
with the VIX rows removed — so no comparison in §6 depends on the 2-day shift, on the grid change of
§4.1, or on the `SPXW`/`SPX` root change at leg 1. Round 1's own published band is quoted alongside
for continuity only.

## 3. The VIX-implied law of the conditional log-contract (`run_vix_diag.py`, `results/vix_diag_log.txt`)

### 3.0 What the formulation actually needs — a full marginal, not a futures level

The brief asked this to be reconsidered explicitly. §1.4 settles it: the **VIX futures level alone is
provably useless**, because a futures price is a statement about `E[VIX_W]`, one moment, and even the
*variance* moment `E[VIX_W²]` — which is what enters `mean(ν)` — is pinned by the SPX marginals via
attempt 7's Lemma 2.4(i). All usable information lives in `ν`'s **shape**, so the **full
Breeden–Litzenberger marginal of `VIX_W` is required**, and the stray draft's extraction layer
(parity → SVI → analytic BL → method-B replication → the `V = (VIX/100)² τ` transform) is reused
essentially verbatim as `p19d_vixmarg.py`. This is the one place where the interrupted attempt's
code was already right.

### 3.1 The VIX slice at `W = 2026-09-16`

| quantity | value |
|---|---|
| dte / `T` | 25 d / 0.068446 yr |
| VIX future `F_vix` (from put–call parity on 54 live pairs) | **17.4904** |
| implied discount `D` | 0.997103 |
| parity residual rms | 0.01458 VIX pts |
| SVI fit | 42 of 45 quotes; price rmse 0.0041 (**0.16 half-spreads**); **97.6% of model prices inside the quoted spread** |
| Durrleman `g` min | `+2.469e−01` — **butterfly-free**, no repair needed |
| quoted `k = ln(K/F_vix)` range | `[−0.154, +1.233]` |
| extracted density mass | 0.99999898 |

The fit quality is *far* better than the SPX side of round 1 (0.16 half-spreads here against 3.14 and
4.29 at round 1's two long SPX maturities). This is a small, tightly quoted surface.

### 3.2 Moments, and the sanity check that matters

| quantity | value | check |
|---|---|---|
| `E[VIX_W]` from the extracted density | **17.4889** | vs the futures price 17.4904 — **diff `−1.5e−03`**, i.e. `8.7e−05` relative |
| `sd(VIX_W)` | 6.1903 | |
| `E[VIX_W²]` | 344.1809 | |
| `sqrt(E[VIX_W²])` | **18.5521** | `≥ F_vix` by Jensen; convexity premium `+1.062` vol pts |
| `E[V_W] = E[(VIX_W/100)²]·τ` | 0.00282888 | the 30-day forward log-contract **variance** |
| `mean(ν) = −E[V_W]/2` | **−0.00141444** | the number (2.4i) must match |

The `E[VIX_W]` vs futures check is the sanity check the brief asked for and it passes to `1.5e−3` VIX
points. Spot VIX in the snapshot is 15.13 and the September future is 17.49 — the steep contango
round 1 §8.4 recorded (16.22 → 22.34 across the curve) is reproduced.

The **left** tail of the VIX density is extrapolation: quotes start at `k = −0.154`, i.e. `VIX ≈ 15.0`.
`E[VIX²]` is dominated by the **upside**, which is quoted out to `k = +1.233` (`VIX ≈ 60`), so this
particular moment is the well-supported one. See audit A3.

### 3.3 The SPX side of the same object

| slice | root | dte | `F` | `E[ln X]` | `w_log = −2E[ln X]` | log-contract vol |
|---|---|---|---|---|---|---|
| 2026-09-16 | `SPXW` | 25 | 7687.50 | `−0.00073264` | 0.00146527 | 14.631% |
| 2026-10-16 | `SPX` | 55 | 7712.83 | `−0.00209158` | 0.00418315 | 16.667% |
| 2026-12-18 | `SPX` | 118 | 7757.11 | `−0.00598324` | 0.01196648 | 19.246% |
| 2027-03-19 | `SPX` | 209 | 7833.74 | `−0.01246426` | 0.02492852 | 20.872% |

So `µ_E(ln) − µ_W(ln) = −0.00135894`, i.e. the SPX-implied 30-day **forward** log-contract variance
over `[W,E]` is `0.00271788`, or **18.1845 annualised vol points**.

### 3.4 The two windows this snapshot cannot use

For context (`V4`), the same extraction at the two other aligned VIX expiries:

| `W` | `E` | `F_vix` | `sqrt(E[VIX_W²])` | `E[V_W]` |
|---|---|---|---|---|
| 2026-11-18 | 2026-12-18 | 19.8790 | 23.7266 | 0.00462698 |
| 2027-02-17 | 2027-03-19 | 21.7477 | 26.6664 | 0.00584464 |

Both would land on round 1's legs 3 and 4 — which carry **34.4% and 49.2%** of round 1's total width
against leg 2's 16.4%. A snapshot with SPX weeklies at those two Wednesdays would therefore test the
same question with ~5× more of the product's uncertainty exposed to it. That is the single most
valuable extension this round can name.

## 4. The LP

*(to be written)*

## 5. Feasibility

*(to be written)*

## 6. The bound

*(to be written)*

## 7. Sanity checks

*(to be written)*

## 8. Honest audit

*(to be written)*

## 9. Verdict

*(to be written)*

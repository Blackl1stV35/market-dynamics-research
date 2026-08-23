# Problem 19, applied bridge — round 3: does a real VIX quote tighten the SPX cliquet bound?

Branch `applications/problem19-vix-logcontract-cost`, off round 2's
`applications/problem19-weekly-calendar` (tip `b748fb4`). Data: the committed 2026-08-22 CBOE
SPX + VIX snapshot used by rounds 1 and 2, unchanged.

---

## 0. What this round does, in outline — and the one-paragraph answer

> Round 2 refuted the hypothesis that more SPX marginals narrow a cliquet bound and asked for a
> **different kind** of information. This round tests real CBOE VIX option quotes. The formulation
> that stalled the previous attempt — "add `law(VIX_W)` as an extra mixed-cone marginal" — is
> provably worthless (attempt 4's Theorem 6.1). The correct object is a **conditional** log-contract
> identity, imposed by making the state at the VIX date the pair `(X_W, Y_W)`. A theorem
> (attempt 7's Lemma 2.4(i)) then says the identity's **mean** carries zero information about the
> plan, so a VIX *future* can never help; only the option surface can. It does: on the one 30-day
> window this snapshot aligns, the model-free band on that leg narrows **8.65%** and its lower
> endpoint **halves**, worth **1.41%** of the whole 4-leg product — about **a third** of the ceiling
> a perfectly known forward variance would give. All of it comes from one side of a two-sided
> convex-order sandwich; the textbook side (`VIX² ≤_cx` realised variance) turns out to be **exactly
> vacuous** on real data.

## 0.1 Outline

Round 1 priced a 4-leg monthly SPX cliquet model-free from four real SPX marginals and got
`[-1.246%, +6.682%]` of notional — 9.06× a naive Black–Scholes estimate. Round 2 **refuted** the
hypothesis that more SPX marginals narrow that: the width grows like `sqrt(n_legs)` and a
confound-free refinement test found adding SPX slices changes the cliquet bound by `0`, with
forward-variance-type payoffs the single exception (`~4%`). Round 2's own closing recommendation
was therefore to test a **different kind** of information. This round does that, with real CBOE
VIX option quotes.

1. §1 The identity, exactly, and the formulation decision (the piece the previous attempt got wrong)
2. §2 Date alignment: which VIX expiry, which SPX legs
3. §3 The VIX-implied law of the conditional log-contract
4. §4 The LP with the auxiliary state coordinate, and Lemmas 4.1–4.2
5. §5 Feasibility: is the joint SPX/VIX problem solvable at all?
6. §6 The bound, side by side with rounds 1–2
7. §7 Sanity checks
8. §8 Honest audit
9. §9 Verdict
10. §10 Reproducing this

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

So all of VIX's usable information must live in the **dispersion of `Y_W`** — the shape of `ν`
beyond its first moment — reachable only through the auxiliary coordinate of §1.3, never through the
mean.

**A precision worth stating, because it is easy to get backwards.** The quantity (2.4i) pins is
`E[V_W] = E[(VIX_W/100)²]·τ`, the forward **variance**-swap rate — *not* the VIX **futures** price,
which is `E[VIX_W]`. Those are different moments, and the futures price is *not* pinned by the SPX
marginals. Indeed, a VIX future plus the SPX marginals together determine
`Var(VIX_W) = E[VIX_W²] − (E[VIX_W])²` outright, which is real dispersion information. So the honest
statement is: **the 30-day forward variance-swap level carries nothing; a VIX future carries a
little; the VIX option surface carries the rest.** This round uses the whole surface, which subsumes
the future (and §7.5 checks that the extracted `ν` reprices it to `9×10⁻⁵` relative).

It is worth noting the structural rhyme with round 1 §8.2. There, forward normalisation equalised
the marginal *means* and the supermartingale drift inequality was forced to bind, collapsing the
mixed cone onto the martingale cone. Here, the same normalisation makes the log-contract's
*unconditional* price a static-book object, and (2.4i) forces the mean of the VIX identity to bind.
Both are the same phenomenon at different levels: **anything the marginals already price cannot
constrain the plan.**

### 1.5 What is actually solved

Two nested implementations, both in `p19d_logcontract.py`:

- **the three-index LP** (`leg_lp_vix`), over `law(X_W, Y_W, X_E)` with `(M)+(L)+(N)` imposed
  directly — the exact formulation, `n_W·m·n_E` variables. Its weaker conditioning `per_l`
  (`E[R | Y_W] = Y_W`) solves; its exact conditioning `per_il` (`E[R | X_W, Y_W] = Y_W`) does not, on
  the grids reached here (§8 A2);
- **the two-index sandwich LP** (`leg_lp_sandwich`), over the pair law only, imposing the two exact
  consequences of Lemma 4.2. This is what every number in §6 uses.

Both impose only a **subset** of the true constraint set, so every bound reported is a valid
**outer** bound on the true VIX-constrained band: any tightening found is a *lower* bound on the
true tightening.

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

## 4. The LP (`p19d_logcontract.py`, `p19d_grids.py`)

### 4.1 The chain decomposition survives a leg-local constraint

**Lemma 4.1 (leg-local constraints decompose). PROVEN.** Let the cost be a chain cost
`ξ = Σ_i f_i(x_{i−1}, x_i)` and let `𝒞` be any set of constraints that depends on `P` only through
the pair law `π_k := law(X_{k−1}, X_k)` of one leg `k`. Then

>     sup{ E^P[ξ] : P ∈ Mart(µ), P ∈ 𝒞 }  =  Σ_{i≠k} M_i  +  M_k^𝒞 ,

where `M_i := sup{E^π[f_i] : π ∈ Mart(µ_{i−1},µ_i)}` and `M_k^𝒞` is the same with `𝒞` imposed.

*Proof.* (≤) Round 1 §5.2: under any admissible `P` the tower property makes each `law(X_{i−1},X_i)`
a two-marginal martingale coupling, so `E^P[f_i] ≤ M_i`; and leg `k`'s pair law lies in `𝒞` by
hypothesis, so `E^P[f_k] ≤ M_k^𝒞`. Sum. (≥) Take an optimal `π_i` per leg (`π_k` optimal for the
constrained problem — the feasible set is a nonempty compact convex polytope, so the sup is
attained) and compose the disintegrations into a Markov chain from `µ_0`. Its time-`i` law is `µ_i`
by induction, it is a martingale, its leg-`k` pair law is exactly `π_k` and hence lies in `𝒞`, and its
value is `Σ_{i≠k} M_i + M_k^𝒞`. ∎

Everything below therefore prices legs 1, 3, 4 with round 1's untouched machinery and only leg 2 with
the VIX rows. No cross-leg coupling is introduced.

### 4.2 The two LP-representable consequences, and which one has teeth

`(M)+(L)+(N)` of §1.3 involve the three-index object `law(X_W, Y_W, X_E)` (implemented as
`leg_lp_vix`, `n_W·m·n_E` variables). Two **exact consequences** live on the much smaller two-index
pair law, and it turns out they are what matters. Write `R := ln(X_E/X_W)` and `m(u) := E[R | X_W=u]`.

> **Lemma 4.2 (the sandwich). PROVEN.** For every model consistent with the SPX marginals and the
> CBOE identity (C′),
>
>     law( m(X_W) )   ≤_cx   ν   ≤_cx   law( R ) ,       with all three means equal.
>
> *Proof.* Right: `E[R | F_W] = Y_W` with `law(Y_W)=ν`, so conditional Jensen gives
> `E[f(R)] ≥ E[f(Y_W)] = ν(f)` for convex `f` (equivalently, Strassen: `R` is a martingale increment
> above `Y_W`). Left: `m(X_W) = E[R|X_W] = E[E[R|F_W]|X_W] = E[Y_W|X_W]` is a *further* conditioning
> of `Y_W`, so `law(m(X_W)) ≤_cx law(Y_W) = ν`. Equality of means is (2.4i). ∎

Both are **linear** in the pair law once written as call-price dominance on a threshold grid `{a_k}`
with targets `C_k := ν((·−a_k)^+)`:

| side | constraint | LP form |
|---|---|---|
| right (`lo`) | `E[(R−a_k)^+] ≥ C_k` | one dense row per `a_k` |
| left (`hi`) | `Σ_i (m_i − a_k q_i)^+ ≤ C_k`, `m_i := Σ_j π_ij r_ij` | auxiliaries `s_{ik} ≥ m_i − a_k q_i ≥ 0`, `Σ_i s_{ik} ≤ C_k` |

plus the single mean equality. Each is a *subset* of the true constraint set, so **every bound below
is a valid outer bound**: the reported tightening is a lower bound on the true tightening.

**Financial reading of the left side, which is the one that binds.** It says: *the SPX model's own
`X_W`-conditional 30-day forward log-variance cannot be more dispersed across states of `X_W` than
the VIX option market says the forward variance is.* A model-free SPX bound is free to make the
conditional variance wildly state-dependent; the VIX smile forbids that. Note it is a genuinely
*joint* statement — nothing about `µ_W` and `µ_E` alone implies it.

### 4.3 The grid, and one artefact that had to be removed first

The left side compares `m(u)` with `ν`'s support, so it is only meaningful if the discretisation can
*represent* values of `m(u)` inside that support. On a **quantile** grid it cannot: the best `m(u)`
achievable at `u` is the concave envelope of `ln` over the `v`-grid, and in the sparse tail cells of a
quantile grid that envelope already sits at `−0.14` — an order of magnitude outside `ν`'s support
`[−0.056, −0.00052]`. The constraint is then **spuriously infeasible**, and the three-index `per_il`
formulation inherits the same defect.

`p19d_grids.log_uniform_grids` fixes it: one grid **uniform in `ln x`**, spanning the union of the
maturities' own `10⁻⁴` quantile ranges. Uniform spacing `h` bounds the artefact by `≈ h²/8` — at
`n = 128` over a log-range of 1.6 that is `2×10⁻⁵`, two orders of magnitude *inside* `ν`'s support.

Two nodes remain genuinely degenerate — the grid endpoints, where the martingale row admits only the
absorbing coupling and forces `m = 0`. They are **excluded from the left-side sum** (deleting a
nonnegative term only weakens the constraint, so the bound stays a valid outer bound); their combined
`µ_W` mass is `2.7×10⁻⁶`, reported at every grid size.

**The log-uniform grid also fixes the log moment**, which is what feasibility hangs on. Measured
30-day forward log-contract vol implied by the *discretised* SPX marginals (`results/vix_leg_log.txt`,
L0):

| `n` | log-uniform grid | round 1's quantile grid |
|---|---|---|
| 32 | 18.0843 | 25.6095 |
| 64 | 18.0818 | 22.5476 |
| 96 | 18.0819 | 21.1953 |
| 128 | 18.0819 | 20.4161 |
| 192 | 18.0819 | 19.5703 |
| 256 | 18.0819 | 19.1378 |
| **continuum** | **18.1845** | 18.1845 |

The quantile grid's own bias in this one moment is **1.0 to 7.4 vol points** and still 0.95 at
`n = 256` — larger than the entire SPX/VIX discrepancy this round is about. The log-uniform grid is
converged from `n = 64` and sits 0.10 vol points low (pure range truncation at `x ∈ [0.292, 1.485]`).

## 5. Feasibility: does the real joint SPX/VIX constraint admit a model at all?

This is the question §1.4 turned into a sharp one. `mean(ν)` must equal `µ_E(ln) − µ_W(ln)` *exactly*
— not approximately — or **no** model reproduces both markets. Equivalently, in annualised vol
points, the SPX-implied and VIX-implied 30-day forward log-contract variance must be the same number.

### 5.1 The measurement (`results/vix_diag_log.txt` V3, `results/vix_chain_log.txt` C3)

30-day forward log-contract volatility over `[2026-09-16, 2026-10-16]`, both sides, all in
annualised vol points:

| side | `ν`/marginal window | value |
|---|---|---|
| **SPX**, continuum SVI densities | — | **18.1845** |
| **SPX**, log-uniform LP grid, `n ≥ 64`, unrepaired | — | 18.0819 |
| **SPX**, log-uniform LP grid, `n = 96`, calendar-repaired (what the LP sees) | — | **18.1810** |
| VIX options, quoted `k` only | `k ∈ [−0.154, +1.233]`, VIX ∈ [14.99, 59.44] | **18.5067** |
| VIX options, `\|k\| ≤ 1.233` | VIX ∈ [11.22, 59.31] | **17.7760** |
| VIX options, `\|k\| ≤ 1.5` | VIX ∈ [11.22, 76.39] | 17.9554 |
| VIX options, `\|k\| ≤ 2.0` (base case) | VIX ∈ [11.22, 117.42] | **18.1905** |
| VIX options, `\|k\| ≤ 3.0` | VIX ∈ [11.22, 199.00] | 18.4009 |
| VIX options, `\|k\| ≤ 4.0` | VIX ∈ [11.22, 240.59] | 18.4490 |
| VIX options, unrestricted SVI extrapolation (continuum, `V1`) | VIX to 955 | **18.5521** |

*(the `k_cap` rows are the discretised `mean(ν)` the LP actually uses, `m = 24` atoms, from `C3`; the
last row is the continuum value from `run_vix_diag.py` V1. `C3` reports `LP feasible: False` on
every one of them.)*

**The exact constraint is infeasible at every one of these — the LP reports `Infeasible` in all
cases (`vix_chain_log.txt`, C3), exactly as Lemma 2.4(i) predicts it must unless the two numbers
coincide to machine precision.** But that is not a *measured* SPX/VIX inconsistency, because:

> **the SPX number 18.18 sits INSIDE the envelope the VIX extrapolation choices sweep out,
> `[17.78, 18.55]`.** Truncating the unquoted low-VIX tail pushes the VIX side up to 18.51;
> truncating the unquoted high-VIX tail pushes it down to 17.78. The two truncations move the level
> in opposite directions and the disagreement changes sign between them.

So: **SPX and VIX agree on the 30-day forward log-contract variance to within about ±0.4 vol points,
which is all this snapshot can resolve.** Guyon's puzzle is not visible in the first moment here.
(At `k_cap = 2.0` the two sides land `0.0095` vol points apart — `δ = −1.4×10⁻⁶` — which is a
coincidence of where the truncation happens to sit, not evidence of anything; the LP is still
infeasible there, because Lemma 2.4(i) demands *exact* equality, not near-equality.)
What is left to test is exactly what §4.2's sandwich tests — the *shape*.

That is a genuinely informative negative on Guyon's puzzle at *this* data quality: the famous
SPX/VIX joint-calibration obstruction is not visible in the first moment at all. What is left to
test is exactly what §4.2's sandwich tests — the *shape*.

### 5.2 The protocol this forces, stated plainly

Because the LP's mean row is an equality, `ν` is rescaled onto the LP's own discrete SPX log moment
before every constrained solve:

- **`mult` (base case):** `y ↦ y · (m_disc / mean(ν))`. Preserves the coefficient of variation of the
  forward-variance law exactly — i.e. it keeps *all* the shape and none of the level.
- **`add` (robustness):** `y ↦ y + (m_disc − mean(ν))`. Preserves the centred law, hence the absolute
  variance.

At the base case (`k_cap = 2.0`) the factor is **0.9881** — a 1.2% level adjustment, of which about
half is the market gap and half is the grid's residual truncation. Every number in §6 is therefore
an answer to a well-posed question that does **not** depend on the level:

> **Does the SHAPE of the VIX-option-implied forward-variance law tighten the SPX cliquet bound?**

The level question is answered in §5.1 and is: *not resolvable at this data quality.*

## 6. The bound, side by side with rounds 1 and 2

### 6.1 Which side of the sandwich carries the information (`results/vix_leg_log.txt`, L2)

Leg `[W, E]` alone, `ν` rescaled by 0.9881, cap/floor ±5%:

| `n` | | unconstrained | `lo` only (`ν ≤_cx law R`) | `hi` only (`law m ≤_cx ν`) | both |
|---|---|---|---|---|---|
| 48 | inf | `−0.00134709` | `−0.00134709` | `−0.00044438` | `−0.00044456` |
| 48 | sup | `+0.01045667` | `+0.01045667` | `+0.01038486` | `+0.01038490` |
| 64 | inf | `−0.00190890` | `−0.00190890` | `−0.00087634` | `−0.00087592` |
| 64 | sup | `+0.01071493` | `+0.01071492` | `+0.01062065` | `+0.01062082` |
| 96 | inf | `−0.00208081` | `−0.00208070` | `−0.00096888` | `−0.00096738` |
| 96 | sup | `+0.01102116` | `+0.01102116` | `+0.01092584` | `+0.01092521` |
| 128 | inf | `−0.00206335` | `−0.00206335` | `−0.00102041` | `−0.00102125` |
| 128 | sup | `+0.01111674` | `+0.01111674` | `+0.01101829` | `+0.01101873` |

> **The right-hand inequality `ν ≤_cx law(ln(X_E/X_W))` is exactly vacuous on real data** —
> it reproduces the unconstrained bound to `≤ 1.1×10⁻⁷` at every grid size. This is not a bug: the
> *conditional mean* of a one-month log return is far less dispersed (`sd(ν) ≈ 0.0028`) than the log
> return itself (`sd ≈ 0.04`), so Strassen's side of the sandwich has an order of magnitude of slack.
> **All the information is in the left inequality**, `law(E[R|X_W]) ≤_cx ν`.

That is the round's central structural finding, and it is worth stating in words: *a VIX quote does
not usefully bound how dispersed the SPX return can be; it bounds how STATE-DEPENDENT the SPX
conditional variance can be.*

*(Numerical notes. (i) `both` differs from `hi`-only by `≤ 1.7×10⁻⁶`, occasionally with the wrong
sign for a nested constraint set. That is HiGHS's feasibility tolerance on a problem whose `lo` rows
are slack by orders of magnitude, not a modelling artefact; it bounds the precision of this table's
last column. (ii) The `n = 128` row is from a first pass; the committed script's sweep stops at
`n = 96` here because the `n = 128` `lo`/`hi`/`both` sextet is intermittently HiGHS-degenerate — it
solved in about 4 minutes on one pass and had not finished in 10 on another, with identical inputs.
Every figure that appeared on both passes reproduced bit for bit.)*

### 6.2 Leg `[W, E]`: grid convergence (`results/vix_leg_log.txt`, L3)

| `n` | unc inf | unc sup | unc width | VIX inf | VIX sup | VIX width | tightening |
|---|---|---|---|---|---|---|---|
| 32 | `−0.00152190` | `+0.00851597` | 0.01003787 | `−0.00044297` | `+0.00848387` | 0.00892684 | 11.07% |
| 48 | `−0.00134709` | `+0.01045667` | 0.01180376 | `−0.00044456` | `+0.01038490` | 0.01082946 | 8.25% |
| 64 | `−0.00190890` | `+0.01071493` | 0.01262384 | `−0.00087592` | `+0.01062082` | 0.01149674 | 8.93% |
| 96 | `−0.00208081` | `+0.01102116` | 0.01310197 | `−0.00096738` | `+0.01092521` | 0.01189258 | 9.23% |
| 128 | `−0.00206335` | `+0.01111674` | 0.01318009 | `−0.00102125` | `+0.01101873` | 0.01203998 | 8.65% |

| 160* | `−0.00210165` | `+0.01117258` | 0.01327423 | `−0.00106140` | `+0.01106360` | 0.01212500 | 8.66% |

*\* the `n = 160` row comes from a first pass of the same script with a wider sweep (`results/`
carries the `n ≤ 128` rerun; the committed script stops at 128 for runtime — a single `n = 160`
sandwich solve took 285 s on one pass and over 15 minutes on another, an instance-dependent HiGHS
degeneracy). Every `n ≤ 128` figure reproduced bit for bit between the two passes.*

The effect is strongly **asymmetric**: the VIX constraint moves the **lower** endpoint by about half
its distance from zero (`−0.00206 → −0.00102` at `n = 128`, a 50% cut) and the upper endpoint by
under 1%. Financially that is exactly right — the cliquet's `inf` is attained by a model that makes
the conditional variance as *state-dependent* as the SPX marginals allow, and that is precisely what
the left-hand inequality forbids.

Converged reading, `n = 128`–`160`: **the model-free band on the `[W, E]` leg narrows by 8.65%,
from a width of 0.01327 to 0.01213 of notional.**

### 6.2b How much of the available room does the real `ν` use?

The same LP with a **point-mass** `ν` — i.e. "the 30-day forward variance is deterministic and equal
to the market level", the strongest statement any variance quote could make — gives, at `n = 96`
(`vix_leg_log.txt` L1):

| leg-2 band at `n = 96` | inf | sup | width | tightening |
|---|---|---|---|---|
| unconstrained | `−0.00208081` | `+0.01102116` | 0.01310197 | — |
| **real VIX `ν`** | `−0.00096738` | `+0.01092521` | 0.01189258 | **9.23%** |
| point-mass `ν` (the ceiling) | `+0.00131592` | `+0.01020216` | 0.00888624 | 32.18% |

So the real VIX option surface delivers **about 29% of the maximum tightening that any
forward-variance information could deliver** on this leg. The remaining 71% is the price of `ν`'s own
dispersion — the market genuinely does not know the forward variance, and a model-free bound has to
respect that.

### 6.3 The whole 4-leg cliquet (`results/vix_chain_log.txt`, C1)

One preliminary. On a grid uniform in `ln x` the far wings carry many nodes, and there the
independently fitted 118 d and 209 d SVI slices **cross in discrete convex order**, making leg 4's
martingale LP infeasible — exactly the failure round 1 §4.2 predicted would eventually appear and
round 2 §5 built the repair for. Round 2's `repair_calendar` (running pointwise maximum of the put
curves; mean-preserving, and it moves every marginal *outward* in convex order, hence widens the
band) is applied and reported (`C-1`):

| `n` | violations before | worst | after | max put increase | max total variation |
|---|---|---|---|---|---|
| 32 | 3 | `−1.93e−05` | 0 | `1.93e−05` | `1.43e−04` |
| 48 | 5 | `−1.88e−05` | 0 | `1.88e−05` | `1.81e−04` |
| 64 | 7 | `−1.95e−05` | 0 | `1.95e−05` | `1.98e−04` |
| 96 | 11 | `−1.96e−05` | 0 | `1.96e−05` | `2.00e−04` |
| 128 | 15 | `−1.96e−05` | 0 | `1.96e−05` | `2.37e−04` |

The repair is `2×10⁻⁵` of forward-normalised put price — about `0.15` SPX index points, far inside
any quoted spread — and it is applied identically to the control and the constrained run.

**The band** (matched control vs VIX-constrained; both on the identical repaired grids):

| `n` | control inf | control sup | control width | VIX inf | VIX sup | VIX width | tightening |
|---|---|---|---|---|---|---|---|
| 32 | `+0.01709994` | `+0.03394289` | 0.01684295 | `+0.01759984` | `+0.03391331` | 0.01631347 | 3.14% |
| 48 | `−0.00048823` | `+0.03272568` | 0.03321391 | `+0.00039074` | `+0.03259644` | 0.03220570 | 3.04% |
| 64 | `−0.00873937` | `+0.04385042` | 0.05258979 | `−0.00792699` | `+0.04371550` | 0.05164248 | 1.80% |
| 96 | `−0.00974508` | `+0.06406411` | 0.07380919 | `−0.00851614` | `+0.06398955` | 0.07250569 | 1.77% |
| 128 | `−0.01144911` | `+0.06332555` | 0.07477466 | `−0.01047227` | `+0.06324815` | 0.07372041 | **1.41%** |

> ### The headline numbers
>
> **On the 4-period ±5% SPX cliquet with observations 2026-09-16 / 10-16 / 12-18 / 2027-03-19, the
> real CBOE VIX option surface at the one aligned 30-day window narrows the model-free band from
> `[−1.145%, +6.333%]` to `[−1.047%, +6.325%]` of notional at `n = 128` — a width reduction of
> `1.05×10⁻³` of notional, or 1.41% of the band.** On \$10m notional: a \$748k spread becomes a
> \$737k spread, \$10.5k narrower.
>
> **Undiluted, on the single leg the VIX quote actually constrains, the band narrows by 8.65%** and
> the lower endpoint by 50% (§6.2).
>
> Round 1's own published band on its (2-days-different) chain was `[−1.246%, +6.682%]`, width
> `0.0792`, at `n = 320` on a quantile grid. The control here is on a coarser effective grid and is
> **not converged** (widths 0.0738 → 0.0748 from `n = 96` to `128`, still climbing). The *ratio* is
> the stable quantity, and it is diluted by exactly the mechanism §6.3 predicts.

### 6.4 Where the tightening goes — leg attribution at `n = 128` (`C2`)

| leg | period | control width | VIX width | tightening |
|---|---|---|---|---|
| 1 | spot → 2026-09-16 | **0.00000000** | 0.00000000 | 0.00% |
| 2 | **2026-09-16 → 2026-10-16** | 0.01220211 | 0.01114786 | **8.64%** |
| 3 | 2026-10-16 → 2026-12-18 | 0.02542163 | 0.02542163 | 0.00% |
| 4 | 2026-12-18 → 2027-03-19 | 0.03715092 | 0.03715092 | 0.00% |

Legs 3 and 4 are **bit-identical** between the two runs, as Lemma 4.1 requires — the VIX rows touch
only leg 2. Leg 1's width is exactly zero, reproducing round 1's own §8.2b / round 2's K3 degenerate
check on this chain. Leg 2 carries only **16.3%** of the total width, which is precisely why an
8.64% narrowing of it shows up as 1.41% of the whole: `0.163 × 8.64% = 1.41%`. **The dilution is
arithmetic, not a weakness of the constraint.**

### 6.5 The ceiling, on the whole product (`C0(b)`)

Replacing `ν` by a point mass — "the 30-day forward variance is deterministic" — gives, at `n = 96`,
a band `[−0.00650, +0.06332]`, width 0.06982, i.e. **5.41%** tightening of the 4-leg band. The real
VIX surface delivers **1.77% of a 5.41% ceiling — about 33% of everything a perfect
forward-variance quote at this one date could ever buy.**

## 7. Sanity checks

### 7.1 The degenerate check the theory predicts — and it passes exactly (`vix_leg_log.txt`, L1)

§1.4 claims, on the strength of attempt 7's Lemma 2.4(i), that **the mean of the VIX identity carries
zero information about the transport plan**. The machine test: replace `ν` by a **single atom at its
own mean**, so that `(N)` says nothing except the mean, and re-solve. At `n = 96`:

| | unconstrained | 3-index `per_l` with a one-atom `ν` | difference |
|---|---|---|---|
| sup | `0.011021163336` | `0.011021163336` | `−1.0×10⁻¹⁶` |
| inf | `−0.002080810321` | `−0.002080698701` | `+1.1×10⁻⁷` |

**Machine precision on the sup, LP tolerance on the inf.** The theorem is confirmed on real data.

*(The sandwich LP is deliberately **not** invariant under this substitution, and must not be: a
one-atom `ν` says the forward variance is DETERMINISTIC, which is the strongest thing a VIX quote
could ever say and makes the left-hand inequality maximally binding. §7.2 turns that into the second,
opposite degenerate check.)*

### 7.2 Bracketing the sandwich: a vacuous `ν` and a point-mass `ν` (`vix_chain_log.txt`, C0)

The sandwich must (i) do **nothing** when `ν` is so dispersed that both inequalities are slack, and
(ii) bite **hardest** when `ν` is a point mass. On the 4-leg chain at `n = 96`:

| `ν` | inf | sup | width | vs control |
|---|---|---|---|---|
| control (no VIX rows) | `−0.00974508` | `+0.06406411` | 0.07380919 | — |
| **vacuous** (2 atoms at 50× and 1/50× the mean) | `−0.00974373` | `+0.06406411` | — | inf `+1.35e−06`, sup `−1.87e−09` |
| real VIX `ν` | `−0.00851614` | `+0.06398955` | 0.07250569 | −1.77% width |
| **point mass** (deterministic forward variance) | `−0.00649825` | `+0.06331864` | 0.06981689 | −5.41% width |

Both bracketing checks behave exactly as they must. The vacuous case returns the control to
`1.4×10⁻⁶` — LP tolerance, not a residual effect.

### 7.3 Why the left side bites, measured directly (`results/vix_checks_log.txt`, K2)

Take the **unconstrained** optimal leg-2 plans and read off the law of
`m(u) = E[ln(X_E/X_W) | X_W = u]` they imply (`n = 96`, chain grid, `µ_W`-mass-weighted):

| | 1% | 10% | 50% | 90% | 99% | `sd` | mean | worst convex-order violation vs `ν` |
|---|---|---|---|---|---|---|---|---|
| `m(u)`, **sup** plan | `−0.011698` | `−0.003186` | `−0.001101` | `−0.000941` | `−0.000909` | 0.001924 | `−0.0013584` | `+1.27×10⁻⁴` |
| `m(u)`, **inf** plan | `−0.017303` | `−0.004696` | `−0.000685` | `−0.000337` | `−4.9×10⁻⁵` | **0.004212** | `−0.0013585` | **`+5.55×10⁻⁴`** |
| `ν` | `−0.049790` | `−0.001944` | `−0.001108` | `−0.000874` | `−0.000786` | 0.002880 | `−0.0013584` | — |

This is the whole mechanism in one table.

- All three have the **same mean** — attempt 7's Lemma 2.4(i) again, now visible in the data.
- The **sup** plan's conditional log-mean is already *less* dispersed than `ν` (`sd` ratio 0.668);
  it violates the left-hand inequality only by `1.3×10⁻⁴`. So the constraint barely moves it.
- The **inf** plan's is *more* dispersed than `ν` (`sd` ratio **1.462**) and violates by
  `5.5×10⁻⁴`, **4.4× more**. Its 99th percentile of `m(u)` is `−4.9×10⁻⁵`, i.e. it wants states in
  which the next month's forward variance is essentially **zero** — which the VIX smile says never
  happens (`ν`'s largest atom is `−7.9×10⁻⁴`, VIX ≈ 11).
- Hence the 50% move in the lower endpoint and the <1% move in the upper one (§6.2). **The
  worst-case-low model for a capped cliquet is a model with wildly state-dependent conditional
  variance, and that is exactly the model a VIX quote rules out.**

### 7.4 LP duality gap (`results/vix_checks_log.txt`, K3)

Primal vs dual objective (`b_eq·y_eq + b_ub·y_ub`) on the constrained leg:

| `n` | sup primal | sup dual | gap | inf primal | inf dual | gap |
|---|---|---|---|---|---|---|
| 48 | `0.004715659498` | `0.004715659498` | `−3.45e−15` | `0.001849498716` | `0.001849498716` | `+1.35e−13` |
| 64 | `0.006929690351` | `0.006929690351` | `−7.78e−14` | `0.000577486000` | `0.000577484677` | `−1.32e−09` |
| 96 | `0.010247082961` | `0.010247082961` | `−1.06e−13` | `−0.000338772233` | `−0.000338772233` | `−1.89e−13` |

Strong duality holds to `10⁻¹³` on five of six solves and `1.3×10⁻⁹` on the sixth — the LP with the
VIX rows and their auxiliary variables is well posed. (Numbers differ from §6.2's because
`run_vix_checks.py` uses the four-maturity chain grid, unrepaired, not the two-maturity leg grid.)

### 7.5 Leg 1's width, and whether the VIX numbers are sane (K4, K5)

- **K4.** Leg 1 (spot → `W`) is a single-maturity European payoff and must have **zero** model-free
  width: `sup 0.003378650669`, `inf 0.003378649853`, width `8.2×10⁻¹⁰`. Round 1's §8.2b / round 2's
  K3 check reproduced on this chain (§6.4 reports it as exactly 0 at `n = 128`).
- **K5.** The extracted `E[VIX_W] = 17.48888` against the **quoted VIX future 17.49040** —
  `−8.7×10⁻⁵` relative. `sqrt(E[VIX_W²]) = 18.5521 ≥` the future, as Jensen requires. Spot VIX 15.13
  → September future 17.49 reproduces the contango round 1 §8.4 recorded. The base-case `ν` implies
  a 30-day forward vol of 18.19, right where §3.3's SPX side sits.

### 7.6 Sensitivity (`results/vix_chain_log.txt`, C4)

All at `n = 96` on the 4-leg product, `ν` rescaled to the SPX log moment throughout, against a
control width of 0.07380919.

**(a) Number of `ν` atoms `m`** — converged by `m = 24`:

| `m` | band | width | tightening |
|---|---|---|---|
| 4 | `[−0.00863121, +0.06404239]` | 0.07267359 | 1.539% |
| 8 | `[−0.00852192, +0.06401739]` | 0.07253931 | 1.720% |
| 12 | `[−0.00852898, +0.06400526]` | 0.07253424 | 1.727% |
| **24** (base) | `[−0.00851614, +0.06398955]` | 0.07250569 | **1.766%** |
| 40 | `[−0.00851559, +0.06399048]` | 0.07250607 | 1.766% |
| 64 | `[−0.00851576, +0.06398868]` | 0.07250444 | 1.768% |

**(b) VIX-smile extrapolation window** — the audit item A3 measurement:

| `k_cap` | `ν`'s VIX support | width | tightening |
|---|---|---|---|
| `[−0.154, +1.233]` — **quoted strikes only** | `[14.99, 59.44]` | 0.07224075 | **2.125%** |
| `\|k\| ≤ 1.233` | `[11.22, 59.31]` | 0.07223559 | 2.132% |
| `\|k\| ≤ 1.5` | `[11.22, 76.39]` | 0.07236691 | 1.954% |
| **`\|k\| ≤ 2.0` (base case)** | `[11.22, 117.42]` | 0.07250569 | **1.766%** |
| `\|k\| ≤ 3.0` | `[11.22, 199.00]` | 0.07261763 | 1.614% |
| `\|k\| ≤ 4.0` | `[11.22, 240.59]` | 0.07264099 | 1.583% |

> **This is the reassuring direction.** More extrapolation of the VIX wings makes `ν` *more*
> dispersed and the left-hand inequality *weaker*. The version built from **quoted strikes only**
> — no extrapolation at all — gives the **largest** tightening, 2.125%. So the base case's 1.766% is
> a **conservative** reading, and audit A3's concern bounds the effect from below, not above: the
> honest range across every extrapolation choice tested is **1.58% – 2.13%** on the product, i.e.
> **9.7% – 13.1% of the leg-2 width**.

**(c) `ν`'s own tail-quantile cut `u_tail`** — which sets `ν`'s support endpoints:

| `u_tail` | `ν`'s VIX support | width | tightening |
|---|---|---|---|
| `2×10⁻⁴` (base) | `[11.22, 117.42]` | 0.07250569 | 1.766% |
| `1×10⁻³` | `[11.72, 95.91]` | 0.07248993 | 1.787% |
| `5×10⁻³` | `[12.30, 67.91]` | 0.07242905 | 1.870% |
| `2×10⁻²` | `[12.90, 47.08]` | 0.07230366 | 2.040% |

Same direction and same message as (b): trimming `ν`'s tails strengthens the constraint, so the base
case is the conservative end. Across (b) and (c) together the tightening never leaves
**1.58% – 2.13%**.

**(d) Rescaling mode** (§5.2) — irrelevant, as it should be at a 1.2% level adjustment:

| mode | band | width | tightening |
|---|---|---|---|
| `mult` (preserves `ν`'s coefficient of variation) | `[−0.00851614, +0.06398955]` | 0.07250569 | 1.766% |
| `add` (preserves `ν`'s centred law) | `[−0.00851706, +0.06398974]` | 0.07250681 | 1.765% |

The two differ by `1.1×10⁻⁶` in width — below the LP tolerance floor of A8. **No conclusion in this
note depends on how the level mismatch of §5.1 is absorbed.**

### 7.7 What was NOT run

`run_vix_leg.py`'s sections **L4** (the three-index formulation, see A2) and **L5** (a forward-start
call battery on the same leg, the undiluted analogue of round 1 §8.3) were **not completed on any
pass** — the script never got past L3 before HiGHS stalled on one of the large sandwich solves
(§6.1 note (ii), A13). The undiluted measure of the effect that *is* available is §6.2's leg band
itself and §6.4's leg attribution; a payoff battery would have sharpened it but does not change any
claim made here.

## 8. Honest audit — everything that is wrong, weak, or unverified

**A1. Every reported bound is a RELAXATION of the true VIX-constrained problem, hence an OUTER
bound.** The exact statement is `law(E[R|F_W]) = ν`. What is imposed is Lemma 4.2's two-sided
convex-order sandwich, which is implied by it but does not imply it back. The three-index
`(M)+(L)+(N)` formulation of §1.3 *is* exact for the `σ(X_W,Y_W)` conditioning, but its stronger
`per_il` rows are not solvable on the grids reached here (A2). So the tightening reported is a
**lower bound** on the true tightening, and the bands are **outer** bounds on the true bands. In the
direction that matters — "does VIX information help?" — this is the conservative direction.

**A2. The three-index `(X_W, Y_W, X_E)` formulation is NOT delivered.** On the round-1 quantile grid
its `per_il` rows are spuriously infeasible (§4.3, min-`L1` slack `1.45×10⁻⁵` against
`|m_disc| = 2.3×10⁻³`); on the **log-uniform** grid the `u`- and `v`-grids coincide, so the two
extreme atoms are absorbing under the per-`(i,l)` martingale rows and no `y` in `ν`'s support is
representable there — HiGHS declares the model infeasible and the presolve-off retry did not
terminate (measured **> 9 minutes** at `n = 32, m = 24`, 24,576 columns, against **4 s** for the
two-index sandwich at the same `n`). The `per_l` rows (conditioning on `Y_W` alone) do solve on the
quantile grid and are exactly as slack as the `lo` side. **So the gap between "the sandwich" and
"the exact conditional law `law(E[R|F_W]) = ν`" is the single largest unquantified item in this
note.** Fixing it needs distinct `u`/`v` grids that are *both* fine in the sense of §4.3 — the two
requirements pulled against each other here and neither round-1's quantile grid nor a single shared
log-uniform grid satisfies both.

**A3. `ν` depends on extrapolation of the VIX smile — but the dependence runs the CONSERVATIVE way.**
VIX quotes span `k ∈ [−0.154, +1.233]`, i.e. `VIX ∈ [15.0, 60]`, and the left-hand sandwich
inequality binds near `ν`'s low-VIX end, which is not quoted. §7.6(b) measures this directly: more
extrapolation makes `ν` more dispersed and the constraint *weaker*, so the quoted-strikes-only `ν`
gives the **largest** tightening (2.125%) and the base case (1.766%) is conservative. The honest
range across all extrapolation choices is 1.58%–2.13% on the product. This does not remove the
sensitivity — a factor of 1.35 between the extremes is not nothing — but it does mean the headline
is not an artefact of extrapolating a wing.

**A4. The level question is unresolved, not resolved (§5.1).** SPX and VIX agree on the 30-day
forward log-contract variance only to `±0.4` vol points, and the sign of the disagreement flips
inside the VIX-wing extrapolation window. Every constrained number therefore comes from a
level-rescaled `ν`, and answers a shape question only.

**A5. Only ONE of the three aligned 30-day windows is usable.** The snapshot has no SPX quotes at
2026-11-18 or 2027-02-17 (§2), so legs 3 and 4 — which carry the great majority of the cliquet's
width — are untouched. The 4-leg tightening in §6.3 is therefore mechanically diluted by roughly
the leg-2 width share, and says nothing about what three VIX constraints would do.

**A6. The product is not literally round 1's.** The first observation moved 2 days (2026-09-18 →
2026-09-16) and changed root (`SPX` → `SPXW`, AM- vs PM-settled). Every comparison in §6 is against a
matched control on the identical chain, so no conclusion depends on this; but round 1's *published*
band is not directly comparable and is quoted for continuity only.

**A7. Round 1's audit items A1–A? are inherited wholesale.** The SVI fit is not inside the market at
the two long SPX maturities (3.14 and 4.29 quoted half-spreads rmse); the upside SPX wing above
`≈ +2.5σ` is model extrapolation; the snapshot is a single weekend pull; the SPX and VIX pulls are
2h55m apart (03:44:38 vs 06:39:10), which is itself a source of level disagreement in §5.1 that this
round cannot separate from a genuine one.

**A8. LP tolerance, not exact arithmetic.** Nested constraint sets occasionally invert by up to
`1.7×10⁻⁶` (§6.1). That bounds the resolution of any tightening claim below about `0.02%` of a
`0.013`-wide leg band. The claimed effects are two to three orders of magnitude larger, but small
sensitivity entries in §7 should be read with this floor in mind.

**A9. The chain decomposition under a leg-local constraint (Lemma 4.1) is proved here but not
independently verified against a full path-space LP**, as round 1 §5.2 did for the unconstrained
case. The proof is four lines and reuses round 1's own argument verbatim, and §6.4's bit-identical
legs 3 and 4 are a partial check, but the full cross-validation was not repeated.

**A10. The 4-leg control is NOT converged in `n`.** Widths run 0.0738 → 0.0748 from `n = 96` to
`128` and are still climbing (round 1 needed `n ≈ 320` on a *narrower* effective grid). The
log-uniform grid spans `x ∈ [0.045, 2.24]` — set by the 209-day marginal's `10⁻⁴` quantiles — so at
the same `n` it resolves the near-money region far more coarsely than round 1's quantile grid. Every
absolute 4-leg number in §6.3 is therefore provisional; the **ratios** (8.64% on the leg, and the
16.3% leg-share that dilutes it) are stable across `n = 96`–`160` and are what the verdict rests on.

**A11. The calendar repair is needed here and was not in round 1 (§6.3).** It is small
(`2×10⁻⁵` in forward-normalised put price, `≈0.15` index points) and conservative (it moves
marginals *outward* in convex order, widening the band), and it is applied identically to control
and treatment — but it is a modification of the market data, inherited from round 2 §5.1's own
justification.

**A13. HiGHS is intermittently degenerate on the large sandwich LPs, and it cost this round two
sections.** The identical model at `n = 128`–`160` solved in 55–285 s on one pass and had not
finished in 10–15 minutes on another, on the same machine with the same inputs. Consequently
`run_vix_leg.py`'s L4 and L5 were never reached, `results/vix_leg_log.txt` is the first pass's
output with a provenance header, and §6.1/§6.2's `n = 128` and `n = 160` rows come from that pass.
Everything that ran on more than one pass reproduced bit for bit, so this is a *coverage* limitation,
not an accuracy one — but it does mean the leg-level convergence table stops one grid earlier than
intended.

**A12. The `k_cap = None` (unrestricted SVI extrapolation) feasibility case was not solved.** Its
`ν` reaches `VIX ≈ 240` at the `2×10⁻⁴` tail quantile, and HiGHS's presolve-off path on the
resulting infeasible model did not terminate in 15 minutes. It is replaced by `k_cap = 4.0` in `C3`;
the uncapped `mean(ν)` is still reported (from `run_vix_diag.py`) and its qualitative message —
"more extrapolation ⇒ higher VIX-implied level" — is unchanged by the substitution.

## 9. Verdict

**Formulation: PROVEN-sound, and the previous attempt's conceptual error is located and fixed.**
A VIX quote is a *conditional* log-contract statement (C′), not an unconditional marginal. Adding
`law(VIX_W)` as an extra mixed-cone coordinate is worthless by attempt 4's Theorem 6.1 — the exact
collapse round 1 §8.2 already observed on this data. The repair is to make the state at `W` the pair
`(X_W, Y_W)` and tie the coordinates by the identity itself: `(M)+(L)+(N)` of §1.3, all three exact
consequences of (C′) by the tower property and all three linear. The log contract is a legal dual
instrument because attempt 7's `Λ^T_µ` (Definition 2.2, Remark 2.3) was enlarged precisely to admit
it, and Lemma 4.1 shows round 1's chain decomposition survives a leg-local constraint — verified
numerically by legs 3 and 4 coming out bit-identical (§6.4).

**A theorem-level negative, established before any computation.** By attempt 7's Lemma 2.4(i), the
log contract's *unconditional* price is a static-book object, so **the mean of the VIX identity
carries exactly zero information about the transport plan** — it is a hard SPX/VIX consistency
condition instead. Confirmed on real data to `1.0×10⁻¹⁶` (§7.1). The precision of §1.4 matters here:
what is pinned is the forward **variance-swap** level `E[VIX_W²]`, *not* the VIX **futures** price
`E[VIX_W]` — the future does carry a little (with the SPX marginals it fixes `Var(VIX_W)`), and the
option surface carries the rest.

**Genuine tightening, quantified, and not spun.**
- On the single leg the aligned VIX quote constrains, the model-free band narrows **8.65%**
  (0.01327 → 0.01213 of notional, converged over `n = 128, 160`), and the **lower endpoint halves**
  (`−0.00210 → −0.00106`).
- On the whole 4-leg cliquet the same effect is **1.41%** (`n = 128`) — arithmetic dilution:
  leg 2 carries 16.3% of the width, and `0.163 × 8.64% = 1.41%`.
- That is **≈ 33% of the ceiling** a perfectly known (deterministic) forward variance at that date
  would give (5.41% on the product, 32.2% on the leg).
- In money, on \$10m notional: a \$748k model-free spread becomes \$737k.

**The precisely-located structural finding, which is the round's main scientific content.** Of the
two exact LP-representable consequences of the identity (Lemma 4.2's sandwich
`law(E[R|X_W]) ≤_cx ν ≤_cx law(R)`):
- the **right** inequality — the textbook "VIX² is dominated in convex order by realised variance"
  necessary condition — is **exactly vacuous on real data**, reproducing the unconstrained bound to
  `≤ 1.1×10⁻⁷` at every grid size, because a one-month *conditional mean* is an order of magnitude
  less dispersed than the return itself;
- the **left** inequality carries **all** of the information. In words: **a VIX quote does not
  usefully bound how dispersed SPX can be; it bounds how STATE-DEPENDENT the SPX conditional variance
  can be** — and a model-free SPX bound's extremal models are exactly the ones that make conditional
  variance wildly state-dependent, which is why the lower endpoint moves so much and the upper one
  barely at all.

**Infeasibility, honestly.** The *exact* market-level constraint is infeasible at every extrapolation
choice, as Lemma 2.4(i) says it must be unless two independently measured numbers agree to machine
precision. But the disagreement is **not measurable** here: the SPX-implied 30-day forward
log-contract vol, 18.18, sits *inside* the `[17.78, 18.55]` envelope swept by the VIX-wing
extrapolation choices, and the sign of the disagreement flips within it (§5.1). All constrained
numbers therefore come from a level-rescaled `ν` (factor 0.9881) and answer a **shape** question.
Guyon's joint-calibration puzzle is not visible in the first moment at this data quality.

**A precisely-located new obstruction, for the next round.** The exact statement is
`law(E[R|F_W]) = ν`; what is imposed is the sandwich, which it implies but which does not imply it.
The three-index `(M)+(L)+(N)` LP *is* exact for the `σ(X_W,Y_W)` conditioning, but its `per_il` rows
were not solvable at usable `(n, m)` within this round (§8 A2). **The gap between "the sandwich" and
"the exact conditional law" is this round's single largest unquantified quantity**, and it is
bounded below by 0 and above by the 5.41% ceiling of §6.5. Closing it is the obvious next target,
alongside the concrete data ask: **SPX weekly quotes at 2026-11-18 and 2027-02-17**, which would put
VIX constraints on legs 3 and 4 — 84% of the product's width instead of 16%.

**What this says about the round-2 recommendation that motivated the round.** Round 2 refuted
calendar density and closed by asking for a *different kind* of information. The answer is now
quantitative: **a different kind of information does help where more of the same kind did not** —
8.65% on the leg it touches, against round 2's measured 0% for extra SPX marginals on the same
product — but it helps through a channel (conditional-variance dispersion) that no amount of
SPX-only data can reach, and it is limited by how much the VIX market itself does not know.

## 10. Reproducing this

Everything runs on `numpy` + `scipy` (HiGHS), no network, no seeds. Data is the committed
2026-08-22 CBOE snapshot under `data/` (`data/PROVENANCE.md`). In order, from
`applications/problem19_mot_bridge/`:

```
python run_vix_diag.py       # 3, 5.1     VIX slice, log moments, the SPX/VIX level gap
python run_vix_leg.py        # 6.1-6.2, 7.1  the leg-[W,E] computation (see A13: its L4/L5
                             #             sections were never reached; the committed
                             #             results/vix_leg_log.txt is a first pass, headered)
python run_vix_chain.py      # 5, 6.3-6.5, 7.2, 7.6  the 4-leg band, feasibility, sensitivity
python run_vix_checks.py     # 7.3-7.5    sanity checks
```

The pipeline is deterministic: `run_vix_chain.py` was run twice end to end (once before and once
after the `retry=False` change of A12) and every `C-1`/`C1` figure reproduced **bit for bit**.

New modules this round: `p19d_vixmarg.py` (VIX parity/SVI/Breeden–Litzenberger, carried over from
the interrupted attempt), `p19d_logcontract.py` (the `ν` extraction in the `V` coordinate, the
three-index `(M)+(L)+(N)` LP, the two-sided sandwich LP, the convex-order cross-check),
`p19d_grids.py` (per-maturity and log-uniform grids). Everything else is rounds 1–2's, unchanged.

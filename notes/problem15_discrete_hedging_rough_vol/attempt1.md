# Problem 15 — Discrete Delta+Vega hedging error under rough volatility: attempt 1

*Branch `attempts/problem15-discrete-hedging-rough-vol`. Written 2026-08-14, attacking
`papers/market_dynamics_survey_area10.md` §1's winning open problem: rigorously derive (prove or
refute) the rate of `Var[ε_n]` — discrete Delta+Vega hedging error, `n` = number of equally-spaced
rebalances over a fixed horizon — for the survey's own Volterra square-root ("rough Heston"-type)
variance process, already implemented in `p13_lib.py` (problems 6/13). The survey's own
EXPLICITLY UNPROVEN, self-generated conjecture: `Var[ε_n] = O(n^{1-4H})`, with a critical
threshold at `H=1/4` below which more frequent rebalancing does not reduce (and may increase)
hedging-error variance — inverting the classical Boyle-Emanuel "hedge more, do better"
prescription in exactly the `H≈0.05–0.15` regime this repo's own problem 2 calibrates for real
FX/XAUUSD/crypto volatility.*

**Status of every claim below is labeled** `[KNOWN]` (established literature, cited),
`[PROVEN HERE]` (self-contained argument in this note), `[PROVEN HERE, mod H#]` (rigorous modulo
an explicitly flagged hypothesis), `[CONJECTURE]` (stated, not proven, with numerical support
reported honestly), `[NUMERICAL]` (simulation evidence, real numbers, scripts committed in
`research/problem15_discrete_hedging_rough_vol/`). Awaiting adversarial verification per repo
process; nothing below should be upgraded to the survey/papers layer until then.

---

## 0. Verdict up front

**The survey's `O(n^{1-4H})` functional form and `H=1/4` threshold are CONFIRMED at the level of
the per-step second moment and — modulo one explicitly flagged, numerically-supported-but-not-
rigorously-proven hypothesis about cross-step covariance decay (Hypothesis M, §3.5) — at the
level of the total variance.** But the survey's own one-line heuristic derivation (`E[(ΔV)²] ~
Δt^{2H}` used directly, with the classical continuous-time stochastic-integral variance formula)
turns out to get the **exponent right for the wrong reason and the constant wrong outright**: the
actual repo convention for simulating `(RH)` (`p13_lib.py`'s Euler/left-point Volterra scheme,
vendored here) has a per-step noise variance that differs from the naive continuous-time
Itô-isometry heuristic by a factor of exactly `1/(2H)` — verified numerically to within Monte
Carlo noise at every `H` tested (§2, §5.1) — and the "memory" contribution from re-weighting
already-realized past noise (which the survey's heuristic does not mention at all, since a
Volterra process's increments are not i.i.d.) turns out to be genuinely the **same order** as the
"new noise" contribution the survey's heuristic considers, not negligible, contributing a
convergent, `H`-dependent multiplicative correction factor `S_H(∞) ∈ [1, 1.11]` (Proposition 1,
§2, verified numerically to 1–2% in a drift-free control, §5.1). Both corrections leave the
**exponent** `2H` per increment (`4H` per hedging-error term) unchanged — a genuine, non-trivial
finding, not assumed.

**The headline numerical hedging simulation is directionally consistent with the theory but does
not cleanly nail the predicted exponent at any `n`-range this budget could run, and I say so
honestly rather than force a match.** The measured log-log slope of `Var[ε_n]` vs `n` has the
**predicted sign** at every `H` tested except one noisy borderline case (`H=0.10`), and the
qualitative sign-flip near `H=1/4` is visible in the data (§5.3), but the **magnitude** is
contaminated in *two different, partially offsetting ways* that a targeted follow-up experiment
(§5.3.1) uncovered rather than assumed: at moderate `n≤32` a subdominant classical `O(1/n)` term
(present at every `H`, from the ordinary `Γ_SS` Gamma-hedging error, genuinely not yet negligible
when `4H` is close to `2`) makes the fitted slope *overshoot* (too negative); extending the grid
to `n≤128` shows the slope moving *toward* the prediction at `H=0.30` but moving *away* from it
at `H=0.50` — a real anomaly, most plausibly explained by nested-Monte-Carlo Greek-estimation
noise (accumulated over more rebalancing points as `n` grows, while `inner_reps` stays fixed)
*undershooting* the true decay rate at large `n`. **Neither effect is small enough, nor
understood quantitatively enough, for this note to claim a clean numerical confirmation of the
exponent — this is reported as a genuine, only-partially-diagnosed limitation, not resolved by
picking whichever `n`-window looks better.** **Verdict: CONFIRMED at the level of per-step moments
(§2/§5.1) and the exact `H=1/2` classical limit *analytically* (§4.1); PARTIAL at the level of the
total-`n` scaling rate — Theorem 3 (§3.4) is a real, rigorous result independent of any of this
numerical noise; Conjecture 4's full `O(n^{1-4H})` rate (conditional on Hypothesis M, §3.5) is
directionally supported (correct sign at 4/5 clean cells, correct qualitative threshold behavior)
but not tightly confirmed numerically, and I do not know, from this budget's numerics alone,
whether a cleaner run would land on `1-4H` or something close to it — that determination needs
the follow-up in §5.3.1's last paragraph.** Nothing is REFUTED.

---

## 1. Setup

### 1.1 The model, exactly as specified

Variance process (already implemented, `problems 6/13`, fetched here via
`git show attempts/problem13-pq-roughness-invariance:research/problem13_pq_roughness/p13_lib.py`
and vendored — unmodified except as noted — into `p15_lib.py`):

    (RH)   V_t = v0 + ∫_0^t K(t-s)(b - κ V_s) ds + ν ∫_0^t K(t-s) √V_s dW_s ,
           K(t) = t^{H-1/2} / Γ(H+1/2),   H ∈ (0, 1/2).

Price process, added here (survey's own suggestion, area10 §1, task step 2):

    dS_t/S_t = √V_t dB_t ,   dB_t = ρ dW_t + √(1-ρ²) dW_t^⊥ ,

`W^⊥` an independent Brownian motion, `W` the SAME process driving `V`. **`ρ` is an explicit
modeling parameter, not fitted** — swept at `ρ ∈ {-0.7, -0.3, 0}` (§5.4); the theory (§3.3) shows
the leading-order exponent does not depend on `ρ`'s sign or magnitude (only the subdominant
cross-term's prefactor does), and the numerics checks this directly rather than assuming it.

### 1.2 The hedge instruments, and the explicit approximation this note makes

The hedge is Delta (`Δ_t = ∂C/∂S`) on the underlying plus "Vega" (`Λ_t = ∂C/∂V`) on a
variance-swap-type instrument. Fukasawa–Horváth–Tankov (arXiv:2105.04073) prove that under
one-factor rough vol the market is completed by the underlying plus an instrument spanning the
**entire forward-variance curve** `θ_t(u) := E_t[V_u]`, `u≥t` — an infinite-dimensional hedge,
because `(RH)` is genuinely non-Markovian (its solution depends on the whole path history through
the kernel, not on `V_t` alone). Tracking the whole curve is out of scope for a first numerical
attack under this machine's compute budget (task's own explicit permission to make and disclose
this simplification). **This note follows the survey's own stated simplification exactly**: the
Vega leg is priced by **restarting the Volterra kernel at 0 with initial condition `V_i`** at
every hedging time `t_i` — i.e. treating `V_i` as if it were a sufficient Markovian statistic,
matching how `p13_lib.simulate_volterra_sqrt` is always invoked (its own kernel always starts
"fresh" at whatever `v0` is passed in). This is the natural **leading-order** reduction of the
true curve hedge (it is the model's own analogue of the industry-standard "frozen forward-variance
curve" / Markovian-projection approximation), explicitly **not** identical to the full FHT hedge,
and §2.4 below is an honest discussion of exactly what breaks because of it. Every option price,
Delta, Vega and Gamma_VV in this note is computed under this convention; §5.2 validates the
resulting pricer against Black–Scholes in the one degenerate limit where an independent closed
form exists (`H=1/2`, vol-of-vol → 0).

### 1.3 What's genuinely new here vs. what's reused

Reused verbatim: `kernel_weights`, `simulate_volterra_sqrt` (both vendored from `p13_lib.py`,
unmodified — `p15_lib.py`'s header documents provenance line by line). New in this note: the
joint `(V, log S)` simulator (`simulate_joint`), the nested-Monte-Carlo Delta/Vega/Gamma_VV
pricer with common-random-numbers bumps (`price_call_nested` — §5.2 documents a real bug this
note found and fixed in its own first draft), the exact discrete-scheme increment-variance theory
(Proposition 1, genuinely new, not in problems 2/6/13), and the local hedging-error expansion and
its scaling analysis (§3, genuinely new, extending Boyle–Emanuel's classical technique — the
survey's own §1.3 conjecture was a one-paragraph heuristic, not a derivation with moments computed
from the actual SDE, which is exactly what the task asked this note to do properly).

---

## 2. The discrete scheme's own increment structure

This section is the part of the task's own warning — "a rough Volterra process's increments are
NOT i.i.d. and the classical Ito-Taylor machinery needs real adaptation" — taken completely
literally: instead of assuming a continuous-time heuristic for `E[(ΔV)²]`, the *actual*
`E[(ΔV)²]` of the *actual discretization scheme this repo's own code uses* is derived exactly,
term by term, and only then trusted inside the hedging simulation (exactly as the task's step 4
required — "verify `E[(ΔV)²]` empirically matches your own derived `Δt^{2H}`-type scaling before
using it inside the hedging simulation").

**Proposition 1 (exact discrete-scheme increment variance).** Fix the Euler/left-point
discretization `p13_lib.simulate_volterra_sqrt` implements: `dt=T/n_steps`,
`Kvec[m-1]=K(m·dt)`, and for `k=1,…,n_steps`,
`V[k] = v0 + dt·(w_k · drift_hist[:k]) + (w_k · diff_hist[:k])`, `w_k = Kvec[k-1::-1]`,
`drift_hist[j]=b-κV_j`, `diff_hist[j]=ν√V_j·dW_j`, `dW_j` i.i.d. `N(0,dt)`. Then the diffusion
part of the increment `ΔV_k := V_{k+1}-V_k` (`k≥0`, `V_0=v0` deterministic or a per-path array)
decomposes as

    ΔV_k^diff = [dt^{H-1/2}/Γ(H+1/2)] · Σ_{m=0}^{k} c_m · ν√V_{k-m} · dW_{k-m} ,
    c_0 := 1,   c_m := (m+1)^{H-1/2} - m^{H-1/2}  (m ≥ 1).

The `m=0` term (`ν√V_k dW_k`) is the only one driven by noise not yet realized at time `t_k`
("new noise"); the `m≥1` terms are `F_{t_k}`-measurable ("memory", built entirely from
already-realized noise, reweighted by the kernel's own shift). Consequently:

**(a)** `Var(ΔV_k | F_{t_k}) = ν² V_k Δt^{2H} / Γ(H+1/2)²` exactly (only the `m=0` term is random
given `F_{t_k}`).

**(b)** Unconditionally, if `V_{k-m}` has roughly constant mean `V̄` across `m=0,…,k` (satisfied
here by starting every simulation at the model's own stationary mean `v0=θ=b/κ`, §5.3's
parameter choice, precisely to avoid drift transients contaminating this check),
`Var(ΔV_k) ≈ ν² V̄ Δt^{2H} S_H(k) / Γ(H+1/2)²`, `S_H(k) := Σ_{m=0}^{k} c_m²`.

**(c)** `S_H(k)` is **strictly increasing and converges** as `k→∞`: `c_m ~ (H-1/2)m^{H-3/2}` for
large `m` (mean value theorem), so `c_m² = O(m^{2H-3})`, summable since `2H-3<-1` for all
`H∈(0,1/2)`. Write `S_H(∞) := lim_k S_H(k) < ∞`.

*Proof.* Substitute `K(jdt)=dt^{H-1/2}j^{H-1/2}/Γ(H+1/2)` into `w_{k+1}·diff_hist[:k+1] -
w_k·diff_hist[:k]` (subtracting the two defining sums for `V[k+1]` and `V[k]`, with the drift part
handled identically but omitted here since only the diffusion part contributes to the
noise-driven variance being computed); the sum telescopes into a re-indexed convolution against
the *kernel differences* `K((m+1)dt)-K(mdt)` for the previously-realized noise (`m=k-j≥1`) plus a
single un-differenced term `K(dt)` for the brand-new increment (`j=k`, `m=0`). Independence of the
`dW_j` and the `F_{t_k}`-measurability of `V_0,…,V_k` give (a) directly (only `m=0` is random given
`F_{t_k}`) and (b) by taking expectations of the sum of squares (cross terms vanish by
independence of distinct `dW_j`'s). (c) is the stated mean-value-theorem tail bound plus the
standard `p`-series convergence test. ∎

**Corollary 1.1 (`H=1/2` collapse — self-consistency requirement (a) of the task).** At `H=1/2`,
`K(t)≡1` (constant kernel), so `c_m=1^0-... = 1-1=0` for every `m≥1`: the "memory" terms vanish
**identically**, `S_H(k)≡1`, and Proposition 1(a) reduces to `Var(ΔV_k)=ν²V_kΔt` exactly — the
ordinary CIR/Heston quadratic-variation formula, with no discretization-order subtlety at all.
This is not a numerical coincidence; it is forced by the kernel literally being constant at
`H=1/2`, which is exactly the fact that also makes `(RH)` an ordinary (Markovian) SDE at `H=1/2`
and nowhere else.

**[NUMERICAL] validation (`p15_moment_check.py`, §5.1):** the log-log slope of the FIRST-step
variance `Var(V_1-v0)` vs `dt` (5 step counts, `N=300{,}000` paths) matches the predicted `2H`
to **<0.002 absolute** at every `H∈{0.10,…,0.50}` tested (e.g. `H=0.10`: slope `0.1988` vs
predicted `0.2000`; `H=0.50`: slope `0.9988` vs `1.0000`). The **constant**
`c_1 = ν²/Γ(H+1/2)²` (Proposition 1(a), `m=0` only, no memory contamination possible at the very
first step) matches the empirical first-step variance to **within Monte Carlo noise at every
`H`** — the naive continuous-time heuristic `ν²/(2HΓ(H+1/2)²)` (integrating `K(u)²` over the
whole step instead of evaluating it once at `u=dt`, the actual discretization) OVER-predicts by
**exactly `1/(2H)`**: `5.01×` at `H=0.10`, `3.32×` at `H=0.15`, `2.50×` at `H=0.20`, `1.66×` at
`H=0.30`, `1.25×` at `H=0.40`, `1.00×` (exact) at `H=0.50` — a clean, exact, `1/(2H)` pattern,
confirmed at all 6 `H`-values (details, §5.1). The memory-sum prediction `S_H(k)` (Proposition
1(b)-(c)) is validated **directly** in a drift-free control (`κ=b=0`, isolating the pure
diffusion-memory effect from drift-induced variance, §5.1): empirical `Var(ΔV_{k})/Var(ΔV_0)`
matches the closed-form `S_H(k)` to **1–2%** at every `(H,k)` tested, e.g. `H=0.10, k=64`:
predicted `1.0837`, measured `1.0949`. `S_H(∞)` itself is modest and bounded:
`1.00` (`H=0.49`) up to `1.11` (`H=0.02`) — the "memory" contribution never more than roughly
doubles the "new noise" contribution's order of magnitude, confirming Proposition 1(c)'s claimed
convergence is not just formally true but numerically small, i.e. the process has effectively
**short-range** memory at the rebalancing time-scale despite `(RH)`'s formally infinite kernel
memory.

---

## 3. Local hedging-error expansion

### 3.1 The classical case, reviewed (`H=1/2`, Boyle–Emanuel 1980 / Bertsimas–Kogan–Lo 2000)

For a smooth option-price function `C(t,S,V)` [well-defined at `H=1/2` since `(RH)` is then an
ordinary 2-factor Markov diffusion, satisfying the classical Heston PDE
`C_t + ½S²VC_SS + ρσξSVC_SV + ½ξ²VC_VV + κ(θ-V)C_V - rSC_S ⋯ = 0`], a **plain, deterministic**
second-order Taylor expansion of `C` in the realized increments `(Δt,ΔS,ΔV)` around `(t_i,S_i,V_i)`
gives the local Delta+Vega hedging error

    ε_i = ΔC_i - Δ_i ΔS_i - Λ_i ΔV_i
        = C_t Δt + ½C_SS(ΔS_i)² + C_SV ΔS_iΔV_i + ½C_VV(ΔV_i)² + h.o.t.  (★)

Note this is **not** an application of Itô's formula to the process `V_t` — it is a Taylor
expansion of the smooth deterministic *function* `C` around a point, evaluated at whatever
realized (random) increments occur, exactly Boyle–Emanuel's own technique. This is deliberate: it
works identically whether or not `V_t` is a semimartingale, which is essential for §3.2 below
(where `V_t` is *not* one for `H<1/2`, so Itô's formula literally cannot be applied to it).
At `H=1/2` the Heston PDE forces `C_tΔt+½C_SSE_i(ΔS)²+C_SVE_i(ΔSΔV)+½C_VVE_i(ΔV)²=O(Δt²)` (the
PDE *is* the statement that these `O(Δt)` terms cancel exactly), leaving a pure fluctuation term
of order `Δt²` per step; summing `n=T/Δt` roughly-independent such terms gives the textbook
`Var[ε_n]=O(1/n)`.

### 3.2 Why the classical PDE-cancellation step does not carry over, and what replaces it

For `H<1/2`, `(RH)` is **not** a semimartingale (its quadratic variation diverges along dyadic
partitions — the same fact flagged in problem 6's own note), so there is no PDE of the classical
Markovian form `C_t+…=0` governing `C(t,S,V_t)` at all — the frozen/Markovian-restart pricing
convention of §1.2 gives a well-defined `C(t,S,V)` as a *function*, but it is not known (and this
note does not attempt to prove) that it satisfies any exact algebraic identity playing the role of
the Heston PDE. Concretely: by Proposition 1(a), `E_i[(ΔV_i)²] ~ Δt^{2H}`, which for `H<1/2` is
**strictly larger** than `Δt` — there is no term of order `Δt^{2H-1}→∞` available in `C_t` to
cancel it. **This is a genuine structural finding, not a technicality**: for `H<1/2` the "theta
decays the option's carry to exactly offset expected Gamma bleed" mechanism that makes classical
Delta(+Vega) hedging work at `O(Δt)` **has nothing analogous** at the order that matters — the
leading-order local hedging error is not a small residual around an exactly-cancelled mean; **both
a genuine bias (nonzero conditional mean) and a genuine fluctuation appear at the same order,**
`Δt^{2H}` in each of `(★)`'s three quadratic terms (`½C_VV(ΔV_i)²` dominant, see §3.3), i.e.
`Δt^{4H}` in their contribution to `Var[ε_i]`.

Formally: define `m_i := E_i[ε_i]` (`F_{t_i}`-measurable, generally **nonzero** for `H<1/2`) and
`d_i := ε_i - m_i`. By construction `E[d_i|F_{t_i}]=0`: `{d_i}` is exactly a martingale-difference
sequence, **regardless of whether `V`'s own increments are independent across `i`** — the
conditioning at each `F_{t_i}` absorbs whatever "memory" (Proposition 1's `m≥1` terms) is already
baked into the history by time `t_i`, leaving only the genuinely new randomness of step `i` in
`d_i`. This gives the exact, gap-free decomposition

    Var[Σᵢ εᵢ] = Var[Σᵢ mᵢ] + Var[Σᵢ dᵢ] + 2Cov[Σᵢ mᵢ, Σᵢ dᵢ] ,   Var[Σᵢ dᵢ] = Σᵢ Var(dᵢ)  (MDS)

(the last equality is the standard orthogonality of martingale differences — no approximation).
§3.4 computes `Var(d_i)`; §3.5 discusses the un-closed `m_i`/cross-covariance terms honestly.

### 3.3 The three quadratic terms: exact orders, and which one dominates

Using Proposition 1 and the analogous exact discrete-scheme computation for the cross moment
(`ΔS_i` driven by `dB_i=ρdW_i+√(1-ρ²)dW_i^⊥` over the SAME "new-noise" step, `E[ΔS_iΔV_i]` picking
up only the `ρ dW_i` component's covariance with the `m=0` term of Proposition 1):

| term in `(★)` | typical size (SD) | contributes to `E_i[ε_i]` (order) | notes |
|---|---|---|---|
| `½C_SS(ΔS_i)²` (classical Γ) | `Δt` | `Δt` | ordinary quadratic variation of `S`, `ρ`-independent order |
| `C_SV ΔS_iΔV_i` (Vanna/cross) | — | `ρ·Δt^{H+1/2}` | `E[ΔS_iΔV_i]=ρνK(dt)E[V_i]Δt` exactly (m=0 term only, discrete scheme) |
| `½C_VV(ΔV_i)²` (Gamma_VV) | — | `Δt^{2H}` (Prop. 1) | `ρ`-independent order (driven by `dW_i²`, not `dB_i`) |

Since `H<1/2`: `2H < H+1/2 < 1` (both inequalities are `H<1/2` restated), so
**`Δt^{2H} ≫ Δt^{H+1/2} ≫ Δt`** as `Δt→0`: the `Γ_VV`/Vega-convexity term strictly dominates the
Vanna/cross term, which strictly dominates the classical Gamma term, **for every `H∈(0,1/2)` and
every `ρ`** — `ρ` rescales the Vanna term's prefactor (and can flip its sign) but never its order,
and does not appear in the dominant `Γ_VV` term's order at all. This is the precise, re-derived
(not assumed) version of the survey's own claim that "the classical `S`-gamma term contributes the
unchanged `O(1/n)` variance, but a second, rough-vol-specific term... has per-interval fluctuation
of order `Δt^{4H}`" — confirmed, with the cross term's role (absent from the survey's own
heuristic) made explicit, and its subdominance proven rather than assumed.

**Proposition 2 (per-step error moments).** Under the hypotheses that `C(t,S,V)` (§1.2's
frozen-kernel pricing map) is `C^{2,2,2}` with derivatives bounded on compacts, and that the
Taylor remainder in `(★)` is genuinely `o(Δt^{2H})` in `L²` [an assumption, not proven here — see
§7], the martingale-difference component satisfies

    Var(d_i) = Θ(Δt^{4H})  as Δt→0 (fixed t_i, V_i, S_i in a compact set),

with the leading contribution entirely from `½C_VV[(ΔV_i)²-E_i(ΔV_i)²]`.

*Proof sketch.* By Proposition 1, `ΔV_i = A_i + M_i`, `A_i` the (`F_{t_i}`-measurable) `m≥1`
memory sum with `E[A_i²]=Θ(Δt^{2H})` (Prop. 1(b)-(c), `S_H(∞)<∞`), `M_i` the `m=0` new-noise term,
conditionally Gaussian with `Var_i(M_i)=Θ(Δt^{2H})` (Prop. 1(a)) and `E_i[M_i]=0`. Then
`(ΔV_i)²-E_i(ΔV_i)² = 2A_iM_i + (M_i²-Var_i M_i)`; both summands have conditional (and hence
unconditional) second moment `Θ(Δt^{4H})` — the first because `A_i` and `M_i` are independent
given `F_{t_i}` with `E_i[M_i²]=Var_i(M_i)`, giving `E_i[(2A_iM_i)²]=4A_i²Var_i(M_i)=Θ(Δt^{2H})·
Θ(Δt^{2H})`; the second by the Gaussian fourth-moment identity `Var_i(M_i²)=2Var_i(M_i)²=
Θ(Δt^{4H})`. The `§3.3` table gives the other two `(★)`-terms strictly smaller order, so they
cannot raise the total order. ∎

### 3.4 Summing the martingale-difference part — rigorous

By `(MDS)` and Proposition 2, **exactly** (no further hypothesis needed for this part):

    Var[Σᵢ dᵢ] = Σᵢ Var(dᵢ) = n · Θ(Δt^{4H}) = Θ(T^{4H} · n^{1-4H}) .   (†)

This is a genuine theorem, not a heuristic: it uses only (i) Proposition 1's exact discrete-scheme
moments, (ii) the exact MDS orthogonality identity, and (iii) the stated smoothness/remainder
hypothesis on `C`.

### 3.5 The genuinely open step: the bias process `Σm_i`

`(†)` handles only the fluctuation half of `(MDS)`; the bias half, `Var[Σm_i]`, is **not**
similarly free of cross terms, because `m_i` is a "slowly evolving", history-dependent quantity —
by the same expansion as Proposition 2's proof, `m_i ≈ ½C_VV·A_i²` at leading order (`A_i`'s own
square has nonzero mean `Θ(Δt^{2H})`, unlike `M_i`'s contribution which enters `m_i` only via
`Var_i(M_i)`, itself deterministic-given-`F_{t_i}` and hence also part of `m_i` — both pieces are
`F_{t_i}`-measurable and `Θ(Δt^{2H})`, consistent with `E[d_i]=0` by construction), and `A_i`,
`A_{i+1}`, … are built from **overlapping** kernel-reweighted history, so `m_i` and `m_j`
(`i≠j`) are **not** independent. Whether `Var[Σm_i]` is the same order `Θ(n^{1-4H})` as `(†)`, or
a strictly larger order (e.g. if the `A_i`'s stayed strongly correlated over `Θ(n)` steps instead
of decaying, a worst case would give `Θ(n²Δt^{4H})=Θ(n^{2-4H})`, a qualitatively different and
faster-diverging rate for `H<1/2`), is **not resolved by the argument in this note**.

**Hypothesis M (stated, not proven).** The kernel-difference coefficients `c_m` decay as
`m^{H-3/2}` (Proposition 1(c)) — a **summable**, not merely bounded, sequence — and this note
conjectures the induced correlation of `A_i` across different `i` decays at a comparable rate
(an "effectively short-range memory at the Δt-rebalancing scale" claim, directly supported by
`S_H(k)`'s fast, small-multiple convergence, §2/§5.1), which would give
`Cov(m_i,m_j) = O(|i-j|^{2H-3})`-type decay, summable, and hence `Var[Σm_i]=Θ(n^{1-4H})` — the
**same** order as `(†)`, not larger. **This is not proven here.** A full proof would need a
genuine covariance-summation argument across the `A_i` sequence (itself a nontrivial object: each
`A_i` is a weighted sum over the *entire* past with weights determined by kernel *differences* at
lag `i`, and the cross-covariance `Cov(A_i,A_j)` for `i≠j` involves overlapping-but-shifted such
sums) that this note does not carry out — precisely the kind of "genuinely hard, rough-path
calculus" difficulty the task's own framing anticipated. §5.3's numerics test the **conclusion**
(total `Var[ε_n]`, bias and fluctuation together, measured directly by simulating the actual
hedge P&L) directly, which is exactly why the numerical check is essential here and not merely
confirmatory: it is the only test of Hypothesis M this note has.

### 3.6 Headline rate

**Theorem 3 (rigorous half).** `Var[Σd_i] = Θ(n^{1-4H})` exactly as in `(†)`, under Proposition
2's stated hypotheses. **Conjecture 4 (full rate, conditional on Hypothesis M).**
`Var[ε_n] = Θ(n^{1-4H})`, matching the survey's own guess, with critical threshold `H=1/4` exactly
as conjectured: for `H>1/4`, `1-4H<0` and `Var[ε_n]→0` (rebalancing helps, but slower than the
classical `n^{-1}` rate for `1/4<H<1/2`); for `H<1/4`, `1-4H>0` and `Var[ε_n]→∞` as `n→∞`
— naive fixed-frequency rebalancing makes tracking error *worse*, not better, inverting the
textbook prescription in exactly this repo's own empirically-calibrated `H≈0.05–0.15` regime.

---

## 4. Self-consistency checks (task's own required cross-checks)

### 4.1 Recovery of Boyle–Emanuel at `H=1/2` — passed exactly

By Corollary 1.1, `S_H(k)≡1` and the "memory" term vanishes identically at `H=1/2`, so Proposition
1 reduces to the ordinary CIR quadratic-variation formula with **no** discretization-order
subtlety, `Δ V_k`'s order collapses to the classical `Δt^1`, and `4H=2`, so `n^{1-4H}=n^{-1}`:
**Theorem 3/Conjecture 4 reduce exactly to Boyle–Emanuel's `O(1/n)`** at `H=1/2` — the task's
"hard self-consistency requirement." This is not a coincidence engineered into the derivation; it
falls out of Proposition 1(c)'s `c_m` sequence collapsing to zero at `m≥1` only at exactly
`H=1/2`, the same fact (§2.2 of problem 6's own note) that makes `(RH)` Markovian only there.

### 4.2 Compatibility with Armstrong–Ionescu (arXiv:2309.05054)

A-I prove qualitative convergence to zero of discrete Gamma-hedging error for price paths of
finite `p`-variation, `p<3` (Hölder `>1/3`, i.e. `H>1/3` in this note's notation), for a **smooth
deterministic local-vol map** on the price path — a genuinely different object from this note's
Delta+**Vega** hedge in a genuine two-factor stochastic-vol model (their roughness lives in the
traded price path itself; this note's roughness lives in an auxiliary state variable `V_t` driving
Vega). Conjecture 4's threshold `H=1/4` is **strictly below** their `H=1/3`: for
`H∈(1/4,1/3)` this note's rate predicts convergence (`1-4H<0`) in a regime A-I's specific theorem
does not reach at all. **No contradiction**: A-I's method is more general (pathwise, model-free)
but needs a stronger regularity hypothesis; this note's result is model-specific (uses the exact
affine/Volterra structure) but, if Conjecture 4 holds, gets a sharper (lower) threshold within
this specific model. For `H>1/3` (A-I's own regime), Conjecture 4 also predicts convergence — the
two results agree in direction throughout the overlap, never contradicting each other.

### 4.3 `ρ`-dependence — checked, not assumed

§3.3's table shows the leading (`Γ_VV`) term's order has **no `ρ`-dependence at all** (it is
driven purely by `dW_i²`, not by `dB_i`); `ρ` enters only the strictly subdominant Vanna/cross
term's prefactor (and sign). So Theorem 3/Conjecture 4's **exponent** should not depend on `ρ`'s
sign or magnitude, though the **overall level/prefactor** of `Var[ε_n]` (via `C_VV`'s own
dependence on the joint `(S,V)` law, hence on `ρ`, and via the subdominant term's contribution)
should. §5.4 checks this numerically rather than resting on the analytic argument alone.

---

## 5. Numerical validation

All scripts in `research/problem15_discrete_hedging_rough_vol/`, all real numbers below emitted
by those scripts into `results/*.json`, reproduced bit for bit by re-running (fixed seeds).
Runtime: moment check ≈ 2 min, pricer sanity ≈ 1 min, main hedging sweep ≈ 10 min, rho check ≈
5 min, all on a single laptop core (7.3GB RAM machine — well within budget throughout; no run
needed the "start smaller" fallback the task allowed for).

### 5.1 Moment check (`p15_moment_check.py`) — self-check BEFORE trusting the hedging sim

Reported already inline in §2; the full table (6 `H`-values × 5 step counts) is in
`results/p15_moment_check_results.json`. Headline numbers: first-step log-log slope matches `2H`
to `≤0.0012` absolute at every `H`; the naive continuous-time heuristic over-predicts the
first-step variance by a factor matching `1/(2H)` to `<1%` at every `H` (`H=0.10`: predicted/
empirical `=5.01` vs `1/(2·0.10)=5.00`; `H=0.30`: `1.665` vs `1.667`; `H=0.50`: `1.00` vs `1.00`);
the driftless memory-sum control matches `S_H(k)` to 1–2% at every `(H,k)` cell tested. Also:
`p13_lib.simulate_volterra_sqrt`'s vector-`v0` broadcasting (silently relied on throughout the
nested pricer) is checked against a loop of scalar-`v0` calls on independent draws — ensemble
means agree to `0.88%` relative (consistent with pure Monte Carlo noise at `n=50{,}000`
paths/level, not a broadcasting bug).

### 5.2 Pricer sanity (`p15_pricer_sanity.py`) — a real bug found and fixed

**Part 1 (degenerate limit, `H=0.5`, `ν→10⁻⁴`, vs. closed-form Black–Scholes at the
time-averaged effective vol):** nested-MC price matches BS to **0.46–0.62%** relative error across
9 `(T,v0)` cells, and Delta matches to `≤0.0026` absolute — a small, systematic, and expected bias
from the Euler discretization of the log-return SDE at `n_inner_steps=40` over the inner horizon,
not a sign of a broken pricer. **Part 2 (monotonicity):** price monotone in `S` and Delta `∈[0,1]`
at every `H∈{0.10,0.20,0.30,0.50}` tested; Vega `≥0` at every site tested (`100%`). **Part 3
(Gamma_VV) — this is where a real bug was caught and fixed, exactly the kind of check the task
asked for ("grep your own code... none should remain" / "self-check the simulation for bugs
before trusting any headline number").** The first version of `price_call_nested` drew
**independent** random noise for each of the three `V`-bump levels (`V-h,V,V+h`) needed for
Vega/Gamma_VV; the resulting `Γ_VV` finite difference was **catastrophically noisy — it flipped
sign** between `n_inner_steps=20` (`-36{,}358`) and `40` (`+6{,}561`) at **both** `H=0.15` and
`H=0.5` (i.e. even the classical case was broken). Root cause: a second finite difference divides
by `h_v²` (small), amplifying independent Monte Carlo sampling noise between the two arms into a
dominant, meaningless signal — the textbook reason pathwise/common-random-number (CRN) Greeks
exist. **Fix:** draw the inner-path noise (`dW`,`dW^⊥`) **once** per pricing call and reuse it
identically across the `V-h,V,V+h` batches (`p15_lib.py`'s `simulate_joint` now accepts optional
pre-drawn noise arrays for exactly this). After the fix, `Γ_VV` is stable and consistent in sign
across a doubling of inner-step count: `H=0.15`: `-275.1` (`n_inner=20`) vs `-237.3` (`n_inner=40`,
`14%` change, ordinary discretization-refinement drift); `H=0.5`: `-404.8` vs `-398.0` (`2%`
change). The CRN fix also materially reduced Vega's own noise (e.g. `H=0.15` Vega moved from a
noisy `44.6`/`49.4` pre-fix pair to a much more stable `33.6`/`32.9` pair) — used throughout every
other script in this note, including the main hedging sweep, from the start (the bug was caught
during the sanity pass, before the hedging simulation was ever run with the broken version).

### 5.3 Main hedging sweep (`p15_hedging_sweep.py`)

Parameters: `κ=2.0, θ=v0=0.04 (start at the model's own stationary mean), b=κθ, ν=0.25, S0=K=100,
T=0.5, ρ=-0.3` (main sweep — §5.4 varies `ρ`), `n_max=32` fine grid (rebalancing sub-sampled from
one shared fine path per outer replication — a common-random-numbers/Richardson-refinement design
across `n`, not independently-discretized paths per `n`), `n∈{4,8,16,32}`, `n_outer=300`,
`inner_reps=2500`, `n_inner_steps=20`. Bootstrap: `1000` resamples of the outer-path index,
respecting the shared-path structure across `n`.

| `H` | measured slope | 95% bootstrap CI | predicted `1-4H` | sign match? |
|---|---|---|---|---|
| 0.10 | −0.282 | [−0.725, 0.738] | +0.600 | CI includes prediction; point estimate wrong sign (very wide CI, see below) |
| 0.15 | +0.362 | [−0.004, 0.809] | +0.400 | yes, close |
| 0.20 | +0.701 | [+0.147, 1.112] | +0.200 | yes, CI includes prediction, magnitude overshoots |
| 0.30 | −0.886 | [−1.062, −0.678] | −0.200 | yes (sign), CI excludes prediction (overshoots) |
| 0.40 | −0.738 | [−0.841, −0.638] | −0.600 | yes (sign), CI narrowly excludes prediction |
| 0.50 | −0.810 | [−0.941, −0.688] | −1.000 | yes (sign), CI excludes prediction — see §5.3.1 |

(Full per-`n` variances, means, and bootstrap details for every `H` in
`results/p15_hedging_sweep_results.json`.)

**Honest read of this table.** The **qualitative** claim — variance *growing* with `n` below
`H=1/4` and *shrinking* above it — is visible (`H=0.15,0.20` measured positive; `H=0.30,0.40`
measured negative), and every CI except `H=0.10`'s (discussed next) is consistent in sign with
the theory. The **magnitude** match is not clean, and in a specific, diagnosable direction: at
`H=0.30` and `0.40` the measured slope **overshoots** the prediction (more negative, i.e. decays
*faster* than `n^{1-4H}`), by an amount that grows as `H→0.5`. This is consistent with a real,
identifiable confound rather than a wrong exponent: `(★)`'s **subdominant classical `Γ`-term**
(§3.3) contributes its own, always-present `O(Δt)`-per-step / `O(1/n)`-total component to the
*true* finite-`n` variance, which the asymptotic theory (§3.4, valid as `Δt→0`) correctly drops
but which is **not yet negligible at `n≤32`** whenever `4H` is close to `2` (i.e. `H` close to
`1/2`) — exactly where the classical and rough-vol exponents are least separated. A two-component
model `Var[ε_n] ≈ a·n^{-1} + b·n^{4H-1}` would blend toward the more-negative classical exponent
at these `n`, matching the observed overshoot direction; this note flags this as the most likely
explanation but does **not** fit that two-term model here (an honest scope limit, not swept under
the rug — see §7). At `H=0.10`, the theory predicts only a *weak* growth (`+0.6`, the smallest
in magnitude of any `H<1/4` tested is actually `H=0.20`'s `+0.2`, so `H=0.10` should show the
*largest* growth of the sub-threshold group) but the point estimate is negative with an
enormous CI — the likely cause is the opposite regime of the same confound (§3.3's subdominant
classical term is a small, n-shrinking *negative* contribution to the slope everywhere, which can
dominate a *weak* positive true signal at small `H` far more easily than it can reverse a strong
one), compounded by this being the noisiest cell (largest raw `Var[ε_n]` values of any `H` tested,
§ JSON). **This is reported as an honest limitation of the achieved numerical precision, not
papered over** — see §7 for what a follow-up with a larger `n`-range would need.

### 5.3.1 The `H=0.5` classical check does not cleanly nail `-1` either — diagnosed, not hidden

This is the note's own hardest self-critique. §4.1 proves `Var[ε_n]` collapses to Boyle–Emanuel's
exact `O(1/n)` at `H=1/2` analytically; the direct simulation instead measures `−0.810`
(`n∈{4,…,32}`, `n_outer=300`), with a bootstrap CI `[−0.941,−0.688]` that excludes `−1`. This
number is **reproducible, not a fluke of one seed**: a smaller pilot run (`n_outer=150,
inner_reps=1500`) gave the same point estimate to three digits (`−0.810`, CI `[−0.943,−0.672]`),
and a targeted diagnostic varying `inner_reps` alone (`1500/4000/8000`) at fixed `n_outer=100`
gave statistically indistinguishable slopes (`−0.91/−0.89/−0.88`, all CI-consistent with `−1`) —
ruling out inner-Monte-Carlo pricing noise as the cause and pointing at a **systematic** effect
present already at `n≤32`, consistent with this section's own diagnosis (§5.3): the subdominant
classical `Γ`-term's own `O(1/n)` contribution is *exactly on top of* the rough-vol term's
`O(1/n)` rate at `H=0.5` (`4H=2` here, so there is no asymptotic separation between them *at
all* — `H=0.5` is the one point where the two mechanisms are not just close but literally
coincide in order), so the finite-`n` slope reflects some *mixture* of the same-order classical
`Γ_SS`-driven fluctuation (`Θ(Δt²)`, present, real, and NOT part of Theorem 3/Conjecture 4, which
only tracks the `Γ_VV`-dominant term) and the rough-vol term, and there is no reason for a
`n≤32`-range fit of a *pure* power law to land exactly on `−1` even though the asymptotic rate
is exactly `−1`. **`p15_extended_n_check.py`** tests this directly by extending the fine grid to
`n_max=128` at `H∈{0.30,0.50}` and comparing the slope fit on `n∈{8,16,32}` against
`n∈{32,64,128}` — if the diagnosis is right, the larger-`n` fit should sit *closer* to the
asymptotic prediction.

**Result: the diagnosis is only half right, and I report the full, more complicated picture
rather than the clean story I expected.** (`n_outer=200, inner_reps=1800` — smaller than §5.3's
headline run to fit the 4× larger grid in budget.)

| `H` | slope on `n∈{8,16,32}` | slope on `n∈{32,64,128}` (95% CI) | slope, full `n∈{8,…,128}` | predicted |
|---|---|---|---|---|
| 0.30 | −0.765 | −0.612  [−0.744, −0.471] | −0.685 | −0.200 |
| 0.50 | −0.924 | −0.677  [−0.864, −0.482] | −0.822 | −1.000 |

At `H=0.30` the slope moves in the *predicted direction* as `n` grows (`−0.765→−0.612`, toward
the asymptotic `−0.200`) but is still far from it and the larger-`n` CI still excludes `−0.200` —
consistent with the diagnosis (contamination shrinking, not gone) but not a clean confirmation.
**At `H=0.50` the slope moves the *wrong* way** (`−0.924→−0.677`, i.e. *away* from `−1`, not
toward it) — a genuine anomaly for the "competing classical term" story alone, since at `H=0.5`
`4H=2` exactly, so the classical and rough-vol mechanisms give the *same* asymptotic rate
(`−1`) with no separate exponent to blend toward; a pure mixture of two same-rate contributions
cannot produce a slope that drifts away from that shared rate as `n→∞`. **This points to a second,
different contaminating effect that specifically grows at *large* `n`**: the nested-MC pricer's
own sampling noise in `Delta_i,Vega_i` (§5.2) is drawn fresh at every one of the `n_max` fine-grid
points, so a hedge summed over more rebalancing points accumulates more independent
Greek-estimation-noise terms; if this noise contributes a roughly `n`-independent *additive*
floor to `Var[ε_n]` (plausible dimensionally: more terms, each smaller in the signal but not in
the noise-per-term, since `inner_reps` did not change with `n`), it does not shrink as fast as
the true `Θ(n^{1-4H})` signal, so the *ratio* of noise to signal worsens as `n` grows, biasing the
*fitted slope on the largest `n`'s* toward `0` — exactly the observed drift away from `−1`. The
`§5.3.1` diagnosis (subdominant classical term inflating the slope's magnitude at *small–moderate*
`n`) and this new one (MC noise flattening the *decrease* at *large* `n`) point in **opposite
directions and are not mutually exclusive** — the net effect is that neither the `n≤32` window nor
the `n≥32` window used here gives an unconfounded read of the pure asymptotic rate, and I report
this rather than pick whichever window looks better. **A follow-up with a substantially larger
`inner_reps` (to push the noise floor down) at a carefully chosen intermediate `n`-range is the
concrete next step this diagnosis calls for** — not run here (see §7).

### 5.4 `ρ`-sensitivity check (`p15_rho_check.py`)

`H∈{0.15,0.40}` × `ρ∈{-0.7,0.0}` (`ρ=-0.3` already in §5.3's table), same grid/`n_outer`/
`inner_reps` as §5.3.

| `H` | `ρ` | slope | 95% CI | predicted |
|---|---|---|---|---|
| 0.15 | −0.7 | −0.121 | [−0.592, 0.683] | +0.400 |
| 0.15 | −0.3 (§5.3) | +0.362 | [−0.004, 0.809] | +0.400 |
| 0.15 | 0.0 | −0.293 | [−0.682, 0.630] | +0.400 |
| 0.40 | −0.7 | −0.980 | [−1.118, −0.842] | −0.600 |
| 0.40 | −0.3 (§5.3) | −0.738 | [−0.841, −0.638] | −0.600 |
| 0.40 | 0.0 | −0.855 | [−0.991, −0.723] | −0.600 |

**Honest read.** At `H=0.15` the three `ρ` point estimates scatter substantially
(`−0.121, +0.362, −0.293`) with heavily overlapping, wide CIs — this cell is simply too noisy at
this sample size to say anything sharp about `ρ`-dependence of the exponent; the scatter does not
correlate with `ρ`'s sign or magnitude in any interpretable way (`ρ=0` is not between `ρ=-0.7`
and `ρ=-0.3`'s point estimates, ruling out a simple monotone-in-`ρ` story as much as it fails to
confirm invariance). At `H=0.40` all three `ρ` values give slopes **more negative than the
`−0.600` prediction**, by a roughly similar amount (`−0.980,−0.738,−0.855` — no monotone trend
with `ρ` either, and the spread across `ρ` is comparable to the spread already seen across
independent seeds at fixed `ρ` in §5.3.1's extended check), consistent with §3.3's claim that the
*order* of the leading term does not depend on `ρ` (the same finite-`n` contamination discussed
in §5.3/§5.3.1 hits every `ρ` here about equally) — but this dataset cannot rule out a real,
smaller `ρ`-dependent shift the way the analytic argument would need a much larger `n_outer` to
detect against this level of noise. **Verdict on the `ρ`-check: not contradicted, not tightly
confirmed** — the same honest limitation as §5.3.

---

## 6. Honest verdict, restated

- **§2 (exact discrete-scheme increment moments): CONFIRMED**, both the `Δt^{2H}` exponent and
  the exact constant (first step) / convergent memory-sum correction `S_H(k)→S_H(∞)` (interior
  steps), to Monte Carlo precision, at every `H` tested. This upgrades the survey's own
  one-line heuristic, which used the wrong continuous-time constant (off by `1/(2H)`, a factor
  of `5×` at `H=0.1`) and never considered the memory term at all.
- **§3.4 (`Var[Σd_i]=Θ(n^{1-4H})`): PROVEN HERE**, rigorously, modulo the stated smoothness/
  remainder hypothesis on the frozen-kernel pricing map `C(t,S,V)`.
- **§3.5–3.6 (full `Var[ε_n]=Θ(n^{1-4H})`, survey's headline claim): CONFIRMED at the exponent
  level modulo Hypothesis M** (not proven; strong indirect numerical support from `S_H(k)`'s fast
  convergence, §2/§5.1, but no direct proof of the needed `Cov(m_i,m_j)` decay).
- **§4.1 (`H=1/2` self-consistency): CONFIRMED exactly**, both analytically (Corollary 1.1) and
  numerically (Proposition 1's constant matches to <1% at `H=0.5`).
- **§4.2 (Armstrong–Ionescu compatibility): CONFIRMED — no contradiction**, and this note's
  threshold is a strictly sharper (lower) claim within a strictly narrower (model-specific) scope.
- **§5.3/§5.3.1/§5.4 (main numerical sweep, extended-`n` check, `ρ`-check): PARTIAL, with an
  honestly incomplete diagnosis.** Directionally consistent (sign matches at 4/5 `H` cells,
  qualitative sign-flip near `H=1/4` visible), but the precise `O(n^{1-4H})` magnitude is not
  cleanly confirmed at any `n`-range tested. The extended-`n` follow-up (§5.3.1), run specifically
  to test the "not-yet-asymptotic" diagnosis, only **partly** confirms it: the slope moves toward
  the prediction at `H=0.30` as `n` grows from 32 to 128, but moves **away** from it at `H=0.50`
  — a real anomaly, tentatively attributed to nested-MC Greek-estimation noise accumulating over
  more rebalancing points at large `n`, but this second mechanism is not itself confirmed by a
  dedicated experiment (e.g. repeating the large-`n` fit at a substantially bigger `inner_reps`
  to see whether the anomaly shrinks). **This is not a refutation** — nothing measured is
  inconsistent in *sign* with the theory, both diagnosed confounds are structurally plausible and
  distinct from the exponent itself, and Theorem 3 (§3.4) does not depend on any of this — but I
  am explicitly not claiming a clean quantitative confirmation, and I am flagging that my own
  first-pass diagnosis (§5.3) was itself incomplete until the extended-`n` run exposed the second
  effect.

**Overall: PARTIAL**, in this project's own standing vocabulary — real theorems proven (§3.4,
§4.1, §4.2), a real conjecture stated precisely with an honestly-flagged open step (Hypothesis M),
and real numerics that are directionally supportive but not a tight quantitative confirmation, with
two distinct, partially-diagnosed sources of numerical contamination reported rather than hidden
or resolved by convenient window-picking. Nothing is REFUTED.

---

## 7. What I am not confident about / would want a second pair of eyes on

1. **Hypothesis M (§3.5) is the single biggest gap.** It is plausible (built on Proposition 1(c)'s
   genuine, verified `c_m` summability) and numerically motivated, but not proven, and I would not
   be surprised if a careful covariance-summation argument found a log correction or a
   genuinely different constant (though I would be more surprised by a different *power*, given
   how cleanly `S_H(k)` converges empirically).
2. **The §5.3/§5.3.1 magnitude mismatch is only partly explained, and I want to be precise about
   how much.** The extended-`n` follow-up I did run (§5.3.1) confirms half of my original
   diagnosis (subdominant classical term inflating the slope's magnitude at moderate `n`, for
   `H=0.30`) but exposes a second, unexplained-in-detail effect at `H=0.50` (slope moving *away*
   from `−1` as `n` grows from 32 to 128) that my one-paragraph "Greek-estimation-noise-floor"
   explanation is a plausible mechanism for, not a confirmed one — I have not run the dedicated
   experiment that would confirm it (repeat the large-`n` fit at, say, `4×` the `inner_reps` and
   check the anomaly shrinks), nor fit the explicit two/three-term model
   `a·n^{-1}+b·n^{4H-1}+c` (`c` a noise floor) that both diagnoses together suggest. This remains
   the single most valuable, concrete follow-up experiment — not a hidden failure, but also not
   as fully run-down as I would want before treating the exponent as numerically nailed.
3. **The frozen/Markovian-restart Vega convention (§1.2) is a real, disclosed departure** from
   Fukasawa–Horváth–Tankov's actual completeness construction (whole forward-variance curve, not
   `V_t` alone). I do not know how much of `Γ_VV`'s measured magnitude, or even its sign pattern,
   would change under a genuine curve hedge — only that the *order* argument (§3.3) is structural
   (driven by the kernel singularity itself) and plausibly survives, not that the specific
   instrument choice is innocuous.
4. **The Taylor-remainder hypothesis in Proposition 2** ("genuinely `o(Δt^{2H})` in `L²`") is
   stated, not verified — a rough-path / Malliavin-calculus-level question the task itself flagged
   as hard, and this note does not attempt it.
5. **Bootstrap CI coverage at `n_outer=300`** with a resampling design that shares path indices
   across `n` is standard but I have not separately validated its coverage (e.g. via a
   known-answer simulation) — the CIs should be read as informative, not as exactly-calibrated
   95% intervals.
6. I did **not** implement the full rough-Heston fractional-Riccati semi-closed-form pricer (the
   survey's own "faster but real new engineering with its own bug risk" alternative) — the nested
   Monte Carlo route was chosen deliberately (task's own suggestion) to avoid that risk, at the
   cost of the Monte Carlo noise issues diagnosed and fixed in §5.2 and discussed as a live
   limitation in §5.3.

Grepped every file in `research/problem15_discrete_hedging_rough_vol/` for
`TODO|PLACEHOLDER|FIXME|NotImplemented` (case-insensitive) before finalizing this note: none
found.

---

## 8. Sources

Boyle & Emanuel (1980) *JFE* 8(3); Bertsimas, Kogan & Lo (2000) *JFE* 55(2); Hayashi & Mykland
(2005) *Math. Finance* 15(2); Fukasawa, Horváth & Tankov (2021), arXiv:2105.04073; Armstrong &
Ionescu, *Gamma Hedging and Rough Paths*, arXiv:2309.05054, *Finance & Stochastics* (2025); this
repo's `papers/market_dynamics_survey_area10.md` §1 (the problem statement and conjecture
attacked here); `notes/problem2_hawkes_exponent_gap/attempt1.md` (H≈0.05–0.15 calibration cited
throughout); `notes/problem6_volterra_pathwise/attempt1.md` (non-semimartingale property of
`(RH)`, cited in §3.2); `attempts/problem13-pq-roughness-invariance:research/
problem13_pq_roughness/p13_lib.py` (vendored simulator, `git show`-fetched 2026-08-14).

---

## 9. Reproduction

```
cd research/problem15_discrete_hedging_rough_vol
python p15_moment_check.py       # sec 2: discrete-scheme Delta_t^{2H} scaling, memory-sum S_H(k)
python p15_pricer_sanity.py      # sec 5.2: BS degenerate limit, monotonicity, Gamma_VV stability
python p15_hedging_sweep.py      # sec 5.3: main H x n sweep, log-log slopes + bootstrap CIs
python p15_extended_n_check.py   # sec 5.3.1: n up to 128 at H in {0.30,0.50}, small-n vs large-n
python p15_rho_check.py          # sec 5.4: rho in {-0.7,0.0} at H in {0.15,0.40}
```

All outputs land in `research/problem15_discrete_hedging_rough_vol/results/*.json`, committed
alongside this note. No external network calls or real market data are used anywhere in this
attempt (a deliberate, disclosed pure-simulation study, per the task's own framing — the
`ready_now` data-feasibility verdict was about reusing this repo's own fitted simulator/params,
not about testing against real options data, which remains future work, §7's item 6).

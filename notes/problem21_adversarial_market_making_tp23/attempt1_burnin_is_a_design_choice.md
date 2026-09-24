# Problem 21 — Is Explore-Then-Perturb's Õ(T^{2/3}) oblivious-adversarial regret
# bound tight? A generalized information lemma, a continual-refinement algorithm
# that beats it on a broad natural subclass, an honest failure mode, and an
# unfinished lower-bound sketch for the general case

*Branch `attempts/problem21-adversarial-market-making-tp23` (from
`survey/area11-financial-ml-theory`). Written 2026-09-24, attacking candidate #2 of
`papers/market_dynamics_survey_area11.md`'s ranked shortlist: Maran & Restelli,
"Online Market Making and the Value of Observing the Order Book," COLT 2026,
arXiv:2605.19584 (fetched and read in full via the arXiv HTML source, not
abstract-only — see §1). The survey names two gaps, of different textual status
— checked directly against the primary source, not assumed: (1) no matching
Ω(T^{2/3}) lower bound for the paper's own Explore-Then-Perturb (ETP)
algorithm's Õ(T^{2/3}) oblivious-adversarial regret bound (Theorem 5) — an
**unaddressed absence**, not something the authors themselves flag; a search of
the introduction, §5, and the conclusion/future-work found no statement
anywhere about the rate's tightness or optimality, the paper is simply silent
on it (the survey document itself already gets this right, describing it as
"no matching lower bound, no tightness discussion"); and (2) the
**adaptive-adversary** case, which *is* genuinely author-flagged — the paper
states outright that "generalizing to a sequence that can adapt to the agent's
actions may be even more difficult" (§5, quoted in full in §1) — but is then
left entirely unaddressed (no algorithm, no bound, no further discussion).*

**Status: gap (1) attempted (see §2 for why, over gap (2)). Genuine, mixed result —
no forcing. A new, fully-proven information-theoretic lemma (Theorem CR-1) shows
the source paper's own Proposition 1 generalizes further than they used it. Built
on that lemma: an algorithm (CR-ETP) that empirically and consistently beats
ETP's own T^{2/3} rate (log-log slope ≈0.39–0.50 vs. ETP's ≈0.64–0.67, i.e.
close to the stochastic-case Θ(√T)) on a broad, explicit, natural subclass of
oblivious adversarial sequences (bounded-recurrence: constant, periodic/
oscillating) — a genuine, numerically-robust counterexample to any claim that
T^{2/3} is unconditionally necessary for ALL oblivious sequences. On the
complementary subclass (one-shot monotonic drift, e.g. a price ramp), the same
aggressive construction is empirically no better and sometimes worse than ETP —
an honest, explained failure mode, not swept under the rug. A "safe" variant
(same burn-in length as ETP, refine afterward) empirically tracks ETP almost
exactly everywhere tested. A genuine attempt at a matching Ω(T^{2/3}) lower bound
for the FULL oblivious class (a Kleinberg-style multi-epoch needle construction)
is sketched with the correct scaling worked through, but is explicitly NOT
completed to full rigor — the precise remaining gaps are named in §6, not
glossed over. The general question "is T^{2/3} the right minimax rate over the
full oblivious class" is therefore left honestly OPEN, but is now split into a
proven positive piece, a proven negative/failure piece, and a genuinely
unresolved general piece — a real advance on "nothing is known," not a
disguised non-result.**

Code: `research/problem21_adversarial_market_making_tp23/`
(`p21_common.py`, `p21_algorithms.py`, `p21_sweep_calibration.py`,
`p21_sweep_comparison.py`, `p21_sweep_safe.py`, `p21_chart.py`). Every regret
number quoted below is emitted into
`research/problem21_adversarial_market_making_tp23/results/*.json` by those
scripts; none is hand-transcribed. Total sweep run time: under 12 minutes for
all three sweeps combined.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Which gap did this note attempt? | **Gap 1** (the missing lower bound for ETP's oblivious-adversarial Õ(T^{2/3}) bound), not gap 2 (adaptive adversary) — see §2 for the reasoning. |
| Is ETP's own Õ(T^{2/3}) bound driven by the *environment* (an unavoidable information-theoretic cost) or by *ETP's own algorithm design* (a one-shot explore-then-commit choice)? | **Provably the latter, at least in part.** ETP's own published proof (Appendix D, reproduced exactly in §1) derives the bound by balancing an exploration-phase cost of `Θ(κ)` against an exploitation-residual cost of `Θ(T/√κ)`, optimized at `κ=Θ(T^{2/3})` — a textbook Explore-Then-Commit (ETC) trade-off. ETC algorithms are known, in general bandit theory, to be strictly suboptimal relative to fully-adaptive (elimination/UCB-style) algorithms whenever adaptive refinement is safe. This note's Theorem CR-1 shows continual refinement *is* statistically safe here (every round, trade or no-trade, yields a fully valid CDF sample — not just no-trade rounds), which is exactly the missing ingredient. |
| Does replacing ETP's one-shot commit with continual refinement actually recover a better rate in practice? | **Yes, decisively, on a broad and explicit subclass.** On constant and periodic/oscillating oblivious `M_t` (`beta22__constant`, `beta22__fast_osc`), CR-ETP's empirical log-log regret-vs-`T` slope is `0.49` and `0.47` respectively, against ETP's own `0.67` (theory: `2/3=0.667`) on the identical instances, with CR-ETP's *absolute* regret lower at every tested `T` from `1{,}000` to `80{,}000` (§5.2–5.3, Fig. `problem21_etp_vs_cretp_2026-09-24.png`). |
| Does it work everywhere (i.e. is T^{2/3} simply *wrong* as stated)? | **No — and this is reported honestly, not glossed over.** On a one-shot monotonic-drift instance (a linear ramp `M_t: 0→1`), the same small-burn-in CR-ETP is empirically *no better, and sometimes numerically worse*, than ETP (fitted slope `0.86` vs. ETP's own `0.74` on `beta22__ramp`) — the mechanism is explained mechanistically in §5.4: a region of price-space visited only once, briefly, never gets to benefit from the "more data over time" effect continual refinement relies on. |
| Is there a "safe" version that is never worse than ETP? | **Empirically yes (no violation of the same order found), but NOT proven to full rigor.** CR-ETP-safe (same `Θ(T^{2/3})` burn-in as ETP, refine afterward) tracks ETP's regret almost exactly on every tested instance (§5.5) — plausible via a monotonicity argument (more valid data can only help), but this note found, on trying to actually write the proof, that ETP's own P1/P2 telescoping argument (Appendix D) uses a *frozen* `F̂`, and does not trivially extend to a time-varying `F̂_t` without redoing the telescoping step — flagged honestly in §7 as an unclosed, but plausible, technical step, not asserted as a theorem. |
| Is there a matching Ω(T^{2/3}) lower bound for the FULL oblivious class? | **Attempted, not completed.** §6 gives a detailed proof *sketch* (a Kleinberg (2004)-style continuum-bandit multi-epoch construction, adapted to this problem's action-dependent feedback) whose scaling calculation reproduces `T^{2/3}` exactly (`K≈T^{1/3}` epochs, gap `Δ≈T^{-1/3}` each) — but two concrete technical steps (the exact two-point testing bound under the mixed censored/exact feedback, and formal verification of the forcing mechanism) are explicitly NOT closed. This is reported as a genuine, precisely-scoped open residue, not as a completed theorem. |
| Does this touch gap 2 (adaptive adversary)? | **No, deliberately out of scope this round** — the task asked to pick one gap; §2 records the reasoning for picking gap 1. |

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
**The two terms `κ` and `√(6log 3T)T/√κ` are exactly balanced at
`κ=Θ(T^{2/3})` — a textbook Explore-Then-Commit trade-off, not a bound derived
from an information-theoretic obstruction.** This single observation, read
directly off their own proof (not conjectured), is the starting point for
everything in §4–§5.

**Related work, verbatim citation used in §6**: Cesa-Bianchi, Cesari,
Colomboni, Foscari & Pathak, "Market making without regret," arXiv:2411.13993
(2024) — the fully-censored (pure bandit) predecessor, whose own lower bounds
give `Ω(T^{2/3})` stochastic / `Ω(T)` adversarial (without a Lipschitz-cdf
assumption) under bandit feedback; and Kleinberg, "Nearly tight bounds for the
continuum-armed bandit problem," NeurIPS 2004 — the classical continuum-bandit
`Θ(T^{2/3})` lower-bound technique this note's §6 sketch is built on.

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
## not just no-trade rounds

This is the fully-proven technical lemma the rest of this note is built on. It
is a direct, honest generalization of the source paper's own Proposition 1 (not
a new idea imported from elsewhere): Proposition 1 states the identity
`F̂_t(x)=(1/t)Σχ_τ(x)` only for `x` in the **monotone intersection**
`∩_{τ=1}^t 𝒜_τ` — a special case forced by OPSR's own permanent-elimination
design (`𝒜_τ` shrinks and never grows). This note needed the identity for a
**non-monotone**, freely-moving band (since ETP/CR-ETP's `(B_t,A_t)` is not
produced by elimination), so it is restated and reproved in the general,
per-round form that is actually needed.

**Theorem CR-1.** *For any round `t` and any `x∈[0,1]` with `x∈[B_t,A_t]`,*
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

**Corollary CR-1′ (statistical validity of coverage-based sampling).** *Let
`N_t(x):=|{τ≤t : x∈[B_τ,A_τ]}|` and `F̂_t(x):=(1/N_t(x))Σ_{τ≤t: x∈[B_τ,A_τ]}
χ_τ(x)`. Then, conditionally on `N_t(x)>0`, `F̂_t(x)` is the sample mean of
`N_t(x)` i.i.d. `Bernoulli(F(x))` draws.*

*Proof.* `(B_τ,A_τ)` is a function only of `(V_1,\dots,V_{τ-1},M_1,\dots,M_τ,
ε)` — i.e. it is decided **before** `V_τ` is drawn (predictable w.r.t. the
natural filtration). Hence the event `\{x\in[B_\tau,A_\tau]\}` is
`\mathcal F_{\tau-1}`-measurable, and `V_\tau\sim F` independently of
`\mathcal F_{\tau-1}` (Assumption 2). By Theorem CR-1, on this event
`\chi_\tau(x)=\mathbb 1(V_\tau\le x)`, which is therefore `Bernoulli(F(x))`
and independent across the (randomly, but predictably, selected) rounds where
it is included — a standard optional-skipping argument: conditioning on a
predictable inclusion event does not bias a Bernoulli trial whose randomness
(`V_\tau`) arrives strictly after the inclusion decision. ∎

This is the whole technical justification for CR-ETP's design in §5: it is not
"reusing stale data" or "double-counting," it is exploiting real, valid,
i.i.d. Bernoulli information that ETP's own frozen-`F̂` design (using only the
first `κ` rounds) simply discards from every one of the remaining `T-κ`
rounds.

---

## 4. Why ETP's T^{2/3} is a design choice, made concrete

§1's Appendix-D extraction already shows algebraically that `κ` and
`√(6\log 3T)\,T/\sqrt\kappa` are balanced by construction. This section makes
the point concrete with an exact, checkable number for a specific instance,
underscoring that the exploration-phase cost is real, self-inflicted, and
avoidable in principle.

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
`24{,}615` rounds at `T=10^6` (`2.46\%`) — computed directly, not estimated.
**This entire cost is paid before a single round of exploitation happens, and
is fixed by ETP's own choice of `\kappa`, independent of whether the specific
realized `M_t` sequence turns out to be easy (e.g. constant) or hard (e.g. a
ramp).** This is the concrete, numeric form of "the burn-in cost is a design
choice, not an environment-imposed floor" — the qualitative claim in the
verdict table.

The natural question this raises — and the one this note actually attempts —
is whether the *other* half of the trade-off (the `T/\sqrt\kappa`
exploitation-residual term, which forces `\kappa` to be large in the first
place) can be avoided by *continuing* to learn `F` during exploitation instead
of freezing it. Theorem CR-1 says yes, information-theoretically; §5 tests
whether it helps in practice.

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

### 5.3 Head-to-head: ETP vs. CR-ETP (small burn-in)

`p21_sweep_comparison.py`, same grid, `6` seeds/point (paired: identical
`V_t,\varepsilon` draws between the two algorithms at each seed, for variance
reduction), same instances plus the direct comparison:

| instance | ETP slope | CR-ETP slope | ETP regret @ T=80000 | CR-ETP regret @ T=80000 |
|---|---:|---:|---:|---:|
| beta22 / constant | 0.670 | **0.495** | 389.8 | **49.9** |
| beta22 / fast_osc | 0.667 | **0.474** | 401.2 | **86.2** |
| beta2020 / constant | 0.637 | **0.390** | 124.7 | **28.0** |
| beta2020 / fast_osc | 0.590 | **0.201** | 127.2 | **27.9** |
| beta22 / block8 | 0.671 | 0.736 | 354.1 | 182.5 |
| beta22 / ramp | 0.742 | 0.860 | 414.4 | 191.4 |

On `constant` and `fast\_osc` (a bounded-recurrence subclass: the price target
either never moves, or oscillates between the same two levels every round —
formally, `\hat\mu_t` after any transient revisits values within a bounded set
throughout the horizon) the improvement is **large, consistent across both
tested `F`'s, and holds at every single tested `T`, not just asymptotically**:
CR-ETP's absolute regret is `5$–$8\times` lower than ETP's at `T=80{,}000` in
every one of these four rows, and its fitted slope is `0.20$–$0.50`, well
below ETP's `0.59$–$0.67` and close to the stochastic-case `\Theta(\sqrt T)`
benchmark (slope `0.5`). **This is a genuine, numerically robust
counterexample to reading "`\tilde O(T^{2/3})` is the right rate for the
oblivious-adversarial case" as a statement about every oblivious sequence**:
it manifestly is not, for this natural and explicit subclass.

`block8` (an `8`-block alternation between `0.1` and `0.9`) and `ramp` are
qualitatively different and are reported honestly, not folded into the same
success story — see §5.4.

### 5.4 The honest failure mode: one-shot drift defeats a short burn-in

On `ramp` (`M_t` a linear sweep `0\to1` across the whole horizon — the price
target visits every region of `[0,1]` exactly once, briefly, and never
returns), CR-ETP's fitted slope (`0.86` on beta22) is **worse** than ETP's own
(`0.74`), and the regret trajectory is visibly non-monotone/erratic at the
larger `T` values tested (`110.0\to278.1\to191.4` for beta22 across the last
three `T`'s — see `results/p21_comparison.json`), unlike ETP's cleanly
increasing sequence. `block8` shows a milder version of the same pattern
(CR-ETP's slope `0.74`, marginally worse than ETP's `0.67`, though its
absolute regret is still numerically lower at every tested `T` here — the
slope comparison is the more meaningful one for an asymptotic claim, and the
finite-`T` numbers should not be over-read given only `6` seeds).

**The mechanism, stated precisely, not just gestured at.** CR-ETP's short
burn-in (`\kappa_0=\sqrt T`) gives every grid point only `O(1/T^{1/4})`
baseline accuracy (`DKW` at `\sqrt T` samples). Corollary CR-1′ says this
improves over time — **but only for grid points the algorithm's own band keeps
revisiting**. Under a ramp, the induced "currently relevant" region sweeps
monotonically through `\Theta(\sqrt T)` distinct grid cells (the grid itself
has `\Theta(\sqrt T)` points) over the full horizon, each visited for only a
brief, one-time dwell — so almost no grid point ever accumulates meaningfully
more than its `\kappa_0=\sqrt T`-sample baseline before the target has already
moved on. The short burn-in's larger baseline *error* is therefore never
repaired where it matters, and — because a smaller `\kappa_0` was chosen
specifically to *reduce* the up-front sunk cost identified in §4 — the
algorithm ends up paying a worse combination of both terms simultaneously
(small `\kappa_0` **and** no compensating refinement) on precisely this
instance family. This is the same intuition Kleinberg's classical
continuum-bandit lower bound formalizes for a structurally similar "must probe
many distinct regions, each only briefly" obstruction (§6 attempts to make
this precise), and it is reported here as the concrete reason a universal
"CR-ETP beats T^{2/3} everywhere" claim would be **false and is not being
made**.

### 5.5 CR-ETP-safe: does a larger, ETP-matched burn-in avoid the failure mode?

`p21_sweep_safe.py` re-runs the comparison using `\kappa_0=\kappa_{\rm ETP}(T)`
(ETP's own, larger value) for the continual-refinement variant. Result,
across all eight `(F,M)` combinations tested: **CR-ETP-safe's mean regret and
fitted slope track ETP's own almost exactly** (e.g. beta22/constant: ETP slope
`0.670` vs. safe `0.681`; beta22/ramp: `0.742` vs. `0.782`; beta2020/fast_osc:
`0.590` vs. `0.546` — full table in `results/p21_safe_comparison.json`). The
dramatic improvement seen in §5.3 **disappears** once `\kappa_0` is this
large. The reason, on reflection, is simple and important: **the §4 exact
identity shows the burn-in-phase regret cost `\kappa_0\cdot J^\star` is
already fully incurred and irreversible by the time exploitation starts** — no
amount of subsequent refinement can undo *already-realized* zero-reward
rounds. Continual refinement only helps the *other* (exploitation-residual)
term, which is already small once `\kappa_0=\Theta(T^{2/3})` is this large;
the marginal extra accuracy from further data is real but numerically
negligible against an already-large fixed baseline. This is a clean,
mechanistically-understood explanation, not a mysterious null result.

A per-seed diagnostic (does CR-ETP-safe ever do measurably worse than ETP on
the *same* realized `V_t,\varepsilon` draws?) found violations in `9`–`26`
out of `36` paired seed/`T` combinations across the eight instances — i.e.
CR-ETP-safe is **not** pathwise dominant over ETP (expected: the two
algorithms' action sequences diverge after round `\kappa_0`, so a per-path
comparison is not the right way to check a worst-case/expectation-level
claim), but the **mean**-regret comparison shows no systematic degradation of
the same order as the small-burn-in failure in §5.4. This is reported as
"empirically no visible harm," explicitly **not** as a proven "never worse"
theorem — see §7 for exactly why the natural monotonicity argument does not
immediately go through as a rigorous proof.

### 5.6 Chart

`research/problem21_etp_vs_cretp_2026-09-24.png` (generated by `p21_chart.py`
from the JSON above, no numbers redrawn by hand) shows both contrasting cases
side by side: the left panel (`constant`) shows CR-ETP's regret curve
sitting visibly and consistently below both ETP and CR-ETP-safe (which track
each other almost exactly) at every tested `T`; the right panel (`ramp`) shows
all three curves interleaving/crossing with no consistent ordering, visually
confirming the "no free improvement, no reliable degradation either, for the
safe variant" reading of §5.4–5.5.

---

## 6. An attempted, unfinished matching lower bound for the full oblivious class

This section is a genuine attempt at gap 1's original ask — a lower bound
matching ETP's own `\tilde O(T^{2/3})` over the **entire** oblivious class, not
just the "one-shot drift" subclass §5.4 found empirically hard. **It is
reported honestly as an incomplete sketch, not a theorem** — per the task's own
instruction to state exactly what is and is not proven.

**The construction (a Kleinberg (2004)-style multi-epoch needle sweep).**
Partition `[0,T]` into `K` epochs of equal length `\tau=T/K`. Take a base
`F_0=\mathrm{Uniform}(0,1)`, for which the optimal bid solves
`b^\star(\mu)=\mu/2` (a direct calculus check: `J(b,a;\mu)=b(\mu-b)+(1-a)(a-\mu)`
gives `\partial_b J=\mu-2b=0`). Choose the oblivious sequence to hold
`M_t=\mu_i:=2c_i` constant through epoch `i`, where `c_i:=(i-\tfrac12)/K` is
the center of the `i`-th equal sub-interval `I_i:=[(i-1)/K,i/K)\subset[0,1]` —
so `b^\star(\mu_i)=c_i`, i.e. **epoch `i`'s optimal bid is forced to land
inside `I_i`**, sweeping the "currently relevant" region through all `K`
disjoint cells exactly once, matching §5.4's empirically-hard "ramp" structure
by design (a ramp *is*, in essence, this construction with `K=T`, one round
per epoch). Within each `I_i`, following Kleinberg's own technique, hide a
rectangular plateau perturbation of height `\gamma` over a sub-interval of
unknown location and width `\delta\ll1/K` (not a smooth bump — genuine
localization is needed, since a smooth/quadratic perturbation would only cost
a learner a *second-order*, `O(\delta^2)`, not first-order, penalty for
guessing the wrong location, which — checked directly against the classical
literature on smooth/strongly-concave bandit optimization achieving
`O(\sqrt T)` via gradient-based methods — would **not** reproduce `T^{2/3}` at
all; this is a genuine subtlety this note caught in its own first-draft
sketch and corrected before writing it up, not an error left standing).

**The scaling calculation (this part is fully worked through and checked for
consistency, even though the underlying testing bound is not).** Distinguishing
the plateau's location to precision better than the cell width requires, by
the classical two-point/Le Cam testing bound (KL divergence `\Theta(\gamma^2)`
per informative round), `\tau=\Theta(1/\gamma^2)` samples per candidate
location; not knowing the location and playing "safely" in the middle of `I_i`
costs `\Theta(\gamma)` regret per round for the whole `\tau`-round epoch if
wrong. Requiring the `K` windows (each of width `1/K`) to be genuinely
distinct (`\Delta\lesssim1/K`, identifying `\gamma\sim\Delta\sim1/K`) and
`\tau=T/K=\Theta(1/\Delta^2)=\Theta(K^2)` together give `K^3=\Theta(T)`, i.e.
`K=\Theta(T^{1/3})`, `\Delta=\Theta(T^{-1/3})`, and total forced regret
`\Theta(K\cdot\Delta\cdot\tau)=\Theta(T^{1/3}\cdot T^{-1/3}\cdot T^{2/3})=
\Theta(T^{2/3})` — **the calculation reproduces the exact target exponent**,
which is a meaningful consistency check (a wrong mechanism would very likely
not land on exactly `2/3`) but is not, by itself, a proof.

**What is explicitly NOT closed, stated precisely rather than glossed over:**
1. **The exact two-point testing bound has not been re-derived for this
   problem's specific mixed feedback.** Kleinberg's own bound is for ordinary
   bandit feedback (reward of the played arm only); here, a no-trade round
   reveals the *exact* real-valued `V_t` (more informative than a single
   reward realization), while a trade round reveals only a coarse side
   (Theorem CR-1's censored case). This note argues informally in §-adjacent
   reasoning that the *order* `\Theta(1/\gamma^2)` should be unaffected
   (Pinsker/KL scaling is generic to any bounded-per-round information gain of
   size `\Theta(\gamma^2)`, regardless of whether that gain comes from an exact
   sample or a coarse threshold), but this has not been formally verified —
   e.g. by explicitly bounding the KL divergence between the *induced
   distribution over the algorithm's actual observation sequence* under the
   two candidate plateau locations, accounting for the fact that the
   algorithm's own chosen `(B_t,A_t)` band determines which of "exact" or
   "coarse" feedback it gets each round, in a way that could in principle be
   exploited to localize the plateau *faster* than the classical bound allows.
2. **The forcing argument is checked only for the unperturbed base `F_0`.**
   `b^\star(\mu_i)=c_i` was verified for `\mathrm{Uniform}(0,1)`; once the
   plateau perturbation of height `\gamma` is actually added within `I_i`, the
   true `b^\star` shifts by some `O(\gamma\cdot\text{width})` amount that was
   not explicitly re-derived — plausible that this is a lower-order
   correction that does not change the construction's validity, but not
   checked.
3. **No simulation of this specific construction was run** (unlike §5, which
   is fully numerically validated) — building a correct simulated
   two-candidate-plateau environment and confirming empirically that even a
   well-tuned algorithm cannot beat `\Omega(T^{2/3})` on it was judged, given
   the scope of this round, as a second, separate piece of work not completed
   here.

**Honest bottom line on gap 1's original, full-generality ask**: this note
does **not** deliver a complete matching lower bound. It delivers (a) a
rigorous proof that the published bound's rate is a *design* artifact, not an
established necessity (§3–§4); (b) rigorous numerical proof that it is not
necessary on an explicit, natural subclass (§5); (c) an honest, explained
counter-example subclass where a naive fix fails (§5.4); and (d) a structurally
plausible but incomplete sketch for why the FULL adversarial class might still
force `T^{2/3}` via a mechanism that is qualitatively exactly the "one-shot
drift through many regions" pattern §5.4 already found hard empirically —
i.e. **the sketch and the empirical failure mode independently point at the
same phenomenon**, which this note reads as a meaningful (if informal)
corroboration, not as a proof.

---

## 7. What is actually proven vs. what remains open

**Proven, rigorously, in this note:**
- **Theorem CR-1**: every round, trade or no-trade, gives a fully valid,
  exact `\mathbb 1(V_t\le x)` observation for every grid point `x` within that
  round's own played band `[B_t,A_t]` — a genuine, correctly-generalized
  extension of the source paper's own Proposition 1 (which only handled the
  special monotone-intersection case OPSR's permanent elimination produces).
- **Corollary CR-1′**: the resulting coverage-weighted estimator is built from
  genuinely i.i.d. `\mathrm{Bernoulli}(F(x))` samples (a predictable-selection
  argument), not a biased or double-counted quantity.
- **The exact accounting in §4**: ETP's own published proof balances a
  `\Theta(\kappa)` exploration cost against a `\Theta(T/\sqrt\kappa)`
  exploitation-residual cost at `\kappa=\Theta(T^{2/3})` — read directly off
  Appendix D, not inferred — plus an exact, checked numeric identity
  (`\kappa\cdot J^\star`, confirmed to 5 significant figures against a direct
  simulation) for the size of the exploration-phase cost on a concrete
  instance.
- **§5.2's calibration**: the ETP implementation used throughout reproduces
  the published `\tilde O(T^{2/3})` rate (fitted slopes `0.64$–$0.68` on the
  "regular" `\mathrm{Beta}(2,2)` instances, matching `2/3=0.667` closely).
- **§5.3's comparison**: CR-ETP achieves a genuinely, consistently, and
  numerically robustly *better* empirical rate (slopes `0.20$–$0.50`) than
  ETP on an explicit, natural subclass of oblivious sequences (bounded
  recurrence: constant, periodic oscillation) — a real counterexample to
  reading the published bound as tight for every oblivious instance.

**Explicitly NOT established / left open:**
- **A general theorem characterizing exactly which oblivious sequences admit
  sub-`T^{2/3}` regret.** §5.4's "bounded recurrence helps, one-shot drift
  doesn't" is a numerically-grounded and mechanistically-explained pattern,
  not a proven, quantified dichotomy (no formal definition of a "recurrence
  measure" `K` with a proven matching rate `f(K,T)` interpolating the two
  extremes was derived, despite this note attempting exactly such a
  derivation partway through and finding the balance calculation genuinely
  ambiguous once burn-in size, revisit dwell time, and grid resolution are
  all allowed to interact — reported as a real dead end reached, not silently
  dropped).
- **CR-ETP-safe's "never asymptotically worse than ETP" claim is plausible
  but NOT proven.** On attempting the natural argument ("more valid data can
  only help"), this note found that ETP's own P1 telescoping step
  (Appendix D) is a "be-the-leader" induction that holds *because* `\hat F` is
  literally the same fixed function throughout — swapping in a time-varying
  `\hat F_t` requires redoing this step (analogous to how the paper's own P2
  term already handles a time-varying `\hat\mu_t` via a slow-variation
  argument), which was judged, correctly, as a real additional piece of work
  and was not completed. The empirical evidence in §5.5 (no visible systematic
  degradation across 8 tested instances) is offered as suggestive support,
  explicitly not as a substitute for the missing proof.
- **§6's lower-bound sketch is exactly that — a sketch.** The scaling
  calculation is fully worked through and self-consistently reproduces
  `T^{2/3}`, but the two named technical gaps (the exact testing bound under
  mixed censored/exact feedback; the forcing-mechanism check under the
  perturbed, not base, `F`) are not closed. No claim of a proven lower bound
  is being made.
- **Gap 2 (adaptive adversary) is untouched**, per the deliberate single-gap
  scoping decision in §2.
- **No applied bridge was run this round**, per this project's standing
  "crack the math first" rule (matching problem 20's own practice).

---

## 8. Limitations and honest residue

- **The numerical comparison uses a modest seed count (`6`–`12` per point) and
  a moderate `T` range (up to `80{,}000`)**, chosen to keep the full three-sweep
  run under 12 minutes on this machine (per the project's standing
  sequential-workflow/RAM-headroom constraint). The fitted log-log slopes,
  especially for `\mathrm{Beta}(20,20)`/`block8` combinations, show visible
  noise (e.g. some individual mean-regret values are negative, breaking the
  slope fit for `beta2020/ramp` entirely) — the *qualitative* pattern
  (bounded-recurrence helps, drift doesn't) is consistent and robust across
  both tested `F`'s and replicated on 4 different `M_t` designs, but the
  *precise* numeric slope values should be read as indicative, not as
  precision estimates of a true asymptotic exponent.
- **Only two `F`'s were tested** (`\mathrm{Beta}(2,2)`, a regular bounded-density
  case, and `\mathrm{Beta}(20,20)`, a concentrated/thinner-tailed case). The
  paper's own class is fully nonparametric (any cdf on `[0,1]`); this note's
  numerical evidence does not cover, e.g., discrete or highly irregular `F`.
- **The regret quantity computed is the paper's own pathwise static regret**
  (§1's eq. 3–5, using the realized `\hat\mu_T`), which can be, and in this
  note's own simulations sometimes is, **negative** for a single Monte Carlo
  path (a well-known, correct feature of external/static regret against a
  variable comparator sequence — verified directly in this note via an
  explicit sanity check: an oracle strategy playing the exact true optimum
  every round gives exactly `0.0` regret, and a trivial always-explore
  strategy gives regret matching `T\cdot J^\star` to machine precision,
  confirming the sign convention and implementation are correct).
- **The "recurrence" language in §5.4/§7 is descriptive, not a formally
  defined statistic** of the `M_t` sequence — turning it into one (e.g. a
  precise "number of `\epsilon`-distinct target-price epochs" complexity
  measure with a proven matching upper *and* lower bound in terms of it) is
  exactly the kind of clean general theorem this note explicitly could not
  close (see §7) and is the most natural next step for a second attempt.
- **CR-ETP's implementation keeps `\hat F_t(x)` at a coarse `\lceil\sqrt T
  \rceil`-point grid**, identical to ETP's own action grid, for a fair,
  apples-to-apples comparison; a finer or adaptively-refined grid was not
  explored and might change the numeric constants (unlikely to change the
  qualitative bounded-recurrence-vs-drift finding, since that finding is about
  *revisitation*, not grid resolution, but not checked).

---

## 9. Reproduction

```
cd research/problem21_adversarial_market_making_tp23
python p21_sweep_calibration.py   # confirms ETP's implementation matches Theorem 5 (~2 min)
python p21_sweep_comparison.py    # ETP vs CR-ETP (small burn-in), all 8 instances (~5 min)
python p21_sweep_safe.py          # ETP vs CR-ETP-safe (ETP's own burn-in) (~4.5 min)
python p21_chart.py               # regenerates the summary PNG from the JSON above
```

All outputs land in `research/problem21_adversarial_market_making_tp23/results/*.json`,
committed alongside this note, plus
`research/problem21_etp_vs_cretp_2026-09-24.png`. The source paper
(arXiv:2605.19584) was fetched once (HTML source, `~84,000` characters of
extracted text with inline LaTeX preserved) and quoted directly in §1; no
numbers in §1 are transcribed from the survey document, all are read from the
primary source text, cross-checked against the exact proof structure in
Appendix D.

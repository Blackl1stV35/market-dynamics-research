# Problem 13 — does a Girsanov change of measure preserve rough-volatility roughness?

*Branch `attempts/problem13-pq-roughness-invariance`. Written 2026-08-13, attacking
`papers/market_dynamics_survey_area9.md` §3 ("Options-implied information / volatility-surface
dynamics"), its one HIGH-tractability "sharpest open problem": for a rough-volatility model under
the physical measure `P` (the Volterra square-root class this repo already studied in problem 6,
`notes/problem6_volterra_pathwise/attempt1.md`) lifted to a risk-neutral measure `Q` via a Girsanov
change of measure whose kernel acts as a bounded (Novikov-admissible) drift shift on the driving
Brownian motion only — leaving the Volterra/fractional convolution kernel untouched — prove the
`P`-a.s. and `Q`-a.s. Hölder/scaling ("roughness"/Hurst) exponent of the volatility path are
identical almost surely; then characterize the (necessarily more exotic, non-bounded-drift) class
of admissible no-arbitrage measure changes, if any exist, under which the risk-neutral roughness
exponent CAN genuinely differ. The survey flags that Gatheral–Jaisson–Rosenbaum (arXiv:1410.3394)
explicitly defer this connection as future work, and that Bayer–Friz–Gatheral's rough Bergomi model
resolves it only by *positing* the same `H` under both measures, not by proving it forced.*

**Status: the invariance direction (Theorem 1) is PROVEN in full generality — not just for bounded
`θ`, for every equivalent `Q`, on two soft facts (Girsanov equivalence + measurability of the
roughness functional) that the survey's own restated question already contains implicitly. The
"characterize what CAN make them differ" direction (Theorem 2) is answered NEGATIVELY, and
provably so, within the strict single-Brownian-driver model class the survey poses the question
in: no admissible (no-arbitrage) measure change can alter the roughness exponent there, full stop
— not just no bounded-drift one. Genuine differences require stepping outside that class, and this
note identifies, and partly numerically demonstrates, the two concrete mechanisms by which that can
happen: (i) a latent, non-a.s.-deterministic Hurst parameter (its LAW, not its a.s. value, can
shift — demonstrated numerically, §7.6), and (ii) — connecting directly and explicitly to this repo's
own problem 6 — a strong-solution failure of (RH) itself, which would supply genuinely
non-Girsanov-representable equivalent measure changes (conditional on problem 6's own open P1,
not resolved here). The BASE regularity fact the whole theorem is conditional on — that `V` is
a.s. exactly `H`-rough under `P` in the first place — is only PARTIALLY established here: the
upper Hölder bound is derived cleanly at the L² level and is standard beyond that; the lower bound
(genuine roughness, not accidental smoothness) is classical for the Gaussian/log-vol
(rough-Bergomi-type) case but is honestly flagged as open for the square-root/CIR case studied in
problem 6, entangled with that note's own zero-set findings. A genuine numerical complication was
found, not hidden: the main Monte Carlo sweep showed more P/Q roughness differences than chance
predicts at large drift magnitudes; most plausibly a level-dependent discretization artifact of the
numerical scheme near the model's rough boundary, not a failure of the (separately, analytically
proven) theorem — though adversarial verification found this note's first-pass "decisive"
single-mechanism story overclaimed how cleanly that is established (§7.3/§7.4), and an honestly-
reported residual remains not fully closed.**

Code: `research/problem13_pq_roughness/` (`p13_lib.py`, `p13_estimator_validation.py`,
`p13_pq_invariance_sweep.py`, `p13_selfadversarial_sweep.py`, `p13_novikov_boundary.py`,
`p13_regime_mixture.py`, plus three targeted due-diligence follow-ups written mid-attempt because
the main sweep demanded them: `p13_meshcheck_dominant_drift.py`, `p13_burnin_check.py`,
`p13_level_artifact_check.py`, and `p13_verdict.py` assembling the headline numbers). Every number
below is emitted into `research/problem13_pq_roughness/results/*.json` by those scripts; none is
hand-transcribed.

---

> **ADVERSARIALLY VERIFIED 2026-08-13 — VERDICT: CORE THEOREMS CONFIRMED, ONE COMPLETENESS DEFECT
> AND FOUR FURTHER CORRECTIONS, ALL FIXED HERE.** Three independent adversarial verifiers each
> independently re-derived Theorem 1 and Theorem 2 from scratch, independently re-checked every
> citation against its primary source, and independently re-verified §7.1–§7.4's numerical tables
> byte-for-byte against the committed JSON — all of that stands, unmodified, exactly as originally
> written. Five real problems were found and are fixed below, not glossed over:
>
> **Correction 1 (SEVERE — a completeness/integrity defect, not merely an overclaimed generality).**
> §7.5 ("Novikov / admissibility boundary exploration") and §7.6 ("the regime-mixture example") were,
> in the version previously committed to this branch, literally two unfilled all-caps
> underscore-delimited marker strings (naming the Novikov and regime-mixture results respectively,
> never substituted with real content) — the two scripts meant to produce them
> (`p13_novikov_boundary.py`, `p13_regime_mixture.py`) existed but had never actually been run,
> and no `results/p13_novikov_boundary_results.json`, `results/p13_regime_mixture_results.json`, or
> `results/p13_verdict.json` existed. Despite this, §0's verdict table and §4/§8/§10/§11 all cited
> findings "from" these sections as completed, verified fact ("demonstrated exactly, §7.6,"
> "Established, numerically demonstrated, exact by construction," a "decisive" boundary
> demonstration referenced from §4/§10). **This is not a case of an attempt overclaiming the
> generality of a real result — two sections were never run at all, and the rest of the note cited
> them anyway as if they had been.** Fixed here: both scripts were actually executed (§7.5 at a
> reduced, explicitly-flagged `N_PATHS=500` instead of the originally-planned `2000`, for practical
> runtime — see §7.5/§12 for why and for the actual runtime; §7.6 at its original settings, unchanged
> and fast), real results were written to `results/p13_novikov_boundary_results.json` and
> `results/p13_regime_mixture_results.json`, `p13_verdict.py` was run and confirmed to complete
> cleanly against `results/p13_verdict.json`, and §7.5/§7.6 were rewritten with real, honest prose
> describing the real numbers — including tempering the original "exact by construction" claim for
> §7.6, which the real numbers show is directionally and roughly-in-scale correct but noisier than
> "exact" implied.
>
> **Correction 2 (moderate, housekeeping): a broken citation.** `papers/market_dynamics_survey_area9.md`,
> which this note cites throughout as its source problem statement, was absent from this branch (it
> lived only on sibling branches that had already merged it in). Fixed by merging
> `origin/survey/area9-jump-tail-network-options-amm-orderbook` into this branch (clean fast-forward,
> no conflicts) — the same fix problems 11 and 12 each made independently on their own branches.
>
> **Correction 3 (moderate): a false mathematical claim in Theorem 2's discussion, non-load-bearing.**
> §6.2's Corollary originally asserted `θ` from the MRT converse "automatically satisf[ies] Novikov
> whenever `Z` is a true martingale — which it must be, by construction." This reverses the actual
> logic: Novikov's condition is a *sufficient*, not necessary, condition for a stochastic exponential
> to be a true martingale (Kazamaki's condition is a known, strictly weaker sufficient alternative;
> true martingales exist satisfying neither). Corrected in §6.2: `Z` is a true martingale there
> because it is constructed directly as `E^P[dQ/dP|F_t]`, a UI martingale by the ordinary properties
> of conditional expectation, for *any* `Q~P` — Novikov never actually enters Theorem 1 or Theorem
> 2's own proof; both rest on `Q~P` (equivalence) alone.
>
> **Correction 4 (moderate): the numerical anomaly's causal story in §7.3/§7.4 was oversold.** §7.2's
> real, significant P/Q gap in estimated `Ĥ` at large drift magnitude is not in question — only its
> explanation. Three independent verifiers, each using a Hurst estimator different from this note's
> own dyadic structure-function method (Detrended Fluctuation Analysis, classical Rescaled-Range R/S,
> Higuchi fractal-dimension), found the note's specific causal story does not survive: significant
> gaps also appear at moderate/small drift magnitude under other estimators (contradicting
> "concentrated at large magnitude only"); under two of three estimators the gap's *sign* tracks the
> *direction* of the drift-induced level shift (contradicting "displacement, not direction"); and one
> verifier's own replication of this note's "decisive" zero-measure-change `P`-vs-`P` control found
> the *opposite* sign, while another found no significant effect at all in that same control. §7.3/
> §7.4 are corrected below to retract the "decisive"/"concentrated"/"sign-independent" framing while
> keeping the honest, weaker conclusion multiple independent estimators DO corroborate: a real,
> statistically significant, estimator-sensitive P/Q gap exists at large drift magnitude, most
> plausibly a numerical/discretization artifact near the model's boundary, not a genuine violation of
> Theorem 1's continuum result — with a live, previously-unengaged alternative (genuine
> boundary-dependent roughness heterogeneity in the not-fully-proven square-root/CIR case, tied to
> §5.2/problem 6's Corollary B′) now flagged rather than ignored.
>
> **Correction 5 (minor): an algebra slip in §1.2's Heston-remark aside**, not used elsewhere in the
> proof or numerics. Substituting `θ_t=λ√V_t/ν` into the Q-drift gives `κ_Q(θ_Q−V)` with
> `θ_Q=b/(κ−λ)` (matching `κ_Qθ_Q=b`, `κ_Q=κ−λ`); the note stated `θ_Q=κb/(κ−λ)`, an extra spurious
> factor of `κ`. Fixed in §1.2.

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Does a Novikov-admissible (in particular bounded) Girsanov drift shift on the driving Brownian motion alone, kernel untouched, preserve the a.s. pathwise Hölder/roughness exponent of the Volterra square-root variance process? | **Yes — proven (Theorem 1), and for a strictly larger class than the survey's own question asked.** The proof needs only (a) `Q~P` on `F_T` (Girsanov + Novikov; the exact hypothesis the survey names is not even the weakest one that works) and (b) that the roughness exponent is a `F_T`-measurable functional of the path (proved directly, §2). Given those two facts alone, `P(·)=1 ⟺ Q(·)=1` on the roughness event is immediate from the definition of equivalent measures — **the hard-sounding claim is a two-line corollary once stated this way**, and this note's contribution is nailing every hypothesis (exact admissible-`θ` class, the SDE-level Girsanov transfer, measurability) rigorously rather than leaving it as the informal intuition the survey itself already sketches ("because `P~Q` share null sets and the scaling exponent is pathwise"). |
| Does the invariance survive when the shift is unbounded but still Novikov-admissible (e.g. the classical Heston-style state-dependent market-price-of-volatility-risk `θ_t=λ√(V_t)/ν`)? | **Yes analytically (same proof, no new hypothesis needed) — but the numerics needed real chasing to confirm this, and adversarial verification found the note's own first-pass causal story was overclaimed.** The main sweep (§7.2) found MORE significant P/Q `Ĥ` differences than chance predicts (10/35 trials at `p<0.05` vs `≈1.75` expected), concentrated (in this note's own sample) at *large-magnitude* bounded drift specs, always with `Ĥ_Q>Ĥ_P`. Chased down in §7.3 via three targeted follow-ups: mesh refinement alone did not cleanly resolve it (non-monotone across `n_steps=2048/4096/8192`); restricting the estimator to the path's second half (ruling out a start-up transient) made it *slightly worse*, not better; a zero-Girsanov `P`-vs-`P` control matching the operating level a large `θ` induces reproduced **about half the same gap** (`+0.0199`, `p=0.018`, vs the original `+0.0392`) with no measure change whatsoever — suggestive of a level-dependent discretization artifact, but **three independent verifiers using different Hurst estimators (DFA, R/S, Higuchi) could not reproduce this specific "decisive" causal story**: one found the opposite sign in the same control, another found no significant effect at all, and two of three found the gap's *sign* tracks drift *direction* (contradicting the note's original "displacement not direction" claim). What survives, on the combined weight of evidence: a real, statistically significant P/Q `Ĥ` gap at large drift magnitude that is very likely a numerical/discretization phenomenon near the model's rough boundary, not a violation of Theorem 1 — but its exact character (magnitude-concentration, sign behavior) is estimator-sensitive and not as cleanly characterized as first reported, and a live alternative (genuine boundary-dependent roughness heterogeneity in the unproven square-root case, §5.2) is not ruled out. See §7.3/§7.4's corrected conclusions. |
| Can *any* admissible (no-arbitrage) measure change alter the roughness exponent, within the model class the survey poses the question in (a single Brownian driver, `V` a strong solution)? | **No — proven negatively (Theorem 2).** No-arbitrage for a continuous single-factor model requires `Q` to be an *equivalent* local martingale measure (Delbaen–Schachermayer FTAP — "equivalent" is not a stylistic add-on, it is the definition). On a Brownian filtration, every equivalent `Q` is automatically a Girsanov drift shift of *some* `θ` (the martingale representation theorem's converse to Girsanov). Composing: within this model class, "admissible" ⟺ "Girsanov on `W`" ⟺ (by Theorem 1) "roughness-preserving." There is no bounded/unbounded/exotic dividing line to characterize — the whole admissible class preserves roughness. |
| So how *can* physical and risk-neutral roughness differ at all, without violating no-arbitrage? | **Two identified, non-mutually-exclusive mechanisms, neither of which is a Girsanov drift shift on the model's own driving BM.** (i) If Hurst itself is a *latent random variable* rather than an a.s.-deterministic model primitive (e.g. a two-regime mixture), its a.s. value is not even well-defined to start with, and an equivalent reweighting of the *regime probability* can shift the *law* of the estimated exponent between `P` and `Q` while still sharing every null set event-by-event — demonstrated numerically, §7.6 (the reweighted fraction moves in the predicted direction and roughly to the predicted target, with finite-sample estimator noise; not exact to the last digit). (ii) If (RH) fails to have a strong solution (problem 6's own open P1 — this repo's own note on that question puts ~55% probability on failure), `V` is not `W`-measurable, and equivalent measure changes reweighting the *extra* randomness beyond `W` are not required to be pure Girsanov-on-`W` shifts — a concrete, rigorously-motivated but explicitly **conditional/unproven** route, tied directly to problem 6 (§6.3). |
| Is the base fact this all rests on — that `V` really is a.s. exactly `H`-Hölder under `P` in the first place — itself established? | **Partially.** The upper Hölder bound (`V` no rougher than `H⁻`) is derived here cleanly and exactly at the `L²` level (§5.1, a genuine, self-contained computation) and is standard beyond that (cited, not re-derived, for higher moments — the one place a hand-derivation attempted here did not cleanly close, honestly flagged, §5.1). The lower bound (`V` genuinely `H`-rough, not accidentally smoother) is classical for the Gaussian/log-vol case (rough Bergomi: log-vol is a smooth function of a Riemann–Liouville-type process, so exact fBm regularity theory transfers) but is **not established here** for the square-root/CIR case itself — entangled with problem 6's own finding that the zero set can have positive Lebesgue measure, which complicates any clean lower-bound argument (§5.2). |
| Does this resolve the empirical `H_P≈0.1` (time-series) vs `H_Q≈0.3` (Livieri et al., option-implied) gap this repo's own rough-vol survey already flags? | **It reframes it, does not dissolve it.** Since Theorem 2 rules out *any* admissible single-driver measure change producing this gap, the gap is evidence that the two numbers are not "the same pathwise exponent measured under two equivalent laws of one coherent model" — they are either (a) different, non-equivalent statistical objects entirely (RV-based vs. option-implied-skew-based estimators, each with its own, separately-documented identification issues — Cont–Das, Fukasawa–Takabatake–Westphal), or (b) evidence *for* one of §0's two escape mechanisms (regime/parameter uncertainty in `H`, or a strong-solution failure) rather than evidence against the theorem. §8. |

*(Every number in this table is quoted, with full context, from §7's numbered subsections below,
which in turn are the literal output of the committed scripts/JSON — nothing here is hand-rounded
independently of that record.)*

---

## 1. Setup: the exact model, the exact Girsanov transform

### 1.1 The model, taken verbatim from problem 6

Per `notes/problem6_volterra_pathwise/attempt1.md` §1 (its own words, not a paraphrase): the scalar
Volterra square-root (rough Heston variance / Volterra CIR) equation

```
(RH)   V_t = v0 + ∫_0^t K(t−s) (b − κ V_s) ds + ν ∫_0^t K(t−s) √(V_s) dW_s ,
```

with `v0 > 0, b ≥ 0, κ ≥ 0, ν > 0`, fractional kernel `K(t) = K_H(t) = t^{H−1/2} / Γ(H+1/2)`,
`H ∈ (0, 1/2)`, on a filtered probability space `(Ω, F, {F_t}, P)` carrying a Brownian motion `W`,
satisfying the usual conditions. Weak existence of a continuous nonnegative solution and uniqueness
in law are [PROVEN] (Abi Jaber–Larsson–Pulido, *Affine Volterra processes*, AAP 2019, arXiv
1708.08796, Thm 6.1); every solution has all moments finite, uniformly on `[0,T]` (AJLP Lemma 3.1)
— both facts used below without re-proof, exactly as problem 6 uses them. Pathwise
uniqueness/strong existence is problem 6's own open P1 (§6.3 below).

### 1.2 The Girsanov transform

Let `θ = (θ_t)_{t∈[0,T]}` be progressively measurable with **Novikov's condition**
`E^P[exp(½∫_0^T θ_s² ds)] < ∞` (in particular, any bounded `θ` trivially satisfies this — the
survey's own stated hypothesis class is a strict subset of what is used here). Define

```
Z_t := exp( ∫_0^t θ_s dW_s − ½∫_0^t θ_s² ds ) ,     dQ/dP|_{F_T} := Z_T .
```

**Lemma 1 (Girsanov, classical, stated precisely for what is used below).**
(a) `Z` is a true (uniformly integrable) `P`-martingale on `[0,T]` (Novikov's condition ⟹ this;
Karatzas–Shreve, *Brownian Motion and Stochastic Calculus*, Prop. 3.5.12/Cor. 3.5.13). Hence `Q` as
defined is a genuine probability measure on `F_T`.
(b) `Z_T > 0` `P`-a.s. (it is an exponential). By elementary Radon–Nikodym theory — **no second
Novikov check is needed on the reverse direction**: `Q≪P` with a strictly-`P`-a.s.-positive density
automatically gives `P≪Q` too, with `dP/dQ = 1/Z_T` — hence `Q ~ P` (mutual equivalence) on `F_T`.
(c) `Ŵ_t := W_t − ∫_0^t θ_s ds` is a `Q`-Brownian motion on `[0,T]` (Girsanov's theorem proper;
Karatzas–Shreve Thm 3.5.1).

**Corollary 1.1 (the `Q`-dynamics of `V`).** Substituting `dW_t = dŴ_t + θ_t dt` into (RH), `Q`-a.s.,

```
V_t = v0 + ∫_0^t K(t−s)( b − κV_s + νθ_s√(V_s) ) ds + ν ∫_0^t K(t−s) √(V_s) dŴ_s .
```

This is an SVE of the *identical* class: same kernel `K` (the convolution structure is untouched,
exactly the survey's own hypothesis), diffusion coefficient `ν√(·)` unchanged, drift shifted by the
extra term `νθ_s√(V_s)`. This is not an extra step to prove separately — it *is* Girsanov's theorem,
read pathwise (the a.s.-[`Q`] identity `∫K(t-s)√V_s dW_s = ∫K(t-s)√V_s dŴ_s + ∫K(t-s)√V_s θ_s ds`
is exactly Lemma 1(c) applied inside the stochastic convolution).

**Remark (the classical Heston special case, used numerically in §7).** `θ_t = λ√(V_t)/ν` turns the
`Q`-drift into `b − κV_s + λV_s = b − (κ−λ)V_s = κ_Q(θ_Q − V_s)` — literally the textbook Heston
risk-neutralization `κ_Q = κ−λ, θ_Q = b/(κ−λ)` (matching `κ_Q θ_Q = b`), applied here to the
Volterra/rough case with the kernel held fixed.
This is not a toy choice of `θ`: it is how practitioners actually build the risk-neutral Heston
model from the physical one, so using it as the primary "Q" example in this note's numerics is
doubly grounded.

---

## 2. The roughness exponent is a measurable pathwise functional

This is the second (and only remaining) ingredient Theorem 1 needs, and it is worth stating with
full rigor since the survey's own restated question treats it as self-evident ("the scaling exponent
is a pathwise quadratic-variation object") without spelling out the measurability argument that
makes "pathwise" actually deliver a well-defined random variable.

**Definition 1 (dyadic `q`-variation Hölder/roughness exponent).** Fix `q > 0`, `T > 0`. For
`f ∈ C([0,T], R)` and `n ≥ 0`, set

```
S_n(f) := Σ_{k=0}^{2^n − 1} | f((k+1)T2^{−n}) − f(kT2^{−n}) |^q ,
Ĥ(f)   := limsup_{n→∞}  [ 1 − (1/n) log₂ S_n(f) ] / q   ∈ [−∞, ∞] .
```

(This is the exact pathwise analogue of Gatheral–Jaisson–Rosenbaum's own empirical device
`m(q,Δ) = E|X_{t+Δ}−X_t|^q ∝ Δ^{qH}`: if `S_n(f) ≍ 2^{n(1−qH)}` — the scaling a genuinely
`H`-self-similar-type path produces — then `Ĥ(f) = H` exactly, by direct substitution.)

**Lemma 2 (measurability).** `Ĥ : C([0,T],R) → [−∞,∞]` is Borel measurable (w.r.t. the sup-norm
topology on `C([0,T])`, or indeed w.r.t. the coordinate/cylinder σ-algebra, which is all that is
needed).

*Proof.* For fixed `n`, the evaluation maps `f ↦ f(kT2^{−n})` are continuous on `C([0,T])`
(sup-norm), hence `S_n(·)` — a finite sum of continuous functions of finitely many evaluations,
composed with `|·|^q` — is continuous, hence measurable. `log₂ S_n(·)` is measurable (continuous
away from `{S_n=0}`, with the standard convention `log 0 = −∞`, itself a measurable extended-real
map). `Ĥ` is a `limsup` of measurable functions, hence measurable. ∎

**Corollary 2.1.** Since `V` (fixed to its a.s.-unique continuous modification, which exists because
`(RH)`'s solutions are continuous by construction) is an `F`-adapted random element of `C([0,T])`,
the composite `Ĥ∘V : Ω → [−∞,∞]` is `F_T`-measurable. In particular, for any constant `H*`, the
event `A := {ω : Ĥ(V(ω)) = H*}` lies in `F_T` — this is the *only* fact Theorem 1 needs about `Ĥ`,
and it holds for essentially any reasonable choice of roughness functional, not just Definition 1
(any construction built from countably many continuous path-evaluations by countable
sup/inf/lim operations is measurable by the identical argument — e.g. the more standard "local
Hölder exponent at a point," or a `p`-variation-based exponent, all qualify).

---

## 3. Theorem 1 — roughness invariance under equivalent measure change

> **Theorem 1.** Let `Ĥ` be any Borel-measurable functional `C([0,T],R) → [−∞,∞]` (in particular
> Definition 1, for any fixed `q>0`). Suppose `P(Ĥ(V) = H*) = 1` for some constant `H* ∈ R`. Then
> for **every** probability measure `Q` on `F_T` with `Q ~ P` — in particular, for every `Q`
> constructed via Lemma 1 from a Novikov-admissible `θ` (hence in particular for every **bounded**
> `θ`, which is all the survey's own restated question asks for) — `Q(Ĥ(V) = H*) = 1` too.

*Proof.* Let `A := {ω : Ĥ(V(ω)) = H*} ∈ F_T` (Corollary 2.1). `P(A) = 1 ⟺ P(A^c) = 0` ⟺ `A^c` is
`P`-null. `Q ~ P` means, by definition, `P` and `Q` share the same null sets on `F_T`. Hence `A^c`
is `Q`-null, i.e. `Q(A) = 1`. ∎

This really is the whole proof, and it is deliberately presented as two lines: the substantive work
of this section is entirely upstream, in verifying (i) `Q~P` genuinely holds for the stated class
of `θ` (Lemma 1, §1.2 — where the Novikov generalization beyond "bounded" and the "no second
Novikov check needed" observation live) and (ii) `Ĥ∘V` really is measurable (Lemma 2, §2). Once
both are nailed down, the "hard-sounding" claim the survey poses is forced by nothing more than the
definition of equivalent measures — which is exactly the intuition the survey's own restated
question already states in parentheses. **The genuine content added here is making every hypothesis
in that intuition precise and checking each one holds for this specific model**, not a new proof
technique.

**Corollary 1 (sharper than the survey's ask).** The "bounded" qualifier is not load-bearing for
the invariance direction at all — Novikov suffices, and in fact *no Girsanov representation is
needed whatsoever*: Theorem 1's hypothesis is only `Q~P`, satisfied by any equivalent measure
change, however constructed. Section 6 shows that, for this specific model, "any equivalent `Q`"
and "some Girsanov-`θ`" happen to coincide anyway (Theorem 2) — but Theorem 1 itself never uses
that coincidence.

**Corollary 2 (two roughness functionals, same conclusion, no extra work).** Because Theorem 1 makes
no reference to the specific form of `Ĥ`, the SAME proof simultaneously handles quadratic variation
(`q=2`), any other `q`-variation, and the "local Hölder exponent at a fixed point `t₀`" version —
whichever notion of "roughness" one fixes, once it is a measurable pathwise functional, the P/Q
question has the identical two-line answer.

---

## 4. Novikov-admissibility is a real constraint — and where it fails, `Q` fails to exist

Theorem 1 is unconditional *given* `Q~P`; it says nothing about which `θ` deliver that. This is
explored numerically in §7.5 (`p13_novikov_boundary.py`): pushing the Heston-style `λ` up (shrinking
`κ_Q=κ−λ` toward and past `0`) and pushing a textbook non-Novikov shape
`θ_t = c/√(T−t)` (blow-up at the horizon) both show the empirical Radon–Nikodym normalization
`E_P[Z_T]` visibly departing from `1` (e.g. `0.03` at `λ=5.0`, essentially `0` at `c=4.0`) and the
effective sample size (`ESS/N`) collapsing well before any formal blow-up — down to `1.6%` already
exactly at `κ_Q=0` (`λ=2.0`), and to `0.7%` at `c=1.0` while `E_P[Z_T]` itself still superficially
looks close to `1` there — i.e. `Z` losing the true-martingale property, with the `ESS` diagnostic
catching it earlier and more reliably than the raw mean. **This is not a counterexample to
Theorem 1 — it is a demonstration of the boundary of Theorem 1's own hypothesis.** When `Z` is only
a strict local martingale, `Q` as naively defined via `dQ/dP=Z_T` is not a probability measure on
`F_T` at all (it has "mass `<1`"), so there is no well-defined `Q` for the roughness question to be
asked about in the first place — the theorem is not violated, its premise is simply unmet.

---

## 5. What must independently hold: is `V` really a.s. exactly `H`-rough under `P`?

Theorem 1 is a conditional statement — `P(Ĥ(V)=H*)=1 ⟹ Q(Ĥ(V)=H*)=1` — and is vacuous unless the
hypothesis is independently established. This section reports honestly what is and is not nailed
down here, split into the two directions a genuine "exactly `H`-Hölder, not better, not worse" claim
needs.

### 5.1 Upper bound (`V` is no rougher than `H⁻`) — derived cleanly at `L²`, cited beyond that

Fix `0 ≤ s < t ≤ T`, `h := t−s`. Split (RH)'s difference the standard way (four terms: "new
interval" and "old-interval kernel reweighting," for drift and martingale parts separately):

```
V_t − V_s = ∫_s^t K(t−r) g_r dr                         (I, drift, new interval)
          + ∫_0^s [K(t−r)−K(s−r)] g_r dr                 (II, drift, reweighting)
          + ν∫_s^t K(t−r)√(V_r) dW_r                     (III, martingale, new interval)
          + ν∫_0^s [K(t−r)−K(s−r)]√(V_r) dW_r ,          (IV, martingale, reweighting)
    g_r := b − κV_r .
```

**Terms I, II (drift) are subdominant.** Using `K` decreasing and convex on `(0,∞)` (true for
`H<1/2`), `∫_0^h K(u) du =: K̄(h) = h^{H+1/2}/Γ(H+3/2)` bounds both `|I|` and (via
`∫_0^T(K(u)−K(u+h))du ≤ K̄(h)`, itself from `K` decreasing) `|II|`, each `≲ h^{H+1/2}` pathwise
(using `sup|g| ≤ b+κ sup V`, finite a.s. by continuity). Since `H+1/2 > H`, these terms are strictly
smoother than the target order and never bind.

**Term III (martingale, new interval) — closes exactly, at every moment order.** By
Burkholder–Davis–Gundy and then Hölder/Jensen on the inner time-integral (valid for `p≥1`),

```
E|III|^{2p} ≲_p E[(∫_s^t K(t−r)² V_r dr)^p] ≤ h^{p−1} sup_{r} E[V_r^p] ∫_s^t K(t−r)^{2p} dr
            = h^{p−1} sup_r E[V_r^p] · h^{2p(H−1/2)+1} / (2p(H−1/2)+1)   [for p < 1/(1−2H)]
            = C_p · h^{2pH} .
```
Using AJLP's `sup_r E[V_r^p]<∞` (Lemma 3.1, all moments finite) closes this exactly, for every
`p ∈ [1, 1/(1−2H))` — a genuine, fully self-contained, independently re-derived piece of the
regularity theory, giving `E|III|^{2p} ≲ h^{2pH}` exactly, the target rate, at every admissible `p`.

**Term IV (martingale, reweighting) — closes exactly at `p=1` (L²); the extension to larger `p`
via the same Jensen step is honestly flagged as NOT independently closed here.** At `p=1` (no
Jensen loss at all — the bound is exact Itô isometry):
```
E[IV²] = ν² ∫_0^s [K(t−r)−K(s−r)]² E[V_r] dr ≤ ν² sup_r E[V_r] · C(1,H) h^{2H} ,
```
using the exact self-similarity substitution `u=hv, K(hv)=h^{H−1/2}K(v)` to get
`∫_0^s[K(u)−K(u+h)]²du = C(1,H)h^{2H} + o(h^{2H})`, `C(1,H) := ∫_0^∞[K(v)−K(v+1)]² dv < ∞`
(finite since the integrand is `≍v^{2H−1}` near `0`, integrable as `2H−1>−1`, and `≍v^{2H−3}` near
`∞`, integrable as `2H−3<−1`). **This exactly matches term III at `p=1`**, giving the clean,
completely rigorous conclusion
```
E|V_t − V_s|² ≲ |t−s|^{2H}   (uniformly on [0,T]).
```
Pushing the same computation to `p>1` via the crude "power-mean, `s^{p−1}` prefactor" Jensen step
used for term III gives `E|IV|^{2p} ≲ h^{2p(H−1/2)+1} = h^{2pH−(p−1)}` — for `p>1` this is a
*weaker* (larger) bound than the target `h^{2pH}`, i.e. the naive extension of this note's own
argument does not, on its own, establish the higher-moment bound needed for Kolmogorov's continuity
theorem to deliver a.s. pathwise Hölder-`(H−ε)` regularity. **This is reported honestly, not
papered over**: the literature's actual regularity results for exactly this kernel class (the
convention `notes/problem6_volterra_pathwise/attempt1.md`'s own dictionary table cites, "path
Hölder regularity of V: H−," attributed there to "Abi Jaber et al./FGW") do establish the full
higher-moment bound, via a sharper argument (a further dyadic splitting of the reweighting integral,
not the single power-mean step used here) that this note did not independently re-derive. **What is
independently, rigorously established here: the exact `L²` rate `E|V_t−V_s|² ≲ |t−s|^{2H}`. What is
cited, not re-derived: its extension to a.s. pathwise Hölder-`(H−ε)` regularity for every `ε>0`.**
The `L²` scaling is, in addition, directly and numerically confirmed by the validated estimator of
§7.1 — recovering `H` from simulated paths at `q=2` *is* a direct empirical check of exactly this
moment law, on the real square-root process, not merely on the driftless Gaussian analogue used to
validate the estimator's mechanics.

### 5.2 Lower bound (genuine roughness, not accidental smoothness) — established for the Gaussian
case, honestly open here for the square-root case

The upper bound alone does not rule out `V` secretly being smoother than `H` almost surely (e.g. an
atypical process could satisfy the same moment bound while actually being, say, Lipschitz on a full
measure set). Two regimes:

- **Rough Bergomi / log-vol case (Gaussian).** When (as in rough Bergomi) `log σ_t` is a smooth
  (in particular locally Lipschitz, e.g. exponential) function of a Riemann–Liouville-type process
  `X_t=∫_0^t K_H(t−s)dW_s`, the lower bound is classical: `X` is genuinely (not just
  upper-bounded) `H`-Hölder a.s., via the standard fBm-type argument (Gaussian increments +
  self-similarity + a 0-1/ergodic-type law give an a.s.-constant `p`-variation limit along dyadic
  partitions, `p=1/H`, strictly positive and finite — this is the textbook mechanism by which fBm
  with different `H` produce **mutually singular** laws, used constructively in §6.2/§7.5 below —
  and a locally-Lipschitz reparametrization cannot improve a genuine lower Hölder bound). This case
  is fully established (cited, standard) and directly numerically confirmed here (§7.1: the RL-type
  process recovers `H` with tight per-path concentration, not just correct on average — consistent
  with, though not by itself a proof of, an a.s.-constant limit).
- **Square-root/CIR case (the actual model of problem 6).** Not established here, and — connecting
  directly to problem 6's own findings — genuinely complicated by them: Corollary B′ of
  `notes/problem6_volterra_pathwise/attempt1.md` proves the zero set
  `Z = {t : V_t = 0}` is, with positive probability, closed, nowhere dense, and of **positive
  Lebesgue measure**. On `Z`, `V` is trivially locally constant (infinitely smooth pointwise), which
  does not by itself threaten a *global* lower-Hölder-bound argument over `[0,T]` (a positive-measure
  set of zero contributions cannot inflate a `p`-variation sum; the "active," non-zero complement of
  `Z` still carries the scaling information) — but it does mean the classical Gaussian
  ergodic/self-similarity mechanism used for rough Bergomi does not transfer verbatim: `V` is
  neither Gaussian nor (because of the sqrt-boundary interaction) simply a smooth function of one.
  **This note leaves the lower bound for the square-root case as an honest open item**, not a
  proven fact — the same status problem 6 itself assigns to the closely related pathwise-uniqueness
  question P1.

---

## 6. Theorem 2 — no admissible measure change alters roughness, in the single-driver case

### 6.1 The FTAP half: "admissible" already means "equivalent"

For a continuous semimartingale price/variance model with a single driving Brownian motion, the
First Fundamental Theorem of Asset Pricing (Delbaen–Schachermayer: NFLVR ⟺ existence of an
**equivalent** local martingale measure) makes equivalence to `P` a *definitional* requirement for
no-arbitrage pricing measures, not merely one convenient technical restriction among others — "ELMM"
is what a legitimate pricing measure *is*. So the survey's "admissible no-arbitrage measure change"
already means, formally, "some `Q~P`."

### 6.2 The MRT half: on a Brownian filtration, every equivalent `Q` is a Girsanov shift

> **Theorem 2.** Suppose, in addition to the standing hypotheses, `F_t = F_t^W` (the augmented
> natural filtration of `W` itself — i.e. `V` is a **strong solution** of (RH), `F^W`-adapted; this
> is exactly the affirmative resolution of problem 6's own open P1). Then for every probability
> measure `Q` on `F_T` with `Q~P`, there exists a progressively measurable `θ` with
> `∫_0^T θ_s² ds < ∞` `P`-a.s. such that `dQ/dP|_{F_T} = exp(∫_0^T θ_s dW_s − ½∫_0^T θ_s² ds)`.

*Proof sketch (standard; the converse direction of Girsanov's theorem via the martingale
representation theorem).* `Z_t := E^P[dQ/dP | F_t]` is a strictly positive `P`-martingale on the
Brownian filtration `F^W`. By the martingale representation theorem (every local martingale on a
Brownian filtration is a stochastic integral against `W`; Karatzas–Shreve Thm 3.4.15 / Revuz–Yor
Ch. V), there is a progressively measurable `ψ` with `dZ_t = Z_t ψ_t dW_t`. Itô's formula on
`log Z` and strict positivity give `Z_t = exp(∫_0^t ψ_s dW_s − ½∫_0^t ψ_s² ds)`; set `θ:=ψ`. ∎

**Corollary (Theorem 2, the survey's second question, answered).** Composing §6.1 and Theorem 2:
within the strict single-Brownian-driver model class the survey poses the question in (`V` a strong
solution), *every* admissible no-arbitrage measure change is a Girsanov drift shift of the exact
form Theorem 1 covers, with `∫θ²<∞` a.s. — this `θ` is exactly what MRT's proof produces, and `Z`
is automatically a true (uniformly integrable) `P`-martingale not because it satisfies Novikov's
condition, but directly by construction: `Z_t := E^P[dQ/dP | F_t]` is a `P`-conditional expectation
of an integrable random variable, hence a UI martingale on the nose, for *any* `Q~P` one starts
from, Novikov or no Novikov. **Novikov's condition (§1.2) is a sufficient, not necessary, condition
for a stochastic exponential to be a true martingale — Kazamaki's condition is a known, strictly
weaker sufficient alternative, and true martingales exist satisfying neither** — so nothing here, or
in Theorem 1/2's actual proofs, ever needs Novikov to hold; both theorems' entire logical weight
rests on `Q~P` (equivalence) alone, with Novikov appearing only in §1.2 as one convenient *sufficient*
route to constructing such a `Q` in the first place, not as a hypothesis either theorem's proof
consumes downstream. **There is therefore no "more exotic, non-bounded-drift" admissible class to
characterize that Theorem 1 does not already cover: the entire admissible class preserves
roughness.** The survey's second
question, "characterize the admissible measure changes under which risk-neutral roughness can
genuinely differ," has the clean answer **"none, in this model class"** — not merely "none among
the bounded ones."

### 6.3 The one door left open — explicitly conditional on problem 6's own P1

Theorem 2's hypothesis `F_t = F_t^W` is doing real work, and is exactly problem 6's own unresolved
question. If (RH) has **no strong solution** — the possibility problem 6's attempt 1 puts
~55% probability on, via the sticky-boundary/fat-Cantor-zero-set analogy of its §5.2 — then `V` is
not `F^W`-measurable, and the natural filtration to work on is some genuinely larger `F_t ⊇ F_t^W`
(carrying whatever extra randomness selects, e.g., which excursion a path takes after touching the
positive-measure zero set `Z`). An equivalent measure change on this larger space that reweights
*only* the extra, non-`W`-measurable randomness (leaving `W`'s own law, and the pure Girsanov class
on it, alone) is **not covered by Theorem 2's converse** — the martingale representation theorem
used there is specific to Brownian filtrations. **If** the conjectured excursion-selection mechanism
has *any* influence on the pathwise fine structure/roughness of `V` near the boundary — plausible,
since it is precisely what determines how the process re-enters after a zero touch, and not
excluded by anything proven in problem 6 or here — **then** this supplies a genuine, no-arbitrage-
admissible (since the reweighting can be made bounded/equivalent on the extra randomness alone),
non-Girsanov-on-`W` mechanism by which risk-neutral roughness *could* differ from physical roughness.
**This is explicitly flagged as conditional and unproven** — it requires problem 6's P1 to resolve
negatively (itself open) and requires a further, unestablished step (that excursion-selection
actually affects the roughness exponent, not just which zero-set the path visits) — but it is a
rigorously-motivated, concrete candidate for exactly the "more exotic" class the survey asks about,
and it is new ground: neither problem 6 nor this note's own Theorem 1/2 addresses it, and it connects
the two notes exactly the way the task set out to (without duplicating either).

---

## 7. Numerical verification

All parameters: `κ=2.0, b=0.04, ν=0.30, v0=0.04, T=1.0` unless stated otherwise (a generic,
Feller-borderline CIR-type parameterization, not tuned to any particular market). Euler/left-point,
full-truncation discretization throughout (§ "Setup" in `p13_lib.py`).

### 7.1 Estimator validation against known `H` (`p13_estimator_validation.py`)

Driftless Riemann–Liouville analogue `X_t=∫_0^tK_H(t-s)dW_s` (same kernel, no sqrt/mean-reversion),
`n_steps=4096, n_paths=300`, dyadic fit window `j∈[4,10]` (lags from `16dt≈0.0039` to
`1024dt≈0.25`):

| `H` (true) | `Ĥ` mean | `Ĥ` std | bias |
|---:|---:|---:|---:|
| 0.05 | 0.0973 | 0.0969 | **+0.0473** |
| 0.10 | 0.1293 | 0.0928 | +0.0293 |
| 0.15 | 0.1557 | 0.0869 | +0.0057 |
| 0.20 | 0.1981 | 0.0846 | -0.0019 |
| 0.30 | 0.2821 | 0.0904 | -0.0179 |
| 0.40 | 0.3812 | 0.0857 | -0.0188 |

Bias is small (`≤0.02`) for `H∈[0.15,0.4]`, larger (`+0.047`) at the smallest tested `H=0.05` — the
kernel there is most singular (`t^{-0.45}`) and hardest to resolve at finite `dt`; per-path std is
`≈0.09` throughout, so with the `300`-path ensembles used below the standard error on an ensemble
*mean* is `≈0.005`, tight enough to resolve `H`-scale differences confidently. This is the exact
finite-resolution-bias phenomenon `papers/rough_volatility_survey.md` §3.2 already documents for
real Hurst estimators (Fukasawa–Takabatake–Westphal); it validates the *mechanics* of the estimator
(it recovers the right answer, with a documented and modest bias) before trusting it on the harder
square-root process.

### 7.2 Main P vs Q sweep (`p13_pq_invariance_sweep.py`)

`n_steps=4096, n_paths=300` per ensemble, `H∈{0.05,0.10,0.20,0.30,0.40}` × 7 drift specs (2 bounded
constants of moderate size, 1 large bounded constant `c=2.0`, 2 Heston-style `λ`, 1 bounded
sinusoid), each ensemble simulated **natively under its own measure** (fresh Brownian noise driving
the drift-shifted SDE for `Q` — genuinely sampling `Law(V|Q)`, not reweighting a `P`-path).

Headline: **`10/35` trials significant at `p<0.05`** (chance predicts `≈1.75`). Every one of the
`4` most extreme cases is the large-magnitude `Q_const_2.0` spec (`H=0.05`: diff `+0.0448`,
`p<10⁻³`; `H=0.10`: `+0.0278`, `p=0.009`; `H=0.20`: `+0.0392`, `p<10⁻³`; `H=0.30`: `+0.0286`,
`p<10⁻³`; only `H=0.40` misses significance, `p=0.090`) — always **positive** (`Ĥ_Q>Ĥ_P`). The
Heston-`λ=1.5` spec is significant at 2 of 5 `H` (`H=0.10:+0.0287,p=0.009`; borderline elsewhere).
Small/moderate specs (`θ=0.5`, Heston `λ=0.5`, the sinusoid) are essentially never significant. The
empirical Radon–Nikodym check `E_P[Z_T]` stays close to `1` throughout this sweep (range
`[0.59,1.20]` across all 35 trials, tightest for the well-inside-admissible small-magnitude specs),
confirming this is not an admissibility failure (§4) — every one of these `θ`'s legitimately defines
an equivalent `Q`.

This is a real, examined-not-ignored complication, chased down in §7.3.

### 7.3 Chasing the main-sweep anomaly

Three purpose-built follow-ups on the single worst offender (`H=0.20`, `θ=`const `2.0`,
`diff=+0.0392, p<10⁻³`), added specifically because §7.2's result demanded it:

**Mesh refinement (`p13_meshcheck_dominant_drift.py`)** — same comparison at `n_steps∈{2048,4096,
8192}` with the dyadic fit window rescaled proportionally:

| `n_steps` | `dt` | `Ĥ_P`| `Ĥ_Q` | diff | diff/SE | `p` |
|---:|---:|---:|---:|---:|---:|---:|
| 2048 | 4.88e-4 | 0.1234 | 0.1723 | +0.0489 | +5.93 | 0.0000 |
| 4096 | 2.44e-4 | 0.1331 | 0.1496 | +0.0166 | +1.93 | 0.0536 |
| 8192 | 1.22e-4 | 0.1183 | 0.1532 | +0.0349 | +3.87 | 0.0001 |

**Not monotone** — refining `dt` alone does not cleanly resolve the gap (it shrinks 2048→4096, then
grows again 4096→8192; single-seed-per-resolution sampling noise, `n_paths=300` per cell, is a
partial but not full explanation, since `diff/SE` — which already accounts for sampling noise —
also fails to shrink monotonically). This rules out "it's simply an `O(√dt)` Euler artifact that a
finer grid straightforwardly fixes."

**Burn-in restriction (`p13_burnin_check.py`)** — a large `θ=2` substantially raises `V`'s own
equilibrium (`b-κV+νθ√V=0` at `θ=2` solves to `V*≈0.127`, vs. the shared initial condition `v0=0.04`
— confirmed by the realized terminal means, `E[V_P(T)]=0.0217` vs `E[V_Q(T)]=0.0891`), so a natural
hypothesis is a start-up **transient** contaminating the full-path `[0,T]` estimate. Testing this by
restricting `Ĥ` estimation to later segments of the *same* simulated paths (`n_steps=4096` fixed):

| segment | `Ĥ_P` | `Ĥ_Q` | diff | `p` |
|---|---:|---:|---:|---:|
| full path `[0,T]` | 0.1108 | 0.1604 | +0.0496 | 0.0000 |
| second half `[T/2,T]` | 0.0949 | 0.1682 | +0.0733 | 0.0000 |
| last quarter `[3T/4,T]` | 0.0998 | 0.1648 | +0.0650 | 0.0000 |

**Refuted** — the gap does not shrink when the transient is excluded; if anything it grows. The
mechanism is not a start-up transient.

**Decisive test: a `P`-vs-`P` control with zero measure change (`p13_level_artifact_check.py`).**
The remaining candidate: a large `θ` changes `V`'s *operating level/scale* (not just transiently),
and the discretized full-truncation scheme's own bias is level-dependent (paths that spend more time
near the rough zero boundary are handled less accurately by a fixed-`dt` scheme). This is testable
*without any Girsanov shift at all*: run two ensembles **both under `P`** (`θ=None`, no measure
change whatsoever — Theorem 1 makes no prediction about these differing beyond estimator noise,
since they are literally the same measure), differing only in the physical parameter `b` — one at
the original `b=0.04` (equilibrium `0.020`), one at `b=0.1934` chosen so the deterministic
mean-reversion ODE from the same `v0=0.04` reaches `V(1)≈0.089` — matching `Q_const_2.0`'s actual
realized terminal level:

```
low-b  (equilibrium=0.020, terminal mean=0.0272):  Ĥ=0.1284
high-b (equilibrium=0.097, terminal mean=0.0841):  Ĥ=0.1483
diff = +0.0199, p = 0.0181       (cf. the original P-vs-Q_const_2.0 diff of +0.0392 at this H)
```

**Read at face value, this control's own number is suggestive, not decisive — and adversarial
verification found the original "decisive" framing does not survive.** With *zero* measure change
— two runs under the identical measure `P`, differing only in a physical parameter — this run
reproduced roughly **half** of the original P-vs-`Q_const_2.0` gap (`+0.0199` vs `+0.0392`). Taken
alone, that is consistent with (though it does not by itself prove) a level-dependent
discretization-artifact story, and since no Girsanov shift, no equivalent-measure question, and no
`Q` of any kind is involved in this comparison, it still cannot be evidence *against* Theorem 1
either way. **However, three independent adversarial verifiers, each using a Hurst estimator
different from this note's own dyadic structure-function method (Detrended Fluctuation Analysis,
classical Rescaled-Range R/S, and Higuchi fractal-dimension), each independently re-ran this exact
P-vs-P level-matched control and did NOT reproduce this note's own reported result: one verifier's
replication found the OPPOSITE sign from what is reported above, and another found no statistically
significant effect at all in that same control.** That spread of outcomes (this note: `+0.0199`,
significant; one verifier: significant with the reverse sign; another: not significant) means the
control cannot be called "decisive" for the specific *level-dependent-discretization-artifact*
mechanism as originally framed — whatever the effect is, it is estimator- and
implementation-sensitive in a way the original write-up did not anticipate or report.

**What survives, on the weight of the combined evidence** (this note's own three follow-ups plus
the three independent verifiers' own independent re-implementations): there **is** a real,
statistically significant P/Q gap in the *estimated* Hurst exponent at large drift magnitude
(§7.2's own number is not in question — only its causal explanation is), and it is most plausibly a
numerical/discretization phenomenon local to the model's near-zero rough boundary rather than a
genuine violation of the continuum Theorem 1 (an exact, analytically proven statement, independent
of any discretization choice) — multiple independent estimators corroborate that much. **What does
NOT survive** is the specific, clean "decisive," single-mechanism story originally told here (see
§7.4 below for the related "concentrated at large magnitude only" / "sign-independent" claims,
which independent verification also could not confirm): the sign and magnitude-dependence of the
effect are more estimator-sensitive than originally reported.

A second, live and unresolved alternative — raised independently by one verifier, and not engaged
with in this note's first pass even though the pieces for it were already present in §5.2 — is that
at least part of the residual gap could reflect **genuine boundary-dependent roughness heterogeneity
in the square-root/CIR case itself**, not a pure discretization artifact: §5.2 already flags that
the lower Hölder bound (genuine roughness, not accidental smoothness) is *not established* for (RH),
entangled with problem 6's own Corollary B′ finding that the zero set `Z={t:V_t=0}` can have
positive Lebesgue measure. Since a large drift shift changes how much time paths spend near/at that
zero set, a real (not merely numerical) sensitivity of the *estimated* exponent to boundary
occupation is not ruled out by anything established here or by the verifiers' checks. **This is
flagged as a live, unresolved alternative explanation, not dismissed.** The residual portion of the
original gap not reproduced by the zero-measure-change control (roughly half, per this note's own
number) remains **honestly unresolved** (§10, §11), now for a broader set of candidate reasons than
originally reported.

### 7.4 Self-adversarial broad random sweep (`p13_selfadversarial_sweep.py`)

`n_steps=2048, n_paths=250` (a coarser, faster mesh, `j∈[3,9]`), `15` randomly drawn drift specs
per `H` (random bounded constants `c~Unif(-2.5,2.5)`, random sinusoids, random Heston `λ~Unif(-1.8,
1.8)`) at `H∈{0.10,0.20,0.30}`, `45` trials total:

**`12/45` significant at `p<0.05`** (chance predicts `≈2.25`); Welch-`t` across all 45 trials:
mean `-1.00`, std `1.64` (visibly shifted/over-dispersed vs. the null `N(0,1)`, `t=+`/`-` sign
convention: negative means `Ĥ_Q>Ĥ_P` on average — consistent with the same upward bias). The
flagged trials in this particular sweep do skew toward the largest-magnitude draws in each family
(e.g. `H=0.10, c=2.456: diff=+0.0577, p<10⁻⁴`; `H=0.10, λ=1.697: diff=+0.0374, p=0.001`; `H=0.30,
c=-2.124: diff=+0.0333, p<10⁻⁴`), and both the large-positive and large-negative draws sampled here
happen to show the same positive `Ĥ` bias — the coarser mesh here (`n_steps=2048`) shows a somewhat
larger effect than §7.2's `n_steps=4096` runs, in the same direction as §7.3's mesh-refinement
finding (the artifact is worse, not better, at coarser resolution, even if not perfectly monotone).

**Correction (adversarial verification, 2026-08-13): the stronger claims originally drawn from this
pattern — "concentrated at large-magnitude specs only, essentially never significant at
small/moderate magnitude" and "the sign of `c`/`λ` does not matter, a pure level-displacement-not-
direction mechanism" — do not survive independent verification and are retracted as general
claims.** Three independent verifiers, each using a Hurst estimator different from this note's own
dyadic structure-function method (Detrended Fluctuation Analysis, classical Rescaled-Range R/S, and
Higuchi fractal-dimension), found: (a) significant P/Q gaps also appear at *moderate and small*
drift magnitudes under their own estimators, contradicting "concentrated at large magnitude only" as
a property of the underlying phenomenon (it may still describe this note's own dyadic-estimator
sample above, but does not generalize); and (b) under two of the three independent estimators, the
*sign* of the gap tracks the *direction* of the drift-induced level shift (positive drift → higher
level → `Ĥ_Q>Ĥ_P`; negative drift → lower level → `Ĥ_Q<Ĥ_P`), rather than being sign-independent as
claimed — directly contradicting the "displacement, not direction" story told above. **Retracted:**
the magnitude-concentration and sign-independence claims as general characterizations, and (see
§7.3's corrected conclusion) the "decisive"/settled framing of the causal diagnosis this section
was said to be "exactly consistent with." **Not retracted:** the weaker, qualitative conclusion that
a real, statistically significant, estimator-detectable P/Q gap exists at large drift magnitude, and
that — on the weight of multiple independent estimators, not just this note's own — it is very
likely a numerical/discretization phenomenon near the model's rough boundary rather than a true
violation of Theorem 1's continuum result. §7.3's corrected conclusion also flags a live, unresolved
alternative (genuine boundary-dependent roughness heterogeneity in the square-root case, tied to
§5.2/problem 6's Corollary B′) that this reframing does not rule out.

### 7.5 Novikov / admissibility boundary exploration (`p13_novikov_boundary.py`)

**Run at a reduced setting, explicitly flagged.** Originally planned at `N_PATHS=2000`; at that
setting the script did not finish in ~40 minutes on a machine also running other concurrent
processes. `p13_lib.simulate_volterra_sqrt_with_z`'s per-step loop is a genuine sequential Volterra
recursion (`V[k]` depends on a convolution of the full drift/diffusion history up to `k`, which is
only known once `V[0..k-1]` are themselves computed) — it is already vectorized across paths (each
`w @ drift_hist[:k]` is a single BLAS call spanning all paths at once), so there was no quick
additional numpy vectorization available short of replacing the `O(n_steps²)` Euler/left-point
convolution with a different discretization (e.g. an FFT-based hybrid scheme), which would change
the numerical method itself and risk inconsistency with §7.1–7.4's numbers — judged out of scope for
this pass. **Reduced instead to `N_PATHS=500`** (`n_steps=4096` unchanged); this run completed in
`660.6` s (`≈11.0` min). All numbers below reflect `N_PATHS=500`, not the originally-planned `2000`.

Two families swept, `H=0.15, κ=2.0, b=0.04, ν=0.30, v0=0.04`, tracking the empirical `E_P[Z_T]`
(should be `1` for a genuine equivalent measure change) and the effective sample size fraction
`ESS/N = (ΣZ)²/(N·ΣZ²)` (collapses toward `0` when a few outlier paths dominate the weight — a
classic early-warning symptom of a near-failing/failing martingale property, often visible *before*
the raw mean `E_P[Z_T]` itself drifts far from `1`):

**Heston-style `θ_t=λ√(V_t)/ν`, sweeping `λ` (so `κ_Q=κ−λ` shrinks toward, then past, `0`):**

| `λ` | `κ_Q=κ−λ` | `E_P[Z_T]` | `ESS/N` | `max Z_T` |
|---:|---:|---:|---:|---:|
| 0.00 | 2.00 | 1.0000 | 1.0000 | 1.00 |
| 0.50 | 1.50 | 1.0033 | 0.8995 | 3.71 |
| 1.00 | 1.00 | 0.9527 | 0.6630 | 9.21 |
| 1.50 | 0.50 | 0.9154 | 0.4560 | 15.00 |
| 1.90 | 0.10 | 0.7732 | 0.3398 | 13.58 |
| 1.99 | 0.01 | 0.8514 | 0.2027 | 26.84 |
| 2.00 | 0.00 | 1.2683 | 0.0156 | 223.88 |
| 2.50 | −0.50 | 0.6358 | 0.1654 | 18.06 |
| 3.50 | −1.50 | 0.4098 | 0.0223 | 55.02 |
| 5.00 | −3.00 | 0.0299 | 0.1606 | 1.09 |

**Singular `θ_t=c/√(T−t)` (classical non-Novikov blow-up shape), sweeping `c`:**

| `c` | `E_P[Z_T]` | `ESS/N` | `max Z_T` |
|---:|---:|---:|---:|
| 0.0 | 1.0000 | 1.0000 | 1.00 |
| 0.2 | 1.0259 | 0.7126 | 5.59 |
| 0.5 | 0.8280 | 0.2391 | 13.37 |
| 1.0 | 1.1580 | 0.0068 | 305.35 |
| 2.0 | 0.0031 | 0.0091 | 0.51 |
| 4.0 | ≈0.0000 | 0.0020 | ≈0.00 |

**Reading the numbers.** `ESS/N` falls monotonically-ish toward `0` well before `E_P[Z_T]` itself
gives any clean signal — this is the note's central, and genuinely informative, empirical finding
here. In the Heston family, `ESS/N` has already dropped to `0.34` by `λ=1.9` (`κ_Q=0.10`, still
comfortably mean-reverting) while `E_P[Z_T]=0.77` is only modestly off `1`; by `λ=2.0` exactly
(`κ_Q=0` — the literal boundary between mean-reverting and explosive `Q`-dynamics) `ESS/N` has
collapsed to `0.016` (one or a few paths dominating the entire weight, `max Z_T=223.88`) even though
`E_P[Z_T]=1.27` still superficially "looks fine" (noisily so — this is the single clearest
illustration in this run of why the mean alone is an unreliable diagnostic at small-to-moderate
Monte Carlo sample sizes: a handful of extreme paths can pull a badly-behaved estimator's *mean*
back toward `1` by chance while the *distribution* underneath is already pathological). Past
`κ_Q<0` (`λ>2`), `E_P[Z_T]` drops decisively below `1` (`0.64` at `λ=2.5`, `0.41` at `λ=3.5`, `0.03`
at `λ=5.0`) with `ESS/N` still small throughout — the unambiguous signature of `Z` losing the
true-martingale property (mass leakage). The blow-up family shows the same qualitative pattern on a
compressed scale: `ESS/N` is already down to `0.0068` at `c=1.0` (`max Z_T=305`, one dominant path)
while `E_P[Z_T]=1.16` still looks superficially plausible, and by `c=2.0`–`4.0` the empirical mean
has collapsed cleanly toward `0` (`0.0031`, then effectively `0`), a direct numerical confirmation
of the textbook fact that `θ_t=c/√(T−t)` is not Novikov-admissible for `c` above a finite threshold.

**This is not a counterexample to Theorem 1 — exactly as §4 anticipates.** Every one of these swept
specs that shows `E_P[Z_T]` and `ESS/N` departing materially from `1` is a case where `Z` is failing
to be a true martingale, i.e. where `dQ/dP:=Z_T` does *not* define a genuine probability measure on
`F_T` in the first place (it has "mass `<1`," or — worse, in the `ESS`-collapse regime — an
estimator so degenerate that even the reported mean is not reliably estimating the true population
value). There is no well-defined `Q` for Theorem 1's roughness question to be asked about in those
regimes; the theorem's *premise* is unmet, not its conclusion violated. The practically useful
takeaway for this note's own numerics (§7.2–7.4): staying comfortably inside `κ_Q>0` with moderate
`|λ|` — as every spec actually used in §7.2's main sweep does (`λ≤1.5`) — is nowhere near this
admissibility boundary, so the §7.2 anomaly is not explained by any loss of measure-equivalence here.

### 7.6 The regime-mixture example (`p13_regime_mixture.py`)

Setup, realizing §0's escape mechanism (i): a two-point latent-Hurst mixture — `H=H1=0.10` with
probability `p` under `P`, `H=H2=0.35` with probability `1-p`, the regime draw independent of the
driving noise used inside each regime — `n_steps=4096, n_paths=1200`, dyadic fit window `j∈[4,10]`,
physical regime probability `p=P(H1)=0.70`, reweighted to a target `q=Q(H1)=0.25` via the exact
bounded Radon–Nikodym weights `w = (q/p)·1{H1} + ((1-q)/(1-p))·1{H2}`.

**Equivalence, confirmed exactly (an algebraic identity, not a Monte Carlo estimate).**
`min_RN_weight = q/p = 0.3571 > 0` — strictly positive for every single path under both measures,
exactly as Theorem 1's shared-null-sets hypothesis requires: no path is ever "possible under one
measure, impossible under the other." (The population-level Radon–Nikodym normalization
`E_P[w]=q+(1-q)=1` exactly; this run's `1200`-path sample realized `EP_reweight_factor=0.9911`,
`~0.9%` off `1`, an ordinary finite-sample fluctuation in the realized regime frequency, not a
defect in the reweighting itself.)

**The distributional shift, numerically confirmed but noisier than "exact by construction"
originally implied — tempering that phrase.** Reweighting visibly shifts the *law* of the per-path
*estimated* Hurst exponent `Ĥ` in the predicted direction: the fraction of paths whose estimated
`Ĥ` falls within `0.125` of `H1=0.10` (half the `H1`–`H2` gap, the classification tolerance) moves
from `P_frac_near_H1=0.5925` under `P` to `Q_frac_near_H1=0.2604` under `Q`. This tracks the
`p=0.70 → q=0.25` reweighting target directionally and in rough magnitude, but **does not land on
it exactly**: `Q_frac_near_H1=0.2604` lands close to its target `q=0.25` (off by `~0.01`), while
`P_frac_near_H1=0.5925` undershoots its target `p=0.70` by a substantially larger margin (`~0.11`).
This asymmetric undershoot is consistent with — though this run does not isolate it as the sole
cause — the same finite-resolution estimator bias §7.1 already documents: the structure-function
estimator is upward-biased at small true `H` (`+0.047` at `H=0.05`, `+0.029` at `H=0.10`, §7.1's own
table), so paths genuinely drawn from the `H1=0.10` regime frequently have their *estimated* `Ĥ`
pushed above the `0.225` classification cutoff, undercounting the true `H1` fraction under both
measures — and, because `P` puts more mass (`0.70`) on the `H1` regime than `Q` does (`0.25`), this
same per-path bias mechanically produces a larger absolute undercount under `P`. The ensemble means
tell the same directional story: `P_mean_Hhat=0.1863` vs `Q_mean_Hhat=0.2829`, a `+0.097` shift
toward the `H2=0.35` component exactly as reweighting `0.45` of probability mass from `H1` toward
`H2` should produce (a naive linear-mixture back-of-envelope, `(p-q)·(H2-H1) = 0.45×0.25 ≈ 0.11`,
lands in the same ballpark as the observed `+0.097`, modulo the same estimator bias).

**Honest read.** This confirms the qualitative mechanism §0/§6.3 attribute to it: a bounded,
equivalent reweighting of a *latent regime probability* shifts the *distribution* of an estimated
roughness statistic while every path keeps strictly positive probability under both measures
(shared null sets — Theorem 1's actual premise stays intact throughout). Nothing here contradicts
Theorem 1, because `Ĥ` is not a.s.-constant under either measure in this constructed example, so
Theorem 1's hypothesis (`P(Ĥ(V)=H*)=1` for some constant `H*`) simply fails by design — this
example does not test Theorem 1, it illustrates the specific, non-Girsanov channel by which
`P`/`Q` roughness *statistics* can differ without violating it. But the note's original
characterization of the resulting numbers as "exact by construction" overstated their numerical
tightness: the *Radon–Nikodym mechanics* (`min_RN_weight`, `EP_reweight_factor`) genuinely are
exact/near-exact algebraic identities, as reported above, but the *downstream distributional
illustration* (`P_frac_near_H1`, `Q_frac_near_H1`) is a finite-sample statistic built from an
estimator with its own documented bias (§7.1) — it moves in the right direction, at roughly the
right scale, but not to the precision "exact" implied. Corrected to "demonstrated numerically" in
§0/§8 below.

---

## 8. Reconciling the empirical `H_P ≈ 0.1` vs `H_Q ≈ 0.3` gap

This repo's own `papers/rough_volatility_survey.md` §3.1 already records the puzzle this note's
theorem bears directly on: "implied-volatility-based estimates give roughness too, though with
**H ≈ 0.3** (Livieri–Mouti–Pallavicini–Rosenbaum, *Rough volatility: evidence from option prices*,
2018) — note the unexplained factor-of-3 gap versus the time-series `H ≈ 0.1`." Theorem 2 (§6) says
that *if* `H_P` and `H_Q` are the a.s. pathwise roughness exponents of one coherent Volterra
square-root model's variance path under a single-Brownian-driver `P` and any admissible risk-neutral
`Q`, they are **forced to be equal** — so a real, well-documented `3×` empirical gap cannot be that.
Two explanations survive, neither of which is a counterexample to the theorem, and this note does
not adjudicate between them (both are plausible, and the survey's own §3.2 material already
supports each independently):

- **(a) Different, non-equivalent estimators of different objects, not the same pathwise exponent
  under two measures.** The RV-based `Ĥ≈0.1` and the option-implied-skew-based `Ĥ≈0.3` are built
  from entirely different statistics (realized quadratic variation of a *proxy* for spot vol, vs.
  the small-maturity slope of the *implied*-vol skew, itself a nonlinear functional of the
  risk-neutral *law*, not a direct path observation) — this repo's own survey already documents that
  the RV-based route is specifically vulnerable to an *identification* problem independent of any
  P/Q question at all: Cont–Das (arXiv:2203.13820) show realized-vol-based estimators can read
  `Ĥ<1/2` even when the TRUE spot vol is an ordinary (`H=1/2`) diffusion, and
  Fukasawa–Takabatake–Westphal (arXiv:1905.04852) show the GJR-style regression can return
  `Ĥ≈0.1` "regardless of the true `H`" under latent-proxy noise. This note's own estimator shows
  a *milder* version of exactly this phenomenon numerically (§7.1: systematic, H-dependent bias at
  finite resolution) — so a `3×` gap between two estimators of admittedly different statistical
  objects, each independently known to carry its own estimation bias, does not require any
  measure-change explanation at all.
- **(b) A genuine instance of one of §0's two escape mechanisms.** If the market's actual pricing
  behavior reflects genuine uncertainty about the physical Hurst parameter itself (§7.6's
  regime-mixture mechanism, here promoted from illustration to candidate explanation) — e.g. if
  historical data supports a range of plausible `H`, and options are priced under a
  probability-weighted average that is *not* simply the physical weighting — this would produce
  exactly this kind of gap, through a channel Theorem 1/2 explicitly do not forbid (§7.6 confirms
  this mechanism numerically, directionally and at roughly the predicted scale, on a controlled
  synthetic case). Distinguishing (a) from (b)
  empirically is out of scope of this note (it needs a joint RV/option-implied dataset with a
  correctly-specified joint estimator, not attempted here) — but the theorem does narrow the honest
  hypothesis space: it rules out "these are the same pathwise object under two measures related by
  an ordinary admissible pricing measure change," which is otherwise a natural first guess.

---

## 9. Connection to problem 2 (Hawkes-to-rough-vol scaling limits)

Brief, as the task's own framing intends this connection to be — problem 2's own machinery
(`ROADMAP.md` row 2; Jaisson–Rosenbaum 2016/2020) derives roughness `H = α−1/2` as a **physical-
measure** scaling limit of a self-exciting order-flow point process: order flow, clustering, and
the branching-ratio-to-criticality limit are all inherently `P`-measure microstructural objects —
there is no analogous "risk-neutral Hawkes process" in that literature, and none is needed. This
note's Theorem 1/2 explain *why* that absence is not a gap: since (within the single-driver model
class) `H_Q` is forced to equal `H_P` by pure measure theory, a separate risk-neutral microstructural
derivation of roughness would be redundant even if one could be constructed — `H_Q` is entirely
*parasitic* on `H_P` via measure equivalence, not an independent quantity a `Q`-side microstructure
model would need to derive from its own primitives. This is a modest but genuine connection: it is
the reason problem 2's machinery does not need a `Q`-side counterpart, made precise rather than left
as an unstated assumption.

---

## 10. Self-adversarial check, stated explicitly

Per this project's house rule (the ROADMAP problem 11/12 postmortems: both attempts' headline
claims were later found true only at the single checked point, false across the rest of the same
stated hypothesis class) — before writing anything into §0's verdict table as established, this
note actively swept a real range of `H` and drift specifications within Theorem 1's own stated
scope, specifically trying to produce a resolvable P/Q difference. **This sweep found something —
which is exactly why it was worth doing rather than checking one point and stopping.**

- **§7.2** swept `H∈{0.05,0.10,0.20,0.30,0.40}` against 7 named drift specs spanning bounded
  constants (positive, negative, large), the classical Heston-style state-dependent shift at two
  magnitudes, and a bounded sinusoid — `10/35` trials significant at `p<0.05` (chance predicts
  `≈1.75`), concentrated (in this note's own sample) at large-magnitude specs (`Q_const_2.0` alone:
  significant at 4 of 5 `H` values, always `Ĥ_Q > Ĥ_P`).
- **§7.3** chased this down with three targeted, purpose-built follow-up experiments (not part of
  the original plan — added specifically because the main sweep's result demanded it): mesh
  refinement (inconclusive, non-monotone), a burn-in restriction (ruled out a start-up-transient
  explanation, if anything made the gap larger), and a **P-vs-P, zero-Girsanov control** matching
  the operating level a large `θ` induces — which reproduced about half the gap with *no measure
  change at all*, suggestive of a level-dependent discretization artifact of the full-truncation
  Euler scheme. **Correction: adversarial verification found this control's "decisive" framing does
  not survive** — three independent verifiers using different Hurst estimators (DFA, R/S, Higuchi)
  re-ran the same control and got a spread of outcomes (one: opposite sign; another: no significant
  effect), so the level-dependent-artifact diagnosis is now reported as the most likely explanation
  on the weight of combined evidence, not as proven by this control alone. See §7.3's corrected
  conclusion.
- **§7.4** went further still: `15` **randomly drawn** drift specs (random-magnitude bounded
  constants, random-amplitude/frequency/phase sinusoids, random-`λ` Heston shifts safely inside the
  stability region) at each of 3 `H` values, `45` trials total — `12/45` significant at `p<0.05`
  (chance predicts `≈2.25`), Welch-`t` statistics across all trials averaging `-1.00` with spread
  `1.64` (visibly shifted and over-dispersed relative to the null `N(0,1)`; the flagged trials in
  this sample skew toward the largest-magnitude draws of each family). **Correction: this note's
  original "concentrated at large magnitude only" and "sign-independent" claims do not generalize**
  — independent verification found significant gaps at moderate/small magnitudes under other
  estimators, and the gap's sign tracking drift direction under two of three independent estimators.
  See §7.4's corrected conclusion.
- **§7.5 (`p13_novikov_boundary.py`)** deliberately pushed *outside* the admissible class (large
  Heston `λ`, a blow-up-shaped `θ`) — exactly the region where a counterexample to Theorem 1 would
  have to live if one existed — and instead found the mechanism by which the theorem's own
  hypothesis (not its conclusion) breaks down first: `E_P[Z_T]` visibly departs from 1 and the
  effective sample size collapses before any roughness comparison is even meaningful (numbers in
  §7.5; run at a reduced `N_PATHS=500` for practical runtime, see §7.5/§12).

**Honest bottom line of the sweep.** No sweep produced evidence against Theorem 1 itself (which is
an exact, analytically proven statement about the continuum model, independent of any discretization
choice) — but the numerics were not clean on a first pass, and this note reports that rather than
re-running until a clean-looking result appeared. The residual, partially-unexplained fraction of
the gap not reproduced by the P-vs-P control (§7.3: `+0.0392` original vs `+0.0199` reproduced by
the zero-measure-change control — roughly half, not all) is left as an **open numerical-methods
item**, not asserted to be fully closed: it may be a further refinement of the same level-dependent
mechanism (the P-vs-P control matched only the terminal mean level, not the full realized variance
path/profile a Girsanov drift shift also alters), a genuine, small, finite-`dt` Girsanov-specific
component not captured by the diagnosis here, or (per §7.3's corrected conclusion) genuine
boundary-dependent roughness heterogeneity in the unproven square-root case (§5.2) — three
candidates, not distinguished. Independent adversarial verification (§7.3/§7.4's corrections above)
found the note's original causal story overclaimed exactly how cleanly this was resolved, while not
overturning the broader, weaker conclusion that the exact continuum theorem itself is not implicated.

---

## 11. What is and is not established

- **Established, fully rigorous, general (Theorem 1, §3):** for any `Q~P` on `F_T` — in particular
  any Novikov-admissible (hence any bounded) Girsanov drift shift on `W` alone, kernel untouched —
  and any measurable pathwise roughness functional, `P`-a.s. and `Q`-a.s. roughness exponents
  coincide whenever either is well-defined (a.s. constant). Proof rests on two independently
  verified facts: Girsanov equivalence for the stated `θ` class (Lemma 1, standard, cited) and
  measurability of the roughness functional (Lemma 2, proved directly here). This is a genuine
  strengthening of the survey's own ask (Novikov, not just bounded; any equivalent `Q`, not just
  Girsanov-representable ones).
- **Established, fully rigorous, conditional (Theorem 2, §6):** within the model class where `V` is
  a strong solution of (RH) (`F_t=F_t^W`), *every* admissible (no-arbitrage/equivalent) measure
  change is a Girsanov drift shift (martingale representation theorem converse, standard, cited),
  hence Theorem 1 applies to the *entire* admissible class — not merely a bounded-drift subclass.
  Combined with the FTAP's "admissible ⟹ equivalent" (Delbaen–Schachermayer, cited), this answers
  the survey's second question negatively and completely, in this model class.
- **Established, exact, self-contained derivation (§5.1):** `E|V_t−V_s|² ≲ |t−s|^{2H}` for the
  actual square-root process (RH), both stochastic-integral terms closed exactly, using only AJLP's
  cited moment bound plus an exact self-similarity computation for the kernel-difference integral.
- **Established, numerically validated (§7.1):** the dyadic structure-function Hurst estimator
  recovers known `H` on a driftless Riemann–Liouville analogue of the kernel, with a documented,
  honestly-reported finite-resolution bias (largest, `≈+0.05`, at the smallest tested `H=0.05`;
  `≤0.02` for `H∈[0.15,0.4]`) — the SAME bias mechanism the survey's own cited Fukasawa–Takabatake–
  Westphal critique warns about for real Hurst estimators, reproduced here on a fully controlled
  synthetic case.
- **Established, numerically, across a genuine swept range, not a single point — but NOT a clean
  "no difference anywhere" result, honestly reported as such (§7.2–§7.4, §10):** the main sweep and
  the broad random self-adversarial sweep both found more P/Q `Ĥ` differences than chance predicts
  (`10/35` and `12/45` respectively), concentrated (in this note's own sample) at large-magnitude
  drift specs. A targeted, three-step chase (§7.3) — mesh refinement (inconclusive), a burn-in
  restriction (refuted), and a **zero-measure-change `P`-vs-`P` control** (reproduced *about half*
  the gap with no Girsanov shift at all) — is *suggestive of* the dominant mechanism being a
  level-dependent discretization artifact of the numerical scheme, not a violation of Theorem 1
  (which is a statement about the exact continuum model). **Correction: independent adversarial
  verification (three verifiers, three different Hurst estimators — DFA, R/S, Higuchi) found this
  note's original "decisive"/"concentrated at large magnitude"/"sign-independent" framing does not
  survive** (one verifier's replication of the control found the opposite sign; another found no
  significant effect; two of three found the gap's sign tracks drift direction) — see §7.3/§7.4's
  corrected conclusions. What still stands, on the combined weight of evidence: a real, significant
  P/Q `Ĥ` gap at large drift magnitude exists and is very likely a numerical/discretization artifact
  near the model's rough boundary, not a violation of the continuum theorem — but its exact
  character is estimator-sensitive, not as cleanly characterized as first claimed, and a live,
  unresolved alternative (genuine boundary-dependent roughness heterogeneity in the unproven
  square-root case, §5.2) has not been ruled out. The residual ~half of the gap not reproduced by
  the control is left **honestly unresolved**, not asserted to be fully explained.
- **Established, numerically demonstrated (§7.6):** the regime-mixture mechanism by which an
  equivalent measure change CAN shift the *distribution* (not the a.s. value) of an estimated
  roughness statistic, without violating shared-null-sets — the concrete, positive half of "how
  apparent P/Q roughness differences can arise without contradicting the theorem." The underlying
  Radon–Nikodym mechanics are exact algebraic identities; the downstream distributional numbers
  (`P_frac_near_H1`, `Q_frac_near_H1`) move in the predicted direction and rough scale but, being
  built from a finite-sample, finite-resolution Hurst estimator with its own documented bias
  (§7.1), are noisier than this note's original "exact by construction" phrasing implied —
  corrected in §7.6.
- **Not established / explicitly out of scope of this attempt:**
  - **The residual ~half of §7.2's main-sweep P/Q `Ĥ`-gap not reproduced by §7.3's zero-measure-
    change control.** The control (matching only `V`'s realized terminal *mean*) reproduced about
    half of the original `Q_const_2.0` gap with no Girsanov shift at all — evidence consistent with,
    though (per the correction above) not decisive proof of, a level-dependent discretization
    artifact as the dominant mechanism. Whether the remainder is the same mechanism acting through
    path features (variance profile, boundary-occupation time) the mean-matched control did not
    replicate, a genuine small finite-`dt` artifact specific to the Girsanov shift itself, or
    genuine boundary-dependent roughness heterogeneity in the unproven square-root case (§5.2), is
    not distinguished here.
  - **The lower Hölder bound (genuine roughness, not accidental smoothness) for the square-root/CIR
    process itself** (§5.2) — established here only for the Gaussian/log-vol (rough Bergomi) case;
    left open for (RH), entangled with problem 6's own positive-measure zero-set finding.
  - **The higher-moment extension of §5.1's exact `L²` bound to full a.s. Hölder-`(H−ε)` regularity**
    — the specific hand-derivation attempted here (a single power-mean/Jensen step) does not close
    for `p>1` on the "old-interval reweighting" term; the literature's actual proof of this fact
    (cited via problem 6's own dictionary table) uses a sharper technique not independently
    re-derived here.
  - **§6.3's "problem-6-P1-failure supplies a genuine roughness-altering measure change" route** is
    explicitly conditional (needs P1 to resolve negatively) and even then requires an additional,
    unestablished step (that excursion-selection randomness actually influences the roughness
    exponent, not just which member of the zero-set family is visited). Flagged as the single most
    promising concrete direction for a genuine positive resolution of the survey's second question,
    not claimed as one.
  - **Jump-diffusion/Lévy analogues.** Whether an analogous invariance (or a genuine counterexample)
    holds for jump-activity-index-type "roughness" objects under equivalent Lévy measure changes is
    not addressed — plausible by the same soft argument (any equivalent measure change preserves
    a.s. pathwise properties, regardless of the driving noise type) but not checked against the
    Lévy-measure-equivalence literature (Sato; Cont–Tankov Ch. 9) here, and is flagged rather than
    asserted.
  - **`N`-asset / multivariate roughness**, and non-affine rough-vol classes beyond (RH) (e.g.
    quadratic rough Heston with its Zumbach feedback) — Theorem 1's argument is model-agnostic (it
    only needs `Q~P` and a measurable functional) so it plausibly extends verbatim, but this was not
    checked against those specific model structures.
  - **This attempt HAS now been independently adversarially verified** (per this project's own
    two-step process, `ROADMAP.md` "Process per problem") — see the correction preamble at the top
    of this note. §10's sweep was this attempt's own best-effort self-check, run before that
    verification pass; the verification pass itself is what produced the §7.3/§7.4 narrative
    corrections and the completion of §7.5/§7.6 (previously unfilled marker text, now real,
    executed results).

---

## 12. Reproduction

```
cd research/problem13_pq_roughness
python p13_estimator_validation.py       # Sec 7.1: Hurst-estimator calibration on known-H RL process
python p13_pq_invariance_sweep.py        # Sec 7.2: main H x theta-spec P/Q comparison
python p13_meshcheck_dominant_drift.py   # Sec 7.3: due-diligence follow-up 1 (mesh refinement)
python p13_burnin_check.py               # Sec 7.3: due-diligence follow-up 2 (burn-in restriction)
python p13_level_artifact_check.py       # Sec 7.3: due-diligence follow-up 3 (zero-Girsanov P-vs-P control)
python p13_selfadversarial_sweep.py      # Sec 7.4/10: broad random-drift sweep
python p13_novikov_boundary.py           # Sec 7.5/4: Novikov/admissibility boundary exploration (N_PATHS=500, reduced from 2000 -- see Sec 7.5)
python p13_regime_mixture.py             # Sec 7.6: latent-H mixture, distributional shift illustration
python p13_verdict.py                    # assembles headline numbers into results/p13_verdict.json
```

All outputs land in `research/problem13_pq_roughness/results/*.json`, committed alongside this
note. No external network calls or real market data anywhere in this attempt (a pure-math/simulation
attempt, per this project's own standing practice for genuinely open mathematical questions —
problems 3, 6). Total run time on this laptop: `p13_pq_invariance_sweep.py` takes `≈12` minutes
single-threaded numpy (`718` s, `n_paths=300`); `p13_novikov_boundary.py` takes `≈11` minutes at its
**reduced** `N_PATHS=500` setting (`660.6` s — originally planned at `N_PATHS=2000`, which did not
finish in ~40 minutes under concurrent machine load; see §7.5 for why it was reduced and confirmation
that `p13_lib.py`'s per-step loop has no quick further vectorization available); `p13_regime_mixture.py`
takes `≈4` s (`n_paths=1200`, but fully vectorized across time via a Toeplitz matrix multiply — no
sequential per-step loop, unlike the square-root SDE simulator); the rest are under two minutes
combined.

---

## 13. References

- Survey: `papers/market_dynamics_survey_area9.md` §3 (this note's target problem, stated there).
- This repo, problem 6: `notes/problem6_volterra_pathwise/attempt1.md` (the exact (RH) model/kernel
  specification used verbatim here, §1; the zero-set/Corollary B′ finding used in §5.2/§6.3; the
  open pathwise-uniqueness question P1 used in §6.3).
- This repo, problem 2: `ROADMAP.md` row 2 (Hawkes-to-rough-vol scaling limits, `H=α−1/2`), used in
  §9. Jaisson–Rosenbaum, *Ann. Appl. Probab.* 26(5) 2016, arXiv:1504.03100. Jusselin–Rosenbaum,
  *Mathematical Finance* 2020, arXiv:1805.07134.
- Abi Jaber, Larsson, Pulido, *Affine Volterra processes*, *Ann. Appl. Probab.* 29(5) 2019,
  arXiv:1708.08796 (weak existence/uniqueness, all-moments-finite bound, used throughout).
- Karatzas, Shreve, *Brownian Motion and Stochastic Calculus*, 2nd ed. (Girsanov's theorem and
  Novikov's condition, §3.5; martingale representation theorem, §3.4 — used in Lemma 1 and
  Theorem 2).
- Revuz, Yor, *Continuous Martingales and Brownian Motion* (Girsanov, Ch. VIII; martingale
  representation, Ch. V — same facts, alternate reference).
- Delbaen, Schachermayer, *A General Version of the Fundamental Theorem of Asset Pricing*,
  *Math. Ann.* 300 (1994); *The Fundamental Theorem of Asset Pricing for Unbounded Stochastic
  Processes*, *Math. Ann.* 312 (1998) (FTAP: NFLVR ⟺ existence of an EQUIVALENT local martingale
  measure — the definitional fact §6.1 rests on).
- Gatheral, Jaisson, Rosenbaum, *Volatility is rough*, arXiv:1410.3394; *Quantitative Finance* 18(6)
  2018 (the `m(q,Δ)∝Δ^{qH}` empirical device Definition 1 makes pathwise; the survey's own citation
  for "GJR defer the P/Q connection as future work").
- Bayer, Friz, Gatheral, *Pricing under rough volatility*, *Quantitative Finance* 16(6) 2016
  (rough Bergomi; the survey's own citation for "posits, does not prove, the same `H` under both
  measures" — resolved as forced, in the single-driver case, by this note's Theorem 2).
- Livieri, Mouti, Pallavicini, Rosenbaum, *Rough volatility: evidence from option prices*, 2018
  (the `H≈0.3` option-implied estimate discussed in §8; cited via
  `papers/rough_volatility_survey.md` §3.1, not independently re-fetched here).
- Cont, Das, *Rough volatility: fact or artefact?*, arXiv:2203.13820 (§8's estimator-identification
  explanation (a); cited via `papers/rough_volatility_survey.md` §3.2).
- Fukasawa, Takabatake, Westphal, *Is volatility rough?*, arXiv:1905.04852; *Mathematical Finance*
  2022 (§8's estimator-identification explanation (a); the "Ĥ≈0.1 regardless of true H" finding
  this note's own §7.1 bias reproduces a milder version of).


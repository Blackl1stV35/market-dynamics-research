# Problem 11 — An extremal-index correction for a stationary heavy-tailed self-exciting jump process

*Branch `attempts/problem11-jump-tail-risk-opa`. Written 2026-08-13, attacking
`papers/market_dynamics_survey_area9.md` section 1.4, item 1: build the
statistical-estimation layer (Hill/POT consistency, asymptotic normality, an
explicit "effective extremal index" correction) for the far tail of a
stationary, subcritical, heavy-tailed self-exciting multivariate Hawkes-driven
jump process, by combining three separately-proven 2023–2025 results that have
never been combined: (i) subcritical multivariate Hawkes processes are
β-mixing (Boly, Cheysson & Nguyen, arXiv:2311.11730); (ii) the cluster-size tail
is multivariate hidden-regularly-varying (Blanchet, Laeven, Wang & Zwart,
arXiv:2503.01004) with second-order refinements available (Horst & Xu,
arXiv:2311.02655); (iii) Hill/POT consistency and CLTs under exactly this kind
of mixing are already proven (Hsing 1991; Drees 2000; Resnick–Stărică 1998).
Per instructions, (iii)'s theorems are cited and used, not re-derived.*

**Status: NO-GO for the specific proof route attempted, established for three
independent reasons — and one of this attempt's own headline "positive"
claims did not survive its own most careful test. Corrected below, not
buried.**

Code: `research/problem11_jump_tail_risk/` (`p11_mixing_feasibility.py`,
`p11_cluster_moments.py`, `p11_multivariate_mean.py`, `p11_extremal_index_sim.py`,
`p11_extremal_index_sim2.py`, `p11_cluster_level_exceedance.py`, `p11_verdict.py`).
Every number below is emitted into `research/problem11_jump_tail_risk/results/*.json`
by those scripts; none is hand-transcribed. Total run time: well under a minute.

---

> **ADVERSARIALLY VERIFIED 2026-08-13 — VERDICT: PARTIAL → CORRECTED HERE, net
> NO-GO, by three independent verifiers, all converging on the same two major
> flaws.** All three re-fetched and read the full primary text (not
> abstract-only) of all three source papers, confirmed every quoted theorem
> and every committed JSON number is genuine and non-fabricated (no
> transcription errors beyond one minor range overstatement in §3.7, now
> corrected below), and each independently wrote fresh Monte Carlo code using
> a **different** simulation algorithm than this note's own scripts (Ogata
> thinning vs. explicit branching-tree generation; Otter/Dwass hitting-time
> Galton-Watson simulation vs. generation-vectorized arrays; a disjoint-blocks
> extremal-index estimator vs. Ferro-Segers intervals) — and all three
> reproduced the same corrected picture below, not merely failed to refute the
> original.
>
> **Correction 1 (major, headline-reversing): θ(m)=1−m is refuted as a
> characterization of the extremal index this open problem asked for.** §3.4's
> derivation substitutes E[N]=E[S] (the branching process's *unconditional*
> mean total cluster size, a threshold-independent quantity) into the
> classical Leadbetter formula θ=1/E[N] — but in that formula "N" is properly
> the *u→∞-limiting* mean number of threshold-*exceedances* per cluster, a
> generally smaller, threshold-dependent quantity that →1 whenever extreme
> *values* do not propagate deterministically through the branching structure.
> This is a definitional substitution error, not merely an extra assumption.
> **The note's own §3.8 data already shows this**: at m=0.95 (T1) predicts
> C(u)→1/θ=20, but the note's own IID-control table (§3.8) shows C(u)→1.008 by
> q=0.99997 — the note's own most careful evidence directly contradicts its
> own headline formula, a tension its verdict-assembly script names in a dict
> key (`part2_iid_mark_asymptotic_theta_is_1_not_1_minus_m`) that the markdown
> prose never carried through to §0/§4. All three verifiers independently
> reproduced θ_hat→1 (not 1−m) via three different simulation methods. See the
> corrected §3.4/§3.9 below for what (T1) actually establishes (a different,
> real, still-useful quantity — the dispersion index κ — not the Hill/POT
> extremal index).
>
> **Correction 2 (major): the "γ>1, universal" rate-condition threshold is not
> universal.** Re-deriving the exact two-sequence Hsing/Drees-style condition
> from this note's own cited secondary source (arXiv:1804.10948, Assumption
> 2.1) rather than its single-sequence simplification: for `k_n ~ n^ρ` order
> statistics, the feasible threshold is **γ_min = ρ/(1−ρ)**, not a flat 1 — it
> equals 1 only at ρ=1/2 (this note's own simplification), equals 2 at ρ=2/3
> (this note's *other* tabulated convention), and can be pushed toward 0 by
> choosing ρ→0 (very slow order-statistic growth), at the real statistical
> cost of using very few exceedances in the Hill estimator. This flips at
> least one entry in §2.2's table (kernel tail exponent α=2.5, β_ceiling=1.5,
> labelled "yes" — actually "no" under the ρ=2/3 convention, since it needs
> γ>2). **This does not change the note's concrete, load-bearing finding**:
> this project's own three problem-2 kernels (β_ceiling ∈ {−0.70,−0.55,−0.30},
> all negative) fail Boly-Cheysson-Nguyen's theorem outright (it needs β>0 at
> minimum) — a conclusion robust to *any* choice of ρ. See corrected §2.2/§2.5
> below.
>
> **Correction 3 (major, newly identified, not in the original note at all): a
> mixing-*type* mismatch.** Boly-Cheysson-Nguyen (arXiv:2311.11730) Theorem
> 3.1 — independently re-verified against the primary source by all three
> verifiers — proves only **α-mixing (strong mixing)**, never β-mixing, despite
> this note's own opening framing (inherited uncritically from the survey it
> is checking) calling it "β-mixing." But this note's own cited rate-condition
> source (arXiv:1804.10948, Assumption 2.1) states β-mixing as a *prior*
> requirement — a strictly stronger property never established for any Hawkes
> kernel — and Drees (2000), one of the two headline "ingredient (iii)"
> citations, is titled *"Weighted Approximations of Tail Processes for
> β-Mixing Random Variables"*, confirming its own machinery needs β-mixing
> specifically. This is a real, independent, previously-unidentified gap in
> the combination, on top of the rate-exponent question — see new §2.5.
>
> **Minor, confirmed:** §3.7's claimed θ_hat range "0.95–1.00 for every
> m∈{0.2,0.4,0.6,0.8} and every α_J∈{1.2,1.8,2.5,4.0,8.0}" does not match its
> own committed script output on exact rerun — at α_J=1.2, θ_hat=0.816±0.135;
> at α_J=1.8, θ_hat=0.878±0.101 — corrected below; does not change the
> qualitative conclusion (still far from 1−m=0.5). The survey document this
> note cites (`papers/market_dynamics_survey_area9.md`) was absent from this
> branch at verification time (it lived only on an unmerged sibling branch) —
> fixed by merging that branch in before this correction pass.
>
> Independent verification code:
> `D:/Temp/claude/d--xauusd-system/9c564d34-654f-4a6b-bd23-31779955c95a/scratchpad/p11_verify/`
> (session scratchpad, three verifiers, not repo-committed, per this
> project's convention).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is Boly-Cheysson-Nguyen's mixing rate for subcritical multivariate Hawkes processes actually "geometric," as the survey text says? | **No.** Full-text-verified Theorem 3.1 gives α_N(τ) = O(τ^-γ) for any γ < β, a **polynomial** rate, β = the finite-moment order of the reproduction kernel. No exponential/geometric case or corollary exists in that paper. The survey's own phrase ("geometrically β-mixing," §1.4 item 1) overstates what is proven. |
| Does that polynomial rate satisfy the Hsing(1991)/Drees(2000)-style big-block/small-block rate condition their Hill-estimator CLTs need? | **Conditionally, and the threshold is convention-dependent — corrected in §2.5.** At the simplified single-sequence reading first used here, the condition is satisfiable iff the polynomial exponent γ>1 (β>1), algebra verified numerically (§2.1–2.2). Adversarial verification found the true threshold is γ_min=ρ/(1−ρ) for k_n~n^ρ order statistics (§2.5a) — 1 only at ρ=1/2, stricter (2) at ρ=2/3, looser as ρ→0. **Robust regardless of convention**: the kernel still needs β>0 just to enter the theorem at all. |
| Does a real kernel this project has already used satisfy β>1? | **No.** This repo's own Hawkes kernel family (`research/p2_hawkes_hyperrough_sim.py`, problem 2), φ(x)=α(1+x)^{-(1+α)}, run in that script at α∈{0.30, 0.45 ("hyper-rough"), 0.70 ("rough control")}, gives β_ceiling=α−1 ∈ {−0.70, −0.55, −0.30} — negative in **every** case tried, including the non-hyper-rough control. Boly-Cheysson-Nguyen's theorem does not even *apply* (needs β>0), let alone satisfy the rate condition (needs β>1, i.e. kernel tail exponent α>2 — nearly 3× to nearly 7× lighter-tailed than any α this repo's own script has actually run). **This specific combination fails for every kernel this project's own problem 2 has run, control included.** |
| Is there an explicit extremal-index-type correction as a function of the Hawkes branching ratio *and* the jump-mark tail index, as the open problem asks? | **No — corrected after adversarial verification.** θ(m)=1−m (§3.4) is a real, correctly-derived closed form, but for a *different* quantity than the Hill/POT extremal index this open problem is about: it is the reciprocal of the compound-process **dispersion index** κ=E[S²]/E[S]², a Neyman-Scott-style count-variance-inflation factor, not the Leadbetter u→∞ exceedance-clustering quantity. The note's own §3.8 IID-control data already shows the actual extremal index **θ→1** (no correction) as the threshold grows, for every branching ratio tested including m=0.95 — directly contradicting θ(m)=1−m's implied behaviour, independently reproduced by three adversarial verifiers using three different simulation methods. See §3.9. |
| Does the mark/offspring tail index matter at all, then? | **Yes, but as a gate on κ (the dispersion index, not the extremal index), not a multiplier on either.** Var(cluster size) = σ_B²/(1−m)³ is only finite when the offspring-count tail index α*>2. Blanchet-Laeven-Wang-Zwart's own Assumption 2 requires only α*∈(1,∞) — their **own headline regime routinely includes α*∈(1,2]**, exactly where κ is undefined (§3.6). This finding is untouched by the θ/κ correction above — it was always about κ, never about the extremal index. |
| Is there any genuine, checkable dependence on the mark tail index anywhere? | **Yes — at finite thresholds, not asymptotically.** A "size-linked" model (mark size feeds reproduction rate, identifying α*=α_J directly — this note's own explicit modelling choice, built in the spirit of Blanchet et al.'s Remark-5 Poisson-mixture construction but going beyond what they state) shows a real, quantifiable finite-threshold clustering effect that *grows* with branching ratio m and mark-tail heaviness, but *decays* toward the trivial θ=1 limit as the threshold becomes more extreme, roughly as (1−q)^0.25 (§3.8, 1M simulated clusters, out to a 1-in-a-million tail probability). Not conclusively resolved whether the true θ=1 or some θ<1: the most extreme quantile tested still has C(u)>1 with only 29 clusters carrying an exceedance. |
| Does the derivation extend to genuinely multivariate (d>1) Hawkes processes? | **Only the mean.** The matrix identity T=(I−B̄)^{-1} (T[j,i] = expected type-j descendants rooted at type i) is verified to <1.3% Monte Carlo error across three 2-type reproduction matrices (§3.5). The variance/dispersion side, and hence the α*>2 breakdown, was **not** re-derived for d>1 — flagged, not attempted. |
| Does the proven mixing result even have the right *type* for the Hill/POT machinery it is meant to feed? | **No — a second, independent gap, found only in adversarial verification.** Boly-Cheysson-Nguyen prove **α-mixing (strong mixing)** only; the Hill/POT CLT machinery this combination needs (Drees 2000; this note's own cited rate-condition source, arXiv:1804.10948's Assumption 2.1) requires **β-mixing**, a strictly stronger property never established for any Hawkes kernel by anyone, in this note or the source literature. Independent of, and in addition to, the rate-exponent question above (§2.5). |
| Overall | **NO-GO for this specific combination, established for three independent reasons — corrected after adversarial verification, not a partial success.** (1) The rate-condition threshold is a genuine, checkable, model-dependent constraint that fails outright for every kernel this project's own problem 2 has actually run (β_ceiling≤−0.3 in all three cases, needs β>0 at minimum) — this finding survives the γ-threshold correction below and is the most solid result in this note. (2) Even where the rate-exponent condition could in principle be satisfied, the proven mixing result is the wrong *type* (α-mixing, not the β-mixing the CLT machinery needs) — an unbridged gap nobody in this chain (survey, this note, or the cited literature) has closed. (3) The requested "explicit correction as a function of branching ratio and mark tail index" does not exist as originally derived: θ(m)=1−m is a correctly-derived formula for a different object (the dispersion index κ, useful in its own right for count-process variance inflation, but not the Hill/POT extremal index); the note's own §3.8 data shows the actual extremal index → 1 (no correction) for iid marks, and a real but not-yet-resolved (possibly vanishing) finite-threshold effect for mark-linked reproduction. |

---

## 1. The three ingredients, as extracted (not re-fetched)

Restated compactly from the three full-paper extractions supplied with this
task (theorem numbers, hypotheses, and "what it does/does not give" all as
independently verified by full-text reading, not abstract-only):

- **(i) Boly, Cheysson & Nguyen, arXiv:2311.11730** ("Mixing Properties for
  Multivariate Hawkes Processes," math.ST, 2023). Under Assumption 2.1
  (spectral radius of the reproduction matrix M<1) and a finite (1+β)-moment
  condition on the reproduction kernels (β>0), Theorem 3.1 gives
  α_N(τ)=O(τ^{-γ}) for every 0<γ<β — polynomial strong-mixing decay, proven via
  a genuinely new multitype-branching/cluster-representation argument (the
  paper's stated technical contribution over the univariate Cheysson-Lang 2022
  precursor). No exponential-kernel special case, no geometric-rate corollary,
  and no discussion of rate tightness/optimality anywhere in the paper
  (full-text search, confirmed absent).
- **(ii) Blanchet, Laeven, Wang & Zwart, arXiv:2503.01004** ("Tail Asymptotics
  of Cluster Sizes in Multivariate Heavy-Tailed Hawkes Processes," math.PR,
  2025). Under sub-criticality (Assumption 1), heavy-tailed progeny
  (Assumption 2: offspring counts B_{j←i} regularly varying with index
  α_{j←i}∈(1,∞)), full connectivity (Assumption 3) and non-tied tail indices
  (Assumption 4), Theorem 3.2 gives a full multivariate-hidden-regular-variation
  characterisation of the cluster-size law P(S_i∈·). Remark 5 explicitly maps
  this onto real Hawkes-process cluster sizes via a Poisson-mixture
  construction: offspring count B_{i←j} = Poisson(W·‖f_{i←j}‖₁), W a copy of
  the excitation-rate r.v. B̃_{i←j}, so B_{i←j} inherits B̃_{i←j}'s regular
  variation index. No mixing/rate results, no Hill/POT/extremal-index content
  anywhere (confirmed absent by full-text search).
- **(iii) Hsing (1991, *Ann. Statist.* 19(3)); Drees (2000, *Ann. Appl.
  Probab.* 10(4)); Resnick & Stărică (1998, *Ann. Appl. Probab.* 8(4))** — cited
  and used per the task's instruction, not re-derived. The rate condition these
  results (and their common descendants, e.g. Drees & Rootzén 2010, and the
  worked review in Kulik-Soulier-style papers — one of which,
  arXiv:1804.10948, was downloaded and its Assumption 2.1 read directly, see
  §2 below) uniformly need is a **big-block/small-block condition**: an
  intermediate sequence r_n→∞, r_n=o(k_n) (k_n = number of upper order
  statistics / effective exceedance count), such that the mixing coefficient
  evaluated at the block length vanishes faster than the reciprocal of the
  number of blocks, k_n·mixing(r_n)→0.

---

## 2. Part A — does the proven mixing rate satisfy the CLT's rate condition?

### 2.1 The algebra

Take r_n = k_n^θ, θ∈(0,1) (so r_n=o(k_n) automatically). With polynomial
mixing decay(r) ~ r^{-γ}, the condition k_n·mixing(r_n)→0 becomes

```
k_n · r_n^{-γ}  =  k_n^{1 - θγ}  →  0     iff     θγ > 1.
```

Since θ ranges over (0,1), a feasible θ exists **iff γ>1** (take any
θ∈(1/γ,1)). If γ≤1, `1/γ≥1` and no θ∈(0,1) clears the bar — not for r_n
polynomial in k_n, and (checked in the script's docstring) not for
faster-than-polynomial r_n either at γ<1 or γ=1 up to log factors.

`p11_mixing_feasibility.py`, function `feasibility_threshold`, confirms this
exactly across γ∈{0.1,...,10}: infeasible for every γ≤1.0, feasible for every
γ≥1.01. The numeric illustration (n from 10³ to 10¹⁵, k_n=n^{0.5} or n^{2/3},
θ at the feasible-range midpoint) shows k_n·r_n^{-γ} **monotonically decreasing
across the entire grid for γ>1** and **monotonically increasing** for γ≤1 —
e.g. at k_n=n^{2/3}, γ=2.0: 0.1 → 10⁻⁵ (14 orders of magnitude decline);
γ=0.5: 10.2 → 1.1×10⁵ (4 orders of magnitude *growth*). This is elementary
algebra, but it is the exact content of the "rate condition is not automatic"
warning the survey flagged, made concrete and checked.

### 2.2 Mapping back to the kernel

**Corrected after adversarial verification — the β>1 threshold below is NOT
universal; see the boxed correction.** Boly-Cheysson-Nguyen deliver γ up to
(not including) β, the reproduction kernel's finite-moment order. The
original version of this section claimed the rate condition is satisfiable
"iff β>1," treating θ (the big-block exponent, r_n=k_n^θ) as the only free
parameter. That is only one slice of the true two-free-parameter condition —
see §2.5 for the corrected threshold, which depends on how fast the number of
order statistics k_n itself is allowed to grow.

For a generic power-law kernel φ(x)~x^{-(1+α)} (finite p-th moment iff p<α,
so β_ceiling=α−1), `p11_mixing_feasibility.py`'s `kernel_moment_ceiling`
table gives, **at the k_n=n^{1/2} convention only** (the note's original,
simplified reading — do not read the "yes/no" column below as convention-free;
§2.5 gives the corrected, convention-dependent version):

| kernel tail exponent α | β ceiling = α−1 | Boly et al.'s theorem applies at all (β>0) | rate condition satisfiable at k_n=n^0.5 (β>1) |
|---:|---:|:---:|:---:|
| 1.0 | 0.0 | no | no |
| 1.5 | 0.5 | yes | no |
| 2.0 | 1.0 | yes | **no (boundary)** |
| 2.5 | 1.5 | yes | **yes at ρ=1/2 — but "no" at ρ=2/3, see §2.5** |
| 3.0 | 2.0 | yes | **yes** |
| 5.0 | 4.0 | yes | **yes** |

**What is robust regardless of convention**: a kernel needs β>0 (finite
moment of *some* positive order) even to enter Boly-Cheysson-Nguyen's theorem
at all, and every additional order of k_n-growth-rate demanded pushes the
needed β higher, never lower — so the "how much moment order is enough"
question is convention-dependent, but "does this kernel have any hope at all"
(β>0) is not, and that weaker bar is what §2.3's concrete kernel-family
finding actually rests on.

### 2.3 A concrete, already-real failure: this project's own kernel family

`research/p2_hawkes_hyperrough_sim.py` (problem 2, Hawkes exponent gap),
line 5, defines exactly the power-law kernel above,
`phi(x) = alpha * (1+x)**-(1+alpha)`. That script's own `main()` (lines
~249–253) runs it at exactly three α values: **0.30 and 0.45**, both labelled
`"hyper-rough alpha=..."`, and **0.70**, labelled `"rough control"` — i.e. even
the deliberately-milder control case is included here, not cherry-picked
against. Plugging these three real, already-run values into the same closed
form: β_ceiling = α−1 ∈ {−0.70, −0.55, −0.30}. **Every one of these three
values is negative**, control included — Boly-Cheysson-Nguyen's Theorem 3.1
**does not even apply** (it needs β>0, i.e. *some* finite positive-order
moment), let alone deliver a mixing rate fast enough for a Hill/POT CLT. This
is not a contrived edge case: it is every single kernel configuration this
repo's own problem 2 has actually executed, now shown to sit squarely in the
region where the present combination's first ingredient is inapplicable.

**This does not refute the combination in general.** A Hawkes kernel with
tail exponent α>2 (e.g. most exponential-kernel models used in market
microstructure Hawkes fitting, for which β=∞ and the rate condition is
satisfied trivially) is untouched by this finding. What is established is
narrower and matches the survey's own framing: the rate condition is a real,
model-dependent constraint, not a formality, and it is violated by at least
one concrete, already-used kernel family in this exact research program.

### 2.4 A caveat on the "big-block/small-block" condition's exact form

The condition used above (k_n·mixing(r_n)→0) is the qualitative,
verified-present-across-the-literature shape of the rate condition Hsing/Drees
-type theorems need, cross-checked against Assumption 2.1(A2) of a paper that
does state it explicitly and was fully downloaded and read here
(arXiv:1804.10948, "Statistical inference for heavy tailed series with
extremal independence," whose own literature line reads: *"Asymptotic
normality of the Hill estimator for beta-mixing sequences is well known. See
e.g. [Drees 2000, Drees 2002]"*, and whose Assumption 2.1 imposes two
non-decreasing integer sequences r_n, l_n with l_n=o(r_n) and both →∞,
alongside r_n·F̄(u_n)→0 and n·F̄(u_n)→∞ — the same "big block r_n, small gap
l_n, block-length vs. exceedance-count" structure used above. Caveat: the
PDF-to-text extraction of this specific equation block (its own eq. 2.1–2.3)
came out with badly mangled formula layout — the sequence names and the
qualitative "two block lengths, both diverging, one asymptotically negligible
relative to the other, tied to the exceedance rate" structure is clear from
the surrounding prose and from where the paper *uses* (A2) later (its proof of
Theorem 6.2 invokes "the β-mixing property and the rate condition (2.2)"
directly), but the exact placement of which named quantity equals which
sub-condition should be treated as a faithful reconstruction, not a verified
character-for-character quote. The primary texts
of Hsing (1991) and Drees (2000) themselves could not be obtained in
machine-readable form in this session (paywalled; the raw PDF/OCR extraction
attempted here did not yield clean, quotable formula text — see §5 for what
was and was not directly verified). **The exact normalising constants in front
of the mixing coefficient differ across editions of this condition in the
literature**; §2.5 below, added during adversarial verification, shows the
γ>1 threshold itself is not the convention-free constant §2.1–2.3 originally
treated it as.

### 2.5 Corrections from adversarial verification: the true rate threshold, and a mixing-type gap

**(a) The rate threshold depends on the order-statistic growth rate, not just
on θ.** §2.1's algebra fixed r_n=k_n^θ but treated k_n itself as given. Working
through arXiv:1804.10948's actual two-sequence condition
((n/r_n)·β(l_n)→0, r_n=o(n/k_n), l_n=o(r_n), k_n:=n·F̄(u_n)) with k_n~n^ρ,
r_n~n^b (b<1−ρ), l_n~n^c (c<b) and polynomial mixing β(l)~l^{-γ}: the
condition becomes γ>(1−b)/c, and since nothing in the stated hypotheses
lower-bounds how slowly k_n itself may grow, taking ρ→0 pushes the feasible
γ arbitrarily close to 0. The honest, convention-explicit statement is
**γ_min = ρ/(1−ρ)** for k_n~n^ρ: **1** at ρ=1/2 (this note's original
simplification), **2** at ρ=2/3 (this note's *other* tabulated convention,
which the original §2.2 table did not apply consistently), and →0 as ρ→0 — at
the real statistical cost of a Hill estimator built from very few order
statistics (high variance, poor finite-sample behaviour), which is not a free
escape hatch even though it is mathematically "allowed." This means §2.2's
flat "β>1" framing was an artifact of implicitly fixing ρ=1/2, not a
convention-free fact — a genuine correction, credited to adversarial
verification (two of three verifiers independently re-derived this,
converging on the same γ_min=ρ/(1−ρ) form). **It does not rescue this
project's own problem-2 kernels**: their β_ceiling is negative (β_ceiling∈
{−0.70,−0.55,−0.30}), so they fail Boly-Cheysson-Nguyen's theorem at the β>0
entry bar itself, before the ρ-dependent threshold is even reached, for
*any* ρ∈(0,1).

**(b) A second, independent gap: mixing type.** Boly-Cheysson-Nguyen's
Theorem 3.1 (re-verified word-for-word against the full primary text during
adversarial verification) proves **α-mixing (strong mixing)** —
`α_N(τ)=O(τ^{-γ})` — and nothing stronger. It never establishes β-mixing.
But arXiv:1804.10948's own Assumption 2.1, the source this note uses for the
rate condition in (a), states as a *prior*, separate clause: "the sequence is
β-mixing with rate β_n" — β-mixing is a strictly stronger property than
α-mixing (β-mixing ⟹ α-mixing, not conversely), and Drees (2000) — one of
this note's two headline citations for ingredient (iii) — is titled
*"Weighted Approximations of Tail Processes for β-Mixing Random Variables,"*
confirming its machinery needs β-mixing specifically, not merely α-mixing.
**This means that even for a kernel with β>0 satisfying the rate-exponent
condition in (a), the specific theorem this note cites (Boly-Cheysson-Nguyen)
does not supply the *type* of mixing the downstream CLT machinery needs** —
an independent obstruction on top of (a), not resolved here, and (per
verifier 1's explicit caveat) not resolvable from this session alone, since
whether Hsing (1991) specifically needs α- or β-mixing could not be checked
against its paywalled primary text. Whether some *other*, unexplored proof of
β-mixing exists for subcritical multivariate Hawkes processes (Boly-Cheysson-
Nguyen's own paper does not attempt one) is left open.

---

## 3. Part B — the extremal-index-type correction factor

### 3.1 Setup: the cluster representation

A subcritical Hawkes process, via its Hawkes–Oakes (1974) cluster/branching
decomposition (used explicitly by Blanchet et al.'s own Remark 5): immigrants
arrive as a Poisson process of rate μ₀; each individual (immigrant or
offspring) independently produces a random number B of children, offspring
counts iid across individuals; the cluster rooted at one immigrant has total
size

```
S  =  1 + sum_{i=1}^{B} S_i,     S_i iid copies of S, independent of B.   (*)
```

Branching ratio m := E[B] < 1 (subcriticality, Blanchet et al.'s Assumption 1
in the scalar case).

### 3.2 Classical branching-process algebra (Athreya-Ney total-progeny moments)

Taking E of (*): E[S] = 1/(1−m). Conditioning on B and using the law of total
variance (E[S|B]=1+Bμ, Var(S|B)=Bσ², μ=1/(1−m), σ²=Var(S)):

```
Var(S) = E[Var(S|B)] + Var(E[S|B]) = σ²·E[B] + μ²·Var(B) = σ²m + μ²σ_B²
     ⟹  σ²(1−m) = σ_B²/(1−m)²   ⟹   Var(S) = σ_B² / (1−m)³.
```

For Poisson offspring (B~Poisson(m), σ_B²=m, the unmarked-Hawkes textbook
case): Var(S) = m/(1−m)³, and E[S²] = 1/(1−m)³.

### 3.3 Cross-check against Horst & Xu (arXiv:2311.02655)

Horst-Xu's Theorem 5.4(1) (subcritical scalar Hawkes, exact, extracted with
confidence) gives E[N(t)]~μ₀t/(1−m), Var(N(t))~μ₀t/(1−m)³ as t→∞ — an
independent result about the *stationary counting process*, not about cluster
sizes. Via the compound-Poisson-of-clusters renewal-reward identity (rate =
μ₀·E[S], variance rate = μ₀·E[S²]), §3.2's E[S]=1/(1−m), E[S²]=1/(1−m)³
reproduce Horst-Xu's formulas *exactly*. `p11_cluster_moments.py`
`step1_horstxu_crosscheck` verifies both routes independently — direct
cluster-branching Monte Carlo (300k clusters per m) against the closed form,
and a full continuous-time point-process simulation (exponential kernel,
immigrants + explicit offspring arrival times, 4000 repetitions of [0,T])
against Horst-Xu's own rate formulas:

| check | max relative error (across m∈{0.2,0.5,0.7,0.85} or {0.3,0.6}) |
|---|---:|
| cluster-branching E[S], Var(S) vs. closed form | 0.92% (mean), 0.79% (var) |
| full point process E[N(T)]/T, Var(N(T))/T vs. Horst-Xu | 0.19% (mean rate), 0.87% (var rate) |

### 3.4 κ(m)=1/(1−m): a real closed form — but for the dispersion index, not the extremal index

**Corrected after adversarial verification — this section originally
mislabelled its own result. The formula below is correct arithmetic; the
name attached to it was wrong.**

The compound-process **index of dispersion** κ:=E[S²]/E[S]² (a classical
Neyman-Scott/cluster-process variance-inflation factor, e.g. Daley &
Vere-Jones, *An Introduction to the Theory of Point Processes*, Ch. 6)
specialises, for Poisson offspring, to κ(m)=[1/(1−m)³]/[1/(1−m)²]=1/(1−m).
`p11_cluster_moments.py` `step3_dispersion_index` verifies κ_sim vs. 1/(1−m)
to ≤1.63% relative error across m∈{0.2,0.5,0.7,0.85} — this arithmetic is
solid and independently reconfirmed by all three adversarial verifiers.

The original draft of this section additionally claimed this equals the
Leadbetter extremal index, via θ=1/E[N], N:="mean cluster size", giving
θ(m):=1/κ(m)=1−m. **This equality does not hold**, because the "N" in
Leadbetter's formula is not E[S] (the branching process's unconditional mean
*total* cluster size, a threshold-independent quantity) — it is the u→∞
*limiting* mean number of threshold-*exceedances* per cluster, a
threshold-dependent quantity that generally differs from, and is bounded
above by, E[S] (an exceedance-cluster can contain at most as many exceedances
as the whole cluster has points, and typically far fewer, since not every
point in a cluster is itself extreme). Substituting one for the other is a
definitional error, not an extra assumption — caught only in adversarial
verification, via the note's own §3.8 data (see §3.9 below) and independently
reproduced by all three verifiers using three different simulation methods
(Ogata thinning + a blocks estimator; Otter/Dwass hitting-time simulation +
a blocks estimator; a direct re-run of this note's own Ferro-Segers code).

**What survives**: κ(m)=1/(1−m) is a real, correctly-derived, and
independently-useful quantity — the count-process variance-inflation factor a
risk-sizing calculation would want if it cared how much a Hawkes cluster's
*size* varies (relevant to, e.g., how bursty the *number* of jumps in a
window is). **What does not survive**: calling 1/κ(m)=1−m "the extremal
index," or presenting it as an answer to the open problem's request for a
Hill/POT tail-index correction. The actual extremal index is addressed in
the corrected §3.9 below.

### 3.5 Multivariate extension of the mean (numerator only)

Horst-Xu is scalar-only (confirmed: "No treatment of multivariate Hawkes
processes whatsoever" in the extraction), so §3.3's cross-check is d=1 only.
Taking expectations of Blanchet et al.'s own fixed-point equation (1.1) gives
a genuinely d>1 identity: with B̄[j,i]=E[# type-j children of a type-i
individual] (their own Assumption-1 convention), the matrix
T:=E[descendant-count matrix] satisfies T = I + B̄T ⟹ **T=(I−B̄)^{-1}**, with
column i of T giving the mean cluster-size vector E[S_i] for a cluster rooted
at type i. `p11_multivariate_mean.py` verifies this against direct 2-type
branching Monte Carlo (200k clusters per case) across three reproduction
matrices (spectral radii 0.50, 0.665, 0.730): **max relative error 1.2%**
across every (matrix, root type, descendant type) triple, plus an independent
linear-algebra cross-check (aggregate totals = row-sums of T =
(I−B̄ᵀ)^{-1}·1) confirmed to machine precision (≤2×10⁻¹⁶). This extends (T1)'s
*numerator* to genuine d>1: θ_{j→i} := 1/T_{i,j}. **The variance/dispersion
side (κ, and the §3.6 breakdown) was not re-derived for d>1** — flagged, not
attempted, given the time budget for this attempt.

### 3.6 The breakdown: Blanchet et al.'s own headline regime makes κ infinite

Blanchet-Laeven-Wang-Zwart's Assumption 2 requires only α_{j←i}∈(1,∞) — a
finite *mean* offspring count, nothing more. Their own Theorem 3.2 is
interesting precisely in the regime where cluster sizes are genuinely
heavy-tailed, which routinely includes α*(j)∈(1,2]: finite mean, **infinite
variance** offspring counts (σ_B²=∞ whenever the regularly-varying tail index
is ≤2, a standard regular-variation moment fact). By §3.2's closed form,
Var(S)=σ_B²/(1−m)³ is then infinite too — κ is undefined, and neither (T1)'s
implicit finite-variance assumption nor the standard √k Hsing/Drees Gaussian
CLT machinery (which needs enough moment structure for a finite long-run
variance) directly applies.

`p11_cluster_moments.py` `step4_heavy_offspring_breakdown` demonstrates this
directly: offspring B|W~Poisson(W), W~Pareto(α*) scaled to mean m=0.5, running
sample variance of cluster size S at checkpoints n∈{2k,...,120k} clusters,
5 independent seeds per α*:

| α* | σ_B² finite in theory | coefficient of variation of Var(S) across 5 seeds, at n=120k clusters |
|---:|:---:|---:|
| 1.3 | no | **1.89** |
| 1.7 | no | 1.50 |
| 1.9 | no | 0.25 (noisy, small-sample artifact — see raw JSON) |
| 2.0 | no (boundary) | 1.20 |
| 2.1 | **yes** | 0.186 |
| 2.5 | yes | 0.101 |
| 3.0 | yes | 0.068 |
| 5.0 | yes | **0.022** |

A single raw trace makes the qualitative point sharply: at α*=1.3, one seed's
running variance goes 14.5 → 90.1 → 80.6 → 57.4 → 104.4 → 90.8 across
checkpoints (stable-looking), while a *second, independently-seeded* run of
the identical process goes 13.7 → 21.3 → 24.6 → **99 865.9** → 49 996.9 →
25 106.9 — a single rare, giant cluster dominates the sample variance
estimate and does not wash out with more data, the textbook signature of a
genuinely infinite-variance quantity, not sampling noise. By α*≥2.1, no run
shows this behaviour and the cross-seed CV falls smoothly (0.186 → 0.101 →
0.068 → 0.022) as α* increases, matching the theoretical Var(S)=σ_B²/(1−m)³
prediction becoming a well-behaved finite number.

**This is the crux tension the note is built to surface**: (T1)/κ's
well-definedness needs α*>2, but Blanchet-Laeven-Wang-Zwart's own theorem is
only non-trivially about a regime that routinely includes α*≤2 — the two
papers' interesting regimes do not fully overlap.

### 3.7 Does the correction depend on the mark tail index? First hypothesis, falsified

The survey's phrasing ("a function of the Hawkes branching ratio *and*
jump-mark tail index") suggested a natural first model: attach an iid
Pareto(α_J) mark to every point (immigrant or offspring) of a full,
continuous-time Hawkes point process, *independent* of the branching
structure, and estimate the extremal index of the resulting mark sequence via
the standard Ferro & Segers (2003, *JRSS-B* 65(3):545–556) intervals
estimator (used exactly as published, no free tuning parameter beyond the
threshold). `p11_extremal_index_sim.py` implements this and gets
**θ_hat mostly in 0.8–1.00 across m∈{0.2,0.4,0.6,0.8} and
α_J∈{1.2,1.8,2.5,4.0,8.0}**, with the two lightest-tail cases somewhat lower
and noisier (θ_hat=0.816±0.135 at α_J=1.2, 0.878±0.101 at α_J=1.8 — corrected
here from an earlier, tighter "0.95–1.00" range that did not match the
script's own committed output on exact rerun, caught in adversarial
verification) — still flatly inconsistent with a θ=1−m prediction, which
should range from 0.8 down to 0.2 across that m grid, and, per §3.9 below,
not actually what this simulation should have been checked against in the
first place.

This is correct, not a bug, and on reflection it should have been expected:
if marks are truly iid and independent of *which point belongs to which
cluster*, knowing that one point's mark is large tells you nothing about a
*different* point's mark (independence is independence) — the probability
that two members of the same cluster simultaneously exceed a high threshold u
is O(p(u)²), asymptotically negligible relative to a single exceedance's
O(p(u)) probability, *regardless of how strongly the arrival times cluster*.
**Hawkes self-excitation clusters the timing of points, not, by itself, the
size of their marks.** `p11_extremal_index_sim2.py` re-tests a size-linked
variant (offspring count of a point with mark J drawn as
Poisson(m·J/E[J]), coupling reproduction rate to mark size) and still gets
θ_hat≈0.93–1.00 at the same Ferro-Segers/point-process-embedded threshold
(99.5th percentile) — the effect, if real, is not visible at that
threshold/sample size via this estimator.

### 3.8 The size-linked model at cluster level: a real, but vanishing, finite-threshold effect

`p11_cluster_level_exceedance.py` re-tests the same size-linked coupling
directly at the cluster level (bypassing the point-process-embedding/gap
estimator, using much larger samples and much more extreme thresholds):
C(u) := E[# exceedances in a cluster | cluster has ≥1 exceedance], pooled
across 400,000–1,000,000 iid clusters, offspring count of a mark-J individual
~Poisson(m·J/E[J]), J~Pareto(α_J). This construction *identifies*
α*=α_J directly — Blanchet et al.'s offspring-count tail index and a market
jump-mark tail index become literally the same parameter — which resolves the
ambiguity between the two notions of "tail index" left open by the papers, but
it is an explicit modelling choice made *by this note*, not something
Blanchet et al. themselves assert: their Remark 5 only specifies that offspring
counts are a Poisson mixture over an unspecified "excitation-rate" r.v.
B̃_{i←j}, without identifying that r.v. with an observable jump-size mark.

**IID control (no size-link), confirming §3.7's finding as u→∞:**

| m | C(u) at q=0.99 | q=0.999 | q=0.9999 | q=0.99997 |
|---:|---:|---:|---:|---:|
| 0.5 | 1.014 | 1.001 | 1.000 | 1.000 |
| 0.8 | 1.112 | 1.013 | 1.000 | 1.000 |
| 0.95 | 2.034 | 1.178 | 1.018 | 1.008 |

C(u)→1 cleanly as the threshold gets more extreme, for every m — the
finite-threshold C(u)>1 at m=0.95 (clusters averaging 20 members) is exactly
the "not yet asymptotic" artifact §3.7 predicts, and it visibly decays away.

**Size-linked model, most aggressive case (m=0.95, α_J=1.3, mean cluster size
20, 1,000,000 clusters / 14.7M simulated points), pushed to a 1-in-a-million
tail probability:**

| quantile q | 1−q | C(u) | clusters carrying an exceedance |
|---:|---:|---:|---:|
| 0.99 | 10⁻² | 6.653 | 25 379 |
| 0.999 | 10⁻³ | 4.280 | 3 945 |
| 0.9999 | 10⁻⁴ | 2.815 | 600 |
| 0.99997 | 3×10⁻⁵ | 2.315 | 219 |
| 0.999997 | 3×10⁻⁶ | 1.759 | 29 |

C(u)−1 decreases monotonically across every quantile tested, with no visible
plateau — a log-log fit of (C(u)−1) against (1−q) across these 5 points gives
a decay exponent of **0.250** (computed by the script, not fit by hand). This
is **consistent with, but does not conclusively prove, asymptotic convergence
to θ=1**: the most extreme point still has C(u)=1.76>1, resting on only 29
clusters. A decisive answer (does C(u)→1, or does it plateau at some θ<1)
would need pushing several more orders of magnitude in cluster count — outside
this attempt's compute budget, and flagged as such rather than guessed.

**What this section does establish, honestly:** at every *practically
attainable* threshold (the 99–99.99th-percentile range a real risk system
would use), the size-linked model shows a real, quantifiable,
m-and-α_J-dependent clustering correction — C(u) grows both with branching
ratio (0.95 vs. 0.5/0.8) and with mark-tail heaviness (not tabulated above but
visible in the main 400k-cluster grid: `results/p11_cluster_level_exceedance.json`,
key `size_linked`, where at fixed m=0.95, α_J=1.3 gives C(0.99)=6.01 vs.
α_J=3.0's C(0.99)=2.61 — a separate, independently-seeded 400k-cluster run
from the 1M-cluster deep dive tabulated above, which is why its own
C(0.99)=6.653 for the same (m,α_J) differs slightly: both are honest Monte
Carlo estimates of the same quantity, and the ~10% gap between them is a fair
measure of the noise still present even at these sample sizes for a case this
heavy-tailed). This is the genuine, checkable, positive residue of
the survey's open problem: **a function of both the branching ratio and the
mark tail index does exist and is directly measurable — but only as a
finite-threshold quantity, and the evidence available here points toward it
vanishing, not stabilising, in the idealised u→∞ limit the classical extremal
index formalism is defined in.**

### 3.9 What §3.8's own data actually says about the extremal index — added on adversarial verification

§3.8's **IID-control table** (no size-link) is, in retrospect, the note's own
direct measurement of the real extremal index: `C(u)` there is defined as the
mean number of *exceedances* per cluster given at least one exceedance —
exactly Leadbetter's u→∞ object, not E[S]. Read as such: **C(u)→1 for every
branching ratio tested, including m=0.95**, cleanly by q=0.9999–0.99997. Since
θ=1/C(u) in the u→∞ limit, this **is** the note's own answer to "what is the
extremal index for a subcritical Hawkes process with iid marks," and it is
**θ→1**, not θ=1−m — a real, if less exciting, closed-form answer: *for iid
marks, no extremal-index correction is needed asymptotically, at any
branching ratio*. This makes sense on reflection (§3.7 already gives the
mechanism: iid marks make the joint-exceedance probability of two cluster
members O(p(u)²), negligible next to a single exceedance's O(p(u)), no matter
how strongly *arrival times* cluster) — Hawkes self-excitation clusters
*timing*, and the size-linked model of §3.8 is precisely what is needed to
make it also cluster *extremeness*, which is where the real, still-open,
finite-threshold effect documented in §3.8's second table lives.

**The corrected Part B answer to the open problem, in one sentence:** the
requested "explicit correction factor as a function of branching ratio and
mark tail index" does not exist as a clean closed form for a Hill/POT
extremal index — for iid marks, the asymptotic extremal index is trivially 1
(no correction, for any branching ratio); a genuine, non-trivial,
branching-ratio-*and*-mark-tail-dependent finite-threshold effect exists only
under a specific mark-linked-reproduction coupling, and whether that effect
survives to the true u→∞ limit or vanishes there (as the (1−q)^0.25 decay in
§3.8 suggests but does not prove) is not resolved by this attempt.

---

## 4. What is and is not established

- **Established, numerically checked, closed-form:** E[S]=1/(1−m),
  Var(S)=σ_B²/(1−m)³ for a subcritical branching/cluster process (classical
  Galton-Watson algebra, not new mathematics, but independently re-derived and
  cross-checked three ways against Horst-Xu's exact asymptotics, and again by
  all three adversarial verifiers using two further, differently-coded
  simulation methods); the multivariate mean matrix T=(I−B̄)^{-1}; κ(m)=1/(1−m),
  the count-process dispersion index, in the finite-offspring-variance regime.
  **κ(m) is not the Hill/POT extremal index** — see the corrected §3.4/§3.9;
  this bullet is scoped to what genuinely survives.
- **Established, the extremal index itself, for iid marks:** θ→1 (no
  correction, at any branching ratio) as the threshold grows, read directly
  off this note's own §3.8 IID-control table and independently reproduced by
  all three adversarial verifiers via three different simulation
  algorithms/estimators (§3.9). This is the *actual*, corrected answer to
  "what is the extremal index of a subcritical Hawkes-driven point process
  with iid marks" — simpler and less useful than the originally-claimed
  θ(m)=1−m, but real.
- **Established, a genuine conditional NO-GO, now on three independent
  grounds:** (1) the corrected Hsing/Drees-style rate-condition threshold
  γ_min=ρ/(1−ρ) (§2.5, depends on the order-statistic growth rate k_n~n^ρ, not
  a flat "β>1") still fails outright, for *any* ρ∈(0,1), for every one of the
  three kernel configurations this project's own problem 2 script has
  actually run (α=0.30, 0.45, and even the 0.70 "control") — they fail the
  weaker β>0 entry bar itself. (2) Independently of the rate exponent, Boly-
  Cheysson-Nguyen's proven mixing type (α-mixing) does not match the type
  (β-mixing) the downstream Hill/POT CLT machinery requires — an unbridged
  gap, found only in adversarial verification (§2.5b), that would block the
  combination even for a kernel that *did* clear the rate-exponent bar.
- **Established, a genuine gap between two papers' interesting regimes:**
  Blanchet-Laeven-Wang-Zwart's own Assumption 2 (α*∈(1,∞)) routinely admits
  α*∈(1,2], exactly where κ (not the extremal index — corrected above) is
  undefined (σ_B²=∞). The two cited papers' headline regimes do not fully
  overlap with the machinery this note builds from them.
- **Established, with an explicit numeric caveat:** a real, m-and-α_J-dependent
  clustering correction exists at finite/practical thresholds in a
  mark-linked-reproduction model, decaying roughly as (1−q)^0.25 toward the
  trivial θ=1 limit — evidenced out to a 1-in-a-million tail probability but
  not proven to converge there (only 29 clusters at the most extreme point
  tested). This remains the note's one genuinely open, unresolved-either-way
  finding.
- **Not established / explicitly out of scope of this attempt:**
  - The primary texts of Hsing (1991) and Drees (2000) were not obtained in
    clean, quotable form in this session (paywalled; only a secondary source,
    arXiv:1804.10948, which cites and uses their results, was fully read and
    is quoted in §2.4/§2.5). Whether Hsing (1991) specifically needs α- or
    β-mixing (as opposed to Drees 2000, confirmed β-mixing by its own title)
    was not resolved — flagged by adversarial verification as a residual
    unknown, not assumed either way.
  - The variance/dispersion side of the multivariate (d>1) extension (§3.5's
    T=(I−B̄)^{-1} covers the mean only) was not attempted.
  - Whether some other, unexplored proof of β-mixing (as opposed to the
    α-mixing Boly-Cheysson-Nguyen actually establish) exists for subcritical
    multivariate Hawkes processes was not investigated — genuinely open,
    found only in adversarial verification (§2.5b).
  - Whether the finite-threshold C(u) correction of §3.8 truly converges to 1,
    or plateaus at some θ<1, was not resolved — the Monte Carlo evidence is
    suggestive (monotone decrease, no plateau visible) but not conclusive at
    the sample sizes reached here.
  - The companion paper arXiv:2504.01119 (Blanchet, Laeven, Wang & Zwart's
    sample-path large-deviations result, mentioned but not proved in
    arXiv:2503.01004) was not fetched or read — per the extraction supplied
    with this task, it addresses a different object (a large-deviations rate
    function, not a mixing rate or a Hill/POT CLT) and was judged out of scope.
  - Whether real market jump-clustering data (this repo has dense XAUUSD/FX
    tick data on hand, per the survey's §1.6 feasibility note) actually sits
    in the β>1, α*>2 "tame" regime, the α*≤2 "undefined-correction" regime, or
    somewhere the size-linked §3.8 model would apply, was not checked against
    real data in this attempt — this note is a pure-math/simulation attempt at
    the open problem as stated, not yet an empirical validation.

---

## 5. Reproduction

```
cd research/problem11_jump_tail_risk
python p11_mixing_feasibility.py       # Part A: rate-condition algebra + kernel mapping
python p11_cluster_moments.py          # Part B: GW moments, Horst-Xu crosscheck, alpha*<=2 breakdown
python p11_multivariate_mean.py        # Part B: d>1 mean-cluster-size matrix identity
python p11_extremal_index_sim.py       # Part B: first (falsified) iid-mark hypothesis, full point process
python p11_extremal_index_sim2.py      # Part B: size-linked variant, same (still-null) point-process test
python p11_cluster_level_exceedance.py # Part B: direct cluster-level C(u), incl. 1M-cluster deep dive
python p11_verdict.py                  # assembles headline numbers from the above into results/p11_verdict.json
```

All outputs land in `research/problem11_jump_tail_risk/results/*.json`, committed
alongside this note. No external network calls are made by any script; the
kernel example in §2.3 reads `research/p2_hawkes_hyperrough_sim.py`'s source
directly (a `grep`/read, not an import or a re-run of that script).

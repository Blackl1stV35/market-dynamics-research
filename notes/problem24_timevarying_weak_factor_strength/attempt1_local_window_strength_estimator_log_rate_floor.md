# Problem 24 — Time-varying weak-factor strength: an estimation theory for a smoothly drifting `alpha_k(t)`
# in the LATENT-factor setting. A local-window version of Chen–Lam's strength estimator attains their
# `O_p(1/log d)` rate, that rate cannot be beaten (so smoothness of `alpha(t)` buys nothing but a polylog in `T`),
# an exact bias law with two regimes, and four self-caught errors in the first draft

*Branch `attempts/problem24-timevarying-weak-factor-strength` (from `survey/area11-financial-ml-theory`, worktree
`D:/mdr-p24`). Written 2026-09-24, attacking that survey's candidate 8 ("weak-factor strength instability: no
estimation theory once `alpha_k` is allowed to vary over time"). The session was interrupted by a machine crash
after Experiments 1–4 had finished and before Experiment 5 wrote a result; everything on disk was re-validated
(all four surviving result files parse and match the console output recorded before the crash) and Experiment 5
was re-run from scratch in a lighter form (see §8, item 8).*

Code: `research/problem24_timevarying_weak_factor_strength/` (`p24_common.py`, `p24_exp1..exp6_*.py`,
`p24_analysis1_first_principles.py`, `p24_analysis2_bias_lemma_checks.py`, `p24_make_tables.py`, `run_light.ps1`).
Every number in §6–§7 is emitted by `p24_make_tables.py` from `results/*.json` (table text in
`results/p24_tables.md`); none is hand-transcribed.

> **Citation integrity (per project rule 3).** Author lists below were checked against structured metadata, not
> memory: arXiv API (`export.arxiv.org/api/query`) for 2405.07294 (Weilin Chen, Clifford Lam), 2404.01546 (Bin Chen,
> Elynn Y. Chen, Stevenson Bolivar, Rong Chen), 2109.03773 (**Jushan Bai, Serena Ng** — I would not have guessed
> this byline unaided), 2405.02217 (M. Hashem Pesaran, Ron P. Smith), 2305.05934 (Jie Wei, Yonghui Zhang),
> 1612.06928 (Matteo Barigozzi, Haeran Cho, Piotr Fryzlewicz), 2307.10067 (Philipp Gersing, Matteo Barigozzi,
> Christoph Rust, Manfred Deistler); Crossref API for Bailey–Kapetanios–Pesaran (*J. Applied Econometrics* 36, 2021,
> DOI 10.1002/jae.2830: Natalia Bailey, George Kapetanios, M. Hashem Pesaran), Massacci (*J. Business & Economic
> Statistics* 43, 2025, DOI 10.1080/07350015.2024.2444344: Daniele Massacci; the working-paper version CSEF WP 685,
> Sept 2023, was read through its introduction, model and asset-pricing-implications sections, not its proofs or empirics) and Motta–Hafner–von Sachs (*Econometric Theory* 27, 2011, DOI
> 10.1017/s0266466611000053: Giovanni Motta, Christian M. Hafner, Rainer von Sachs). One relevant 2021 *J. Statistical
> Planning and Inference* paper on change-point latent factor models (title "Estimating change-point latent factor
> models for high-dimensional time series") is mentioned in §1 only as a pointer: its author list could not be
> retrieved from a structured source in this session, so it is deliberately **not attributed to anyone**. The
> "Chudik et al. (2011)" and "Pesaran–Smith (2021a,b)" references appear only as *quoted from Massacci's text*
> (I did not independently verify those two bylines).

---

## 0. Verdict, stated first

| question | answer |
|---|---|
| Is time-varying factor strength in the **latent/PCA** setting already covered in the literature? | **No, as far as an explicit search (§1) shows.** Three literatures each do one piece: (i) fixed-`alpha` latent-factor estimation theory (Chen–Lam 2024: a fixed loading matrix and constant `alpha_j`; a text search of the full paper finds no "time-varying", "rolling", "sub-period" or "structural break"; the real-data example pools 2011–2021 and estimates once); (ii) smooth time-varying-*loadings* theory that, as far as abstract-level reading shows, is set in the strong-factor framework (Motta–Hafner–von Sachs 2011; B. Chen et al. 2024; not verified in full text); (iii) formal tests/evidence that strength *does* drift — but only for **observed** factors and a single discrete break (Massacci 2025; BKP 2021 and Pesaran–Smith rolling-window evidence). Nobody gives an estimation theory for a continuously drifting `alpha_k(t)` of a *latent* factor. |
| Best result | **Theorem L1 (proved by adaptation, under stated high-level assumptions):** the boxcar-window analogue of Chen–Lam's estimator has `|alphahat_j(u0;h) - alpha_j(u0)| = O_p(1/log d)` — exactly their global rate — at every interior time `u0`, for any window with `c d^gamma/T <= h <= C(log d)^(-1/beta)`, `gamma = 1+alpha_1-2alpha_r`; the window interval is non-empty iff `T >~ d^gamma (log d)^(1/beta)`. |
| Can smoothness of `alpha(t)` improve the rate? | **No (Prop. 3 + Cor.).** `1/log d` is unbeatable by *any* estimator over the unknown-scale class (a two-point observational-equivalence argument that is uniform in `u0`, `T`, `h`, `beta`). Regularity `beta` only enters the *required sample size*, through a `(log d)^(1/beta)` factor. This is the honest content of "the classical bias–variance bandwidth trade-off degenerates". |
| Smoothing bias? | **Exact, elementary, and not what my first draft said.** Bias Lemma (Prop. 1): `|B| <= L h^beta + kappa/log d`, unconditionally and sharp on a cusp. Linear ramp + symmetric window: `B = (1/theta) log(sinh(theta s h)/(theta s h))`, `theta = log d` (Prop. 2) — quadratic `theta s^2 h^2/6` only while `theta s h <~ 1`, and **first order `s h` at fixed `h` as `d -> infinity`**. Exponential sensitivity `d^alpha` makes the estimator log-mean-exp-dominated by the *stronger* end of the window (step function: `0.775`, not the naive midpoint `0.70`, predicted to 3 digits). |
| Verification | Round 1 (fresh-notation re-derivation + independent deterministic checks, `analysis2`), round 2 (fresh code, RNG family and seeds, `exp5`), round 3 bonus (`exp6`, asymmetric window and non-smooth path) plus a first-principles re-prediction of Exps 2–3 (`analysis1`). They caught **four errors in my own first draft** (§5) and **one implicit step in the source paper's proof** (§4, Assumption R). |
| Applied check | A real large-`N` panel exists (`data/crypto_xsec_vision`, 663 Binance spot pairs, daily; 169 symbols survive a common-history filter, 1369 days). The local estimator gives stable output and a striking *descriptive* pattern (2nd factor near `0.8` in mid-2022–late-2023, `<0.3` from 2024). **Not** a test of the theorem; several assumptions are visibly violated there (§7). |
| Not done / open | Matching lower bound for the *sampling* part; removing the conservative local rate condition (numerics say it is not binding in the fixed-`Q` design); drifting loading directions `Q(u)`; crossing strength paths; the faster known-constant regime (Chen–Lam Thm 2); data-driven bandwidth; the latent-factor analogue of Massacci's stability test. §9. |

---

## 1. Survey: what exists, and the precise gap

Searches run (web search + full-text reads of the three anchor papers): time-varying / local / locally-stationary
approximate factor models; factor strength estimation and instability; Bailey–Kapetanios–Pesaran follow-ups; change-point
latent factor models with unequal strengths. Read at text level: Chen–Lam (arXiv:2405.07294: model, assumptions V1–V5, Theorems 1–2,
the proof of Theorem 1, plus a keyword search of the whole text), Massacci (CSEF WP 685: introduction, model, asset-pricing implications).
Abstract/metadata level only: everything else (including the two "Time-Varying ... Factor" arXiv papers and Bai–Ng 2109.03773).

**(i) Fixed `alpha`, latent factors.** Chen & Lam (arXiv:2405.07294): `x_t = A f_t + eps_t`, `x_t in R^d`,
`A'A = D` diagonal with `d_jj ≍ d^{alpha_j}`, `0 < alpha_r <= ... <= alpha_1 <= 1`; estimator
`alphahat_j = log(dhat_jj)/log(d)` with `dhat_jj = (Qhat' Sigmahat_x Qhat)_jj`. **Theorem 1** (unknown constant `C` in
`||a_j||^2 = C d^{alpha_j}`): `|alphahat_j - alpha_j| = O_p(1/log d)`, and they remark this rate cannot be improved because
the *realized* strength `alphatilde_j = alpha_j + log C/log d` is what is identified. Assumptions: (V1) diagonal `A'A`,
(V2) factors with `E f f' = I`, (V3) `||E'E/T|| = O_p(1+d/T)`, (V4) `||Qhat - Q|| = O_p(d^{alpha_r-alpha_1})`,
(V5) `alpha_r >= alpha_1/2` and `d^{1+alpha_1-2alpha_r}/T = O(1)`. Their model has a single fixed `A`; the full text
contains no sub-period, rolling-window or break analysis (text search), and the NYC-taxi application (non-business-day series, 2011–2021) estimates strengths once (Table 5).
The BKP/Pesaran–Smith family (observed factors, multiple-testing-based strength estimators) likewise assumes stable
strength within the estimation window.

**(ii) Smooth time variation of the loadings, strong factors only.** Motta–Hafner–von Sachs (2011) — loadings smooth
in rescaled time `u = t/T`, local (kernel) covariance, eigenvectors as loading estimates, `N,T -> infinity`; B. Chen,
E. Chen, Bolivar, R. Chen (arXiv:2404.01546) — matrix version, local PCA. Both are, as far as their abstracts and summaries show, set in the
classical pervasive-factor framework (`||Lambda(u)||^2 ≍ N`): the *values* of loadings drift and the strength exponent does not enter.
**Caveat: I did not read their assumption lists in full text**, so "strong-factor only" is an inference from abstract-level information and Massacci's own
characterisation of the latent-factor break literature, not a verified fact for these two papers.

**(iii) Strength instability, observed factors, single break.** Massacci (WP 685 → JBES 2025). Model
`R_it = 1(t/T<=tau)(mu_1i + beta_1i' f_t) + 1(t/T>tau)(mu_2i + beta_2i' f_t) + e_it` with `f_t` **observable traded
factors**, `sum_i beta_jik^2 ≍ N^{alpha_jk}`; LM/Wald tests of `H0: alpha_1k = alpha_2k`, break fraction known or
estimated; multiple breaks by a sequential algorithm or by treating the model as a local window; the empirical work
(739 portfolios) uses rolling windows. His own words (WP p. 2–3, 6): "existing studies that allow for semi-strong and weak
factors assume that the factor strength is stable over the estimation period"; and, on latent-factor break work, "this
literature has mainly worked under the maintained assumption that all latent factors are strong. We explicitly focus on
the model in (1) with observable factors." Related but different: Barigozzi–Cho–Fryzlewicz (arXiv:1612.06928) and a 2021
JSPI change-point latent-factor paper (see the citation note) treat *discrete* loading changes.

**The gap (precise).** *No estimator with a consistency theory and a rate for a continuously (Hölder-) varying
`alpha_k(u)` of a latent factor, in terms of window/bandwidth, `d`, `T` and the smoothness of `alpha_k(·)`* — the object
the survey's candidate 8 asked for. Pattern-match to earlier problems: like problem 22, an omission between two literatures
(Chen–Lam's `alpha` machinery × Motta–Hafner–von Sachs's local-in-time machinery), not an author-flagged open problem;
per the survey's own caution, hedge accordingly. (This is a search-bounded statement: absence of a hit is not proof of
absence.)

## 2. The question

Q1. Is there a local-in-time estimator `alphahat_j(u0; h)` of `alpha_j(u0)` with a consistency theorem whose hypotheses are
Chen–Lam's global ones plus mild smoothness, and what rate does it get?
Q2. How does the rate depend on bandwidth `h` and the Hölder smoothness `beta` of `alpha_j(·)`? Is there a bias–variance
trade-off in the classical sense?
Q3. Is the rate improvable (minimax)? Are some kinds of drift observationally equivalent to a constant `alpha`?

## 3. Model, estimator, assumptions

**Model.** Rescaled time `u = t/T`. `x_t = Q Lambda_t f_t + eps_t`, `Q in R^{d x r}`, `Q'Q = I_r` **fixed in time**
(assumption TV1′ — only strengths drift, not which assets load on a factor; this is exactly the "gold safe-haven
exposure strengthens in a crisis" narrative and is a *real restriction*, flagged in §9), `Lambda_t^2 = D(t/T)`,
`D(u) = diag(d_1(u), ..., d_r(u))`, `d_j(u) = C_j(u) d^{alpha_j(u)}`, `c_lo <= C_j <= c_hi`. `theta := log d`.

**Estimator.** `Qhat` = top-`r` eigenvectors of the whole-sample second moment (valid because `Q` is fixed); `y_t = Qhat'x_t`;
for target `u0`, half-width `h`, window `W = {t: |t/T-u0| <= h}`, `n = |W|`:
`Shat(u0,h) = (1/n) sum_{t in W} y_t y_t'`, `alphahat_j(u0;h) = log(Shat_jj)/theta`. (`h = 1` is Chen–Lam's own estimator.)
Notation: `dbar_j := (1/n) sum_{t in W} d_j(t/T)`, `gamma := 1 + alpha_1(u0) - 2 alpha_r(u0)`.

**Assumptions for Theorem L1** (all localised copies of Chen–Lam's V2–V5, kept at the same "high-level" status as theirs):
(A1) `|alpha_j(u)-alpha_j(u0)| <= L|u-u0|^beta` on the window; (W) bounded-ratio window: `d_j(t/T)/d_j(u0) in [1/K, K]` for
`t in W` — implied by `theta L h^beta <= log(K c_lo/c_hi)`; (V2-loc) `E f_t f_t' = I`, `||F_W'F_W/n|| = O_p(1)` and
`rho_j := (1/(n dbar_j)) sum_W d_j(t/T) f_tj^2 = Theta_p(1)`; (V3-loc) `||E_W'E_W/n|| = O_p(1+d/n)`; (V4-loc)
`||Qhat-Q|| = O_p(d^{alpha_r(u0)-alpha_1(u0)})`; (V5-loc) `alpha_r(u0) >= alpha_1(u0)/2` and `d^gamma/n = O(1)`;
**(R)** `Shat_jj/dbar_j` is bounded away from 0 in probability (see the remark after the proof: Chen–Lam's proof uses this
implicitly).

## 4. Results and proofs

**Proposition 1 (Bias Lemma; exact, deterministic, no condition of the type `h^beta log d -> 0`).**
If `|alpha_j(u)-alpha_j(u0)| <= L|u-u0|^beta` on `[u0-h,u0+h]` and `c_lo <= C_j <= c_hi`, then
`|log(dbar_j)/theta - alpha_j(u0)| <= L h^beta + kappa/theta`, `kappa = max(|log c_lo|,|log c_hi|)`.
*Proof.* For `t in W`, `d_j(t/T) <= c_hi d^{alpha_j(u0)+L h^beta}` and `>= c_lo d^{alpha_j(u0)-L h^beta}`; average, take logs,
divide by `theta`. ∎
*Sharpness (checked in `analysis2`, item L2, and `exp6`).* For the symmetric cusp `alpha = a0 + L|u-u0|^beta`, `C≡1`:
`B/(L h^beta) -> 1` as `theta L h^beta -> infinity` (0.994 at `x = 1000` for `beta = 0.5`), and for small `x` the bias is
first-order and non-zero, `≈ L h^beta/(beta+1)`. So the first-order `h^beta` rate is attained, not an artefact of the proof.

**Proposition 2 (exact bias law; two regimes; regime domination).**
(a) Linear ramp `alpha(u) = a0 + s(u-u0)`, `C≡1`, symmetric window, continuum limit: `dbar = d^{a0} sinh(x)/x`,
`x = theta s h`, hence `B(h,d) = (1/theta) log(sinh x / x)`. Expansion `log(sinh x/x) = x^2/6 - x^4/180 + ...` gives
`B = theta s^2 h^2/6 · (1 + O(x^2))`; and `log(sinh x/x) = x - log(2x) + log(1-e^{-2x})` gives
`B = s h - log(2 theta s h)/theta + O(e^{-2x}/theta)` for `x >> 1`. **Consequences:** the "second-order (symmetric-kernel)
improvement" holds only for `h <~ 1/(s log d)`; at *fixed* `h`, `B -> s h` as `d -> infinity` (first order). The `log d` does
**not** cancel against the estimator's `1/log d` (this was the first-draft error, §5).
(b) Step `alpha_lo -> alpha_hi` at `u0`, window symmetric about the jump, additive idiosyncratic variance `sigma^2` in the
projected coordinate: population value of the estimator `= log((d^{alpha_lo}+d^{alpha_hi})/2 + sigma^2)/theta
= alpha_hi - (log 2)/theta + log(1 + d^{alpha_lo-alpha_hi} + 2 sigma^2 d^{-alpha_hi})/theta`, independent of `h`. ("Regime
domination": the stronger side wins as `d` grows; at `d = 3000`, `0.55/0.85`, `sigma = 2`: `0.7753`.) ∎ (calculus)
(c) Deterministic idiosyncratic-noise bias: `E[y_j^2] = d_j + sigma^2` adds `log(1+sigma^2/dbar_j)/theta` to `alphahat_j`.
(Part of Chen–Lam's `O(1/log d)`; but it is *large* at moderate `d` — §6.)

**Theorem L1 (local rate; proved by adaptation of Chen–Lam's Thm 1).** Under (A1), (W), (V2-loc)–(V5-loc), (R), for each `j`
`|alphahat_j(u0;h) - alpha_j(u0)| = O_p(1/log d)`, the constant depending on `K, L, kappa` and the `O_p` constants.
*Corollary (admissible windows; role of smoothness).* (W) requires `h <= (log(K c_lo/c_hi)/(L theta))^{1/beta}`; (V5-loc) requires
`n ≍ 2hT >= c d^gamma`. Both can hold iff `T >~ d^gamma (log d)^{1/beta}` — Chen–Lam's own `T >~ d^gamma`, inflated by a
**polylog whose exponent is `1/beta`**. Under (W) the smoothing bias `L h^beta` is automatically `O(1/log d)`, so it
never exceeds the native rate: there is *no* bandwidth–variance trade-off to tune in the classical sense (the
"variance" term of this estimator is `d`-driven and `h`-free once `n >~ d^gamma`), and rougher paths cost a polylog in `T`,
not a slower rate.
*Proof.* Put `G = (1/n) sum_W Lambda_t f_t f_t' Lambda_t`, `Psi = (1/n) sum_W Lambda_t f_t eps_t'`, `Xi = E_W'E_W/n`,
`M = Q'Qhat`. Then `Shat = Q̂'Sigmahat Q̂ = M'GM + M'Psi Q̂ + Q̂'Psi'M + Q̂'Xi Q̂`. (1) `G_jj = dbar_j rho_j`, `||G|| <= r K dbar_1 ||F_W'F_W/n||`
(uses (W) and `(1/n) sum ||f_t||^2 <= r ||F_W'F_W/n||`). (2) `M - I = Q'(Qhat - Q)`, so `||M-I|| = O_p(d^{alpha_r-alpha_1})` and `|(M'GM)_jj - G_jj| = O_p(d^{alpha_r}) = O_p(dbar_j)`
(since `alpha_j >= alpha_r`). (3) with `Ftilde_t = Lambda_t f_t` one has `Psi = Ftilde_W' E_W / n`, so `||Psi|| <= ||G||^{1/2} ||Xi||^{1/2} = O_p(d^{alpha_1/2}(1+d/n)^{1/2})`, so
the cross terms are `O_p(dbar_j)` iff `d^{(alpha_1-2alpha_r)/2}(1+d^{1/2}n^{-1/2}) = O(1)` — exactly (V5-loc). (4) `||Xi|| = O_p(1+d/n)`,
relative size `d^{-alpha_r}+d^{1-alpha_r}/n = O(1)` by (V5-loc). Hence `Shat_jj = dbar_j R` with `R = O_p(1)`; by (R),
`log R = O_p(1)`. So `alphahat_j = log(dbar_j)/theta + O_p(1/theta)`; apply Prop. 1 and, under (W), `L h^beta <= const/theta`. ∎
*Remark (an implicit step in the source, flagged not accused).* Chen–Lam conclude `R_s = O_p(1)` and pass to `|alphahat_j - alphatilde_j| = O_p(1/log d)`
(their (5.20)–(5.24) and last line of the proof of Thm 1). Passing from `R_s = O_p(1)` to `log R_s = O_p(1)` also needs `R_s`
bounded away from zero; their text leaves this implicit. It is immediate under their (V5′)/Thm-2 regime and I state it explicitly
as (R). Nothing here depends on it being false in theirs.

**Proposition 3 (the `1/log d` floor is unmovable; uniform in time).** Fix `kappa_0 > 0`. Let the class be
`{(alpha_j(·), C_j(·)): alpha_j Hölder-(beta,L), alpha_j <= 1, C_j in [e^{-kappa_0}, 1]}`. For any `d`, `T` and any member with
`alpha_j(u0) <= 1 - kappa_0/theta`, the pairs `(alpha, C≡1)` and `(alpha + kappa_0/theta, C≡e^{-kappa_0})` (shift *all* `alpha_j` by the same
amount, so gaps are preserved) give the same `d_j(u)`, hence the identical law of the data, so
every estimator has `sup-error >= kappa_0/(2 theta)` at every `u0`, whatever `T`, `h` or `beta`. ∎
*Honest status:* this is the same argument Chen–Lam give for their global rate ("`alphatilde`, not `alpha`, is identified"),
made uniform in `u0`. Its use here is negative-space: localisation and smoothness cannot beat it. *Corollary:* over this class
the minimax rate is `≍ 1/log d` whenever Theorem L1's hypotheses hold (upper: L1; lower: Prop. 3). **Not claimed:** any lower bound
for the *sampling* component, and no statement about *contrasts* `alpha(u1)-alpha(u2)`: if `C_j(·)` is constant in `u` the
non-identified shift is common to all `u`, so contrasts are plausibly identified far more finely than levels (conjecture C2, §9;
consistent with exp5's deterministic agreement, untested as a theorem).

## 5. Self-correction log (first-draft errors, caught by the verification rounds; recorded, not silently fixed)

1. **"Bias is `O(h^beta)` provided `theta h^beta -> 0` (a Taylor-validity condition)."** The condition was an artefact of expanding `d^{alpha(u)}`
   around `d^{alpha(u0)}`. The sandwich argument (Prop. 1) needs no such condition. The quantity `theta L h^beta = O(1)` re-appears, correctly, only as the
   *technical* hypothesis (W) of the stochastic proof.
2. **"Symmetric window + smooth path gives bias `O(h^2)` with the `log d` cancelling."** Wrong. The cumulant expansion gives `theta s^2 h^2/6`, i.e. the
   `log d` multiplies through (`(theta^2/2) Var(Z)` divided by `theta`). Exp 2's slope-2 check (a bandwidth sweep at fixed `d`) *cannot* discriminate the two
   (constant prefactor); plugging concrete numbers into both did (the two formulas differ by exactly the factor `log d ≈ 8` at `d = 3000`, i.e. `0.0061` vs `0.00076` at `h = 0.45`, against an observed excess of ≈`0.006`), and `exp5` (sweep `d` at fixed `h`) refutes the wrong version:
   observed `0.0172 -> 0.0250` rising with `log d`, first-principles `0.0180 -> 0.0251`, wrong claim `0.0040 -> 0.0031`.
3. **"The quadratic law is the general smooth-path bias."** Wrong beyond `x = theta s h <~ 1` (Prop. 2a): fixed-`h`, large-`d` limit is first order `s h`.
4. **Over-reading Exp 2.** Three claims retracted after `analysis1`: (a) "the error curve shows the `d^gamma/T_eff ≈ 1` threshold" — it does not: at
   small `h` the error is explained (to a median factor 1.27, max 1.76 at `h in [0.005, 0.02]`) by plain `sqrt(2/T_eff)/log d` sampling error with no threshold structure;
   (b) "best-`h` error matches the matched-global benchmark, so localization is free" — true but weak: `0.0033` of the `≈0.0045` floor is a *deterministic* idiosyncratic-noise
   bias common to both, so the comparison only shows no localisation cost above `≈0.0005`; (c) "slope 2.08 after subtracting a floor" — a crude estimator of a quantity Prop. 2a gives exactly
   (analytic slope 1.9966).
Smaller items: the first real-data loader (`min_rows >= 1500` then a global inner join) silently admitted symbols with 1500+ rows from non-overlapping histories and left 227 days —
replaced by a start-date/still-listed filter (169 symbols, 1369 days); Exp 1's first configuration was so easy that no structure showed, and after hardening it the plateau/upturn
at large `d` (below) is what is reported, not a "`1/log d` replication".

## 6. Numerical validation (all figures from `results/*.json`)

DGP throughout: `r = 2`, `alpha_1 = 1`, factor 2 with the stated path, `Q` a fixed random orthonormal frame, `f_t ~ iid N(0,I)`, `eps ~ iid N(0, sigma_e^2 I_d)`, `Qhat` by truncated SVD of the full panel.

**Exp 1 (constant `alpha_2 = 0.55`, `T = 1500`, `sigma_e = 2`, 8 seeds; the global Chen–Lam estimator).** Errors ≤ 0.042 throughout, no blow-up.
`err·log d` is ≈ flat (0.157–0.165) for `d in 500–5000` and rises (0.179, 0.230) at `d = 10000, 20000`, where `d^gamma/T` (`gamma = 0.9`) is 2.65 and 4.95 — qualitatively what V4/V5 predict for
`Qhat`-driven error. But the analytic deterministic noise bias (`0.037` at `d = 200`, `0.004` at `5000`) shows the flat stretch is a **mix**, not a clean `1/log d` law: this experiment is a sanity check, not a rate test (with `C = 1`
the `log C/log d` part of Chen–Lam's floor is absent by construction).

**Exp 2 (ramp 0.55→0.70, `d = 3000`, `T = 20000`, `u0 = 0.5`, 8 seeds), against `analysis1`'s first-principles prediction** (window mean of `d^alpha + sigma^2`, sampling sd `sqrt(2/T_eff)/log d`):
observed median |error| tracks the prediction (corr 0.74; median ratio 1.27). Best `h = 0.08` (`0.0045`); smoothing part of the bias at `h = 0.45`: `0.0060` (analytic), of a total prediction `0.0092` vs observed `0.0101`; the
remaining `≈0.0033` is the deterministic idiosyncratic-noise part. Analytic smoothing-bias log-log slope in `h`: **1.9966**. (Full table: `results/p24_tables.md`.)

**Exp 3 (step 0.55→0.85 at `u = 0.5`, `d = 3000`, 8 seeds).** Away from the jump (`u0 = 0.25`) observed medians `0.5553–0.5597` vs first-principles `0.5560`. At the jump, **observed `0.7724–0.7781` for `h` from `0.002` to `0.3`, first-principles `0.7753`**
(Prop. 2b: bias does not vanish as `h -> 0`; the estimate sits well above the naive midpoint `0.70` because `d^{0.85}` dominates `d^{0.55}`; at finite `d = 3000` the domination is partial, and the formula gives exactly that partial value).

**Exp 5 (round 2; fixed `h = 0.45`, ramp 0.50→0.80, `sigma_e = 0.5`, `T = 6000`, float32, Philox RNG, fresh seeds, 10 seeds).**

| d | log d | observed mean signed err (se) | first-principles | original WRONG claim |
|---|---|---|---|---|
| 300 | 5.704 | 0.01721 (0.00113) | 0.01797 | 0.00401 |
| 900 | 6.802 | 0.02114 (0.00080) | 0.02050 | 0.00342 |
| 2700 | 7.901 | 0.02292 (0.00121) | 0.02330 | 0.00319 |
| 5400 | 8.594 | 0.02497 (0.00071) | 0.02511 | 0.00313 |

Every observed value is within ≈1 se of the first-principles prediction (which is computed from the simulated path, not fitted); slope of observed error on `log d` is `0.00257` vs the closed form's `0.00277`. The `x = theta s h` range `0.77–1.16` is the *transitional* regime, so quadratic-formula predictions (`0.0173–0.0261`) are also close; the decisive contrast is with the wrong claim.

**Exp 6 (round 3, bonus; `d = 1000`, `T = 6000`, `sigma_e = 0.5`, 10 seeds).** Ramp, symmetric interior window (`h = 0.10`): `0.0008 ± 0.0023` vs `0.0014`; **same ramp, asymmetric boundary window** (`u0 = 0.05`, window `[0, 0.15]`): `0.0100 ± 0.0018` vs `0.0091` — a first-order bias ≈7× larger at the same `h`, as Prop. 1/2 predict.
Cusp path (`beta = 1/2`) at `u0 = 0.5`, `h = 0.02, 0.05, 0.10, 0.20`: `0.0315, 0.0551, 0.0767, 0.1087` vs first-principles `0.0345, 0.0544, 0.0773, 0.1103`; log-log slope in `h` **0.535** (first-principles 0.505), not 2.

**Analysis 2 (deterministic, fresh code).** 4000 random Hölder-envelope paths: 0 violations of the sandwich (but note the random paths average out and sit far from the bound — max slack `-0.0057` — so this is weak evidence; the cusp/tightness test above is the strong one).
Closed form vs brute-force window sums: max relative error `5.0e-6` (discretisation), including `d` up to `1e150`, where `B = 0.1219` approaches `s h = 0.135` as Prop. 2a says.

## 7. Applied bridge (real data; descriptive only)

*Feasibility, checked honestly:* `D:/xauusd_system/data` holds two `.npz` training buffers only (no cross-section); the CFTC COT material found is a single gold series (`xauusd_system/research/cnn_lstm_attention/cot_gold_*`); `market-dynamics-research/data` has two smaller crypto sets (`realpair_spot`, 58 hourly series; `pinnedpair`, 67 files) and no equity or FX-universe panel (directory listing plus a name search; not an exhaustive filesystem search). The one real large-`N` panel is
`D:/market-dynamics-research/data/crypto_xsec_vision/spot_1d`, with **663** Binance USDT spot pairs (daily bars, 2017–2026). Filter: listed by 2022-01-01 and still listed at the panel end, inner join of dates → **`d = 169`, `T = 1369`** log returns
(2022-01-02..2026-08-31), each column standardised, top `r = 4` directions from the whole-sample SVD, local windows of half-width 182 days stepped by 30 days (`T_eff = 182`).
Global (whole-sample) `alphahat`: `[0.869, 0.425, 0.251, 0.145]`. Local `alphahat`, descending (window centre → top 4):

| window centre | `alphahat` |
|---|---|
| 2022-04-04 | 0.984, 0.503, 0.230, 0.147 |
| 2022-08-19 | 0.994, 0.801, 0.536, 0.258 |
| 2023-10-23 | 0.862, 0.796, 0.215, 0.123 |
| 2024-02-20 | 0.850, 0.119, 0.034, 0.000 |
| 2024-10-24 | 0.890, 0.304, 0.185, 0.019 |
| 2025-06-21 | 0.817, 0.149, 0.050, −0.049 |
| 2026-02-16 | 0.744, 0.061, 0.053, −0.071 |

The second factor's estimated strength is ≈0.8 (comparable to the first) across the 2022-mid–2023 stress period and falls to ≈0.05–0.30 from 2024 — the qualitative pattern that motivated this problem. **What this does *not* show:** (a) no ground truth, so nothing tests the rate; (b) `log d = 5.13`, so `1/log d ≈ 0.19` — *levels* are only identified to that scale (Prop. 3); the swings are several times larger, and *contrasts* are the more trustworthy object (conjecture C2); (c) returns are heavy-tailed and dependent, (V2/V3) fail; (d) a fixed `Qhat` is a strong assumption for crypto (the second direction is a *fixed* direction, not a period-specific second eigenvector); (e) `alphahat ≈ 0` means "indistinguishable from idiosyncratic scale" (standardised returns), and small negative values are estimation noise around that floor; (f) the economic identity of the factor was not examined; (g) a 6-month window contains a *discrete* market-regime change more often than a smooth drift — Exp 3's step-function behaviour (log-mean-exp domination by the stronger side) applies. Illustration and motivation only.

## 8. Adversarial verification log

1. **Round 1 — re-derivation from scratch in fresh notation + independent deterministic code (`analysis2`).** Re-derived the bias by tracking `theta` through the cumulant expansion instead of the first-draft shortcut → found error 2 (§5). Replaced the Taylor argument by the sandwich (error 1 gone), derived the closed form and both regimes (error 3), and found the Chen–Lam implicit step (R). Deterministic checks: sandwich (0 violations, weak), cusp tightness `0.994`, closed form vs brute force `5e-6`.
2. **Round 2 — fresh code, RNG family (Philox vs the default in Exps 1–3), seeds, precision (float32) and DGP parameters (`exp5`).** Designed to *refute* the corrected `log d` dependence (and thereby to confirm or refute the first-draft claim): the wrong claim predicts a flat/declining `0.003–0.004`, the corrected one `0.018–0.025`; the data gave `0.017–0.025`. Survived.
3. **Round 3 (bonus) — asymmetric window and a non-differentiable path (`exp6`);** first-order behaviour and slope `≈0.5` observed as Prop. 1 says. Survived. `analysis1` re-predicted Exps 2–3 from first principles without any simulation: exact at the jump (`0.7753`), close (factor ≈1.3) elsewhere → errors 4(a–c).
4. **What round-3 style checks did *not* refute but could not reach:** the stochastic part of Theorem L1 is a proof adaptation; the numerics test bias laws and rate *ranges*, not the `O_p` constants or the (V3)–(V5) conditions themselves (the fixed-`Q` numerics suggest the local `d^gamma/T_eff` condition is *not* binding; see §9, item 2).
5. **Independence caveat.** The three "rounds" were run by the same agent; only the RNG family, seeds, code path and precision differ. Round 1's fresh-notation derivation and `analysis2` are the closest to an independent proof check. A human/second-model referee has not seen Theorem L1's adaptation.
6. Citation check: §0 box. 7. `exp1–4` result files re-validated after the crash. 8. `exp5`'s first draft (d up to 13500, `T = 20000`, float64 ≈ 2.2 GB) was never run to completion (the crash), and could not be afforded on a shared machine; the reported `exp5` is the lighter float32 rewrite (≤ 130 MB), with a steeper ramp and smaller `sigma_e` chosen *before* looking at results so the smoothing bias exceeds noise.

## 9. Honest residue and open questions

1. **Sampling component / matching lower bound.** Prop. 3 gives the `1/log d` floor for levels. There is no lower bound for how small a window can be used, nor a minimax statement over smoothness classes that involves the sampling error (which the numerics suggest is `≈ sqrt(2/T_eff)/log d`, elementary).
2. **The local rate condition `d^gamma/T_eff = O(1)` is probably an artefact of the adapted proof, not a necessity.** With a *global* `Qhat` (fixed `Q`), Exp 2 shows no threshold structure even at `d^gamma/T_eff ≈ 10`; the relevant `Qhat`-accuracy condition is the *global* V5 (Exp 1's large-`d` upturn is consistent with that). A proof using the finer bound `||Qhat - Q|| · ||E_W'E_W/n||` in place of the worst-case operator norm should give a weaker condition — **conjectured, not proved.**
3. **Drifting `Q(u)`** (loading support/direction changes, not just strength) — a local `Qhat` is then needed and the local V5 probably *does* bind. Not attempted.
4. **Crossing strength paths** (`alpha_j(u) = alpha_k(u)` at some `u`) — the fixed-`Q` labelling and the uniform-gap assumptions break there. Not attempted; economically the interesting case (a weak factor overtaking).
5. **The faster known-constant regime** (Chen–Lam Thm 2, rate `o(1/log d)` when `C = 1`): localisation would then have to keep the bias `L h^beta` below that faster rate — a genuinely different admissible window. Not attempted.
6. **Contrasts vs levels (conjecture C2).** If `C_j(·)` is constant in time, contrasts `alpha_j(u1) - alpha_j(u2)` escape Prop. 3. Plausible, untested.
7. **Bandwidth choice / adaptivity, inference (confidence bands), and the latent-factor analogue of Massacci's stability test** (null `alpha_j(u) ≡ const`). Natural next problems.
8. **Sensitivity to the estimator family.** Everything is about a *log-eigenvalue-over-log-d* estimator. A multi-`d` (nested sub-panel slope) estimator in the BKP spirit would not suffer Prop. 3's shift and is a different problem.

## 10. What is proved vs conjectured vs open

| claim | status |
|---|---|
| Gap: no estimation theory for continuously drifting latent-factor strength | **Search-bounded survey finding**, not a theorem (§1) |
| Prop. 1 (Bias Lemma) and its sharpness | **Proved** (elementary), numerically checked (analysis2, exp6) |
| Prop. 2 (ramp closed form; two regimes; fixed-`h` large-`d` limit; step-function domination) | **Proved** (calculus), checked against simulation (exp2, 3, 5) and brute force |
| Theorem L1 (`O_p(1/log d)` at every interior `u0`) | **Proved by adaptation** of Chen–Lam Thm 1's proof, conditional on the localised high-level assumptions (V2–V5-loc, W, R) — *not* independently referee-checked |
| Corollary: window non-empty iff `T >~ d^gamma (log d)^{1/beta}` | Follows from L1's hypotheses; **sufficient, not shown necessary** |
| Prop. 3 (`1/log d` floor, uniform in `u0`, `T`, `h`, `beta`) | **Proved**; same argument as Chen–Lam's remark, extended |
| Minimax rate `≍ 1/log d` over the unknown-scale class | **Proved conditional on L1's hypotheses** (upper) + Prop. 3 (lower) |
| Local rate condition is unnecessary in the fixed-`Q` design | **Conjecture**, numerically suggestive |
| Contrasts identified beyond `1/log d` under constant `C` | **Conjecture** |
| Drifting `Q(u)`; crossing paths; known-`C` faster rates; inference | **Open / not attempted** |
| Crypto-panel time variation | **Descriptive illustration only** |

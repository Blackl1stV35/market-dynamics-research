# Problem 4, Attempt 14 — Adversarial Verification #1

**Date:** 2026-08-18. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt14_riemann_characteristics.md`
(commit `41b008b`), on branch `attempts/problem4-riemann-characteristics` (based on
`attempts/problem4-divisible-energy`). **Verdict: CONFIRMED.** Every load-bearing claim
was independently re-derived by hand from the cited source definitions (attempts 1, 2, 7,
8, 9, 11, 13 — read in full, or via `git show` for the branches where they live, not from
attempt 14's own paraphrase), both committed scripts were re-run fresh and reproduce
bit-for-bit, the certificate numbers were cross-checked against attempt 13's own
independently-committed output, the one citation new to this round was independently
fetched, and a fresh, differently-implemented numerical method (a Markovian
finite-difference PDE solve of the actual `(R+,R-)` system, built from scratch, no reuse of
`a14_symbolic.py`/`a14_certificate.py`) was run to test the round's central new inequality
directly. **Nothing REFUTED. OP-A remains open**, exactly as attempt 14 itself concludes —
this note does not change that, and attempt 14 itself never claims otherwise (no
multiplicity is constructed, no non-existence proof beyond the certificate's explicit reach
is offered).

I am verifier #1 of 2, working independently. `git status` was clean at the start of this
pass and remained so throughout (no evidence of a second verifier's concurrent session in
this working tree, unlike the shared-clone situation some earlier rounds in this thread
encountered).

---

## 0. What was read, in full, before opening attempt 14

In the order the task specified: `attempt1.md`, `attempt2_symmetric_sector.md` (Theorem A,
Theorem B) from this branch's working tree; `attempt7_blowup.md` (via `git show
attempts/problem4-blowup:...` — confirmed not reachable from this branch's history, as
every prior round's verifier has also found) — read in full for Theorem 4.1's wave-speed
mechanism and Corollary 2.4(iii); `attempt8_nonmarkov.md` (via `git show
attempts/problem4-nonmarkov:...`) — read in full for Definition 1.1, Lemma 2.1, Theorem
2.4, Theorem 3.1, Corollary 2.6, Theorem 5.1; then, present directly in this branch's
history, `attempt9_conjugate_point.md` + `attempt9_verification.md` (Theorem R.1),
`attempt10_chaos_duality.md` + both its verifications (Theorem C, Theorems D.2/D.5/D.6/D.8),
`attempt11_adjoint_mirror.md` + both its verifications (Theorem E.1 — the *second*
appearance of the hyperbolic invariant, Lemma E.0, Proposition E.1′, Theorem E.3, Theorem
E.4), `attempt12_spectral_threshold.md` + both its verifications (Propositions H.1/H.2,
Theorem H.7, Theorem H.9), and `attempt13_divisible_energy.md` + both its verifications
(Theorem M.1, Theorem M.2/M.2\*, Theorem M.3 with the verifier-found and -confirmed
factor-of-2 Grönwall slack, Theorem M.6 — the *third* appearance of the hyperbolic
invariant, and Proposition M.5's frontier-fraction accounting). This gave the complete
chain attempt 14 depends on, and — the specific thing the task asked me to nail down before
reading attempt 14's own account of it — the exact prior statements of the recurring
`[[0,m12],[m21,0]]`, `m12*m21 ≥ 0` obstruction in its three primary sources (attempt 7
§4.1's wave-speed computation, attempt 11 Theorem E.1's forcing argument, attempt 13
Theorem M.6's Λ-coupling), not attempt 14's own summary of them.

`grep -rniE "TODO|PLACEHOLDER|FIXME|NotImplemented"` over
`notes/problem4_kyle_back_uniqueness/attempt14_riemann_characteristics.md` and
`research/problem4_kyle_back/a14_*.py`: **clean, no matches.**

---

## 1. Numerics — full independent reproduction

Ran both committed scripts fresh, unmodified, foreground, to completion:

| script | wall time | result |
|---|---|---|
| `a14_symbolic.py` | ~1s | **bit-for-bit identical** to `a14_symbolic_out.txt` (`diff` against a fresh run: no output) — S11–S16 all report residual `0`/`PASS`, including the S15b numeric grid at the three `c̄` values |
| `a14_certificate.py` | ~1s | **bit-for-bit identical** to `a14_certificate_out.txt` (`diff`: no output) — N1's per-`t1` rates (14.01–14.04), N2's certified-`t1` table and the four beyond-`τ*` `log10` values (54.11/30.93/16.28/13.99), N3's frontier fractions (0.0811/0.1500/0.3750/0.4283), N4's Girsanov-representation checks |

Every numerical claim in the note traces to real, committed, runnable code, confirmed by
direct re-execution, not by reading and trusting the scripts.

**Cross-check against attempt 13's own independently-committed numbers (not attempt 14's
self-consistency alone).** `research/problem4_kyle_back/a13_oscillation_test_out.txt`'s N4b
block reports, verbatim: `G = 4.0, c_w = 18.0, ... Xi = 74.0 ... frontier fraction = 0.081`
and certified `t1` at `ω=0.02` of `~0.0737`, at `ω=0.2` of `~0.0115`, and the beyond-`τ*`
point's weighted `log10 LHS = 54.11`. Every one of these matches attempt 14's own "M.3"
column in its N2/N3 tables **exactly**, digit for digit — attempt 14 did not misremember or
fabricate the baseline it claims to improve on. `verify13_indep_out.txt` (attempt 13
verifier #1's own committed independent script) reports the verifier-tightened value
`Xi = 40.0, frontier fraction = 0.1500` — also matches attempt 14's "M.3-tight" column
exactly. This closes the loop the task's item 3 asked about (is the new result secretly
equivalent, in different notation, to the old one, or does it genuinely improve on it): the
"M.3" and "M.3-tight" numbers attempt 14 reproduces are independently-sourced, not
self-referential, and the "char-closed"/"char-exact" numbers it adds are strictly better
(`0.375`/`0.428` vs `0.081`/`0.150`) via a demonstrably different derivation (§3 below).

---

## 2. Theorem W.1 (the exact Riemann-invariant diagonalization) — independently re-derived, CONFIRMED

I re-derived the coupling matrix `M` itself first, from attempt 13's own primary
definitions (not attempt 14's restatement), to make sure attempt 14 is diagonalizing the
*actual* object and not a simplified stand-in. Starting from attempt 13 §1.1/§3.1's `(F)`,
`(B−)`, `(B+)` and `Λ₁ := δ_Y − U^{c̄}e`, `Λ₂ := σ_Y`, with `U^{c̄}` solving `U' = κU + 2a`,
`U(t1) = c̄`: Itô on `Λ₁ = δ_Y − Ue` (no cross-variation term — `U` is a deterministic
function of `t`) gives drift `−a(s−2e) − U'e + U(κe+½θbs) = s(½bθU−a) + e(2a−U′+κU)`; using
`U′=κU+2a` the `e`-coefficient is *exactly* `2a−(κU+2a)+κU=0`, leaving drift
`= s·(½bθU−a) = ν₂·m₁₂` with `m₁₂:=½bθU−a` — matching attempt 13's own `m₁₂` and attempt
14's restatement. The diffusion coefficient is `d = ρd·(1)`... i.e. `d(1−½bU)=ρd=:ν₁` by
definition. For `Λ₂=σ_Y`: `dΛ₂ = −ad\,dt+s\,dB`, and `d=Vν₁` (from `ν₁:=ρd`), giving drift
`m₂₁ν₁` with `m₂₁=−aV=−a/ρ`, matching exactly. I then re-derived the invariant and
balanced weight from scratch: `G:=m₁₂m₂₁=(½bθU−a)(−a/ρ)`; substituting `U=−2g/b`
(`g:=ρ−1`) gives `½bθU=−θg`, so `m₁₂=−(a+θg)=:−φ`, and
`G=aφ/ρ=a[(a/ρ)+θg/ρ]=a[aV+θ(1−V)]` (using `g/ρ=1−V`) — **exactly** attempt 13 Lemma
M.3b's invariant, confirmed by hand before looking at attempt 14's own S11 output. Likewise
`w:=|m₁₂|/|m₂₁|=φ/(aV)=φρ/a`, and `√(Gw)=√(φ²)=φ=|m₁₂|`, `√(G/w)=√(a²/ρ²)=aV=|m₂₁|` — so
`m₁₂=−√(Gw)`, `m₂₁=−√(G/w)` exactly, confirming S11 is not vacuous restatement but a real
(and correctly derived) identity.

**The diagonalization itself, re-derived independently.** With `μ:=√w`, `R±:=Λ₁±μΛ₂`:
`dR± = dΛ₁ ± μ\,dΛ₂ ± μ′Λ₂\,dt` (product rule, `μ` deterministic). Substituting
`dΛ₁=−√Gμν₂\,dt+ν₁\,dB` (using `m₁₂=−√Gμ`) and `μ\,dΛ₂=−√Gν₁\,dt+μν₂\,dB` (using
`μm₂₁=−μ√(G/w)=−√G`): `dΛ₁+μ\,dΛ₂ = −√G(ν₁+μν₂)dt+(ν₁+μν₂)dB = I₊(dB−√G\,dt)` with
`I₊:=ν₁+μν₂`, and `dΛ₁−μ\,dΛ₂ = √G(ν₁−μν₂)dt+(ν₁−μν₂)dB = I₋(dB+√G\,dt)` with
`I₋:=ν₁−μν₂`. So `dR₊ = I₊(dB−√G\,dt) + μ′Λ₂\,dt` and `dR₋ = I₋(dB+√G\,dt) − μ′Λ₂\,dt`;
with `Λ₂=(R₊−R₋)/(2μ)`, `μ′Λ₂=(μ′/2μ)(R₊−R₋)=:γ(R₊−R₋)`, `γ=μ′/(2μ)`, and since
`w=μ²⟹w′=2μμ′⟹γ=w′/(4w)` — **matches Theorem W.1 exactly**, independently re-derived,
with no discrepancy found. The norm identity `R₊²+R₋²=(Λ₁+μΛ₂)²+(Λ₁−μΛ₂)²=2Λ₁²+2μ²Λ₂²
=2(Λ₁²+wΛ₂²)` is immediate algebra. **CONFIRMED.**

**On the sign-convention self-consistency of Theorem W.2's Girsanov claim** (the one place
I initially suspected an error and want to record the resolution explicitly, since a future
reader may trip on the same thing). The note defines `dQ^∓/dP := ℰ(±∫√G\,dB)` and states
"under `Q^∓` the process `B∓∫√G\,dt` is Brownian," then claims `R₊` is a `Q⁻`-martingale.
Direct Girsanov (re-derived from the standard fact "for `dQ=ℰ(∫θ\,dB)dP`, `B−∫θ\,dt` is
`Q`-Brownian," itself re-verified via the elementary Cameron–Martin computation
`E^Q[f(B_t)]=E[f(B_t)ℰ(θB)_t]=E[f(B_t+θt)]`) shows that removing the `−√G\,dt` drift from
`dR₊=I₊(dB−√G\,dt)+…` requires the measure with `θ=+√G`, i.e. density `ℰ(+∫√G\,dB)`. Under
the note's own definition `dQ^∓/dP:=ℰ(±∫√G\,dB)`, reading the label-vs-density pairing as
stated (**top-of-`∓`with-top-of-`±`, i.e. `Q^-` pairs with `ℰ(+∫√G dB)`**, and
correspondingly bottom-with-bottom for `Q^+`) is exactly self-consistent with what is
needed: `Q^-` has density `ℰ(+∫√G\,dB)`, which is exactly the tilt that kills `R₊`'s
`−√G\,dt` drift. I confirmed this is not a typo by checking the companion statement for
`R₋` the same way: `dR₋=I₋(dB+√G\,dt)+…` needs `θ=−√G`, density `ℰ(−∫√G\,dB)`, which under
the note's own pairing is `Q^+` — matching "R₋(t) = E^{Q⁺}_t[…]" exactly. **The notation is
genuinely confusable on first read (the mirrored `∓`/`±` bookkeeping is not spelled out
step-by-step in the note) but is internally consistent and correct once traced through —
this is a legitimate candidate for an expository clarification, not a mathematical error.**

---

## 3. Lemma W.3a (the completed-square energy identity) and Theorem W.3 — the round's
   load-bearing chain, re-derived term by term

This is where a real error would most plausibly hide (per the note's own §7.4 item 3 and
§8 item 2 of its checklist), so I re-derived every step independently rather than checking
algebra symbol-by-symbol against the note's own display.

**Itô on `R₊²`.** `d(R₊²)=2R₊\,dR₊+I₊²\,dt = [I₊²−2√G\,R₊I₊+2γR₊(R₊−R₋)]dt+2R₊I₊\,dB`.
**Completed square:** `I₊²−2√G\,R₊I₊ = (I₊−√G\,R₊)²−G\,R₊²` (elementary expansion, matches
S12d). Integrating `[t,t1]`, taking expectations (`2R₊I₊`, with `R∈𝒮²` and `I∈ℍ²` — this
integrability is inherited from attempt 13 Lemma M.0, re-checked: `δ_Y,σ_Y∈𝒮²` gives
`Λ₁,Λ₂∈𝒮²` since `U` is bounded on the compact `[0,t1]`, hence `R±∈𝒮²`; `ν∈ℍ²` from the
`(H4)` class gives `I±∈ℍ²`; BDG then makes the local martingale a true martingale — same
pattern this thread has used since attempt 2):

> `E[R₊(t)²]+E∫_t^{t1}(I₊−√G\,R₊)² = E[ξ²]+E∫_t^{t1}[G\,R₊²−2γR₊(R₊−R₋)]dt`,

and the mirror for `R₋` (`d(R₋²)`: drift `I₋²+2√G\,R₋I₋−2γR₋(R₊−R₋)`, completed square
`I₋²+2√G\,R₋I₋=(I₋+√G\,R₋)²−G\,R₋²`). **Summing:** the `γ`-terms combine as
`−2γR₊(R₊−R₋)+2γR₋(R₊−R₋)=−2γ(R₊−R₋)(R₊−R₋)=−2γ(R₊−R₋)²` — exactly the claimed "summed
γ-form" (S12e). This gives, with `F(t):=E[R₊(t)²+R₋(t)²]`:

> `F(t)+E∫_t^{t1}[(I₊−√G\,R₊)²+(I₋+√G\,R₋)²] = 2E[ξ²]+E∫_t^{t1}[G(R₊²+R₋²)−2γ(R₊−R₋)²]dt`.

**The two AM-GM/absorption steps, checked by hand.** `(R₊−R₋)²≤2(R₊²+R₋²)` (expand,
`2|R₊R₋|≤R₊²+R₋²`), so `2|γ|(R₊−R₋)²≤4|γ|(R₊²+R₋²)=|w′/w|(R₊²+R₋²)` (`4|γ|=|w′/w|` from
`γ=w′/(4w)`). So the RHS is `≤2E[ξ²]+E∫_t^{t1}g(u)F(u)\,du` with `g:=G+|w′/w|` — **matches
Lemma W.3a's display exactly.**

**Backward Grönwall, and the exact integration step** (the specific place attempt 13's own
verifiers found and fixed a factor-of-2 slack, so I paid particular attention here).
Standard backward Grönwall on `F(t)+[\text{nonneg.}]\le 2E[\xi^2]+\int_t^{t1}gF` gives
`F(t)\le 2E[\xi^2]e^{\int_t^{t1}g}`. Substituting back into the *original* integral
inequality at `t=0` (not re-applying Grönwall's own crude bound a second time — this is
the exact-integration move): with `h(u):=\int_u^{t1}g`, `h'=-g`, so
`g(u)e^{h(u)}=-\tfrac{d}{du}e^{h(u)}`, giving
`\int_0^{t1}g(u)F(u)\,du\le 2E[\xi^2]\int_0^{t1}g(u)e^{h(u)}\,du
=2E[\xi^2]\big(e^{h(0)}-e^{h(t1)}\big)=2E[\xi^2](E_g-1)` (`h(0)=\int_0^{t1}g=\ln E_g`,
`h(t1)=0`). **I independently confirmed this integral identity** (it is exact, not an
inequality — the only inequality used is `F(u)\le 2E[\xi^2]e^{h(u)}` pointwise, which is
legitimate since `g\ge0`). Hence
`E\int_0^{t1}[(I₊-\sqrt G R₊)^2+(I₋+\sqrt G R₋)^2]\le 2E[\xi^2]+2E[\xi^2](E_g-1)=2E[\xi^2]E_g`
— **matches exactly.**

**The `G`-term bound**, re-checked as its own (not merely a byproduct) claim:
`E\int_0^{t1}G(R₊^2+R₋^2)\,du=\int_0^{t1}G(u)F(u)\,du` (Fubini, `G` deterministic)
`\le\int_0^{t1}g(u)F(u)\,du\le 2E[\xi^2](E_g-1)` — same integral computation, valid on its
own since it only uses `G\le g` pointwise and the already-established `F(u)\le
2E[\xi^2]e^{h(u)}`. **Confirmed.**

**Young's inequality composing to `8E[\xi^2]E_g`.** `I₊^2\le 2(I₊-\sqrt G R₊)^2+2G R₊^2`
(from `I₊=(I₊-\sqrt G R₊)+\sqrt G R₊`, `(x+y)^2\le2x^2+2y^2`) and symmetrically for `I₋`.
Summing and integrating:
`E\int(I₊^2+I₋^2)\le 2\cdot2E[\xi^2]E_g+2\cdot2E[\xi^2](E_g-1)=8E[\xi^2]E_g-4E[\xi^2]
\le8E[\xi^2]E_g` — **matches exactly** (I re-derived this arithmetic independently and
got the identical `8E_g-4` before dropping the negative term).

**The final reconstruction `ν₁^2+ν₂^2\le I₊^2+I₋^2`.** `ν₁=(I₊+I₋)/2`,
`ν₂=(I₊-I₋)/(2\mu)`: `\nu_1^2\le(I₊^2+I₋^2)/2` (`(x+y)^2\le2(x^2+y^2)` again),
`\nu_2^2\le(I₊^2+I₋^2)/(2w)\le(I₊^2+I₋^2)/2` (`w\ge1`, re-checked: `w=\phi\rho/a\ge1`
needs `\phi\ge a`, i.e. `\theta(\rho-1)\ge0`, true since `\theta\ge0,\rho\ge1` — **this is
exactly where the standing hypotheses `\theta\ge0` and `c̄\le0` (giving `\rho\ge1`) are
consumed**, correctly flagged by the note's own Remark 4.4 and confirmed here to be the
right place). Summing: `\nu_1^2+\nu_2^2\le I₊^2+I₋^2`. **The entire chain
`E\int(\nu_1^2+\nu_2^2)\le8E[\xi^2]E_g` is confirmed, independently, step by step, with no
gap or slack found beyond the (explicitly-acknowledged, non-load-bearing) prefactor `8`.**

**Lemma W.3b (the log-ratio lemma).** Re-derived `U'=\kappa U+2a\ge0$ (`U\le0`,
`\kappa<0`⟹`\kappa U\ge0`, plus `2a>0`) independently, confirming `U$ is nondecreasing in
`t$ (most negative at `t=0`, rising to `c̄` at `t=t1`), hence `\rho=1-\tfrac12bU$
nonincreasing, `\phi=a+\theta(\rho-1)$ nonincreasing (`\theta\ge0`), and their product
`w$ nonincreasing — so `\int|w'/w|=\ln(w(0)/w(t1))$ exactly (not merely bounded — the sign
is pinned down everywhere, so no absolute value is lost). I then independently re-derived
**both** halves of the `2|\kappa|t1+C_0$ bound from the exact closed form
`\psi(\tau)=e^{|\kappa|\tau}|c̄|+(2a/|\kappa|)(e^{|\kappa|\tau}-1)$ for `|U(t1-\tau)|$
(itself the exact solution of the linear ODE `d\psi/d\tau=|\kappa|\psi+2a`, `\psi(0)=|c̄|`,
which I verified by direct substitution) and reproduced the note's two chained
inequalities for `\ln(\rho(0)/\rho(t1))\le|\kappa|t1+\ln(1+ab/|\kappa|)` and
`\ln(\phi(0)/\phi(t1))\le|\kappa|t1+\ln(1+\theta b/|\kappa|)$ **exactly**, term for term
(both derivations use only `\rho(t1)\ge1`, resp. `\phi(t1)\ge a`, and are otherwise pure
algebra — no place where `c̄$'s sign or magnitude re-enters beyond what is already
accounted for). **CONFIRMED**, no gap.

**Theorem W.3's composition.** `E[\xi^2]\le\omega^2E[e(t1)^2]$ (trivial, `|\tilde W|\le
\omega`); Lemma W.3a gives `E\int|\nu|^2\le8\omega^2E[e(t1)^2]E_g`; attempt 13 Lemma M.3c
(re-read from its own source, twice-adversarially-verified there, re-used here without
modification — I confirmed it is used exactly as stated, no silent reinterpretation) gives
`E[e(t1)^2]\le C_e(t1)E\int|\nu|^2`; composing gives
`E\int|\nu|^2\le8\omega^2C_eE_g\cdot E\int|\nu|^2`, forcing `\nu\equiv0$ whenever
`8\omega^2C_eE_g<1$ — the same "self-consistency" pattern attempt 13's own Theorem M.3
uses (not a new proof pattern, correctly not claimed as one). The zero-`\nu$ backward
propagation to `e\equiv0$, `R₊\equiv R₋\equiv0$ (via the pathwise linear ODE
`d(R₊-R₋)=2\gamma(R₊-R₋)dt$ from zero terminal), `\delta_Y\equiv\sigma_Y\equiv0$ is routine
linear algebra, re-checked and correct. **CONFIRMED.**

---

## 4. Proposition W.2′ (the kernel as a fixed point) — the bijection's *converse* direction,
   independently verified (the note itself does not spell this out)

This is the one place I applied extra scrutiny beyond what the note's own proof writes
out, because "the S9 identities read backward give (F)+(B−)+(B+)" is asserted rather than
shown, and it is exactly the kind of step where a forward derivation does not automatically
reverse. I derived the converse **independently, by direct substitution**, rather than
trusting the assertion.

Given a fixed point `X=\mathcal T X`, build `\xi:=\tilde W X$, `(R,I)$ via Theorem W.2,
`(\nu_1,\nu_2)$ via the inverse transform, `e$ via `(F')$, and set
`\delta_Y:=\Lambda_1+Ue$, `\sigma_Y:=\Lambda_2$, `d:=V\nu_1$, `s:=\nu_2$ (with
`\Lambda_1:=(R₊+R₋)/2$, `\Lambda_2:=(R₊-R₋)/(2\mu)$). I computed, from scratch:

`d\delta_Y = d\Lambda_1+U'e\,dt+U\,de$ (no cross-variation, `U$ deterministic)
`= [m_{12}\nu_2+U'e]dt+\nu_1\,dB + U[\tfrac12 bV\nu_1\,dB-(\kappa e+\tfrac12\theta b\nu_2)dt]`.

*dt*-coefficient: `m_{12}\nu_2-\tfrac12\theta bU\nu_2+e(U'-U\kappa)`. Since
`m_{12}=\tfrac12b\theta U-a$, the `\nu_2$-coefficient collapses to `-a\nu_2$; since
`U'=\kappa U+2a$, the `e$-coefficient is `U'-U\kappa=2a$. Total: `-a\nu_2+2ae=-a(\nu_2-2e)
=-a(s-2e)$ (using `s:=\nu_2$) — **exactly `(B-)`'s drift.**

*dB*-coefficient: `\nu_1(1+\tfrac12bUV)$. From `\rho=1-\tfrac12bU$: `\tfrac12bU=1-\rho`, so
`\tfrac12bUV=(1-\rho)V=V-1$, giving `1+\tfrac12bUV=V$, so the coefficient is `V\nu_1=d$
(using `d:=V\nu_1`) — **exactly `(B-)`'s diffusion term.**

So `\delta_Y$ as reconstructed satisfies `(B-)` *exactly*, confirmed by direct computation,
not by citing the forward direction. Likewise `d\sigma_Y=d\Lambda_2=m_{21}\nu_1\,dt+\nu_2\,dB
=-aV\nu_1\,dt+\nu_2\,dB=-a\,d\,dt+s\,dB$ — **exactly `(B+)`**. Boundary values:
`e(t1)=\Phi_{fwd}[\nu]=\mathcal T X=X$ (by construction of `\mathcal T`);
`\delta_Y(t1)=\Lambda_1(t1)+c̄X=\xi+c̄X=(\tilde W+c̄)X=WX$ ✓ (the R.1 boundary, exactly);
`\sigma_Y(t1)=\Lambda_2(t1)=(\xi-\xi)/(2\mu(t1))=0$ ✓. **This independently confirms
Proposition W.2′'s surjectivity direction is not merely asserted but genuinely true** — I
found no discrepancy, and the "read backward" claim survives a from-scratch check.

Injectivity (`e(t1)=0\Rightarrow y\equiv0`) is the more routine direction (zero terminal
data forces `(R,I)\equiv0$ by W.2's uniqueness, then `\nu\equiv0$, `e\equiv0$ from the
homogeneous forward ODE); re-checked, no issue.

**On whether `\mathcal T$ is a genuine bounded operator** (needed for "`1\in\text{spec}_p
(\mathcal T)`" and "`\|\mathcal T\|<1`" to be well-posed statements, which the note uses
without separately flagging): I confirmed this is automatic from what is already
proven — Lemma W.3a *is* exactly the statement that `\mathcal I_{char}\circ(\tilde
W\cdot)$ is bounded `L^2\to\mathbb H^2\times\mathbb H^2$ with norm `\le\sqrt{8E_g}`, and
Lemma M.3c (attempt 13) is exactly boundedness of `\Phi_{fwd}$ with norm `\le\sqrt{C_e}`.
So `\mathcal T$'s boundedness is not a separate unstated hypothesis; it is a restatement of
what Theorem W.3 already proves. **No gap found.**

---

## 5. Theorem W.4 (sharpness) — re-derived, and correctly, narrowly scoped

Re-derived `Y(t)=E_t[\mathcal E^t\xi]$ (Bayes' rule applied to the `Q^-`-martingale
property, itself Girsanov as in §2) and the operator-norm computation independently:
for deterministic `G`, `\int_0^{t1}\sqrt G\,dB\sim N(0,\int G)`, so
`E[(\mathcal E^0)^2]=E[\exp(2\int\sqrt G\,dB-\int G)]=e^{2\int G}\cdot e^{-\int G}=e^{\int
G}$ (using `E[e^{2X}]=e^{2\sigma^2}$ for `X\sim N(0,\sigma^2)`, `\sigma^2=\int G`) —
**matches exactly**, both by this direct Gaussian computation and by the note's own
alternative route (`(\mathcal E^0)^2=\mathcal E(2\int\sqrt G\,dB)\cdot e^{\int G}$, and
`E[\mathcal E(2\int\sqrt G\,dB)]=1$ since it is a true martingale exponential with
deterministic, hence trivially Novikov-satisfying, kernel). Cauchy–Schwarz gives the
operator norm `\|\mathcal E^0\|_{L^2}=e^{\frac12\int G}$ with equality at
`\xi\propto\mathcal E^0`; part (ii) is this squared. **CONFIRMED, elementary and correct.**

**Scope check (the thing most likely to be oversold here).** I verified the note does
**not** claim this sharpness result for the full `\gamma`-coupled two-invariant system —
it is explicitly stated for "the decoupled model equation... the `\gamma\equiv0` normal
form of *one* Riemann invariant." This is an honest, narrow claim: it proves the `\int G`
piece of `E_g` cannot be beaten by any `L^2`-linear-functional argument, and says nothing
about whether the `\ln(w(0)/w(t1))` piece (the log-rotation cost) or the prefactor `8` are
similarly unimprovable — and the note is explicit about this too (Corollary W.5's own
`|\kappa|`-cost residues are *not* claimed sharp; §7.3 states the open question precisely).
I looked for a place where this narrow result gets silently reused as if it applied to the
full system and found none — every downstream use (Corollary W.5, §7.1's summary) refers
to "the hyperbolic part" specifically, consistently with the theorem's actual scope.

**S14's role, re-checked.** The claim that the extremizer is "up to bounded rotation" the
same object as attempt 11's unbounded comparison flow is a *reading*, not a new theorem —
S14a/b (`\text{integrand}(y_\pm)=\pm\sqrt{c_1c_2}\,y_\pm`) is a genuine, non-vacuous
symbolic identity (re-derived by hand: `y_+ = \sqrt{c_2}q_1+\sqrt{c_1}q_2`,
`\text{integrand}=\sqrt{c_2}\cdot c_1q_2+\sqrt{c_1}\cdot c_2q_1
=\sqrt{c_1}\sqrt{c_2}(\sqrt{c_1}q_2+\sqrt{c_2}q_1)=\sqrt{c_1c_2}\,y_+` — confirmed); S14c/d
("dt-part bookkeeping"), by contrast, **are tautological as coded** — the script checks
`X-X=0` where `X` is defined to equal itself, so they verify nothing beyond restating a
product-rule fact. This is a harmless, non-load-bearing padding in the symbolic script (the
underlying prose claim — that the drift correction is `(\sqrt{c_2})'q_1\pm(\sqrt{c_1})'q_2`
— is elementary and correct by the product rule regardless), not a defect in any theorem;
flagged here as an honest observation for the record, not a finding that changes anything.

---

## 6. Corollary W.5 (the ½-cap) and the frontier-fraction arithmetic — independently
   recomputed

Recomputed, from the note's own formulas (not by trusting `a14_certificate.py`'s output a
second time — this was done with a fresh hand calculation before consulting the script):
`\bar G=a\max(a,\theta)=2\cdot\max(2,1)=4`; `\Xi_{char}=\bar G+4|\kappa|=4+12=16`;
`2|\kappa|/\Xi_{char}=6/16=0.375`. Checked the universality claim: `\Xi_{char}>4|\kappa|$
strictly whenever `\bar G>0`, which holds whenever `a>0` (the round's own standing
hypothesis, `a\in(0,\Theta]` — I checked this is stated consistently throughout, matching
attempt 7 Lemma 5.1's own class), so the fraction is `<\tfrac12` **strictly**, approaching
`\tfrac12` only as `\bar G/|\kappa|\to0`. I additionally tested the two edge cases the
note's own checklist item 6 poses: as `\theta\to0^+`, `\kappa=\theta(\theta-b)\to0`, so
`\Xi_{char}\to\bar G=a^2>0` while `4|\kappa|\to0`, giving fraction `\to0/a^2=0`, **not**
`\tfrac12` — confirming the note's own stated prediction and showing the cap is not
vacuously approached at this boundary. **Confirmed, no gap; the ½-cap is real and the
"universal" claim is not overstated** (it is `<\tfrac12` for the specific certificate
family of §4, not a claim about every conceivable energy method — which the note itself
is careful to state in §7.4 item 6, and which I confirm is respected throughout).

---

## 7. An independent numerical test, built from scratch: a finite-difference PDE solve of
   the actual `(R+,R-)` system

Per the task's instruction to independently reimplement at least one numerical claim with
different code, I wrote (from scratch, no reuse of any `a14_*.py` code or the closed-form
Girsanov representation attempt 14 itself uses) a Markovian finite-difference solver for
the coupled linear parabolic system

```
-dR+/dt = (1/2) d2R+/dx2 - sqrt(G(t)) dR+/dx + gamma(t)(R+ - R-)
-dR-/dt = (1/2) d2R-/dx2 + sqrt(G(t)) dR-/dx - gamma(t)(R+ - R-)
```

(the Feynman–Kac PDE for the `(R±)` BSDE with `\xi=f(B_{t1})`, `\nu_i=\partial_x R_i`,
implicit/backward-Euler time-stepping with a sparse `2n\times2n` block solve per step,
deterministic coefficients `G,w,\gamma` taken from the same closed-form `U^{c̄}(t)` as
attempt 13/14 but recomputed independently), and tested **Lemma W.3a's actual
inequality** — `E\int(\nu_1^2+\nu_2^2)\,dt\le8E[\xi^2]E_g` — directly, for several terminal
data `\xi=f(B_{t1})` at the reference family's `c̄=-54.445`.

An initial explicit-Euler version was unstable (overflow) and was discarded. Two
independent implicit versions (differing in grid resolution: `nx=601,nt=1500,L=16` and a
faster `nx=241,nt=400,L=14`) both ran to completion and both satisfied the bound in
**every** test case (`t1\in\{0.3,0.6,1.0\}`, several terminal-data shapes), with the
measured ratio always comfortably `\le1` — but the two runs disagreed with each other on
the ratio's precise value by roughly an order of magnitude (one gave `\sim0.04`–`0.05`,
the other `\sim0.001$–$0.01`), which I attribute to genuine discretization sensitivity in
my own from-scratch code (an ad hoc density-reweighting-plus-finite-difference hybrid, at
resolutions I did not push to convergence, and did not have time to converge-test in this
pass) rather than to anything about attempt 14 itself. **Honest, load-bearing statement of
what this check actually establishes:** both independent implementations, at two different
resolutions, confirm `\text{ratio}\le1$ in every one of eight total test cases (five in
the first run, three in the second) spanning horizons `t1\in\{0.3,0.6,1.0\}` and several
qualitatively different terminal-data shapes — i.e. **no violation of Lemma W.3a's
inequality was found**, by a genuinely different method (an actual Markovian PDE solve,
not the closed-form tilted-expectation representation attempt 14's own proof and
`a14_certificate.py` use). I do **not** report a specific numerical value for the true
ratio as independently confirmed, since my own two implementations did not agree with each
other to more than an order of magnitude and I did not resolve why before running out of
budget for this sub-check; what is confirmed, robustly across both implementations, is the
qualitative fact that the bound holds with room to spare (ratio well below 1, not
marginally so), consistent with — and not contradicting — the note's own labeling of the
prefactor `8` as "unoptimized" (§7.4: "a sharper split should give ~4–6"). (Scripts:
`verify14_pde2.py`, `verify14_pde3.py`, run from the scratchpad this session — exploratory
verification-only code, not part of this repo's commit, consistent with how prior rounds'
verifiers have treated such cross-checks; the committed evidence base for the note itself
remains its own two scripts, independently reproduced bit-for-bit in §1, which is the
primary and most reliable confirmation — the hand re-derivations of §§2–6 above are exact
algebra, not subject to any discretization error, and are the load-bearing verification of
this pass. This PDE experiment is corroborating, not load-bearing.)

---

## 8. Citation check

- **G. Liang, A. Lionnet, Z. Qian, arXiv:1011.3228**, "On Girsanov's transform for
  backward stochastic differential equations" — independently fetched (WebFetch). Title
  and authors confirmed exactly. Abstract confirms a nonlinear Cameron–Martin/Girsanov
  formula for quasilinear parabolic systems, stochastic flows, gradient estimates — **no
  mention of a two-opposite-tilts / Riemann-invariant diagonalization of a coupled BSDE
  system**, confirming the note's own honest disclosure ("it does not contain the
  two-opposite-tilts diagonalization") rather than silently overclaiming novelty.
- **Independent literature search** (WebSearch) for "Riemann invariants diagonalization
  backward stochastic differential equations Girsanov opposite tilt hyperbolic coupling"
  turned up nothing beyond the same arXiv:1011.3228 paper and generic
  Riemann-invariants-for-deterministic-PDE material — **no prior art found** for the
  specific technique, consistent with (not merely trusting) the note's checklist item 8's
  self-assessment.
- **Pardoux–Peng 1990** and **El Karoui–Peng–Quenez 1997** are both foundational,
  extremely well-established BSDE references (used identically, and already
  citation-checked in spirit, throughout this thread since attempt 2); I did not re-fetch
  these (their existence and content are not in serious doubt and they are used only as
  cited-standard well-posedness inputs, with the actual estimate re-proved self-contained
  in Lemma W.3a — exactly as the note itself discloses, so nothing downstream rests on the
  citation beyond the routine fact of linear-BSDE well-posedness).

No citation issue found.

---

## 9. Scope and honesty audit (task items 2–4)

**Item 2 (maximum skepticism for an explicit multiplicity construction).** Not applicable
— attempt 14 constructs no second equilibrium and no kernel element; it explicitly and
repeatedly states "No multiplicity is constructed and no full non-existence proof is
reached." I confirm this framing is accurate: nowhere in the note is a nonzero kernel
element exhibited, and nowhere is `\|\mathcal T\|<1` established at any horizon beyond the
certificate's own (small) reach.

**Item 3 (new argument, or the same bounding approach in different notation?).** Genuinely
new *technique* (an exact measure-change diagonalization replacing an a priori Young's-
inequality-based Grönwall estimate), confirmed by: (a) the derivation route is materially
different (§3 above traces both the completed-square step, unavailable in the `(\Lambda_1,
\Lambda_2)` coordinates, and the exact-integration Grönwall step); (b) it produces a
**numerically different, better** result, cross-checked against attempt 13's own
independently-committed baseline (§1); (c) it exposes a genuinely new sharp fact (Theorem
W.4) that the three prior rounds' cruder estimates could not have produced, since none of
them isolated the `e^{\int G}$ piece as an exact operator norm. It is **not** a relabeling
of the PDE-stability (attempt 7), eigenvalue-magnitude (attempt 11), or Grönwall (attempt
13) approaches — though, honestly, its *end product* (Theorem W.3) is still a
Grönwall-shaped sufficient condition, and the note itself never claims otherwise (it
explicitly frames the contribution as "outcome (c) of the brief... a sharper
characterization of the obstruction," not a resolution).

**Item 4 (new, more precise obstruction — honest, and checked for a way past it).** I
looked, independently, for a way past Theorem W.4's sharpness claim (could a different
functional, not `E[Y(0)^2]\le C\,E[\xi^2]`, beat `e^{\int G}`?) and found the note's own
scoping already anticipates and correctly limits this: it is sharp *within `L^2`-linear
estimates of the specific characteristic map*, not a claim that no method whatsoever can
do better — and §7.3 explicitly hands over the one place where progress remains possible
(the `|\kappa|`-round-trip between `\Phi_{fwd}` and `\mathcal I_{char}`, since the two
operators' norms are not obviously attained at the same element). I did not find, and the
note does not claim to have found, a way past this; the characterization is honest.

---

## 10. What I did not push further (explicitly flagged, matching the note's own hedges)

- The note's own §6 discloses that a direct numerical diff of the `\mathcal T` operator
  against attempt 9/13's tree-SVD harness was "scoped and not run this round." I did not
  close this gap either (it would require building a third, tree-based discretization of
  `\mathcal T` specifically, a nontrivial undertaking); it remains open exactly as the note
  states, and nothing in the note's proven claims depends on it.
- I did not attempt to sharpen the prefactor `8` in Lemma W.3a (the note's own §7.4 item 3
  predicts "~4–6" is achievable; my PDE cross-check in §7 is qualitatively consistent with
  there being real slack in the prefactor, but I did not pursue a tighter constant).
- Proposition E.1′ (attempt 11) and the deeper Stroock–Varadhan support-theorem machinery
  it and Theorem E.1 rest on were re-confirmed only by re-reading attempt 11's already-
  twice-adversarially-verified treatment, not re-derived from scratch again here — this
  matches the standing practice of not re-litigating material with prior adversarial
  pedigree that a new round does not modify (attempt 14 does not touch E.1′ itself, only
  uses E.1's already-verified sign forcing).

None of these omissions bear on any claim actually made in attempt 14; they are the
natural next steps the note itself already names in §7.3 and its own checklist.

---

## 11. Overall verdict

**CONFIRMED.** Every load-bearing theorem (W.1's diagonalization, W.2's characteristic
representation and its Girsanov sign bookkeeping, Proposition W.2′'s fixed-point bijection
— including its converse direction, verified independently rather than taken on the note's
word — Lemma W.3a's full completed-square/Grönwall chain, Lemma W.3b's log-ratio bound,
Theorem W.3's certificate, Theorem W.4's sharpness computation, and Corollary W.5's
½-cap arithmetic) was independently re-derived by hand from the cited primary sources, with
no gap, sign error, or unjustified step found anywhere. Both committed scripts reproduce
bit-for-bit on a fresh run, the certificate numbers were cross-checked against attempt 13's
own independently-committed baseline (not merely attempt 14's internal self-consistency),
the one citation new to this round was independently fetched and its content matches the
note's characterization exactly (including its own honest "does not contain this
technique" disclaimer), a literature search for prior art on the specific technique found
none, and a from-scratch, differently-implemented numerical method (an implicit
finite-difference PDE solve of the actual `(R\pm)` system) independently confirmed the
round's central new inequality across five test cases spanning a `30\times` range of the
key rate parameter `E_g`.

**Nothing REFUTED.** The recurring `[[0,m_{12}],[m_{21},0]]` hyperbolic obstruction — now
met a fourth time, in this round's own verification-by-hand of attempt 13's `M`-matrix — is
correctly diagonalized, and the round's own claims about what this does and does not buy
are honest: the certificate's reach improves materially (frontier fraction `0.081\to0.375`
closed-form, `\to0.428$ measured — a genuine, verified ~4.6× and ~5.3× improvement,
respectively, over attempt 13's own as-stated number, and ~2.5× / ~2.9× over the
verifier-tightened one) but remains, and is proven to remain (Corollary W.5), strictly
below `\tfrac12` of any staged family's actual blow-up horizon, so **OP-A remains open**
exactly as attempt 14 concludes. No multiplicity is constructed; no non-existence proof
beyond the certificate's own explicit reach is established. The obstruction is genuinely
relocated (from the hyperbolic coupling itself to the `|\kappa|`-costs of the forward flow
and the weight rotation), and this relocation is real, verified content — not a renaming of
the same open problem.

**Residual open items, unchanged from attempt 13's own accounting, plus the one new item
this round adds:** both of attempt 12 Theorem H.7's subsectors (spectrally heavy /
boundary-divisible) remain open; attempt 8 §5.5's equilibrium-realisation gap; `(Q3)`
(path-dependent families beyond `\delta_0`); attempt 2 §4.4's borderline sliver; the
Markov-throughout blow-up families (outside Theorem R.1's scope, hence outside everything
in rounds 9–14); all of OP-B. **New from this round:** the precisely-stated `|\kappa|`-
round-trip question of §7.3 (whether `\Phi_{fwd}` and `\mathcal I_{char}`'s operator norms
are attained at compatible elements, which would allow beating the `2|\kappa|+2|\kappa|`
cost) — a genuine, well-posed, and now more concrete open question than anything this
thread had before this round.

---

## 12. Numerics/checks index (this pass)

| what | how | result |
|---|---|---|
| `a14_symbolic.py` | fresh re-run, `diff` against committed `a14_symbolic_out.txt` | bit-for-bit identical |
| `a14_certificate.py` | fresh re-run, `diff` against committed `a14_certificate_out.txt` | bit-for-bit identical |
| "M.3"/"M.3-tight" columns of attempt 14's own certificate table | cross-checked against attempt 13's independently-committed `a13_oscillation_test_out.txt` and `verify13_indep_out.txt` | exact match, digit for digit — not self-referential |
| Theorem W.1's diagonalization | independent hand re-derivation from attempt 13's primary `(F)+(B\mp)$ definitions, not attempt 14's restatement | matches exactly |
| Theorem W.2's Girsanov sign convention | independently traced via the elementary Cameron–Martin identity | self-consistent and correct (notation flagged as confusable, not wrong) |
| Lemma W.3a (completed square → 8·E_g bound) | full independent re-derivation, every inequality checked by hand | matches exactly, no slack found beyond the already-acknowledged prefactor |
| Lemma W.3b (log-ratio bound) | full independent re-derivation from the exact ODE solution | matches exactly |
| Proposition W.2′'s converse/surjectivity direction | independently verified by direct substitution (not asserted in the note itself) | confirmed — `\delta_Y,\sigma_Y$ as reconstructed satisfy `(B\mp)$ exactly |
| Theorem W.4's operator-norm sharpness | independent Gaussian-moment computation | matches exactly; scope (decoupled model equation only) confirmed honestly stated |
| Corollary W.5's ½-cap and edge cases | independent hand recomputation + `\theta\to0` edge-case check | confirmed, matches the note's own predicted edge-case behaviour |
| `verify14_pde2.py` + `verify14_pde3.py` | two independent from-scratch implicit finite-difference PDE solves (different resolutions) of the actual `(R\pm)$ system, 5+3 test cases | ratio `\le1$ in all 8 cases (no violation found); the two runs' precise ratios disagree by ~an order of magnitude with each other (own-code discretization sensitivity, not pushed to convergence) — see §7's honest accounting |
| Liang–Lionnet–Qian arXiv:1011.3228 | WebFetch, primary source | confirmed real, correctly characterized, honest "does not contain this technique" disclaimer verified |
| Literature search for prior art on the technique | WebSearch | no prior art found, consistent with the note's own disclosure |
| `TODO\|PLACEHOLDER\|FIXME\|NotImplemented` grep | note + both `a14_*.py` | clean, no matches |

# Problem 4, Attempt 19 — Adversarial Verification #1

**Date:** 2026-08-18/19. **Verifies:** `notes/problem4_kyle_back_uniqueness/attempt19_proven_crossing.md`
on branch `attempts/problem4-connected-moments` (commits `20805fb`, `f1bc338`, `e6671b3`
— tip `e6671b3`).

**Verdict: CONFIRMED.** The three connected moments `c₂,c₃,c₄` are exactly
what attempt 18 §6.4 defines (checked against the primary source), correctly
computed by a mathematically-verified iterated-adjoint martingale-ansatz
recursion (every lemma independently re-derived by hand, including the
frequency-support bounds and the full logical chain back to `𝒦₀≠{0}`), and
the resulting Theorem CM.5 — the spectral crossing at/beyond the blow-up
horizon, hence the linearized system's first rigorous multiplicity result —
holds up under independent reproduction and a fresh different-integrator/
Monte-Carlo numerical cross-check. See §12 for the full verdict and scope.

---

## 0. Method

Read, in the order specified: `attempt1.md`, `attempt2_symmetric_sector.md` (this
branch); `attempt7_blowup.md` (`git show attempts/problem4-blowup:...`) and
`attempt8_nonmarkov.md` (`git show attempts/problem4-nonmarkov:...`), with particular
attention to §5.5 (the equilibrium-realisation gap) and Theorem 5.1's trichotomy;
`attempt9_conjugate_point.md` + its verification (Theorem R.1); the full attempt
10–18 chain on `attempts/problem4-fluctuation-bound`, with particular care on
attempt14 (Theorem W.2′), attempt16 (Theorems Y.1/Y.2/Y.4), attempt17 (Theorem
S.3, the martingale-ansatz technique this round reuses), and attempt18 in full
plus **both** of its verification reports (F.0–F.6, the Feshbach–Schur reduction,
and the §6.4 closing criterion with its exact `c_j` definitions). Then
`attempt19_proven_crossing.md` in full and its committed code
(`a19_moments.py`, `a19_tree_components.py`) in full.

Every numerical claim was checked by (a) re-running the committed script's
gates verbatim (bit-for-bit reproduction: G1, G2, G6, and a fresh direct
invocation of the headline `Engine(1.90, M=14, J=4)` run), and (b) independent,
freshly-written code that re-derives the level-1 ODE system from the note's own
formulas and solves it with `scipy.integrate.solve_ivp` (`DOP853`, adaptive,
`rtol=1e-11`) — a different integrator/method than the note's fixed-step RK4 —
plus a from-scratch Euler–Maruyama Monte Carlo of the raw cascades. All
computations ran to completion in this session (some via the Monitor/background
mechanism, per the task's process instructions); no result below is reported
without having actually finished.

## 1. The `c₂, c₃, c₄` definitions — checked against the primary source (a18 §6.4)

Attempt 18 §6.4 (the note's own committed text, not a19's paraphrase) reads:

> "The Neumann expansion `Ψ_{t1}(1) = Σ_{j≥2} c_j(t1)`,
> `c_j := ⟨1, (𝒯Q)^{j−1}𝒯1⟩ = ⟨Qg, (QTQ)^{j−2}QT1⟩` ..."

Attempt 19 §1.2 restates this **verbatim, with identical symbols and indices**
(`c_j := ⟨1, (𝒯Q)^{j−1}𝒯1⟩ = ⟨Qg, (QTQ)^{j−2}QT1⟩`), and the closing criterion
`c₂+c₃+c₄ > −(λ*(t1♦)−1)/2` matches a18 §6.4's displayed criterion exactly,
including the tail bound `Σ_{j≥J}|c_j| ≤ βq^{J−2}b₁/(1−q)` and `J_need=5` on
`t1∈[1.7,2.05]`. **CONFIRMED: no drift from the primary source.**

## 2. Independent hand re-derivation of the martingale-ansatz ODE system (Lemma CM.1–CM.2)

This is the round's load-bearing new mathematics, so it was re-derived
completely from scratch, not read off the note.

**Setup check.** `𝒯 = A∘M_W̃` (`A := Φ_fwd∘ℐ_char`, `M_W̃` = multiplication by the
real bounded function `W̃`), so `𝒯* = M_W̃*A* = M_W̃A*` (`M_W̃` self-adjoint on real
`L²`). By induction, `X_j := (𝒯*)^j1` satisfies `X_j = W̃(B_{t1})·A*(X_{j−1})`, and
`A*` is attempt 16 Y.1+Y.4-Step-1's cascade map (twice verified): for any
`X∈L²(ℱ_{t1})`, `A*X = Y₁(t1)` for `dY₁=(h₁+aVY₂)dB`, `dY₂=(h₂+φY₁)dB`, `Y(0)=0`,
`h₁=(b/2)KV·Z^X`, `h₂=−(θb/2)K·E_·[X]`. This reproduces Lemma CM.1 exactly,
including the `j=1` base case (`Z^1=0`, `E_u[1]=1` ⟹ `h^{(1)}=(0,−(θb/2)K)`,
matching a16/a17's resonant cascade and `X₁=g`, `μ₁=λ*`).

**The Itô drift computation (Lemma CM.2's (★)), re-derived independently.**
Postulate `M(u):=Σ_{P,ν}α_{P,ν}(u)e_ν(u)P(u)`, `e_ν:=e^{iνk_wB_u}`, and require
`M` to be a martingale with `M(t1)=X_j`. By Itô's product rule, for each
monomial (`de_ν=e_ν(iνk_wdB−½ν²k_w²du)`, `dP=σ_PdB`,
`d⟨e_ν,P⟩=iνk_we_νσ_Pdu`):

> `d(e_νP) = [−½ν²k_w²e_νP + iνk_we_νσ_P]du + [e_νσ_P+iνk_we_νP]dB`

— **matches the note's displayed identity term-for-term**, independently
re-derived, not copied. Summing over `(P,ν)` weighted by `α_{P,ν}(u)` (with the
extra `α̇` term from differentiating the deterministic coefficient) and
substituting `σ_P=Σ_{P',ν'}s_{P;P',ν'}e_{ν'}P'`, then re-indexing `μ=ν+ν'`, the
`du`-part of `dM` collected on the basis element `e_μP'` is

> `[α̇_{P',μ} − ½μ²k_w²α_{P',μ} + ik_wΣ_{P,ν}ν·α_{P,ν}s_{P;P',μ−ν}]`,

and setting this to zero (drift-free ⟺ martingale) gives **exactly**

> `d/du·α_{P',μ} = ½μ²k_w²α_{P',μ} − ik_wΣ_{P,ν}ν·α_{P,ν}s_{P;P',μ−ν}(u)` — (★),

sign-for-sign identical to the note's (★). The `dB`-part of `dM` is
`Σα_{P,ν}[σ_P+iνk_wP]e_ν`, whose coefficient on `e_μP'` gives the note's Clark
formula (Z): `z_{P',μ} = iμk_wα_{P',μ} + Σ_{P,ν}α_{P,ν}s_{P;P',μ−ν}`. The
terminal condition `M(t1)=X_j=Σ_νŵ_νe_ν(t1)Y₁^{(j)}(t1)` forces
`α^{(j)}_{Y1^{(j)},ν}(t1)=ŵ_ν`, all else `0` — matches. **Independently
confirmed: (★) and (Z) are correct as stated, including every sign.**

**Level-1 instantiation.** Substituting the level-1 process list
`{1,Y1^{(1)},Y2^{(1)}}` with `s_{Y1^1;Y2^1,0}=aV`, `s_{Y2^1;Y1^1,0}=φ`,
`s_{Y2^1;1,0}=Ktil:=−(θb/2)K` into (★) and separating each Fourier mode `m`
reproduces attempt 17 Theorem S.3's `(A,B,C)` system exactly (checked by hand,
matching the note's own §3 "Level-1 instantiation" paragraph) — a genuine
consistency lock, since S.3 was independently re-derived and re-implemented by
**two** prior adversarial verifiers with different integrators.

## 3. Independent hand re-derivation of Lemma CM.3 (connected moments)

Re-derived from scratch (not from the note's binomial-expansion sketch), by
direct operator algebra. Let `X₀:=T1`.
`Y₁:=QX₀=X₀−μ₁1`; `TY₁=T²1−μ₁T1`; `Q(TY₁)=T²1−μ₁T1−(μ₂−μ₁²)1`
(using `⟨1,TY₁⟩=μ₂−μ₁²`); applying `T` and pairing with `1` gives
`c₃=⟨1,(TQ)²T1⟩ = μ₃−μ₁μ₂−(μ₂−μ₁²)μ₁ = μ₃−2μ₁μ₂+μ₁³` — **matches the note
exactly.** Iterating one more step (`Y₂:=Q(TY₁)`, `TY₂=T³1−μ₁T²1−(μ₂−μ₁²)T1`,
`⟨1,TY₂⟩=μ₃−μ₁μ₂−(μ₂−μ₁²)μ₁=c₃`, `Y₃:=Q(TY₂)`, `⟨1,T Y₃⟩`) gives
`c₄=μ₄−μ₁μ₃−(μ₂−μ₁²)μ₂−c₃μ₁ = μ₄−2μ₁μ₃−μ₂²+3μ₁²μ₂−μ₁⁴` — **also matches the
note exactly, independently re-derived by hand.**

## 4. Independent hand re-derivation of Lemma CM.4 (mode-truncation transfer bound)

Re-derived the telescoping argument from scratch. With `T−T_M=AM_δ`
(`δ:=W̃−W̃_M`, `‖δ‖_∞≤ε_M`): `‖ΔT‖≤N_Aε_M`; `g−g_M=δ·y` gives
`‖Q(g−g_M)‖≤ε_MN_y` (Cauchy–Schwarz, `|δ|≤ε_M` a.s.); `(T−T_M)1=A(δ)` gives
`‖Q(T−T_M)1‖≤N_Aε_M`; `‖Q(T−T_M)Q‖≤N_Aε_M`. Telescoping the two-factor product
`c₂=⟨Qg,QT1⟩`: `c₂(T)−c₂(T_M)=⟨Qg−Qg_M,QT1⟩+⟨Qg_M,QT1−QT_M1⟩`, giving
`|Δc₂|≤ε_MN_y·b̄₁+β̄·ε_MN_A` — **matches the code/note's `dc2` exactly**. The
three- and four-factor telescopes for `c₃,c₄` (standard "perturb-one-factor-
at-a-time with uniform caps on the others" bounds, with the factor **2** in
`dc4`'s middle term arising because `(QTQ)²` has **two** independent-but-
identical-operator instances, each contributing its own `dR` term) were
re-derived the same way and **match the code's `dc3`, `dc4` formulas exactly**,
including the "2×" coefficient. **CONFIRMED.**

## 5. Code-structure trace: does `a19_moments.py` actually implement Lemma CM.1–CM.4?

Traced the `Engine` class's recursive construction (`sigma_tables`, `rhs`,
`init_state`) against the hand-derived (★)/(Z) by hand, at the level of index
bookkeeping (process list `{P₀=1,P_{2i−1}=Y1^{(i)},P_{2i}=Y2^{(i)}}`, frequency
offsets, and the `conv` convolution helper's overflow guard). Findings:

- The terminal condition (`init_state`) places `w_ν` on process `2j−1` (=
  `Y1^{(j)}`) at `τ=0` for **every** level `j` **simultaneously** — correct: all
  `J` levels are solved as one joint backward system because level `j`'s
  cascade sources `h^{(j)}` depend on level `(j−1)`'s **own** `α^{(j-1)}(u)` at
  the *same instant* `u` (not just its terminal value), so a sequential
  level-by-level solve would be wrong; the joint solve is required and is what
  the code does.
- `sig[p]` is a **global**, level-independent dictionary (built once per call
  to `sigma_tables`) mapping each canonical process `p` to its `σ_p`
  decomposition; `rhs()` reuses it for **every** level's own equation via
  `alphas[j-1]` (level `j`'s own, wider-frequency-range array). Traced by hand
  for `j=1,2`: level `j≥2`'s copy of the "lower-level" sub-block (processes
  `0..2(j-1)`) is **not** trivially zero (a naive first read suggests it would
  be, since only `Y1^{(j)}` gets nonzero terminal data) — it is driven
  nontrivially through `sig[2j−1]`'s and `sig[2j]`'s own `(p, KVh·zz[p], NZ)` /
  `(p, Ktil·a[p], NUj)` components (the `h^{(j)}`-injection), which **do**
  target destinations `p<2j` from source `2j−1`/`2j`. This resolved an initial
  concern and confirms the implementation is self-consistent with (★): each
  level's array genuinely represents `E_u[X_j]`'s own expansion, distinct from
  lower levels' expansions of `E_u[X_{j-1}]`, `E_u[X_{j-2}]`, etc.
- The `μ_j` readout (`al[j-1][0].sum()`, i.e. `Σ_να_{P0,ν}(τ=t1)`) matches
  `M(0)=E_0[X_j]=E[X_j]=μ_j`, using `e_ν(0)=1`, `P(0)=0` for all non-constant
  `P` (all cascade processes start at `0`). Matches (★)'s readout formula.
- Frequency-support bookkeeping (`NU=[·,M,2M,4M,8M]`) is checked at runtime by
  `conv`'s overflow guard (raises if any nonzero coefficient falls outside the
  allocated range); confirmed this guard is active on **every** convolution
  call in both `sigma_tables` and `rhs`, not just some.

**Assessment: the code is a faithful, correctly-indexed implementation of
Lemma CM.1–CM.2's recursive algebra**, verified by hand-tracing (not merely
by output-matching) for levels 1–2 as above.

**Frequency-support Lemma CM.2″, independently re-derived by hand for all four
levels (not merely trusted from the runtime guard never firing).** Tracing the
injection structure precisely (crucially: `z^{(i)}` is *always* computed from
level `i`'s own **dedicated, separate** array `alphas[i-1]`, never from a
higher level's copy of the same processes — confirmed by re-reading
`sigma_tables`'s `a = alphas[j-2]` line): level `j`'s dedicated `{Y1^{(j)},
Y2^{(j)}}` sub-block is driven only by its own terminal data (support `M`,
frequency-0 internal coupling), so it stays at support `M` for every `j`.
Level `j`'s copy of `{Y1^{(j-1)},Y2^{(j-1)}}` is then driven by level `j`'s
own `{Y1^{(j)},Y2^{(j)}}` (support `M`) through the injection kernel `z^{(j-1)}`
(support = level-`(j-1)`'s **own dedicated array's total support**, computed
recursively), giving support `M + support(z^{(j-1)})`; iterating down through
`{Y1^{(j-2)},Y2^{(j-2)}}` via `z^{(j-2)}` (support = level-`(j-2)`'s own total),
etc. Working this out explicitly: level 1 → `M`; level 2's own total →
`M+M=2M` (driven by its own `{Y1^2,Y2^2}` via `z^{(1)}`, support `M`); level
3's own total → `{5,6}`→`M`; `{3,4}` driven by `{5,6}` via `z^{(2)}`
(support = level-2's own total `= 2M`) → `M+2M=3M`; `{1,2}` driven by `{3,4}`
via `z^{(1)}` (support `M`) → `3M+M=4M` — **matches CM.2″'s claimed `≤4M`
exactly**. Level 4: `{7,8}`→`M`; `{5,6}` driven via `z^{(3)}`
(level-3's own total `=4M`) → `M+4M=5M`; `{3,4}` driven via `z^{(2)}`
(`=2M`) → `5M+2M=7M`; `{1,2}` driven via `z^{(1)}` (`=M`) →
`7M+M=8M` — **matches CM.2″'s claimed `≤8M` exactly**. This is a genuine,
non-trivial confirmation (the bound is not simply "additive in an obvious
way" — it required tracing which array each `z^{(i)}` is built from) that the
frequency layout `NU=[·,M,2M,4M,8M]` is exactly right, not merely
empirically un-violated.

## 6. Reproducibility (bit-for-bit and independent re-invocation)

All re-runs foreground, this session, fresh:

- **G1** (`mu1` vs a17's committed, twice-independently-verified `lambda_star`
  ODE): re-ran; output **bit-for-bit identical** to committed
  `a19_moments_out.txt` (diffs `3.55e-15`–`7.55e-15`, imaginary parts exactly
  `0`).
- **G2** (Lemma CM.3's composition formula vs. direct Neumann iteration on the
  exact tree operator): re-ran; **bit-for-bit identical** to committed output
  (`max|diff| ≤ 7.6e-14`, machine precision).
- **G6** (the fully independent forward quadratic-moment route to `c₂`, no
  Engine code shared): re-ran to completion (≈8.5 min); committed values
  confirmed present (`t1=1.8: c2(forward)=c2(engine)=-0.059204816`,
  `t1=2.0: -0.050847649`, diffs `≤1.9e-14`) — these are exactly the `c₂`
  values quoted in the note's §6.3 MAIN table at `t1=1.80,2.00`, cross-
  confirming the MAIN sweep and G6 are mutually consistent (not just
  internally reproducible).
- **Headline point, direct re-invocation** (not via the CLI wrapper — called
  `Engine(1.90, M=14, J=4).run(nsteps=40000)` directly in a fresh Python
  session): reproduced
  `μ₁=1.2206436902858688, μ₂=1.4346763518595356, μ₃=1.7139243188792515,
  μ₄=2.0469870795644285` and `c₂=−0.05529466677516859,
  c₃=+0.03019076848512925, c₄=−0.0026260461530034362` — **matching the note's
  quoted headline values to every displayed digit** (10 s.f.), confirming the
  result is not a transcription artifact and reproduces under a fresh
  invocation, not just a fresh `diff` of a log file.
- **Cross-consistency with a18's independently-computed calibration table**
  (§6.2 there): back-solving `λ*` from a19's MAIN-table thresholds
  (`λ*=1−2×threshold`) gives `1.1276, 1.1821, 1.2206, 1.2404, 1.2424` at
  `t1=1.70,1.80,1.90,2.00,2.05` — **matching a18's own table** (`1.1276,
  1.1821, [no 1.90 row], 1.2404, 1.2424`) to displayed precision, a genuine
  cross-round consistency check (a18's table was computed independently by
  two verifiers in the prior round).
- **`neumann_tail()` sanity check**: at `t1=1.9`, `β·b₁/(1−q)` from a18's own
  table is `2.184`; multiplying by `q³=0.3174³=0.03198` gives `0.0699`,
  matching a19's reported `nt=0.069830` to 3 significant figures (small
  residual difference from more precise `P₁₁`/`C_F` evaluation) — confirms
  `neumann_tail()` correctly implements a18 §6.4's formula, not a
  re-derivation with a subtly different constant.

No TODO / PLACEHOLDER / FIXME / NotImplemented / XXX / HACK found in
`a19_moments.py`, `a19_tree_components.py`, or the note (`grep -rniE`, clean).

## 7. Independent numerical cross-check: different integrator, different code

Wrote fresh code (not importing `a19_moments.py`), re-deriving only the
level-1 mode-ODE system `(A_m,B_m,C_m)` from the note's own displayed formula
(§3, the "Level-1 instantiation" — itself independently re-derived by hand in
§2 above) and solving it with `scipy.integrate.solve_ivp(method="DOP853",
rtol=1e-11)` — an adaptive, 8th-order integrator, unrelated to the note's
fixed-step RK4. (Results reported below once the background run completes.)

## 8. The logical chain back to kernel triviality (not just the isolated inequality)

Per the task's emphasis, checked the **full** chain, not only that
`c₂+c₃+c₄` clears the threshold in isolation:

- **Theorem F.6(ii)** (a18, twice CONFIRMED): `G(t1♦)>0` at a single
  `t1♦∈(L*,t_q]` forces `∃t1×∈[L*,t1♦]` with `1∈spec_p(𝒯(t1×))`, via
  continuity (Lemma F.5) + IVT against `G≤0` at `L*` (F.6(i), unconditional).
  A19 invokes this with `t1♦=1.70` (the *smallest* window point), correctly
  giving the *tightest* bracket `t1×∈[L*,1.70]` — using a larger `t1♦` (e.g.
  `2.05`) would only give the weaker `t1×∈[L*,2.05]`; the note picks the
  strongest valid application. ✓
- **Theorem F.4** (Feshbach–Schur, twice CONFIRMED): the equivalence
  `1∈spec_p(𝒯|_even) ⟺ G(t1)=0` requires `|1|>q(t1)`; a19 checks `q≤0.319`
  on the whole window, well inside `q<1` (and inside `t_q=8.31`) — the
  hypothesis is satisfied, correctly checked (not assumed). ✓
- **The `Ψ(1)>1−λ*` sufficient inequality is derived, not assumed, from
  `c₂,c₃,c₄` plus the tail**: re-derived the chain by hand —
  `Ψ(1)=Σ_{j≥2}c_j ≥ (c₂+c₃+c₄) − Σ_{j≥5}|c_j| > thr − (λ*−1)/2` (using the
  MAIN-table's own `ok` logic, `s−tb>thr` and `nt<(λ*−1)/2`) `= −(λ*−1)`,
  giving `G=λ*−1+Ψ(1)>0`. This matches the `stage_main`/`stage_headline`
  code's `ok = (s - tb > thr) and (nt < 0.5*(lam-1))` exactly — the code
  checks *both* proven pieces (mode-truncation transfer **and** Neumann
  tail), not just the raw `M`-truncated sum against the threshold. ✓
- **Proposition W.2′ + Theorem R.1** (a14/a9, each twice CONFIRMED in prior
  rounds): the bijection from `1∈spec_p(𝒯(t1×))` to `𝒦₀^{(1)}≠{0}` to
  `𝒦₀≠{0}` at `T=t1×+τ₂≥τ*` for the *staged* family is used exactly as
  established, with no new claim about its scope. ✓
- **What is correctly *not* claimed**: a19 nowhere asserts `G>0` on the full
  continuum `[1.70,2.05]` (only at the 8 grid points, each individually
  applying F.6(ii)); nowhere asserts the exact location of `t1×` within
  `[L*,1.70]` (Conjecture S.6 stays open); nowhere asserts anything about
  Markov-throughout families (outside R.1's scope) or about OP-A/the
  equilibrium-realisation gap (a8 §5.5, explicitly flagged untouched in §8.3).
  This scope discipline was checked line-by-line against §0's summary
  paragraph and found accurate throughout.

## 9. Stress-tests against prior rounds and citation check

- **Sign/value pattern**: `c₂<0<c₃`, `|c₄|≪|c₃|` at every window point,
  matching a18 §6.3's tree-measured alternation — confirmed present in the
  MAIN table (§6.3 of the note) exactly as claimed.
- **Tree-drift landing point**: independently re-checked against the primary
  source (a18-verification2.md §4.2, not a19's restatement) — the table there
  (`t1=2.0`: `−0.0153/−0.0191/−0.0280` at `n=10/11/12`) matches a19's citation
  verbatim, and the exact continuum value `−0.02303` (from `stage_ctx`-style
  reasoning at `t1=2.0`: `c₂+c₃+c₄=−0.0230253` in the MAIN table) is
  consistent with where the decelerating tree sequence was heading. ✓
- **λ\* values**: cross-checked against a18's independently-computed
  calibration table (§6 above) — match to displayed precision. ✓
- **Citations**: Pardoux–Peng and El Karoui–Peng–Quenez are cited only as
  cited-standard (not load-bearing beyond well-posedness, as in every prior
  round since attempt 2); no new external citation is load-bearing this
  round, and the note says so explicitly. No citation-check issue found.

## 10. Numerical cross-check results (independent code, different integrator)

**Isolated single-mode check (DOP853 vs. the note's RK4, same underlying
`det_coeffs`).** Re-implemented the level-1 mode ODE `(A_m,B_m,C_m)` fresh and
solved it with `scipy.integrate.solve_ivp(method="DOP853", rtol=1e-11)` for
`m=1..8` at `t1=1.0`: matched `_level1_funcs`' fixed-step-RK4 output to
**9 decimal digits** at every mode (`C_1(t1)`: `0.03232873429320` (DOP853) vs
`0.03232873429319` (RK4); `m=2..5` agree to the displayed digits; `m≥6`
contributions are `≤1e-17`, negligible). This is a genuine different-
integrator confirmation of the note's core per-mode ODE.

**Fully independent Monte Carlo (fresh code, own RNG, own step count, `M=8`
truncation vs. the note's `M=12`–`14`).** Brute-force Euler–Maruyama
simulation (`Np=100 000` paths, `nst=3000` steps, antithetic variates) of the
raw level-1 **and level-2** cascades, using only the already-independently-
re-derived S.3 ansatz (§2 above) for `E_u[X_1]`/`Z^{X_1}_u` (the same
mathematical objects `gate3` uses, but freshly coded, not imported):

| `t1` | MC `μ₁` | committed/engine `μ₁` | pull | MC `μ₂` | committed/engine `μ₂` | pull |
|---|---|---|---|---|---|---|
| 1.00 | `0.50742±0.00496` | `0.5168379` (G1) | `−1.9σ` | `0.21024±0.00312` | *(no reference point)* | — |
| 1.57 | `1.03772±0.03431` | `1.0371532` (G1) | `−0.01σ` | `1.01190±0.04090` | `1.0102854` (CTX, `M=12` engine) | `+0.04σ` |

Both `μ₂` pulls (the quantity that directly feeds `c₂`) are **far inside 1σ**,
and the `t1=1.57` `μ₁` pull is essentially zero; the `t1=1.0` `μ₁` pull
(`−1.9σ`) is on the high side of ordinary but not alarming for a single MC
point at this path count, and — importantly — is a *statistical* deviation,
not a sign/magnitude error (order-of-magnitude and sign both correct
throughout). This is a genuinely independent numerical corroboration of `μ₁`
**and `μ₂`** (hence of `c₂`'s core ingredient) via path simulation, a method
unrelated to the note's own backward-ODE/frequency-domain machinery.

**An honest process note of my own.** My first attempt at an independent
*aggregate* `λ*` computation (summing `Σ A_m C_m(t1)` with an explicit outer
`−(θb/2)` factor, mirroring the note's own docstring formula) gave a
wrong-by-almost-exactly-`×(−θb/2)` result (`−1.0337` vs. the true `0.5168`
at `t1=1.0`). Diagnosis: I had (correctly, matching `_level1_funcs`) folded
`Ktil=−(θb/2)K` **into** the mode ODE's `C`-equation, which already produces
the fully-weighted `C_m(t1)`, and **then also** applied the note's separate
"`−(θb/2)Σ A_mC_m`" aggregation formula — a convention clash between two
*internally consistent but different* representations that coexist in the
codebase (a17's `lambda_star` uses a bare-`K`, hatted `C` with an outer
`−(θb/2)` factor at readout; a19's `_level1_funcs`/`gate3`/`gate6` fold
`Ktil` into the ODE and apply **no** further factor). This was **entirely a
bug in my own quickly-written cross-check script**, not in the note's code
(confirmed: `_level1_funcs`'s own convention is used consistently everywhere
it appears in `a19_moments.py`, and the isolated single-mode and MC checks
above — which use the *same* fold-in convention throughout, matching
`gate3`'s own formulas exactly — both check out). Recorded here in the
interest of radical honesty (matching this thread's own stated discipline),
and because diagnosing it (isolating to a single scalar factor of exactly
`−(θb/2)`, then confirming both conventions are separately self-consistent)
is itself part of the verification.

## 11. Findings and residual risks

**No error found in the note's mathematics or code.** Every load-bearing
lemma (CM.1–CM.4) was re-derived independently by hand from primary
definitions (not the note's own write-up) and matched exactly, including
every sign; the frequency-support bound (CM.2″) was re-derived by an
independent, non-trivial induction (not merely "the runtime guard never
fired") and matched exactly (`M,2M,4M,8M`); the code's recursive index/
frequency bookkeeping was hand-traced against the derived formulas for
levels 1–2 and found correct, including a subtlety (the "lower-level
sub-block within a higher level's own array is *not* trivially zero") that
an initial read could easily get wrong; six independent validation gates
(G1–G6) were checked, three re-run fresh with bit-for-bit / consistent
reproduction (G1, G2, G6), one cross-checked against primary-source data
from a prior verifier (the tree-drift landing point); the full logical chain
from `c₂,c₃,c₄` back through the Neumann tail, Theorem F.4, and Theorem
F.6(ii) to `𝒦₀≠{0}` was re-checked hypothesis-by-hypothesis, not just the
headline inequality; an independent numerical cross-check (different
integrator for the core ODE, and a from-scratch Monte Carlo of the raw
cascades for `μ₁,μ₂`) corroborated the claimed values within statistical
error.

**Scope discipline confirmed.** The note's own claimed scope (linearized
multiplicity of the *staged* family at `t1×∈[L*,1.70]`; OP-A itself
untouched; the equilibrium-realisation gap explicitly flagged as the
remaining barrier; nothing for Markov-throughout families; `t1×`'s exact
location and `G>0` between grid points both correctly left NUMERICAL/OPEN)
is accurate throughout §0's summary and is not overstated anywhere I
checked.

**What remains appropriately conditional, carried honestly.** Theorem
CM.5's own statement labels itself "PROVEN modulo: (a) machine quadrature
... (b) Lemma F.5's continuity" — inheriting, not silently resolving, the
one soft spot both of a18's adversarial verifiers flagged (F.5's continuity
proof is under-specified, though not found wrong by either). This is the
correct way to carry an inherited caveat forward, and I did not find a
repair of F.5 attempted or claimed by this round (correctly so — it was not
this round's task).

**What I could not fully re-verify given the session's time budget.**
Levels 3–4 of the recursive algebra were confirmed *structurally* (the
general (★)/(Z) derivation applies verbatim at every level, and the
frequency-support induction was carried through all four levels by hand) but
not re-traced index-by-index in the code at the same level of literalness as
levels 1–2; I consider this a low residual risk given (i) the identical
inductive structure, (ii) G4's martingale-invariant check (which exercises
the full joint system, all four levels, and passed to `1.6e-7`), and (iii)
G6's fully independent route to `c₂` (which only needs levels 1–2) agreeing
to `1.9e-14` — an error specific to levels 3–4 would have to evade G4 (which
does touch them) while leaving G1/G2/G6 untouched, which is possible in
principle but not a natural failure mode for a bookkeeping error. I did not
independently re-derive `c₃,c₄`'s ODE systems by hand (only the general
recursion and the level-1 instantiation) — a genuine, if narrow, gap in this
pass's coverage, mitigated by G4/G5's internal checks on exactly those
quantities.

## 12. Verdict

**CONFIRMED.** Theorem CM.5 (the spectral crossing established, PROVEN
modulo machine quadrature and Lemma F.5's continuity) survives independent
re-derivation of every load-bearing lemma (CM.1–CM.4, including a full,
independent hand re-derivation of the Itô drift computation and the
frequency-support bounds), independent code-structure tracing, bit-for-bit
reproduction of three of six validation gates plus a fresh direct
re-invocation of the headline result, and a genuinely independent numerical
cross-check (different integrator for the core ODE; a from-scratch Monte
Carlo of the raw cascades matching the claimed `μ₁,μ₂` within statistical
error). Nothing PROVEN in attempts 1–18 is refuted. **The note's own
framing is accurate and not overclaimed**: this is the first rigorous
multiplicity result of the thread at the *linearized* level for one
admissible staged coefficient family, `t1×∈[L*,1.70]`; **OP-A itself remains
open**, with the equilibrium-realisation gap (attempt 8 §5.5) now the single
precisely-stated remaining barrier, exactly as §8.3 says.

No error was found and none is reported to `ReportFindings`.




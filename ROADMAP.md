# Roadmap — attempting to close the surveyed open problems

Authorized 2026-08-01 (overnight, unsupervised): attempt genuine progress on each of the 6
problems identified in `papers/*_survey.md`, in priority order, with the same discipline used
throughout: real attempt → independent adversarial verification → honest CONFIRMED /
PARTIAL / STILL-OPEN labeling. "Still open, here is exactly the obstruction" is a valid,
expected, reportable outcome for the harder problems below — not a failure to hide.

| # | Problem | Depth | Status |
|---|---|---|---|
| 1 | Horizon-structure theorem (momentum/reversal crossover horizons from order-flow memory γ and impact-decay β) | under-explored, most tractable | attempt 1 adversarially verified 2026-08-02: **PARTIAL** — Lemma 1, no-go theorem, fast-layer band structure/h₁\*, Routh–Hurwitz stability, Prop 5 inequality, and R1 masking counterexample all CONFIRMED by independent re-derivation + independent frequency-domain numerics; DOWNGRADED: "dimensional analysis alone" framing of the no-go (needs P1 — amplitude ratio S_ξ/t₀²c_γ does furnish a timescale), novelty of h₃\*≈√(τ_fτ_v) (recasts the known extended-Chiarella cycle frequency 1/ω_n), Prop 5 illustrative threshold number (0.27 belongs to τ_G=15, not the quoted 50/125 ⟹ 0.31), Prop 4's "S non-constant ⟹ A≢0" step asserted not proven (true, closable via C(ℓ)=2C(2ℓ)); JSON grid-edge artifact found (T3b second flip @17803 is spurious, indep. quadrature: no flip to 4·10⁴); 4-band visibility in A demonstrated in one tuned config only; localization lemma (R1) genuinely open — nothing REFUTED. Details in verification report of this date |
| 2 | Hawkes exponent gap in rough volatility (scaling limits for α∈(0,1/2], outside the proven (1/2,1) window) | crisp extension | attempting |
| 3 | Stochastic Brock-Hommes ergodicity / Kesten-type tail-index theorem | under-explored | attempt 1 written (`notes/problem3_stochastic_brock_hommes/attempt1.md`, numerics in `research/problem3_stochastic_brock_hommes/`): canonical noisy BH98 — geometric ergodicity for g<R² and transience for g>R² PROVEN (all β>0, sharp dichotomy, β=0⁺ discontinuity), NO power-law tails in ergodic regime PROVEN (Kesten mechanism structurally disabled by dollar fitness); bounded/ordinal-fitness variant + switching noise — exact reduction to IID SRE along excursions, ergodicity iff γ(β)<0, Kesten tail index κ(β) solving E[A^κ]=1 PROVEN-MODULO one Goldie-transfer lemma (L2); sims match κ(β) to Hill error at two β and two noise scales — awaiting adversarial verification |
| 4 | Kyle-Back global equilibrium uniqueness beyond small time horizons | concrete, recently cracked at the edges | attempt 1 written (`notes/problem4_kyle_back_uniqueness/attempt1.md`, numerics in `research/problem4_kyle_back/`): explicit small-time constant; technique-failure horizon located (feedback gain crosses 1 at τ\*≈3.09, grid-robust); sign-rigidity theorem for the linearized loop (all-horizon, frozen coefficients); two precise gaps (G1, G2) to a conditional global theorem — awaiting adversarial verification |
| 5 | General N-player adversarial execution equilibrium (existence fails without regularization per a 2025 result) | genuinely deep | attempt 1 written (`notes/problem5_nplayer_execution/attempt1.md`, numerics in `research/problem5_nplayer_execution/`): rigidity theorem — Campbell–Nutz's quadratic block cost is the *unique* convex block-cost regularization giving existence for all inventories (N≥3; deterministic class; N=2 terminal side reduced to explicit 1-d condition, open), + two-mode failure taxonomy (value-collapse vs KKT knife-edge) and spread-cost impossibility; verified numerically vs published closed forms; awaiting adversarial verification. OP3 proper (closed-loop, concave impact, asym. info) untouched |
| 6 | Pathwise uniqueness for Volterra square-root SDEs (rough-vol foundations) | genuinely deep | attempt 1 adversarially verified 2026-08-02 (`notes/problem6_volterra_pathwise/attempt1.md`): **PARTIAL / STILL-OPEN** as the attempt itself states — P1 not resolved. Citation audit: all 5 load-bearing papers real and accurately used (BJ arXiv 2606.07482 Thm 3 atom bound matches verbatim incl. constants; FGW 2606.07290 two-sided bounds/exact β=0 formula/regular-case Feller/positive-Lebesgue-occupation all confirmed; PS 2212.08029, AJLP 1708.08796 Lem 3.1 & Thm 6.1, MMP 2014 3/4−ε all check out); two minor citation errors — BJ's title mis-paraphrased (actual: "Moments in Rough Bergomi and Boundary Attainment in Rough Heston", all versions), and the claim that BJ's *introduction* asserts uniqueness-before-zero in passing is FALSE (BJ only poses pathwise uniqueness as open in its conclusion — this *strengthens* Thm A's novelty). Theorem A CONFIRMED (proof independently checked; local-property/début/singular-Grönwall steps all sound). Theorem B + Cor B′ CONFIRMED (IBP representation re-derived, analyticity + resurrection argument valid; fat-Cantor zero-set structure stands). §3 PS-anatomy CONFIRMED against LaTeX source (Lemma lem:Lem14 states literally α/(2ξ−1)<ζ<((1/2−α)/(1−ξ))∧1 with the same ξ(1−α)>1/2 algebra; T_{ζ,K}, I_4/lem:13, m^(n)=a_{n−1}^{−1/η}, η=ζ/α, a_n=e^{−n(n+1)/2} all literal matches; the ξ=1/2 ⟹ infinite-demand observation is correct). DOWNGRADED: §5.1 Cherny–Kurtz dichotomy — the marginal-to-joint uniqueness upgrade needed for the Cherny direction is unproven for SVEs and is obstructed by exactly the positive-measure zero set (√V=0 there ⟹ W not recoverable from V), so "P1 ⟺ W-measurability" and the 55/45 split are conjectural-modulo-transfer, not established (attempt did flag this; "low-risk" was an overstatement). Nothing REFUTED. |

Problem 1 has a real external check available: the xauusd_system trading-project research
(separate repo, `d:\xauusd_system\research\`) independently measured empirical
signal-decay crossover horizons — XAUUSD ~40 bars, USDJPY ~10 bars, GBPJPY not
significant at any tested horizon. A correct horizon-structure theorem should be
consistent with these numbers when fed that market's own order-flow/impact parameters.
This is a validation target, not the research goal itself — the two repos stay logically
separate.

## Process per problem

1. Attempt (Fable-5 agent): real construction/proof attempt, full literature grounding,
   explicit statement of what's proven vs assumed vs still missing.
2. Adversarial verification (separate Fable-5 agent, doesn't see the attempt's own framing
   uncritically): try to break every step, check against known counterexamples/impossibility
   results, check the result isn't just a relabeled known theorem.
3. Iterate if the verification finds a fixable gap; finalize (CONFIRMED / PARTIAL /
   STILL-OPEN-with-documented-obstruction) if not.
4. Commit to `notes/` (working) or `papers/` (finalized), update this file's status column.

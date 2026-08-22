# Problem 19, attempt 7 — independent adversarial verification #1

**Verdict: CONFIRMED**, with two small in-note fixes applied directly (both citation/computation
slips; neither touches any theorem's hypotheses, proof logic, or conclusion). Branch confirmed
genuinely new (`attempts/problem19-statically-dominated-growth`, 5 commits ahead of
`attempts/problem19-uniqueness-gauge-rigidity` at the time I started, since grown to include
verifier #2's concurrent commit `1cb3100` — we appear to share the same local checkout/working
tree, so I periodically re-fetched to stay synchronized rather than clobber their work).

## Method

Read attempt 7 in full, plus the exact cited theorems from attempts 1–6 (attempt 1's Cor. 5.2;
attempt 2's Lemma 5.1/Cor. 5.2/Thm 6.1/Prop. 6.3/Prop. 7.2/Rmk 5.5; attempt 3's Lemma 7.3/
Rmk 7.3′/Cor. 7.4; attempt 4's Prop. 5.3/5.6, Cor. 6.2, Thm 7.7; attempt 5's Def. 7.1; attempt 6's
chain-cost machinery/Prop. 8.1), checking every citation against the primary line numbers rather
than trusting the restatement. Independently fetched BDN (arXiv:2212.14174) and CKPS
(arXiv:1904.04644): the WebFetch tool could not render the raw PDFs (compressed streams), so I
converted both locally with `pdftotext -layout` and grepped/read the actual source text directly
— a stronger check than the note's own restatement. Hand-rederived every non-trivial inequality in
§§2–8 (Lemma 2.4, Lemma 4.4, Theorem 5.1's proof, Theorem 6.1's four-step proof, Theorem 7.1's
rate, Propositions 3.4/3.6/8.2). Reran the committed code fresh in an isolated scratch directory,
and additionally wrote two from-scratch, independently-coded LPs (different variable layout, no
shared code) reproducing (a) the sharp Doob bound `sup P(‖X‖≥R)=min(1/R,1)` and (b) the escaping-
mass tail `sup_P E[X_u 1_{‖X‖≥R}]=1` for every `R` at an unconstrained time — both exact matches.

## Findings

**Citations against attempts 1–6**: all checked out. `d/R` barrier (attempt 3, Lemma 7.3 +
Remark 7.3′ knife-edge patch), the four boundedness uses in attempt 2 (Cor. 5.2, Thm 6.1,
Prop. 6.3, Prop. 7.2 with `c₁:=‖ζ₀‖_∞`), attempt 4's Prop. 5.3 (`𝒜ˢ_K=K*`-valued) and Prop. 5.6
(killing device NOT cone-generic — correctly why attempt 7 uses only the barrier), attempt 5's
Def. 7.1 ("in particular its range is unchanged") — all verbatim-accurate.

**CKPS**: `B_p(Ω)`, Assumption 2.2 (`|X_T|^q≤c_q+ξ_q`), the Doob-`L^q` consequence
`c*_q:=sup_Q E_Q[X_*^q]<∞`, and the one-scale truncation rate `c^{1-q/p}` — all confirmed verbatim
against the actual paper text.

**BDN — one genuine citation error found and fixed.** Attempt 7's §1.3/§8/References cited "their
(5.x)" / "Theorem 5.x" for the verification-theorem hypothesis
`µ(λ̄)=∫∫λ̄₀(t,x)µ_t(dx)γ(dt)<∞`. I converted the actual PDF and confirmed BDN's paper has **no
Section 5 at all** (its structure is §1 Intro, §2 SOT problem, §3 Main results, §4 Examples,
Appendices A–B). The correct citation is **Theorem 3.15, equation (3.12)** — I located and read it
in full; the mathematical content attempt 7 describes (an a posteriori finiteness hypothesis on
the explicitly-constructed dual optimizer, used as a verification-theorem input) is accurate, only
the label was wrong. Fixed both occurrences directly with an explanatory note. All of BDN's other
quotes (the one-period hypothesis `|c(x,y)|≤a₀(x)+a₁(y)`, `C(x)`'s Föllmer-limit definition,
Assumption 2.2, `Λ(µ)`, `𝓗`) matched the source verbatim, confirmed against `pdftotext` output.

**Proposition 8.2, minor computational slip fixed.** The claimed asymptotic
`C(ω^n)=(n−1)·[c(1−ε,1+ε)+c(1+ε,1−ε)]+O(1)` double-counts: the `n−1` alternating jumps split into
two interleaved half-sequences of opposite direction, so the correct leading coefficient is
`⌊(n−1)/2⌋`, not `n−1`. This is a remark illustrating the theorem, not part of its proof — the
theorem's actual claim (`[ω^n]_1→∞` while every `λ∈Λ` is uniformly bounded on the family's common
compact value range) never uses this line and is unaffected. Fixed with an explanatory note.

**Independent hand-rederivation, all confirmed correct**: Prop. 3.4(i) (double-or-nothing ladder,
`E[‖X‖]=Σ½=∞`), Prop. 3.4(ii) (single-jump family, `E[(∫X dt)^q]≥K^{q-1}/2^q→∞`), Remark 3.5 (the
Doob-`L^q` gap: conditional Jensen plus the wrong-direction supermartingale inequality gives no
ordering of `X_t^q` vs. `X_s^q`), Prop. 3.6(a)/(b) (buy-and-hold exact replication; escaping-mass
tail `=1` for every `R`), Lemma 2.4(ii)/4.4/4.5/4.6, Theorem 5.1 and Theorem 6.1's four-step proof
(the two-scale split genuinely never re-enters the wrapped bounded-cost core), Theorem 7.1's rate
derivation (Markov-type bound, calculus-of-variations optimum). All algebra checks out.

**Numerics**: fresh rerun of `p19_growth_lp.py` in an isolated directory reproduced every printed
number in W1–W5 exactly (including the honestly-reported loosest case, (p,q)=(2,8): measured 0.730
vs. predicted 0.750). My own independent from-scratch LPs (Doob bound, escaping mass) cross-
validate the engine on a different code path. No TODO/PLACEHOLDER/FIXME/NotImplemented found.

**Scope discipline**: confirmed — zero mentions of P19.5-a/P19.6-a-c/K-shaving in the note body;
§0's out-of-scope list is honored; no real market data or engine-scaling work was done.

## Commit / push

Applied two fixes directly (BDN citation ×2, Prop. 8.2 coefficient ×1) plus this report. Committed
and pushed to `origin/attempts/problem19-statically-dominated-growth`.

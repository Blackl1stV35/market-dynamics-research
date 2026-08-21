# Attempt 28 adversarial verification #2

**Verifier:** independent pass #2 of 2 (no verification #1 was present on the branch
at the time this pass began; ran fully independently). **Branch:**
`attempts/problem4-mass-descent` (confirmed new: 4 commits ahead of
`attempts/problem4-ratio-coupling`'s tip `edd24ac`, tip `f575cc9`).

## Verdict: **CONFIRMED**

Attempt 28 does **not** claim to close (SGN₂)/(CAP)/Gap G2/OP-A — it explicitly and
repeatedly disclaims this (§0, §6.4, §7, §10.1), so the task's "capstone" severity
tier does not apply; the actual claim is (a) four new PROVEN profile lemmas
(M.1–M.4) extracted from the mass identity, and (b) a decisive PROVEN negative
result (Theorem M.5): explicit machine-verified witnesses showing the static
mass/envelope/descent machinery *cannot* sign SP in the outer region, closing the
"strong hope" flagged by attempts 26 §7.2 and 27 §9.4. Both halves check out under
independent re-derivation and independent re-computation.

## What I independently confirmed

**Citations (re-fetched from primary sources, not paraphrase).**
- Lemma Q.2(v) (attempt 25, `attempts/problem4-cap-sign-reduction`): `∫₀¹ζᵢ dx = Ẑᵢ(τ,1)−Ẑᵢ(τ,0) = −2` — quoted verbatim correctly; a28's §1.2 "mass is trace-pinning, not extra info" reading is accurate.
- Theorem S.1 (attempt 22): `w₁ ≤ 0 ≤ w₂` unconditional under (REG°) — confirmed.
- Theorem T.6's G₁ display (attempt 26, line 429) — compared term-by-term against `a28_mass_identities.py`'s `G1` expression: **exact match**, all 7 terms.
- Theorem J.3's R4 slice identity (attempt 27) — compared against the `M4c-slice` check's `slice_ref`: **exact match**.
- Attempt 26 §7.2 and attempt 27 §9.4, read in full: a28's stated task (§0, §1.3) is an accurate, non-strawmanned restatement of both.

**Symbolic identities (`a28_mass_identities.py`, re-run clean): all 16 checks PASS**, residual 0, matching the committed `_out.txt` byte-for-byte. Independently hand-rederived Lemma M.1 (i)–(iv), Theorem M.2 (i),(v), and Theorem M.3's touch identity from the standing (η)-system and Lemma B.1's traces — all algebra checks out; no circularity in the M.2(i) two-step minimization (endpoint cases `x₀∈{0,x}` correctly recover the weaker bounds as claimed in §10.2 item 1).

**Theorem M.5 witnesses — the decisive claim.** Re-ran `a28_witness.py` clean: **103/103 PASS**, exact rational G₁/Ω₁ values match the note's §0/§6.2 digit-for-digit (e.g. κ=1/4: `G1 = -29333713/1327104000`). I then independently *re-implemented* the construction from scratch (not reusing their `rng_ok`/`_cert_pos01` certificate code) and brute-force sampled e₁, e₂, and both envelope margins on a fine grid for all four κ. First pass (numpy float64) showed large spurious negative values — traced this to catastrophic cancellation in naive float64 evaluation of the degree-13 tail polynomial (huge ~10⁴²-scale rational coefficients from the envelope-hugging construction), confirmed by exact sympy evaluation at a sample point. Redone at 60-digit mpmath precision (4001 pts × 7 pieces × 4 κ = ~112k evaluations): **all violations vanish to ≤10⁻⁴¹**, occurring only at the two points where equality is exact by construction (x=x*, x=1). This independently corroborates positivity/envelope-containment beyond just re-running their own checker, and is itself a useful finding: it validates the note's own §10.2 item 2 worry about the certificate machinery being load-bearing, and shows why an exact-arithmetic certificate (not float sampling) was the right tool.

**Numerics (`a28_mass_numerics.py`).** Ran the `quad` model in full (both resolutions) and the `ref` model's guard resolution. Reproduced the note's §8 item 4 table digit-for-digit: LB* = 0.2538/0.1712/0.1199/0.0851/0.0580 vs thr* = 0.2549/0.1632/0.1187/0.0926/0.0755 at τ=0.5…2.5 (LB≥thr at τ=1,1.5 with margins +0.0080/+0.0012, matching "+0.008, +0.001" exactly); mass = −2.0000 exact throughout. Reproduced §8 item 2's ref capture-ratio table (κ_eff‖D‖₂² = 1.124/0.778/0.474/0.335/0.255 vs Dmin = 1.382/1.091/0.805/0.661/0.573, ratio 81%→45%) and item 4's ref LB column (+0.215/+0.124/+0.028/−0.023/−0.054) to the printed precision, including the guard-resolution mass discretization artifact (−1.9999 at τ=8) the note flags. No sign of fabrication anywhere.

**Scope/honesty.** Grep for TODO/PLACEHOLDER/FIXME/NotImplemented in the new files: none. §9's consistency sweep against attempts 22–27 checked against primary texts where load-bearing (Q.2(v), S.1, T.6, J.3/J.4) — accurate. No prior PROVEN result is touched or contradicted.

## One correction (does not change the verdict)

Remark M.4⁰′ calls `a ≤ 2(1−x), b ≤ 2x` "available since round 22 and never stated." This is inaccurate as stated: attempt 22's **Corollary S.2(iv)** literally proves `Ẑ¹ ≤ A₁, Ẑ² ≥ A₂` (exactly this bound, same mechanism `w₁σ≤0≤w₂σ`) — see the primary text at line 412 of `attempt22_sgn_from_reg.md`. It was stated, just never *exploited downstream as a profile constraint* until this round — which is the load-bearing (and true) part of the claim. Pure attribution/framing nitpick; the citation to S.1 as source and the mathematical use of the bound are both correct. Recommend softening "never stated" to "never exploited" in a future pass; not fixed here since it is not load-bearing for any theorem.

## What I did not exhaustively redo

The `ref`/`asym` models' full two-resolution runs (spot-checked `ref`'s guard resolution only, which matched exactly); manual line-by-line re-verification of all 103 witness sub-checks' internal algebra (relied on independent reconstruction + high-precision brute force instead, which is a stronger check against the specific "certificate machinery" risk §10.2 flags). Given attempt 28 makes no full-closure claim, this scope is calibrated to the claim actually made, per the task's own conditional structure.

## Commit / push status

Committed on `attempts/problem4-mass-descent` as this file. Push: see final message.

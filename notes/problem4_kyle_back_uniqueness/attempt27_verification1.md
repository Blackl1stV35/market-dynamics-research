# Problem 4, Attempt 27 — Adversarial Verification #1

**Verdict: CONFIRMED**, with one process bug found and fixed (harmless to the
mathematical content once fixed — see §1). Attempt 27 does **not** claim to close
(SGN₂), (CAP), Gap G2, or OP-A, and repeatedly says so explicitly; this verification
confirms that framing is accurate, not an understatement masking a hidden closure.
No claim in attempts 1–26 is touched or contradicted.

Branch `attempts/problem4-ratio-coupling` (tip `41329e9`) confirmed genuinely new:
built directly on attempt 26's twice-verified tip `cf64b63`, three fresh commits,
touching only new `a27_*` files plus the note.

## 1. The one real finding: R4–R6's committed output was a crash, not a pass

`a27_ratio_identities.py` calls `sympy.Poly.count_roots(0, 1/sp.sqrt(3*kappa))` —
sympy's `count_roots` requires a **rational** bound, and `1/sqrt(3·kappa)` is
irrational, so the committed `a27_ratio_identities_out.txt` was, as delivered, a
**stack-trace crash mid-R4**, never reaching R5, R6, or "ALL CHECKS PASS," despite
the note's §0/§10 claiming these checks pass. This is exactly the kind of
committed-but-not-actually-run claim the task asked me to catch. I patched the
comparison to bracket the irrational bound by two tight rationals (root count
agrees on both sides ⟹ exact count at the true bound) and re-ran: **all of
R1–R6 now execute cleanly and reproduce every numeric claim in the note exactly**
(D_sym(1/8,1/4,49/100) = 0.884387/0.634477/0.462965; g_crit = 0.4961/0.4921/0.4842).
So the underlying mathematics was correct all along — the bug was a sympy-API
misuse, not a wrong claim — but the committed artifact did not establish this
before my pass. I found the repo already mid-fix (uncommitted changes to the same
two files, apparently from a concurrent verifier) using an equivalent, cleaner fix
(`poly.real_roots()` filtered by exact symbolic comparison); I independently
reproduced the same pass/fail outcome via my own scratchpad patch first, then
verified their fix runs clean, and left it in place rather than overwrite it.

## 2. What I independently re-derived, not just re-ran

- **Lemma J.1(i), the F-factorization**: re-derived by hand from
  `C̃η₁+Cη₂ = D·s/2 + δ(Z̄−χ′D/2)` (via `C+C̃=D`, `C̃−C=2Z̄−χ′D`) — exact, matches.
  The `|2F/D| ≤ β²(5/2+|s|/2+3|u|)` bound re-derived and confirmed.
- **Lemma J.1(ii), the ratio-jet system**: machine-checked, residual 0 (ran myself).
- **Theorem J.2, the coupling estimate**: the *entire* Bernstein/Young-inequality
  proof in §3.2–3.3 re-derived term by term by hand (diffusion, transport,
  mismatch splits, all four zeroth-order pieces, the source bound) — every Young
  split checks out, and the P-linear/√(2P̂)-linear totals sum exactly to the
  claimed `A = 16c²+5+2/w` and `B = 4c²/√w+8c²+c+5/2` (§3.3's tight sum is
  16c²+2/w+2, generously padded to A — consistent, not an error). The ε-shift
  comparison argument matches the pattern of the already-twice-verified
  Proposition Q.6/Corollary Q.7; boundary values `P(0,·) ≤ w/8 < P_ε(0)` and
  `P|_{lines}=0` checked directly from Lemma B.1/Z.1's traces.
- **Corollary J.4's windows**: reran `a27_windows.py` (τ_flr = 0.2757/0.3366/0.3878;
  ratio-route ≈ 0.019/0.023/0.026 — matches note exactly) and independently
  cross-validated the ratio-route crossing times with a from-scratch `scipy.
  solve_ivp` integration (tight tolerances, `max_step=1e-4`) — agrees to 4 digits.
- **Numerics**: independently reran `a27_ratio_numerics.py ref` (2m46s) and `asym`
  (3m14s, the "thinnest-margin" model) — both reproduced the committed tables
  **bit-for-bit** at both resolutions. Cross-checked every quoted figure in §7
  (umax, x*, D*, g*, ν vs g* at τ=4/6/8 on ref, τ=2/2.5 on quad, τ=4 on asym)
  against the tables — all match. min-D column matches a25 §8 item 5 exactly, as
  claimed.
- **Theorem Z.6 citation**: confirmed accurate — Z.6 bounds Ψ=½(ζ₁²+ζ₂²) (level-2
  ζ itself), not ζ′; Lemma J.0's "level-3 wall" claim is correctly stated.
- **Scope discipline**: grepped the note's every mention of (SGN₂)/(CAP)/G2/OP-A —
  all correctly hedged as open; Corollary J.4(4)/(6) correctly scope their
  closures to the symmetric slice, not the full corner.
- **Citations**: grepped for TODO/PLACEHOLDER/FIXME/NotImplemented — none found.
  Spot-checked 2 of the 3 fresh (explicitly non-load-bearing) literature cites via
  WebFetch (arXiv:2601.12992, arXiv:2407.20719) — both genuine, topically accurate.

## 3. Not independently re-run

`quad` model's numerics (~14 min per the note) — inspected the committed table
only (internally two-resolution-consistent, `vmax` pinned at exactly 0.5000 as
claimed); not independently re-executed given time budget. `a26` P1–P6 (touch
dossier) were re-used, not re-verified here (already twice-CONFIRMED).

## 4. Commit / push

Committed the (already-in-progress) script fix together with this report.
Commit hash and push status reported in the calling turn's summary.

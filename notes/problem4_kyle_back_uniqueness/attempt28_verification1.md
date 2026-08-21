# Problem 4, Attempt 28 — Adversarial Verification #1

**Verifier:** independent adversarial verifier #1 of 2. **Branch verified:**
`attempts/problem4-mass-descent` (HEAD `f575cc9`, 4 commits ahead of
`attempts/problem4-ratio-coupling` at `edd24ac`; `git diff --stat` against the
parent shows a clean 9-file, 1924-line *addition* only — no prior note or script
was touched). **Scope note:** attempt 28 does **not** claim to close (SGN₂),
(CAP), Gap G2, or OP‑A, and does not claim Conjecture (RATIO). It claims (a)
genuinely new τ‑free profile bounds (Lemmas/Theorems M.1–M.4) and (b) a
**negative/impossibility** result (Theorem M.5): explicit static witnesses
proving the mass‑conservation channel *cannot* close the outer region by itself.
Since no capstone/full‑closure claim is made, this review applies thorough
verification of every new claim and its citations rather than a full re-proof
of the 27‑round composed chain (which the note does not invoke as a conclusion).

## Verdict: **CONFIRMED**

Every new result (Lemma M.1, Theorem M.2, Theorem M.3, Lemma M.4⁰, Theorem M.4,
Theorem M.5) checks out — by independent hand re-derivation from the cited
primary definitions **and** by independently re-running all three committed
scripts, which reproduce the committed output files byte-for-byte. One minor,
non-load-bearing provenance inaccuracy is noted below (not a math error).

### What was independently re-derived by hand (not just re-run)

- **Mass identity (§1.2):** confirmed against attempt 25's actual Lemma Q.2(v)
  primary text (`∫₀¹ ζ_i dx = Ẑ_i(τ,1) − Ẑ_i(τ,0) = −2`) — exact match, no
  paraphrase drift.
- **Lemma M.1** (mass–excess decomposition): re-derived (i)–(iv) from FTC +
  Lemma B.1's traces + the definition `ζ₁ = ∂ₓa`, `−ζ₂ = ∂ₓb` (itself checked
  against `η_i = ∂_yẐ_i = χζ_i` and `y = logit(x)` ⟹ `∂_y = χ∂ₓ`). All four
  clauses reproduce exactly.
- **Theorem M.2** (descent bounds): re-derived the two-step chain (choose
  `x₀∈[0,x]`, bound `a(x₀)` via M.1(i), minimize over `x₀`) by hand; checked
  the endpoint cases `x₀∈{0,x}` are the two weaker corollaries the note
  describes, confirming no circularity. The floor (v) is immediate from
  M.1(iii) alone. `κ=½,τ=0` saturation verified both by hand and by the
  machine check (M2a/M2b, residual 0).
- **Theorem M.3** (touch gradient = other component's excess): one-line
  identity from M.1(iv) evaluated at `e₁(x*)=0`; signs at `i₀=1` vs `i₀=2`
  checked against T.2(2)'s δ-sign convention.
- **Lemma M.4⁰** (the (SGN)-envelope): confirmed against attempt 22's actual
  Corollary S.2 (`Ẑ¹ ≤ A₁, Ẑ² ≥ A₂` with `A₁=2(1−x), A₂=−2x` from the (P)
  system's own display) — this **is** `a ≤ 2(1−x), b ≤ 2x`, exactly as claimed.
  **Minor finding (non-load-bearing):** Remark M.4⁰′'s framing "this one-line
  bound has been available since round 22 and *was never stated*" is not
  accurate — it *was* stated verbatim as Corollary S.2 in attempt 22 (only its
  *application* to the SP/touch program is new, which is the substantive and
  correct point). Does not affect any proof; a wording fix, not a math fix.
- **Theorem M.4** (outer SP bound): re-derived the linear identity
  `SP=(1−x)(3x−1)D+χ′a` by direct substitution `b=D−a` into the SP definition
  (matches machine check M1a/M1b, residual 0), then combined with M.4⁰ and
  M.2(i)'s min. The C-refinement (iii) correctly uses M.2(iii)'s *lower* bound
  on `a` to get an *upper* bound on `C=2(1−x)D−a`.
- **G₁ formula transcription:** the script's G₁ polynomial was checked term-
  by-term against attempt 26's actual Theorem T.6 display (line 429 of the
  primary note) — exact match, including the `κ=0` collapse to `2Ω₁` (T.6's own
  claim) and the failure direction (`G₁≤0` is the necessary condition at a
  touch, not a refutation of any dynamics — correctly scoped in §6.4).
- **Dossier completeness cross-check for Theorem M.5's §6.1 list:** checked
  item-by-item against attempt 26's Theorem T.2(0)–(4)/T.6 (interiority, spatial-
  max conditions, the N.1 sign package, the caps, the failure inequality) and
  attempt 27's Theorem J.2 (pointwise `|∂_y log D|≤Γ_w`, not touch-only),
  J.3(ii) (the ν-item and its vacuity condition), Corollary J.4. Found no
  proven necessary condition omitted from the witness's constraint list T0–T11.

### Independent code execution (all from the actual committed files, not re-typed)

- `a28_mass_identities.py`: reran — **all 16 checks PASS, residual 0**,
  output **byte-identical** to `a28_mass_identities_out.txt`.
- `a28_witness.py`: reran (≈12s on this machine, not ≈7min as estimated in the
  note — a machine-speed difference, not a correctness issue) — **103/103
  PASS, 0 FAIL**, output **byte-identical** to `a28_witness_out.txt`. Hand-
  verified two of the four exact G₁/Ω₁ values independently from the raw
  rational data (κ=1/4: G₁=−29333713/1327104000≈−0.0221; κ=0:
  Ω₁=−419/72000≈−0.00582) — both match the printed values to the digit.
  Independently re-derived the Bernstein/Goursat positivity certificate
  (`r(t):=(1+t)ⁿp(t/(1+t))`, all coefficients ≥0 with one >0 ⟹ `p>0` on
  `(0,1)`) — mathematically sound; the two process-note-flagged tooling bugs
  (endpoint-division sign flip, `nsimplify` corruption) are visibly absent
  from the current code (division correctly by `(1−x)`; no `nsimplify` calls
  anywhere in the file).
- `a28_mass_numerics.py`: reran the **ref** model at guard resolution
  (Y=16,N=3201,dτ=2e‑4) and the **quad** model at guard resolution
  (Y=22,N=5201,dτ=5e‑5) directly from the committed module — output matched
  `a28_mass_ref.txt` / the quoted quad numbers **row-for-row to 3–4 significant
  figures** (e.g. ref flr=1.124/0.778/0.474/0.335/0.255 vs Dmin=1.382/1.091/
  0.805/0.661/0.573 at τ=1,2,4,6,8, exactly as printed; quad LB*=0.2541/
  0.1707/0.1203/0.0847/0.0584 vs thr*=0.2549/0.1632/0.1187/0.0926/0.0755 at
  τ=0.5…2.5, reproducing the note's headline "LB≥thr at τ=1,1.5" claim with
  matching margins +0.0075/+0.0016). `cov` (the M.4 pointwise-validity check)
  was positive at every output on both models, as required. This is a genuine,
  reproducible numerical result, not a fabricated table. (`asym` was spot-read
  from the committed file only, not independently rerun — lower priority per
  the note's own "structural-diagnostic scope" caveat, and internally
  consistent across its own two resolutions.)
- Grep for `TODO|PLACEHOLDER|FIXME|NotImplemented|XXX|HACK` across all four
  new files: **zero matches**.

### Scope discipline

Confirmed §0/§6.4/§7/§10.1 nowhere claim (SGN₂), (CAP), G2, or OP‑A resolved,
nor that M.5 refutes (SGN₂⁺_κ) dynamically (M.5 excludes only *static-profile*
touch arguments; §6.4 states this explicitly and correctly). The note's own
self-audit narrative (§10.3, first-draft witnesses killed by the very envelope
this round promotes to Lemma M.4⁰) is corroborated by the code: the final
`build()` witnesses genuinely hug the envelope (`envA-star` margins 0.010–0.030)
exactly as described.

**Nothing in attempts 1–27 is touched or refuted.** OP‑A remains open in both
directions.

## Commit / push status

Committed locally on `attempts/problem4-mass-descent` and pushed to origin.

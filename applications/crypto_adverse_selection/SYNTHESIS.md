# Synthesis — crypto adverse-selection / Kyle-Back funding-rate application

2026-08-02. Branch `applications/crypto-adverse-selection`. Full detail in `attempt1.md` and
the verification trail summarized in `ROADMAP.md`'s Applications table. This file is the
compressed executive view for that thread, in the same spirit as the top-level `SYNTHESIS.md`.

**Question tested:** does perpetual-futures funding formalize as a Kyle-Back adverse-selection
price (`P_t = E[V|F_t]`), and if not, does the better-fitting reclassification (a transitory
crowding/inventory cost) make a falsifiable, checkable prediction?

**Verdict: CONFIRMED as an honest, well-executed negative/mixed result.** The theoretical
reclassification (Part A) holds up; the pre-registered empirical test it motivated (Part B)
came back null. Nothing in either part was found to be fabricated, hand-waved, or
misrepresented under adversarial re-verification.

---

## 1. Theoretical mapping (Part A) — status: holds, citation-checked, not hand-wavy

**Claim:** funding *partially* holds as a Kyle-Back analog at the level of economic function
(both price the risk of standing on the other side of one-sided flow), but **breaks down
mechanistically** on four specific points:

1. Spot is public and continuously observed — there is no hidden terminal value for funding to
   filter, so the entire Bayesian-filtering apparatus Kyle-Back exists to solve has no problem
   to solve here.
2. Funding is a periodic transfer payment computed from an *existing* price gap
   (perp-index premium), not a transaction-price update — in Hagströmer's
   permanent(adverse-selection)/transitory(inventory) spread taxonomy it is structurally the
   **inventory** component (self-canceling by design), not the adverse-selection component.
3. The funding formula filters *price*, not *flow* — the inverse of what Kyle-Back's market
   maker does.
4. The single/few-insider structure doesn't fit thousands of anonymous accounts, and the
   rigorous multi-insider extension (Back, Cao & Willard 2000) proves equilibrium *degenerates*
   under highly correlated signals — exactly the crowded regime where funding is most extreme,
   undermining rather than rescuing the "just add more insiders" fix.

Two better-fitting frameworks already used elsewhere in this repo were identified instead:
Cardaliaguet-Lehalle's mean-field-game-of-controls (aggregating many symmetric agents into a
crowd statistic) and Brock-Hommes fitness-switching (treating extreme funding as a
herding/population-state measure, already used for funding by the sibling `crypto_regime`
application).

**Verification result:** every citation checked against this repo's own already-fact-checked
surveys and one external source, and all matched verbatim — Back-Cao-Willard degeneracy
(`papers/multiagent_statmech_survey.md` §1.1), Cardaliaguet-Lehalle exogenous-impact framing
(§1.2), and the Hagströmer taxonomy's specific section citations
(`D:\HFTExperiment\PATCH_NOTES_PHASE7_05052026.md` §2.2/3.4/6.2). The four-point breakdown
argument is logically sound and appropriately hedged as an economic argument, not oversold as a
theorem. **One minor overstatement found and not corrected in-place:** calling funding's
"formal home" the inventory component slightly oversells the fit — funding, unlike an
inventory-driven quote concession, never touches the transaction price at all. "Functionally
analogous to" would have been the more defensible phrasing. Immaterial to the conclusion.

## 2. Empirical finding (Part B) — status: honest null

**Pre-registered hypothesis (H1):** if funding is a transitory crowding/inventory cost rather
than Kyle-Back adverse selection, elevated funding should predict return **reversal**, not
continuation, beyond momentum: `fwd_ret_h = a + b·fund + c·mom7`, one-sided `H0: b >= 0`,
tested on BTC/ETH × h∈{1,3,7,14}. Success bar fixed in advance: ≥5/8 cells significant
(one-sided, circular-block-shift null) **and** ≥6/8 correctly signed.

**Result: 0/8 cells reached p<0.05; only 4/8 even had the predicted sign.** BTC alone showed a
monotonically strengthening, buffer-robust but never-significant near-miss at h=14
(p≈0.055, buffer-robustness range ≈0.055–0.075). ETH showed the opposite sign at every horizon.
The pre-registered bar was not met and the result is reported as a clean null, not reframed.

A secondary, non-pre-registered exploratory read (H2: an OHLCV-only order-flow proxy) showed a
continuation-consistent, nominally significant signal in ETH at h=7,14 — but absent in BTC, not
robust to a full-family multiplicity correction across the 24 total cells tested, and correctly
kept out of the confirmed-findings column.

**Method quality:** the null-testing method itself (circular block-shift, not naive OLS/HAC)
was validated on synthetic data with a true null *before* being trusted on real data — naive
inference was badly anti-conservative at h=7,14 (27.0%/31.5% empirical size at nominal 5%)
while the circular-shift null held at 5.0–6.0%. This directly extends this repo's Lesson-1
discipline (originally caught in the sibling app's GSADF unit-root test) to a predictive-
regression setting, and the extension was genuine, not just claimed.

## 3. What survived adversarial verification, and what didn't

**Survived, unqualified:**
- End-to-end reproduction from a clean checkout: every number in every results table
  reproduced exactly, including bit-for-bit-identical `size_check.json` (deterministic
  seeding) and the H1 verdict (0/8 significant, 4/8 signed, `H1_supported: false`).
- No look-ahead bias: every predictor traced and confirmed strictly causal/trailing; forward
  return strictly future.
- No naive/IID null used for reported real-data p-values; circular-shift null is what the
  pre-registered criterion is actually scored against.
- All four citations underpinning Part A checked verbatim against source material.
- Design-level defense against the "tautology trap" (Lesson 2): the pre-registered alternative
  (b<0, reversal) is the *opposite* sign a generic momentum-continuation story would predict,
  so the design structurally discriminates rather than restating momentum. An independent,
  non-pre-registered robustness check (adding a `mom7²` extremity control) showed the BTC
  near-miss survives and strengthens (β −21.2→−24.9, p 0.055→0.023) rather than being explained
  away as a generic "extreme moves revert" artifact — supportive, though it doesn't change the
  overall null verdict since it wasn't pre-registered.

**Did not fully survive / caveated (none rise to a downgrade):**
- **Buffer/seed-robustness ranges:** the specific numeric ranges quoted for the two near-miss
  cells (BTC h=14 "0.055–0.075"; ETH H2 h=14 "0.0035–0.0075") were close to but not
  bit-for-bit reproduced by an independent re-check with fresh seeds (reproduced ranges
  0.0495–0.0725 and 0.0025–0.0075 respectively) — immaterial to any conclusion, but the ad hoc
  code behind that specific claim was not committed, so it rests on trust rather than
  independent reproduction.
- **Part A's "formal home in the inventory component" phrasing** slightly overstates the fit
  (see §1 above).
- **Pre-registration timing cannot be independently verified from git history** — write-up, all
  four scripts, and all results landed in one commit 22 seconds after the prior commit. This is
  a structural limitation of this repo's one-commit-per-attempt practice, not evidence of
  tampering: internal consistency between the stated spec and the committed code is exact, and
  the reported result *fails* its own pre-registered bar — not the shape of a bar someone
  reverse-engineers after seeing results.

**Nothing was REFUTED.** No fabricated numbers, no silently-dropped inconvenient cells, no
naive null substituted for the rigorous one, no look-ahead leakage.

## 4. Plain final recommendation

**Close out this round as honestly null; do not open a round 2 on this exact spec.** The
pre-registered empirical test failed cleanly, the null-testing machinery that produced that
failure is independently validated and trustworthy, and re-running the same regression would
not change that. What should carry forward is Part A's mechanistic reclassification (funding =
crowding/inventory cost, not Kyle-Back adverse selection) — it is citation-sound and is this
attempt's more durable output — plus the write-up's own next-step recommendation: fetch perp
price history (keyless, same Binance endpoint family already used for funding) and test
basis-mean-reversion directly, which is the theory-faithful version of H1 this attempt could
not run because no perp price series was available, only funding.

**Priority if resumed: low-to-medium, contingent on new data.** Nothing here is broken or
under-verified enough to warrant a repair pass; the honest outcome is that the first-pass
empirical test, run correctly, did not find the effect. Continuing is worthwhile only as a
*new* pre-registration on the basis-mean-reversion version of the test (or a fresh,
independently pre-registered pass at the ETH order-flow hint on held-out data) — not as a
patch-up of this round's regression.

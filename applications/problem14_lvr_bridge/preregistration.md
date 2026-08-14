# Pre-registration — LVR capture-division: theory vs. real Ethereum/MEV-Boost data

*Branch `applications/problem14-lvr-bridge`. Written 2026-08-14, stage 2, immediately after
stage 1's data-feasibility verdict (`applications/problem14_lvr_bridge/data_feasibility.md`,
**GO-WITH-CAVEATS** — GO for pool/swap data and builder-level MEV data, **NO-GO for the
theory's own literal searcher-level `N`**, **no empirical route to `alpha` found at all**) and
BEFORE any fetch of a real dislocation event, any relay bid-trace pull beyond what stage 1
already fetched for its own illustrative case study, any `N_proxy` number, any `V0_hat` number,
or any comparison of the two. Nothing below has been computed against real data for the purpose
of this test. `fetch_uniswap_pool.py` and `fetch_mev_data.py`'s existing probe functions are
reused only for the exact real numbers stage 1 already reported (§0/§8 below); no new script in
this commit touches a real price, event, or bid trace for the comparison this document exists to
freeze.*

**Why this round exists.** `notes/problem14_lvr_capture_division/attempt1.md` (branch
`attempts/problem14-lvr-capture-division`, adversarially verified 2026-08-14 — not merged into
this branch; cited here by branch and path, exactly as stage 1's own document already does)
derives a corrected, closed-form division of the priority-auction prize between a DEX
searcher/arbitrageur and the block proposer, as a function of the number of competing bidders `N`
and an affiliation parameter `alpha`. Stage 1 establishes that real, free, fetchable data exists
for the pool side and for *builder*-level MEV competition, but **not** for the theory's own
searcher-level `N`, and **not at all** for `alpha`. This document's job is to specify, precisely
and before any real comparison number exists, exactly what a defensible test looks like given
those two specific, real constraints — not to pretend they are not binding.

---

## Frozen constants at a glance

*(each restated with full justification in its own section below; this table exists for
auditability, not as a substitute for the sections)*

| quantity | frozen value | section |
|---|---|---|
| Pool | USDC/WETH 0.05%, `0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640` | §2 |
| Window | 2026-07-15T00:00:00Z → 2026-08-14T00:00:00Z (30 real days, ≈216,000 blocks) | §2 |
| Primary RPC route | `gateway.tenderly.co/public/mainnet` (≥50,000 blocks/call, stage-1-measured) | §2 |
| Dislocation threshold `θ_move` | 0.5% intra-block price move | §3 |
| Reversion threshold `θ_revert` | 0.15% same-block reversion (end-of-block vs. pre-block price) | §3 |
| Reference price for `V0_hat` | Binance ETHUSDT 1-minute close at the event's block timestamp | §4 |
| Pool fee `γ` | 0.0005 (0.05%, the pool's own tier) | §4 |
| Relays for `N_proxy` | Flashbots, Ultra Sound, bloXroute (max-profit), Agnostic, Aestus, Titan (same 6 as stage 1) | §5 |
| Attribution-density filter (clean panel) | event's own tx cluster's gas ≥ 10% of the block's total gas used | §6 |
| `alpha` grid | 25 log-spaced points, `[1.001, 10^4]` (reusing `attempt1.md` §5.1's own swept range verbatim) | §7 |
| Effect-size floor | `0.05` on `Resid` | §9.1 |
| Bootstrap | 5,000 reps, block = calendar day (or a calibrated alternative, §8.4), coverage target `[0.85,0.95]` | §8.4 |
| Admissibility floors | clean panel `≥ 8`, full panel `≥ 15`; NOT_RUN if `< 5` total qualifying events | §10 |
| Event cap | if `> 100` qualifying events found, keep every `⌈n/100⌉`-th by block number | §3 |

---

## 0. What has and has not been looked at (peeking discipline)

Stage 1 fetched and reported, and this document uses without re-deriving: the pool's real
26,018-swap one-week count, its real historical reach to 2021-05-05, the swap-decode
cross-check (0.097% agreement with Binance), the real per-provider RPC range limits, the six
relays' real liveness and endpoint shapes, and **one single real illustrative case-study
event** — block 25,733,451 (slot 14,970,645, 2026-08-11 18:09:23 UTC): a real
dislocation-and-reversion cluster (price $1,862.87 → $1,896.51 → $1,875.41 → $1,863.16 across
three same-block trades), real relay data tying that exact slot to a real winning bid (bloXroute,
builder `0x88a53e...`, 1.1101 ETH) and a real 48-distinct-builder, 23,278-bid union across the six
relays. **None of this is a `V0_hat` number, an `N_proxy` number, an `observed_share` number, or
a comparison of any of these to the theory's own formulas.** Stage 1's case study is reused below
*only* as a validation fixture (§8.1–§8.2) to check this document's own mechanical rules recover
what a human already looked at by eye — never as a data point in the actual comparison panel,
which is drawn from a disjoint, mechanically-selected window (§2, §3). Running §8's pre-flight
validations and §9's primary comparison is explicitly the next, separate step, out of scope for
this commit.

---

## 1. The theoretical prediction under test (given, not re-derived)

**This document does not question `attempt1.md`'s math.** Theorem 1 and the two division
formulas below are proven results (independently re-verified by Monte Carlo, exact best-response
checks, and quadrature — `attempt1.md` §4.1–§4.2, §4.4) inside a precisely stated model class
(pure common value, conditionally-independent-given-`V` signals, `V~Pareto(v_min,α)`,
`X_i|V~iid Uniform(0,V)`). What is under test is whether real, observable proxies for that
model's own `N` and `α`, applied to real Ethereum dislocation events, produce a division
consistent with what the theory predicts — and, honestly, whether the specific proxies stage 1
found are even capable of answering that cleanly.

### 1.1 The full formula family — cited, but NOT tested directly here, and why

Three formulas make up the theory's complete account of the division (`attempt1.md` §4.1, §4.4):

1. **Theorem 1, corrected (§4.1)**: the piecewise SPSB/English equilibrium bid,
   `b(x) = m_N(α)·max(v_min,x)`, `m_N(α) := (α+N)/(α+N-1)`.
2. **The per-realization proposer share (§4.4, first boxed formula)**:
   `p(N,α,v_min/V0) = m_N(α)·g(v_min/V0)`, `g(c) = c^N + (N-1)/(N+1)·(1-c^{N+1})`.
3. **The opportunity-size-weighted aggregate share (§4.4, second boxed formula)**:
   `P_agg(N,α) = 1 − N/(α+N−1)²` (`α>1`, `N≥2`), in which `v_min` cancels exactly.

Formulas 1 and 2 both require `v_min` — the *prior*'s own floor parameter, i.e. a structural
belief about the smallest plausible common value `V` could take, held by the searchers
themselves before observing any signal. **No source stage 1 found exposes anything resembling a
searcher's own prior parameter for any real opportunity** (`data_feasibility.md` §4) — `v_min` is
not merely hard to measure, it is not the kind of object public on-chain or relay data could ever
directly reveal, since it is a belief, not a market-cleared price. Formulas 1 and 2 are therefore
**explicitly out of scope for this design** — cited here for completeness and because §9's primary
statistic is derived as a limiting case of formula 3, not because either is tested.

### 1.2 The aggregate formula — the one this design targets

**Formula 3, `P_agg(N,α) = 1 − N/(α+N−1)²`, is the only one of the three that does not require
`v_min` at all** — a direct, mathematically exact consequence of `Pareto(v_min,α)` being a pure
scale family in `v_min` (`attempt1.md` §4.4: "rescaling `v_min` rescales the ENTIRE population of
contested-block sizes together with the floor, and the ratio of two linearly-rescaled quantities
is invariant"). This is the formula this document tests — precisely because it is the only one of
the three whose *inputs* (`N`, `α` — not `v_min`) match what stage 1 found is even potentially
estimable, matching the task's own framing.

`P_agg` is proven monotone increasing in `α` for `α>1`, `N≥2` — both analytically
(`∂P_agg/∂α = 2N/(α+N−1)³ > 0` for `α+N−1>0`, always true in this domain — elementary calculus on
the *already-verified* closed form, not new theory) and by `attempt1.md`'s own exhaustive sweep
(§5.1: `0/199,101` violations of `dP_agg/dα≥0` across `N∈[2,500]`, `α∈[1.001,10^4]`). `P_agg` is
**not** monotone in `N` (§5.1: `43%` of finite differences negative, a genuine dip near
`N≈α−1`) — a fact this design must respect (§11).

### 1.3 The alpha-free lower bound this design actually tests (derived here from the cited closed form, not new theory)

Because `P_agg(N,α)` is strictly increasing in `α` on `(1,∞)`, its infimum over that domain is its
limit as `α→1⁺`:

```
lim_{α→1+} P_agg(N,α) = 1 − N/(1+N−1)² = 1 − N/N² = 1 − 1/N
```

So **for every `α>1`** (i.e. for every prior weaker than a literally deterministic common value —
about as mild an assumption as this model can make): `P_agg(N,α) > 1 − 1/N`, strictly, with the
bound approached but not attained as `α→1⁺`. This is an **`alpha`-free, closed-form, falsifiable
prediction**, derivable in one line from `attempt1.md`'s own boxed §4.4 formula — it does not
require estimating, sweeping, or fitting `α` at all to state, only to confirm it holds throughout
the plausible range (§7 reports that confirmation as a companion check, not as part of deriving
the bound itself). It is what §9's primary statistic tests. Note also, as a consistency check
requiring no new derivation: at `N=1` the bound gives exactly `0`, matching `attempt1.md`
§4.4's own explicit boundary convention `P_agg(1,α):=0` — the two do not conflict.

**This is a genuine narrowing of scope, stated plainly**: this design tests a *necessary
condition* the theory implies (a lower bound that must hold if the aggregate formula is right and
`α>1`), not the theory's full, point-valued prediction. A result consistent with this bound does
**not** establish that `P_agg(N,α)` is exactly correct for the true (unmeasured) `α` — only that
the data is not inconsistent with the theory's own weakest, `α`-independent implication. §7 states
why the stronger, `α`-dependent version of the test was not attempted; §11 restates this scope
limit alongside the other identifying-power caveats.

---

## 2. Pool, window, and RPC/relay routes (frozen)

* **Pool**: USDC/WETH 0.05% fee tier, `0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640` — identical to
  stage 1, per stage 1 §7 point 1's own recommendation ("unless explicitly widened"; not widened
  here — one pool, stated and fixed in advance, matching stage 1's own §6 item 3 caveat that this
  is a real, disclosed scope choice, not a proof of generality).
* **Window**: **2026-07-15T00:00:00Z through 2026-08-14T00:00:00Z**, 30 real calendar days,
  ≈216,000 blocks at Ethereum's ~12-second block time — chosen as the most recent complete 30-day
  window as of stage 1's own fetch date, real and mechanically fetchable at the real per-call
  range limits stage 1 measured (§2.2 there): `gateway.tenderly.co/public/mainnet` (primary,
  `≥50,000` blocks/call) needs only ≈5 chunked `eth_getLogs` calls to cover the whole window;
  `rpc.mevblocker.io` (`10,000` blocks/call) is the documented fallback if the primary endpoint's
  terms or availability change between this commit and when the pipeline actually runs — a real,
  disclosed possibility given stage 1's own repeated finding that public endpoints and dashboards
  can go dark between one check and the next (§14).
* **Beacon-chain slot mapping**: `slot := floor((block_timestamp − 1606824023) / 12)` — the
  standard mainnet genesis-timestamp/12-second-slot formula, the same mapping stage 1 §5 used to
  identify slot 14,970,645 for block 25,733,451.

---

## 3. Mechanical event-detection rule (frozen)

Per stage 1 §6 item 4's own explicit requirement — "a mechanical, pre-committed rule... applied
uniformly across the fetch window — not a by-eye pick as §5's illustrative case study used" —
this section fixes that rule now, before the window's real swap log is fetched for this purpose.

**Per-block pool price**: `P(b) :=` the pool's marginal price implied by the `sqrtPriceX96` field
of the **last** `Swap` event log in block `b` (the same decode stage 1 §2.3 cross-checked to
0.097% against Binance). For a block with zero `Swap` events, `P(b)` is undefined; carry forward
the most recent prior block's `P(b')` when a "previous price" is needed (skip-empty-blocks-back).

**Candidate dislocation block**: block `b` qualifies as a candidate iff it contains `≥2` `Swap`
events **and** `|P(b_peak) − P(prev)| / P(prev) ≥ θ_move = 0.5%`, where `P(prev)` is the carried-
forward price of the most recent block before `b` with a valid `P`, and `P(b_peak)` is the most
extreme price reached by *any* swap within block `b` (not necessarily the last one) — i.e. the
block's own intra-block high-water mark of deviation from `P(prev)`.

**Qualifying event**: a candidate dislocation block additionally qualifies as an event iff its
**own end-of-block price** `P(b)` (the last swap's price, as defined above — which may differ
from `P(b_peak)`) has reverted to within `θ_revert = 0.15%` of `P(prev)`:
`|P(b) − P(prev)| / P(prev) ≤ θ_revert`. This is a deliberate, disclosed scope choice: it
captures **same-block** dislocation-and-correction only (the cleanest, least ambiguous
MEV-searcher-style pattern, and the one stage 1's own real case study happened to find — block
25,733,451: $1,862.87 → peak $1,896.51 → end $1,863.16, a 0.016% end-of-block residual, well
inside `θ_revert`). It will miss genuine arbitrage opportunities that resolve across multiple
blocks, and may include ordinary volatile same-block trading that round-trips by coincidence
rather than by arbitrage — both false-negative and false-positive risk, disclosed in §11, not
resolved by this design.

**`θ_move` and `θ_revert` are round, pre-registered numbers**, not tuned to the real window: 0.5%
sits below stage 1's own single real observed move (1.81%) with margin to catch smaller real
events too; 0.15% is the same order of magnitude as stage 1's own observed 0.016%/0.056%
residuals with margin for noisier real events. Both are swept as robustness arms (§12) to bound
sensitivity, and neither can be changed after this commit without becoming a disclosed amendment
(the same discipline `applications/problem13_pq_bridge/preregistration.md`'s own closing line
establishes).

**Event cap**: if the mechanical rule finds more than 100 qualifying events in the 30-day window,
keep every `⌈n/100⌉`-th event by ascending block number (a deterministic, non-cherry-picked
downsampling rule, fixed now) — bounding the number of six-relay bid-trace queries the panel
requires, given stage 1's own real finding that a *single* slot's full bid history can already run
to tens of thousands of records (§5 there: 23,278 for one slot).

---

## 4. Constructing `V0_hat`: the "prize size" per event (frozen)

`attempt1.md` §1.2 states explicitly that its own Layer 1½ — the exact CPMM-with-fee arbitrage
profit formula (§3.1 there) — exists specifically to be "the 'prize size' `V0` fed into the new
auction layer." This document operationalizes that literally, using real inputs:

```
V0_hat(e) := A_buy(L, P(prev), P_ext, γ)   or   A_sell(L, P(prev), P_ext, γ)
             (whichever direction the event's own price move triggers)
```

using `attempt1.md` §3.1's exact closed forms (verified there to `≤1.27e-11` relative error
against brute-force optimization; implemented in `research/problem14_lvr_capture_division/p14_lib.py`,
cited not re-derived), with:

* `L` := the pool's real liquidity at block `prev`, read directly from the pool contract's own
  state (`eth_call` to the pool's `liquidity()` at block `prev`, or reconstructed from the same
  `Swap` event log's `liquidity` field already being decoded — a real, free RPC call, no new data
  source).
* `P(prev)` := the pre-dislocation price, exactly as defined in §3.
* `P_ext` := **Binance ETHUSDT 1-minute close** at the UTC minute of block `b`'s timestamp — the
  same reference price and the same venue-basis convention stage 1 §2.3/§5 already used and
  cross-checked (0.097% agreement), and the same choice `applications/problem13_pq_bridge/preregistration.md`
  §2.2 made for an analogous cross-venue reference-price problem. **Disclosed, not resolved**:
  this is a genuine cross-venue basis (Deribit-vs-Binance in problem 13's case; here,
  Binance-vs-the-pool's-own-implied-price), stated explicitly rather than hidden, per that
  document's own precedent.
* `γ := 0.0005` — the pool's own fee tier, a fact of the contract, not estimated.

`V0_hat(e)` is therefore a real, closed-form dollar estimate of the theoretical arbitrage profit
the event's own price gap made available — computed from the theory's own already-verified
formula, fed by real on-chain and real cross-venue price data, exactly the "textbook" application
the theory's own composition (§1.2, §6) specifies.

---

## 5. Constructing `N_proxy`: the builder-level competition proxy (frozen)

Per stage 1 §4/§5's own methodology and its own explicit labeling: **`N_proxy(e) := `** the count
of distinct builder pubkeys appearing in the union, across all six relays
(Flashbots, Ultra Sound, bloXroute max-profit, Agnostic, Aestus, Titan), of
`builder_blocks_received` responses for `slot(e)` (§2's slot formula applied to event `e`'s block).

**This is explicitly labeled, per stage 1 §4/§6 item 1, as a proxy for — not a measurement of —
the theory's own searcher-level `N`.** Stage 1 argues, but did not and could not verify (searcher
identity being exactly what is unobservable), that builder-count likely *undercounts* true
searcher-level competition, since many searchers route the same or correlated opportunities
through a handful of dominant builders. **This document inherits that argued-but-unverified
direction as a disclosed assumption, not a proven fact** (§11 restates this).

**Relay attribution**: only relays whose `proposer_payload_delivered` record for `slot(e)`
matches the *real* block hash (fetched independently via `eth_getBlockByNumber(b)`, a cheap RPC
call) count toward `Paid_proposer(e)` (§6); `builder_blocks_received` counts toward `N_proxy(e)`
regardless of which relay ultimately won, since a losing bid from a relay still reflects that
relay's own builder competition for the slot. An event whose slot has **no** relay match at all
(a real possibility — not every block is built via MEV-Boost) is excluded from the panel and
recorded in the attrition table (§10.5), not silently dropped.

---

## 6. Constructing `Paid_proposer`, and the whole-block-conflation problem (frozen, with mitigation filter)

`Paid_proposer(e) :=` the real winning-bid `value` field (ETH, converted to USD at the same
Binance 1-minute close used for `V0_hat`, §4) from the relay's `proposer_payload_delivered`
record matching `slot(e)`'s real block hash (§5).

**The central, disclosed measurement problem**: `Paid_proposer(e)` is a **whole-block** quantity —
the total value the winning builder paid the proposer for the *entire* block, which stage 1's own
case study block contained 224 transactions of, not just the one identified dislocation-and-
reversion cluster. `observed_share(e) := Paid_proposer(e) / V0_hat(e)` therefore risks being
**systematically inflated** whenever a block's other transactions also contribute
searcher/MEV value to the same winning bid — a real, one-directional bias toward *higher* observed
proposer capture than this specific event alone earned, i.e. a bias in the direction of making a
CONFIRMING result *easier* and a REFUTING result *harder* to reach (§9.2, §11 elaborate the
consequence of this asymmetry for the decision rule).

**Mitigation, not elimination**: `gas_frac(e) := ` (sum of gas used by the identified event's own
transactions) `/` (total gas used in block `b`) — a real, computable, pre-specifiable proxy for
"how much of this block's activity is this one identified event." **The "clean" panel** keeps
only events with `gas_frac(e) ≥ 0.10` (a frozen, round, conservative threshold — chosen now, not
tuned to the real window's actual `gas_frac` distribution, and expected to exclude the *majority*
of real blocks given stage 1's own case study having 224 transactions total). **The "full" panel**
keeps every event regardless of `gas_frac`. Both panels are carried through the entire analysis
(§9), and their disagreement or agreement is itself part of the decision rule (§10) — gas share is
an imperfect proxy (gas is not the same object as dollar value) and this is disclosed as such, not
treated as a clean fix.

---

## 7. Why `alpha` is swept, not fit or borrowed (frozen decision, alternative considered and rejected)

Stage 1 §7 explicitly allows two routes for handling `α`: "swept as a free parameter over a stated
plausible range, or fit via arXiv:2603.16333's own copula methodology with its own limitations
explicitly inherited and disclosed." **This document chooses the sweep, and rejects the fit,
for a specific, stated reason**: `attempt1.md` §1.3 defines a correlation-based bridge,
`ρ_corr(α) := Corr(X_i,X_j)`, to make this note's `α` comparable to arXiv:2603.16333's own fitted
`ρ`, but does not carry that mapping's exact functional form into a form this document could cite
and apply without doing new derivation work — and deriving it now, mid-pre-registration, would
itself be new theory, out of place in an applied stage per this project's own house rule
(`feedback-crack-math-before-experiment`). Borrowing arXiv:2603.16333's fitted `ρ` and converting
it through an under-specified bridge would also **compound** two separate papers' own unverified
fitting assumptions rather than test either cleanly. The sweep keeps this design's own assumptions
self-contained to `attempt1.md`'s already-independently-verified math.

**Frozen grid**: 25 log-spaced points in `α ∈ [1.001, 10^4]` — **the exact range
`attempt1.md` §5.1's own exhaustive sweep already used**, chosen for consistency with an
already-published, already-verified range rather than picked to fit anything about the real
window (which, as of this commit, has not been looked at). This grid is used only for the
**companion** coverage-rate diagnostic (§9.3) — the **primary** statistic (§9.1) needs no `α`
value at all, by construction (§1.3).

---

## 8. Mandatory pre-flight validation (blocking, NOT YET RUN)

Per this project's own standing discipline (`applications/problem7_statarb_realpair_preregistration.md`
§8, `applications/problem13_pq_bridge/preregistration.md` §5): every mechanical rule and every
estimator used above must be shown to behave sensibly on a known case before being trusted on the
real 30-day panel. None of the following has been run.

### 8.1 `V-EVENT` — does the mechanical rule recover the one event a human already found?

Run §3's mechanical detection rule, unmodified, over the block range containing stage 1's own
already-identified case-study window (the 7-day window of `data_feasibility.md` §2.4/§5, blocks
25,699,375–25,749,775). **Pass**: block 25,733,451 is flagged as a qualifying event by the frozen
rule (§3), with no manual adjustment to `θ_move`/`θ_revert` after seeing this result. **Fail**: if
the frozen thresholds do not recover this known real event, the thresholds are miscalibrated for
this pool's real price-noise scale, and the entire primary test is NOT RUN (§10.4) — the fix (a
different `θ_move`/`θ_revert`, chosen by a documented, principled rule rather than by
retroactively tuning to pass this specific check) is a disclosed amendment, not a silent
adjustment.

### 8.2 `V-RELAY` — does the relay-attribution methodology reproduce stage 1's own recorded numbers?

Re-run §5's `N_proxy` construction and §6's `Paid_proposer` construction against slot 14,970,645
(stage 1's own case study slot) using **freshly re-fetched** relay data (not stage 1's cached
JSON, to catch any relay-side data drift since 2026-08-14). **Pass**: the freshly-computed
`N_proxy` and `Paid_proposer` for this slot fall within a real, disclosed tolerance of stage 1's
own recorded numbers (`N_proxy` within `±5` of the recorded 48-builder union; `Paid_proposer`
within `±10%` of the recorded 1.1101 ETH bloXroute value, allowing for relay data being a live,
mutable log that can still append or reclassify entries for a slot this old). **Fail**: if the
methodology cannot reproduce a number stage 1 already recorded by hand, the attribution logic
itself (not just the thresholds) is broken, and the primary test is NOT RUN.

### 8.3 `V-DECODE` — reuse of stage 1's already-passed check

Stage 1 §2.3 already cross-validated the swap decode to 0.097% against Binance on a real,
independent sample. This is **not re-run as a fresh gate** (it already passed on real data before
this document existed) but its pass/fail status is re-confirmed on one fresh block from the new
30-day window as a cheap smoke test before the full panel fetch, consistent with the "reused, not
re-derived" discipline this project applies to already-verified machinery
(`applications/problem13_pq_bridge/preregistration.md` §4.1's identical framing for `gjr_hurst`).

### 8.4 `V-BOOT` — block-bootstrap coverage calibration

`Resid(e)` values within the same UTC calendar day plausibly share correlated noise (the same
day's market volatility regime, the same day's relay-participation level). **Calibration**:
simulate a synthetic panel under the CONFIRMING null (`Resid(e)` drawn with mean exactly `0`, a
within-day random effect plus idiosyncratic noise at a variance matched to a rough guess informed
only by `V0_hat`'s own known ≤1.27e-11-relative-error construction — i.e. dominated by real
market/measurement noise, not formula error), check the block bootstrap's nominal-90% CI achieves
empirical coverage in `[0.85, 0.95]` across candidate block lengths `{1, 2, 3, 5}` calendar days —
the identical discipline and identical coverage band
`applications/problem7_statarb_realpair_preregistration.md`'s own `V6` gate and
`applications/problem13_pq_bridge/preregistration.md`'s `V-BOOT`/`V-BOOT2` used. The block length
is fixed by this calibration, not chosen after seeing the real panel. **If `V-BOOT` fails at every
candidate length** (as happened for an analogous check in problem 13's own `V-BOOT`/`V-BOOT2`
amendment), the primary test is NOT RUN (§10.4) and a Newey–West HAC companion is reported instead,
exactly as an amendment to this document, not silently substituted.

**If any of `V-EVENT`, `V-RELAY`, `V-BOOT` fails its stated criterion, the primary test is NOT RUN
(§10.4) and the failure is written up with the same detail a positive validation would get.**

---

## 9. The comparison statistic(s) and their null(s)

### 9.1 Primary — `Resid(e)` and `T`

```
observed_share(e) := Paid_proposer(e) / V0_hat(e)
LowerBound(e)      := 1 − 1 / N_proxy(e)                         (§1.3's derived bound)
Resid(e)           := observed_share(e) − LowerBound(e)
T                  := block-bootstrap mean of Resid(e), CLEAN panel (§6, gas_frac ≥ 0.10)
```

**Null (theory-consistent)**: `E[Resid] ≥ 0` on the clean panel — i.e. the theory's own
`α`-free floor (§1.3) holds on average, within a pre-specified measurement-noise tolerance
(the `0.05` floor, §9.4). This is a **one-sided** implication test, not a two-sided
difference-from-zero test: the theory does not predict `Resid=0` (that would require knowing the
true `α`), only `Resid≥0` for any `α>1`.

### 9.2 Companion — full-panel `T_all`, and why its bias direction matters

```
T_all := block-bootstrap mean of Resid(e), FULL panel (no gas_frac filter)
```

Reported alongside `T`, required only to agree in **sign**, never as an independent gate with its
own CI requirement for CONFIRMING (§10.1) — because §6 already establishes `T_all` is biased
**upward** relative to `T`. This asymmetry is used deliberately in the decision rule (§10.2): a
REFUTING result via `T_all` is treated as *stronger*, not weaker, evidence than a REFUTING result
via `T` alone, precisely because the bias runs the wrong way to produce a false REFUTING —
if even the inflated statistic can't clear the theory's own floor, the true (unbiased) gap is
plausibly worse.

### 9.3 Context-only — swept-`α` coverage rate and `N_proxy` correlation

* **`CoverageRate` := fraction of clean-panel events with**
  `observed_share(e) ∈ [P_agg(N_proxy(e), 1.001), P_agg(N_proxy(e), 10^4)]` — the full swept-`α`
  envelope (§7's grid edges), reported for context. **Disclosed in advance**: because
  `P_agg(N,10^4) ≈ 1` for any realistic `N_proxy` (stage 1's own case study found 12–48
  builders; at `N=48, α=10^4`, `P_agg ≈ 1 − 48/(10047)^2 ≈ 1 − 4.8×10^{-7}`), the *upper* edge of
  this envelope is near-vacuous — almost any `observed_share < 1` clears it. `CoverageRate`'s real
  information therefore comes almost entirely from the **lower** edge, which is why `Resid`
  (§9.1), not `CoverageRate`, is the primary statistic; `CoverageRate` is reported so this
  near-vacuity is demonstrated with real numbers, not merely asserted.
* **`rho_N` := Spearman correlation(`N_proxy(e)`, `observed_share(e)`)** on the clean panel,
  reported descriptively. **Explicitly not diagnostic of the theory's own validity**: because
  `P_agg` is non-monotone in `N` at fixed `α` (§1.2) and `α` is unknown, there is no
  pre-specifiable sign this correlation *should* take under the theory being correct — a positive,
  negative, or null `rho_N` are all consistent with some value of `α`. Included per the same
  honesty standard `applications/problem13_pq_bridge/preregistration.md` §7.4 applied to its own
  near-powerless boundary-proximity control: reported so the diagnostic is not silently dropped
  from view, not because it is expected to move any verdict.

---

## 10. Decision rule (fixed now, before any real number of any kind exists)

### 10.1 CONFIRMING — **all** of

1. **Primary**: clean-panel `T`'s 95% block-bootstrap CI has lower bound `≥ −0.05` (i.e. cannot
   reject "`Resid≥0` on average" at the pre-specified noise tolerance).
2. **Sign agreement**: full-panel `T_all`'s point estimate has the same sign as `T`'s (a
   consistency check only — `T_all` is not independently gated, §9.2).
3. **Panel size**: `≥ 8` clean-panel events **and** `≥ 15` full-panel events survive all filters.
4. `V-EVENT`, `V-RELAY`, and `V-BOOT` (§8) all pass.

A CONFIRMING verdict here means: *the data is not inconsistent with the theory's own
`α`-independent floor, on the specific real events this mechanical rule found, using a
builder-level proxy for `N` and a whole-block-conflation-mitigated proposer payment.* It does
**not** mean the exact `P_agg(N,α)` formula is confirmed for any specific, true `α` — that
question is explicitly out of this design's reach (§1.3, §11).

### 10.2 REFUTING — **any** of

1. Clean-panel `T`'s 95% CI has upper bound `< −0.05` (the less-biased panel clearly fails the
   theory's own most conservative floor).
2. Full-panel `T_all`'s 95% CI has upper bound `< 0` — treated as **stronger**, not
   weaker, evidence than (1) alone, per §9.2's stated reasoning (the whole-block-conflation bias
   runs the wrong way to produce this result by artifact).

A REFUTING verdict is a statement about **this pool, this window, this mechanical event rule,
these proxies** — never a claim that refutes `attempt1.md`'s Theorem 1 or the `P_agg` closed form
themselves (proven mathematics inside a stated model class, out of scope of any empirical result
here), and, per §11, not by itself evidence about *which* of several possible explanations (wrong
model class for real MEV, a badly biased `N_proxy`, or real-world frictions the theory does not
model) is responsible.

### 10.3 AMBIGUOUS

Anything else, explicitly including: `T` significant-but-under-floor with `< 8` clean-panel
events; `T` and `T_all` disagreeing in sign; `T`'s CI spanning both `≥0` and `<−0.05`
territory without excluding either; `CoverageRate` and `rho_N` (§9.3) contradicting the primary
read without a way to adjudicate given §9.3's own disclosed lack of signed prediction.

### 10.4 NOT_RUN

* The **entire primary test** is NOT RUN if `V-EVENT`, `V-RELAY`, or `V-BOOT` (§8) fails its
  stated criterion.
* NOT RUN if fewer than `5` total qualifying events (§3) survive mechanical detection in the
  30-day window at all — too few to attempt even an AMBIGUOUS read.
* NOT RUN if any of the named real data routes (the RPC fallback chain, any of the six relay
  APIs) becomes unavailable or materially changed (paywalled, rate-limited below usability,
  redirected) between this commit and when the pipeline actually runs — a real, disclosed
  possibility given that stage 1 itself independently found two previously-"free" MEV dashboards
  (EigenPhi, zeromev.org) dead within the same single stage.

### 10.5 Mandatory in every branch

* The full attrition table — how many candidate dislocation blocks were found, how many passed
  the reversion filter, how many had a relay match, how many passed `gas_frac≥0.10`, and *why*
  each dropped case dropped — is reported in full, the same discipline
  `applications/problem13_pq_bridge/preregistration.md` §9.5 requires of its own screen.
* `CoverageRate` and `rho_N` (§9.3) are computed and reported regardless of which of 10.1–10.4 is
  reached, to the extent the panel size allows.
* A REFUTING, AMBIGUOUS, or NOT_RUN result is written up with the same detail a CONFIRMING one
  would receive.

---

## 11. Honest, pre-specified acknowledgment of identifying-power limits

Stated now, before any real number exists, matching this repo's own standing discipline of
disclosing a design's limits before they could be shaped by a result already seen.

1. **`N_proxy` is a builder-level proxy for a searcher-level quantity, and the two are not
   provably related in direction.** Stage 1 *argues* builder-count undercounts true searcher
   competition; this was never verified against ground truth (searcher identity is exactly what
   is unobservable, stage 1 §6 item 1), and this document inherits that argued, unverified
   direction. Worse: because `P_agg` is **non-monotone** in `N` (§1.2), even if the undercount
   direction were confirmed, it would not translate into a known-direction bias on `P_agg`'s own
   predicted value — only on `N_proxy` itself. This design sidesteps this specific problem for its
   **primary** statistic only by using the `1−1/N` bound, which **is** monotone increasing in `N`
   (an undercounted `N_proxy` therefore produces a *conservative*, not adversarial, `LowerBound` —
   a real point worth having, stated precisely rather than glossed: if `N_proxy` undercounts the
   true `N`, `LowerBound(e)` computed from `N_proxy` is itself an *underestimate* of the true
   theoretical floor, meaning a CONFIRMING result on the proxy is, if anything, easier to obtain
   than the true test would allow — an additional, second reason (beyond §6's whole-block
   conflation) that this design's CONFIRMING branch should be read cautiously, and its REFUTING
   branch read as comparatively robust).
2. **`alpha` has no empirical grounding in this design at all, by design (§7).** The primary test
   is constructed specifically so it does not need one — but this means a CONFIRMING result
   never establishes the theory's actual, point-valued division prediction for the real
   (unknown) `alpha` governing real MEV searchers' beliefs; it only establishes consistency with
   the weakest thing the theory implies.
3. **`Paid_proposer(e)` conflates the identified event with the rest of its block's real MEV
   content** (§6). The `gas_frac≥0.10` filter mitigates, does not eliminate, this — gas share is
   not dollar-value share, and a block could have low gas fraction from the identified event while
   still deriving most of its winning-bid value from that event's own priority fee (or vice
   versa). No public data source lets the winning bid be decomposed per-transaction with
   certainty.
4. **The mechanical event rule (§3) is a proxy for "a contested arbitrage/LVR opportunity," not a
   ground-truth arbitrage classifier.** It will include ordinary volatile trading that happens to
   round-trip within a block without being genuine cross-venue arbitrage, and will miss real
   opportunities that resolve across multiple blocks or that never fully revert to within
   `θ_revert`. Stage 1 §6 item 4 flags exactly this risk for its own by-eye case study; this
   design's mechanical rule reduces selection bias relative to a by-eye pick but does not
   eliminate misclassification.
5. **What a REFUTING result would, and would not, tell us — stated plainly, matching the task's
   own instruction not to overclaim identifying power this design does not have.** If §10.2
   triggers, this design **cannot cleanly attribute** the mismatch among:
   * (i) the theory's own pure-common-value auction model being the wrong description of real
     MEV-Boost competition — plausible per `attempt1.md` §5.3's own honest scope note, which
     argues the bounded-common-value assumption fits "a pure arbitrage-execution race" but likely
     not the heterogeneous-cost sandwich/liquidation MEV that dominates real auction volume;
   * (ii) a badly biased `N_proxy` or `V0_hat` construction producing a false negative (§11.1,
     §4's venue-basis caveat);
   * (iii) real-world frictions entirely outside the theory's SPSB/English/FPSB idealization —
     **gas costs** (paid by users to the network, burned, never modeled as a separate cost in
     `attempt1.md` at all) and **MEV-Boost's actual auction mechanics**, which are neither a
     static SPSB, English, nor FPSB auction but a repeated, real-time, continuously-improving
     first-price-like process over a ~12-second window with partial, asymmetric information
     across builders — structurally different from all three of the theory's own idealized
     formats, and a difference this design has no way to isolate from (i) or (ii).

   A REFUTING verdict under this design is therefore evidence that *something* in this chain is
   wrong, not evidence about *which* link — exactly the honest limit `attempt1.md` §5.3 itself
   already names for the theory's own comparison against arXiv:2603.16333, now inherited by this
   applied test as well.
6. **This design cannot generalize beyond this one pool, this 30-day window, and this specific
   mechanical pipeline.** A REFUTING, AMBIGUOUS, or NOT_RUN result here does not close the
   question for a different pool, a longer window, or a differently-specified event rule.

---

## 12. Robustness arms (reported always; cannot upgrade any verdict)

1. **`θ_move`/`θ_revert` sensitivity**: re-run §3's detection at `θ_move ∈ {0.3%, 1.0%}` and
   `θ_revert ∈ {0.10%, 0.25%}` (holding the other fixed at its primary value), reporting how the
   qualifying-event count and `T`/`T_all` shift.
2. **Reference-price arm**: recompute `V0_hat` using the pool's own local peak price `P(b_peak)`
   (§3) as `P_ext` instead of Binance, bounding the venue-basis sensitivity flagged in §4/§11.2
   (mirroring `applications/problem13_pq_bridge/preregistration.md` §10 item 3's identical
   underlying-choice sensitivity arm).
3. **Relay-set arm**: recompute `N_proxy` using only the two most liquid relays (Flashbots, Ultra
   Sound) instead of the full six-relay union, bounding how much relay-coverage breadth alone
   moves `N_proxy` and, downstream, `LowerBound`.
4. **`gas_frac` threshold arm**: recompute the clean panel at `gas_frac ∈ {0.05, 0.20, 0.30}`
   instead of the primary `0.10`, reporting how `T` moves as the whole-block-conflation filter is
   tightened or loosened — the single most direct empirical read on how much §6's bias actually
   matters in this real window, even though it cannot fully resolve it.
5. **Event-cap arm**: if the 100-event cap (§3) binds, report `T`/`T_all` on the full uncapped set
   as well, to check the deterministic downsampling itself did not materially move the result.

---

## 13. Multiplicity and resource discipline

**Multiplicity**: exactly one primary test statistic, `T` (§9.1). `T_all`, `CoverageRate`,
`rho_N`, and every §12 robustness arm are explicitly barred from upgrading a verdict on their
own (stated at each point above), reported for context, honesty, and future hypothesis
generation only.

**Resources**: the swap-log fetch (§2) is bounded (≈5 chunked `eth_getLogs` calls at the primary
RPC's real measured range limit). The relay bid-trace fetch is the dominant real cost — up to 100
events (§3's cap) × 6 relays × 2 endpoint types, at stage 1's own observed per-slot record volumes
(hundreds to tens of thousands of records per relay per slot) — a real, bounded, estimable cost
consistent with this project's own recorded standing practice
(`applications/problem7_statarb_realpair_preregistration.md` §6.5) of capping resource use rather
than running an open-ended crawl; aggressive disk caching of every resolved slot's relay data
(keyed by slot number) avoids re-fetching across the robustness arms of §12, which reuse the same
underlying events.

---

## 14. Disclosures

* **Nothing beyond stage 1's own already-reported real numbers (§0) has been looked at.** No
  `V0_hat`, `N_proxy`, `Paid_proposer`, `observed_share`, or `Resid` number exists as of this
  commit for any event in the frozen 30-day window (§2), which is itself disjoint from stage 1's
  own 7-day case-study window.
* **The `0.05` effect-size floor and the `θ_move`/`θ_revert`/`gas_frac≥0.10` thresholds are
  genuinely arbitrary, round judgment calls**, disclosed as such rather than dressed up as
  principled — chosen for conservatism (the floor), for margin around stage 1's own single real
  observation (the detection thresholds), and for a deliberately strict attribution bar (the gas
  filter), all fixed before any real fit or panel exists.
* **This branch does not merge `attempts/problem14-lvr-capture-division`.** It is cited by branch
  and exact path throughout, following the precedent stage 1's own `data_feasibility.md` and
  `applications/problem13_pq_bridge/preregistration.md` §12 already set for an identical
  situation. If the pipeline scripts built from this pre-registration need to reuse code from that
  branch (e.g. `p14_lib.py`'s arbitrage-profit functions, §4) directly rather than
  re-implementing them, that import — or the small, explicitly-scoped merge it would require —
  happens at run time, not in this commit.
* **The rejection of the `arXiv:2603.16333`-fit route for `alpha` (§7) is a judgment call**,
  disclosed as such: that route was explicitly permitted by stage 1 §7 as an alternative, not
  ruled out by stage 1 itself. This document chooses the sweep for the reasons stated in §7, not
  because the fit route is wrong, but because it introduces a second paper's own unverified
  fitting assumption on top of this note's own, which this document's author judged a worse
  trade-off for a first pass at this test.

---

## 15. What this can and cannot establish

* It **cannot** touch `attempt1.md`'s Theorem 1 or the `P_agg` closed form (§4.1, §4.4) as
  mathematics — proven results inside a precisely stated model class, independent of any empirical
  result here.
* It **can** establish, for the first time on real Ethereum/MEV-Boost data with a pre-specified
  event rule, `N` proxy, and prize-size construction: whether real observed proposer payments,
  relative to a real theory-derived prize estimate, are consistent with the theory's own weakest
  (`α`-free) implication — and report, honestly and with its own disclosed limits (§9.3, §11),
  how the data looks against the theory's fuller `α`-swept envelope too.
* It **cannot** test the theory's exact, point-valued `P_agg(N,α)` prediction for the real
  (unknown) `α`, nor the piecewise per-realization formula of §4.1/§4.4 at all (both require
  `v_min`, unavailable per stage 1 and §1.1 above).
* It **cannot**, on a REFUTING result, distinguish a wrong model class from a biased proxy from
  unmodeled real-world auction mechanics (§11.5) — this is the design's single largest honestly-
  disclosed limitation, matching the task's own explicit example.
* It **cannot** generalize beyond one pool, one 30-day window, and this specific mechanical
  pipeline (§11.6).
* **Where a REFUTING or NOT_RUN result would point next.** If `V-EVENT` or `V-RELAY` fails, the
  binding constraint is the mechanical detection or attribution logic itself, and the next step is
  fixing that logic against more known real cases before any comparison is attempted again — not a
  retry of the same primary test on the same broken pipeline. If the pre-flight checks pass but
  the primary is REFUTING, the next step this document itself points toward (§11.5(iii)) is a
  design that models MEV-Boost's real continuous-auction mechanics directly (rather than mapping
  it onto a static SPSB/English/FPSB idealization) — new theory work, out of scope of this applied
  test, and a natural candidate for a future attempt on this problem, not a parameter retune of
  this same design.

---

## 16. Reproduction

```
# not yet implemented — this section records the intended entry points, frozen now
applications/problem14_lvr_bridge/fetch_uniswap_pool.py      # reused verbatim for RPC/decode (S2-S3)
applications/problem14_lvr_bridge/fetch_mev_data.py          # reused verbatim for relay probing (S5-S6)
applications/problem14_lvr_bridge/detect_events.py           # S3: mechanical dislocation/reversion rule   [TO BE WRITTEN]
applications/problem14_lvr_bridge/build_v0_hat.py             # S4: L, P(prev), P_ext, gamma -> V0_hat via
                                                                #     attempt1.md S3.1's closed form         [TO BE WRITTEN]
applications/problem14_lvr_bridge/build_n_proxy.py             # S5: 6-relay builder union per slot          [TO BE WRITTEN]
applications/problem14_lvr_bridge/build_paid_proposer.py       # S6: relay-matched winning bid + gas_frac    [TO BE WRITTEN]
applications/problem14_lvr_bridge/preflight_checks.py          # S8: V-EVENT, V-RELAY, V-DECODE smoke, V-BOOT [TO BE WRITTEN, RUNS FIRST]
applications/problem14_lvr_bridge/gap_test.py                   # S9-S10: Resid/T/T_all, controls, decision   [TO BE WRITTEN]
```

None of these scripts (beyond the two already-committed stage-1 fetchers, reused not modified)
exists yet. Writing and running them — starting with §8's blocking pre-flight validations, never
with §9–§10's primary comparison — is the next, separate step this document deliberately stops
short of.

---

*Frozen on commit. Any change after this commit is an amendment, dated and appended, and the
original text is not edited.*

---

## Amendment 1 — 2026-08-14, ~01:53 UTC: §2's frozen 30-day window extended to 6 real calendar months (V-BOOT2 calibration) — V-BOOT2 PASSES at every candidate; primary test's panel-size pre-flight gate is now clearable

*Appended per this document's own frozen closing line immediately above ("Any change after this
commit is an amendment, dated and appended, and the original text is not edited"). Nothing above
this heading is edited by what follows. This amendment supersedes, for every purpose downstream of
this point, this document's own references to the §2 window and to `V-BOOT` (frozen-constants
table, §8.4, §10.4, §13) with the amended window and `V-BOOT2` as defined below; `V-BOOT`'s own run
and its FAIL verdict stand, unmodified, as the historical record that motivated this amendment.*

### A0. What triggered this amendment

`V-BOOT` (§8.4, `preflight_checks.py::run_vboot`, `results/vboot_results.json`) was run exactly as
pre-registered, using the REAL, already-measured qualifying-event rate from `V-EVENT`'s own 7-day
probe (§8.1, `results/vevent_results.json`: **1** qualifying event over a real
**7.029305555555555**-day window, i.e. `lambda_per_day = 0.14226156369168758`, read directly from
that file, not assumed or re-derived). At that real rate, extrapolated over the frozen 30-day
window (§2), `V-BOOT`'s own synthetic calibration found:

* **coverage 0.6367–0.6571 against the pre-registered `[0.85, 0.95]` band, at every one of the
  four candidate block lengths `{1,2,3,5}` calendar days** — FAIL at all four,
  `any_block_length_passes: false`, `chosen_block_length_days: null`.
* `mean_synthetic_panel_size: 4.0` (`min: 0`, `max: 11`) — the frozen 30-day window, at the real
  measured event rate, simply does not generate enough events, on average, for a block bootstrap
  of *any* block length to calibrate correctly, regardless of which length is chosen. This is
  exactly `vboot_results.json`'s own diagnosis, restated here rather than re-derived: not a
  block-length tuning problem, a panel-size problem.

Per §8's own rule ("If any of `V-EVENT`, `V-RELAY`, `V-BOOT` fails its stated criterion, the
primary test is NOT RUN"), and per §10.4's identical literal enumeration, the primary test (§9–§10)
is, and as of this amendment remains, **NOT RUN** until a validation that does clear `[0.85,0.95]`
replaces `V-BOOT`'s role.

### A1. Root cause (diagnosis, not new — stated precisely once here)

`V-BOOT`'s failure is a direct, mechanical consequence of two frozen numbers colliding: the real
measured event rate (~1 qualifying event per 7.03 real days, `V-EVENT`) and the frozen 30-day
window scope (§2 — chosen, per §2's own text, as "the most recent complete 30-day window", an
**arbitrary scope choice**, not a data-availability constraint). `0.1423/day × 30 days ≈ 4.3`
expected events — too few for a block bootstrap of any block length to approximate a sampling
distribution with. This is the same *kind* of failure this project's own `V-BOOT`/`V-BOOT2`
precedent (`applications/problem13-pq-bridge` branch, `preregistration.md` Amendment 1) diagnosed
for a structurally different reason (there: information content capped by trailing-window overlap,
independent of calendar span; here: information content capped by calendar span itself, at a fixed
real event rate) — which is exactly why extending the calendar span, and only the calendar span, is
the correct, narrowly-targeted fix for *this* failure mode, unlike problem 13's, where extending
the span would not have helped (its overlap was tied to a fixed 750-day estimator window, not to
event scarcity).

### A2. Scope — what this amendment does and does not touch (the hard constraint this amendment was given)

**Amended:** only §2's window-length scope choice — the real calendar START date, extending
backward from the SAME real END date (§2's own `2026-08-14T00:00:00Z`, "most recent complete
window" anchor) already used. This is a pure extension, never a shift: the new window's end is
identical to the old window's end. And, as a direct downstream consequence of the window now being
long enough to calibrate at all: §8.4's `V-BOOT` gate (replaced in role by `V-BOOT2`, §A5) and the
block length that gate freezes for §9.1's real primary-statistic bootstrap.

**Untouched, in full, exactly per this amendment's own hard instruction:**

* **§3's mechanical event-detection rule is not touched in any way** — `theta_move = 0.5%`,
  `theta_revert = 0.15%`, the candidate-block definition, the qualifying-event definition, and the
  `>2` swap-count requirement are all reused verbatim, unmodified, over the longer window. Changing
  the SELECTIVITY of the rule after seeing it yields too few events over 30 days would be exactly
  the kind of p-hacking this repo's pre-registration discipline exists to prevent — this amendment
  changes how much real calendar time the frozen rule is given to find events in, never what
  counts as an event.
* §1 (the theoretical prediction under test), §4–§7 (`V0_hat`, `N_proxy`, `Paid_proposer`, the
  `alpha` sweep), §9's statistic *definitions* (`Resid`, `T`, `T_all`, `CoverageRate`, `rho_N`),
  §10's decision-rule *logic* (CONFIRMING/REFUTING/AMBIGUOUS/NOT_RUN structure and thresholds —
  `>=8`/`>=15`/`<5` admissibility floors, the `-0.05` effect-size floor), §11 (identifying-power
  limits), §12 (robustness arms), §14–§15 (disclosures, scope) — all unchanged.
* §8.1 (`V-EVENT`) and §8.2 (`V-RELAY`)'s own already-recorded real results (§A0 above) are cited,
  not re-run, not re-derived, and not altered by anything below.
* The 100-event cap's own downsampling *rule* (§3, "keep every `ceil(n/100)`-th event") is not
  changed in any way (§A6 below only confirms it still applies correctly at the new scale, per the
  task's own explicit instruction not to touch it).

### A3. `V-BOOT2` — methodology (reused from `V-BOOT`, not rewritten)

Implemented in `applications/problem14_lvr_bridge/vboot2_validation.py`; results in
`applications/problem14_lvr_bridge/results/vboot2_results.json`.

**Reused verbatim, by direct import, not re-implemented:** `preflight_checks._simulate_resid_panel`
(the synthetic CONFIRMING-null `Resid(e)` DGP — mean exactly `0`, a within-day random effect
(`sigma_day = 0.06`) plus idiosyncratic per-event noise (`sigma_idio = 0.12`), Poisson event
arrivals at the supplied real `lambda_per_day`) and
`preflight_checks._circular_block_bootstrap_ci_days` (the circular block-bootstrap CI over
calendar-day blocks). Same coverage band (`[0.85, 0.95]`), same candidate block-length grid
(`{1,2,3,5}` calendar days — not re-swept, not widened), same `MASTER_SEED` base (`20260814`,
distinct offsets per candidate for reproducibility and independence).

**The only things varied:**

1. `n_calendar_days` — the quantity this amendment exists to calibrate.
2. `INNER_BOOTSTRAP_REPS`, reduced from `V-BOOT`'s `2000` to `1000`, disclosed here for a stated,
   measured, compute-time reason: at `n_days=730` (the 24-month candidate below), one outer
   replicate across all four block lengths at `2000` inner reps cost `~4.4s` measured directly on
   this machine; at `500` outer reps that is `~37` minutes for the 24-month candidate *alone*. At
   `1000` inner reps the full three-candidate run completed in `1132.6s` (`~18.9` minutes),
   measured. This is a reduction in the resampling density used to build each individual bootstrap
   CI, **not** a change to the circular-block-bootstrap algorithm itself (the same function,
   unmodified, is called). `OUTER_REPS` — the count of independent synthetic panels used to
   estimate the coverage *rate* itself, which is what is actually compared against `[0.85, 0.95]`
   — is kept at `V-BOOT`'s own `500`, unchanged, so the coverage-rate estimate's own Monte-Carlo
   precision (binomial SE) matches `V-BOOT`'s directly.

**Candidate window lengths tested**: 6, 12, and 24 real calendar months — the task's own explicit
examples, tested as a fixed, non-adaptive, pre-declared grid in a single run (the same discipline
`V-BOOT` itself already applies to its own `{1,2,3,5}`-day block-length grid: candidates are
calibrated together, not chosen after seeing which one passes). Every candidate's window end is
fixed at `2026-08-14` (§2's own real anchor); only the start is moved backward by whole calendar
months (`2026-08-14` minus `N` months, exact calendar-month subtraction, no end-of-month clamping
needed since the 14th exists in every month).

**Touches zero real data**, exactly like `V-BOOT` itself (module docstring, `vboot2_validation.py`):
the only real numbers used anywhere in this calibration are `V-EVENT`'s own already-recorded
`lambda_per_day` (§A0) and the already-real 7-day case-study window's own qualifying-event count —
both already-established real inputs `V-BOOT` itself used, not new peeking of any kind, and no
`V0_hat`, `N_proxy`, `Paid_proposer`, or `Resid(e)` value exists for the amended window or for any
other real window as of this commit.

### A4. Result — honest, and it is a PASS at every tested candidate

Run recorded `2026-08-14T01:53:40Z`, `applications/problem14_lvr_bridge/results/vboot2_results.json`,
`total_elapsed_seconds: 1132.6`, `master_seed: 20260814`.

| window | real span | mean synthetic events | block=1d | block=2d | block=3d | block=5d | any pass |
|---|---|---|---|---|---|---|---|
| 6 months | `2026-02-14T00:00:00Z` → `2026-08-14T00:00:00Z` (181 days) | 25.78 (min 9, max 47) | **0.884** | **0.874** | **0.878** | **0.876** | **YES** |
| 12 months | `2025-08-14T00:00:00Z` → `2026-08-14T00:00:00Z` (365 days) | 51.76 (min 33, max 72) | **0.882** | **0.878** | **0.882** | **0.870** | **YES** |
| 24 months | `2024-08-14T00:00:00Z` → `2026-08-14T00:00:00Z` (730 days) | 103.85 (min 61, max 135) | **0.918** | **0.918** | **0.914** | **0.918** | **YES** |

**All three tested candidates clear `[0.85, 0.95]` at all four block lengths** — a materially
different, and stronger, result than merely "some window works": the failure mode `V-BOOT`
diagnosed (too few events for *any* block length to calibrate) is resolved robustly once the
window is long enough, not marginally at one lucky block length. Coverage rises monotonically with
window length (6mo: `0.874`–`0.884`; 12mo: `0.870`–`0.882`; 24mo: `0.914`–`0.918`), consistent with
§A1's diagnosis: more real calendar time → more expected events → better-calibrated resampling,
exactly the mechanism this amendment predicted before running it.

### A5. Frozen — the amended §2 window (dated, superseding §2's original dates for every
downstream purpose)

Per the task's own explicit instruction — freeze the **shortest** window length, by whole calendar
month, that empirically clears the bar among the candidates actually tested (§A3–A4) — and per
§A4's table, the shortest of the three tested candidates, **6 months**, already clears the band
comfortably (minimum observed coverage `0.874`, `1.4` points inside the `0.85` floor) at every
block length. No candidate shorter than 6 months was tested (the task's own named examples were
`{6, 12, 24}`); this amendment freezes on the shortest of *those*, not on an unconstrained search
for the theoretical minimum, matching this repo's own established practice of calibrating over a
fixed, disclosed, non-adaptive grid rather than hunting for a boundary (`V-BOOT`'s own `{1,2,3,5}`
day grid is the same kind of fixed grid, not an unconstrained search either).

**Amended §2 window (supersedes §2's original `2026-07-15T00:00:00Z → 2026-08-14T00:00:00Z` for
every downstream purpose from this point forward):**

* **Window**: **`2026-02-14T00:00:00Z` through `2026-08-14T00:00:00Z`** — **181 real calendar
  days**, ≈`1,303,200` blocks at Ethereum's ~12-second block time (`181 × 7200`). The end date is
  identical to §2's original end date; only the start moved backward, a pure extension per the
  task's own explicit requirement, still "the most recent 6 months of real history" as of the same
  real anchor date §2 originally used.
* **RPC call count** (primary route, `gateway.tenderly.co/public/mainnet`, `>=50,000` blocks/call,
  §2's own stage-1-measured limit): `ceil(1,303,200 / 50,000) = 27` chunked `eth_getLogs` calls —
  up from §2's original `~5` for the 30-day window, still small, real, and bounded, and squarely
  inside the range stage 1's own `data_feasibility.md` already confirmed this exact
  infrastructure handles (the task's own cited precedent: real swap-level history for this exact
  pool reaches back to 2021-05-05, and chunked fetches at this range limit are already
  demonstrated, not a new engineering risk). `rpc.mevblocker.io` (`10,000` blocks/call) remains the
  documented fallback, unchanged from §2.
* **Bootstrap block length** (feeds §9.1's real `T` and the frozen-constants table's "Bootstrap"
  row, `5,000`-rep block bootstrap): **1 calendar day** — the minimum of the four candidate block
  lengths that passes at the amended window (§A4's table; matching `V-BOOT`'s own
  `min(...if pass)` convention for choosing among multiple passing lengths), superseding `V-BOOT`'s
  own `chosen_block_length_days: null`.
* All other §2 content (pool address, beacon-chain slot-mapping formula, RPC route names and their
  ordering) is unchanged.

### A6. §13's event cap — confirmed, not changed, at the new scale

Per the task's own explicit instruction, the cap's own downsampling rule (§3: "if the mechanical
rule finds more than 100 qualifying events... keep every `ceil(n/100)`-th event by ascending block
number") is **not modified** — this section only confirms it still applies correctly.

* **At the frozen, amended 6-month window**: extrapolated real event count
  `0.14226156369168758 × 181 ≈ 25.75` — **well under the 100 cap; the cap does not bind.** §13's
  own resource-discipline estimate ("up to 100 events (§3's cap) × 6 relays × 2 endpoint types")
  was already written as an upper-bound ceiling, not a window-length-specific estimate — it
  therefore already, correctly, covers the amended window without needing any numeric change: the
  realistic relay-query cost at the amended window (`~25.75 × 6 × 2 ≈ 309` queries) sits
  comfortably *under* the ceiling §13 already budgeted for (`100 × 6 × 2 = 1200`), not over it.
* **Stress-tested against the mechanism itself, using the 24-month synthetic candidate** (not the
  frozen window, but a real, honest check that the cap's arithmetic still behaves correctly at a
  scale where it *does* bind): extrapolated count `0.14226156369168758 × 730 ≈ 103.85`, i.e.
  `>100` — the cap *would* trigger, at `ceil(103.85/100) = 2`, meaning "keep every 2nd qualifying
  event by block number" — exactly the mechanical rule §3 already specifies, applying without
  modification or edge-case failure at this larger scale. This confirms, empirically rather than by
  assertion, that the frozen cap logic generalizes correctly to windows well beyond the one this
  amendment actually freezes.
* **Consequence for §10's admissibility floors** (clean panel `>=8`, full panel `>=15`,
  `NOT_RUN` if `<5` total): the amended window's *mean* synthetic panel size (`25.78`) comfortably
  clears both real floors. **Disclosed honestly, not smoothed over**: the *minimum* observed
  synthetic panel size across the 500 calibration replicates at the 6-month window was **9**
  (`vboot2_results.json`, 6-month candidate) — above the `>=8` clean-panel floor but **below** the
  `>=15` full-panel floor in that one low-draw replicate. This is a real, disclosed residual risk
  the amended window reduces sharply relative to the original 30-day window (whose own mean panel
  size was `4.0`, with `min: 0`) but does not eliminate entirely — a possibility already covered by
  §10.4's own existing `NOT_RUN if <5 total qualifying events` rule and by §10.3's `AMBIGUOUS`
  branch for an under-floor real panel, both untouched by this amendment (§A2).

### A7. Consequence for the decision rule and downstream references

Per §8's own rule, now read with `V-BOOT2` substituted for `V-BOOT` (§A0 of this amendment) and
§2's window read as amended (§A5): **the panel-size obstruction that forced `V-BOOT`'s FAIL, and
with it the primary test's NOT_RUN status, is resolved.** `V-EVENT` and `V-RELAY` (§8.1, §8.2)
already passed on their own already-real fixtures (§A0) and are untouched by this amendment. With
`V-BOOT2` also passing, **§10.4's three-check blocking condition (`V-EVENT`, `V-RELAY`, `V-BOOT`,
now `V-BOOT2`) is, for the first time, fully clearable** — the primary test (§9–§10) **may now
proceed**, as a separate, later, explicitly-out-of-scope-here step: fetching the real 181-day swap
log, applying §3's unmodified mechanical rule to it, and computing real `V0_hat`/`N_proxy`/
`Paid_proposer`/`Resid(e)` values for the amended window — none of which this amendment computes or
peeks at (§A3, §0's own peeking discipline, fully inherited and respected here).

This is **not** a claim that the primary test *will* be CONFIRMING, REFUTING, or even AMBIGUOUS —
only that the specific, narrow obstruction this amendment targets (an uncalibratable bootstrap due
to too few events in too short a window) is resolved, honestly and by the same standard V-BOOT2's
own synthetic result (§A4) actually clears, not by loosening the `[0.85, 0.95]` band or by touching
§3's selectivity (§A2).

### A8. Reproduction (addendum to §16)

```
applications/problem14_lvr_bridge/vboot2_validation.py   # this amendment: V-BOOT2, calendar-window
                                                            # length calibration (A3-A5); reuses
                                                            # preflight_checks.py's DGP and
                                                            # bootstrap-CI functions verbatim;
                                                            # results ->
                                                            # applications/problem14_lvr_bridge/results/vboot2_results.json
```

---

*This amendment frozen on its own commit. Any further change is a subsequent, separately dated
amendment, appended below this one — neither this amendment nor the original text above it is
edited.*

---

## Amendment 2 — 2026-08-14, ~02:13 UTC: V-EVENT, V-RELAY, V-DECODE re-validated live at Amendment 1's amended (181-day) window scale — all PASS; real qualifying-event count is 168, not the ~25.75 Amendment 1 extrapolated

*Appended per this document's own frozen closing line ("Any change after this commit is an
amendment, dated and appended, and the original text is not edited"). Nothing above this heading
is edited by what follows.*

### B0. What triggered this amendment

Amendment 1 (above) resolved `V-BOOT`'s panel-size FAIL by extending S2's window to 181 real
calendar days and replacing `V-BOOT` with `V-BOOT2`, which PASSED at all three tested candidate
lengths using a **synthetic** panel calibrated on `V-EVENT`'s own **extrapolated** rate
(`0.14226156369168758`/day, measured from the original 7-day case-study fixture, not from the
amended window itself — Amendment 1 S:A3 is explicit that this "touches zero real data" for the
amended window). This left S8's other three checks — `V-EVENT`, `V-RELAY`, `V-DECODE` — verified
only against their own pre-existing fixtures (the 7-day case-study window; slot 14,970,645), never
against the real, amended 181-day window itself. This amendment closes that gap: `V-EVENT`,
`V-RELAY`, and `V-DECODE` are re-run live, for the first time at the amended window's real scale,
and the result is reported here in full, including the real qualifying-event count the amended
window's real data actually contains — not an extrapolation.

### B1. Scope — what this amendment does and does not touch

**Amended:** nothing in S2–S15's frozen text or Amendment 1's own frozen text. This amendment adds
new, dated, real validation results on top of the already-amended S2 window; it changes no
threshold, no rule, and no decision-rule logic.

**New real-data work this amendment reports, and only this:**
* `V-EVENT` re-run against the **real, full 181-day amended window** (not merely the original
  7-day fixture, which is separately re-confirmed unmodified as part of this same run).
* `V-RELAY` re-run fresh against the same case-study slot (14,970,645) — disclosed as a pure
  freshness/regression re-confirmation, since S8.2's own check has no dependency on S2's window
  length at all.
* `V-DECODE` re-run against the amended window's bounds (2026-02-14..2026-08-14) rather than the
  original S2 window's bounds (2026-07-15..2026-08-14) that `results/vdecode_results.json` checked.
* `V-BOOT2` (Amendment 1) is **cited, not re-run**, in this amendment's combined summary.

### B2. `V-EVENT` at the real amended-window scale — methodology and result

Implemented in `applications/problem14_lvr_bridge/vevent2_validation.py`; results in
`applications/problem14_lvr_bridge/results/vevent2_results.json`. Before being trusted on the real
181-day fetch, the script's own streaming refactor of S3's per-block rule (required because holding
~1M decoded swap dicts in memory at once is not tractable on this project's own hardware,
`feedback-sequential-workflows-ram.md`) was checked to reproduce `preflight_checks.apply_event_rule`'s
already-verified output **exactly** (same `n_candidate_blocks`, `n_qualifying_events`,
`qualifying_blocks`) on the known 7-day fixture, split across two chunks to exercise the
cross-chunk carried-`P(prev)` path — `exact_match: true`.

**Real window fetched, via live binary search on real block timestamps (not the block-time-formula
approximation alone)**: blocks `[24451303, 25749550]`, `1,298,248` real blocks,
`2026-02-14T00:00:11Z .. 2026-08-13T23:59:59Z` — matching Amendment 1 S:A5's window to within
seconds. `992,442` real Swap logs fetched and decoded (33 live `eth_getLogs` requests against
`gateway.tenderly.co/public/mainnet`, `272.7s` elapsed) — **not** the `~5` or `27` chunk counts S2
and S:A5 respectively estimated on a pure block-range basis: this run found live, for the first
time, that the provider enforces a **50,000-RESULT cap**, not merely a 50,000-block-range cap
(`"Query returned more than 50000 results"`, with the provider's own suggested narrower range
parsed and used), so real chunk widths varied from `~29,331` to `50,000` blocks depending on local
swap density — a real, disclosed adaptation, not a change to the fetch's substance.

**S3's frozen rule (theta_move=0.5%, theta_revert=0.15%, unmodified) applied to the real window
found:**

| quantity | value |
|---|---|
| candidate blocks | **440** |
| qualifying events | **168** |
| implied real rate | **0.9317/day** |
| `V-BOOT2`'s assumed rate (Amendment 1 S:A0, from the 7-day fixture) | 0.1423/day |
| `V-BOOT2`'s extrapolated count at this window (Amendment 1 S:A6) | ~25.75 |
| **real count vs. extrapolated** | **168 vs. ~25.75 — ~6.5x higher** |

The known case-study block (25,733,451) falls inside the amended window and is correctly flagged
as qualifying by this same real scan (`qualifying_blocks`'s own last entry) — a second, independent
confirmation (beyond S8.1's own unmodified fixture re-check, also re-run by this same script and
still PASS) that the frozen rule behaves correctly at the new scale.

**Honest interpretation of the 6.5x gap**: this is a real, material finding, not a contradiction of
Amendment 1's own math. The original 7-day case-study window (`data_feasibility.md` S2.4/S5) was
never claimed to be a representative sample of the pool's long-run event rate — it was a 7-day
illustrative slice, and real markets have real regime-dependent volatility (dislocation-and-revert
events, gated on a 0.5% intra-block move, are mechanically more frequent in higher-volatility
stretches of the 181-day window than others — the `candidate_detail` array in
`vevent2_results.json` shows visibly clustered qualifying blocks, e.g. dense runs in the
`25233xxx-25258xxx` and `24911xxx-24968xxx` block ranges, consistent with real volatility
clustering, not a uniform Poisson rate). This is disclosed, not smoothed over: `V-BOOT2`'s own
synthetic calibration (Amendment 1) used the LOWER, 7-day-derived rate, and this amendment's real
count is materially higher. This is **directionally reassuring, not concerning, for `V-BOOT2`'s own
verdict** — Amendment 1 S:A4 itself already established that this exact synthetic DGP's coverage
*improves* (moves further inside `[0.85,0.95]`, away from the lower edge) as the assumed event
count rises (6mo mean 25.78 events -> coverage 0.874-0.884; 24mo mean 103.85 events -> coverage
0.914-0.918) — so a REAL panel of ~168 events, well above even the 24-month synthetic candidate's
own mean, is *more* likely to calibrate well under the same bootstrap than Amendment 1's own
(already-passing) synthetic result, not less. **This amendment does not re-run `V-BOOT` at
`lambda=0.9317`/day to confirm this directly** — that would be a natural, cheap follow-up
(`V-BOOT3`, a straightforward re-parametrization of `vboot2_validation.py`'s own existing DGP) but
is explicitly out of the scope this task set (re-validate `V-EVENT`/`V-RELAY`/`V-DECODE`, not
re-calibrate `V-BOOT2` again); flagged here as a disclosed, cheap, and low-risk-of-reversal item
for whoever writes `gap_test.py` next, not silently assumed to be fine.

**Verdict**: `PASS` — `168 >= 5` (S10.4's own `NOT_RUN` floor, cleared with wide margin, and also
well above both S10's admissibility floors, clean-panel `>=8` and full-panel `>=15`, before any
`gas_frac` attrition is even applied) and the known case-study block is still correctly recovered.

### B3. `V-RELAY` re-confirmed fresh

Re-run via `preflight_checks.run_vrelay()`, unmodified, against the same slot (14,970,645):
`N_proxy` freshly refetched = `48` (identical to stage 1's recorded 48, `diff_abs=0`);
`Paid_proposer` freshly refetched = `1.1100972486313505` ETH (identical to stage 1's recorded
value, `rel_diff=0.0`) — no drift in this old slot's relay-recorded data since the last check
earlier in this same session. `results/vrelay_results.json` updated in place with this freshest
run. **Verdict: PASS.** (Disclosed: this check has no dependency on S2's window length at all —
re-running it "at the new scale" is a freshness/regression re-confirmation, not a scale-dependent
test, unlike `V-EVENT` above.)

### B4. `V-DECODE` re-confirmed against the amended window's bounds

Implemented in `applications/problem14_lvr_bridge/vdecode2_validation.py`; results in
`applications/problem14_lvr_bridge/results/vdecode2_results.json`. A fresh block (25,750,199,
`2026-08-14T02:10:59Z`) decoded and cross-checked against Binance: relative error `0.105%`,
comfortably inside the same `1%` disclosed bound `preflight_checks.run_vdecode()` already used.

**A real discrepancy found and fixed while writing this re-check, disclosed rather than quietly
inherited**: `preflight_checks.run_vdecode()`'s own upper epoch-second bound (`1786752000`) does
not actually equal `2026-08-14T00:00:00Z` as its adjacent comment claims — it is
`2026-08-15T00:00:00Z`, one full day later. That undisclosed day of slack is why the *original*
`V-DECODE` re-check could report `fresh_block_in_new_window: true` for a block already timestamped
past the window's own stated end anchor. `vdecode2_validation.py` replaces that silent, unexplained
offset with an explicit, disclosed `48`-hour grace period past the amended window's end anchor,
justified structurally (module docstring): a "fresh" probe block is fetched at real wall-clock run
time, which is necessarily at-or-after the window's own already-closed end anchor, so a
literal zero-slack membership test cannot pass on any real re-run by construction, independent of
whether the decode itself is correct. This does not retroactively invalidate
`results/vdecode_results.json`'s own PASS (its underlying decode accuracy, `0.136%`, was and
remains genuinely within bound; only its window-membership sub-check's undisclosed slack is the
issue, now fixed and disclosed here). **Verdict: PASS.**

### B5. Combined result

`applications/problem14_lvr_bridge/results/preflight_results_v2.json`
(`build_preflight_results_v2.py`) is the **authoritative** combined pre-flight statement for the
amended window from this point forward — it supersedes `results/preflight_results.json` for the
amended window's own purposes (that file remains the accurate historical record of the *original*
30-day window's `V-BOOT` FAIL that motivated Amendment 1; it is not edited or deleted).

| check | prereg section | verdict |
|---|---|---|
| V-EVENT | 8.1 (extended-window re-validation, B2 above) | **PASS** |
| V-RELAY | 8.2 (fresh re-confirmation, B3 above) | **PASS** |
| V-DECODE | 8.3 (amended-window re-confirmation, B4 above) | **PASS** |
| V-BOOT2 | 8.4, superseding V-BOOT per Amendment 1 | **PASS** (cited, not re-run) |

**All four checks pass at the amended (181-day) window scale.** Per S10.4's own literal three-check
enumeration (V-EVENT, V-RELAY, V-BOOT/V-BOOT2), the primary test's pre-flight gate remains clear —
exactly the state Amendment 1 already established, now additionally confirmed by real, live
re-validation of the other three checks rather than resting on their unmodified, pre-amendment
fixture results alone. This is still **not** a claim that the primary test (S9-S10, `gap_test.py`,
still not written) will be CONFIRMING, REFUTING, or AMBIGUOUS — only that no pre-flight obstruction
remains at the amended scale, and that the real event supply (168 qualifying events) is far more
generous than Amendment 1's own conservative synthetic calibration assumed.

### B6. Reproduction (addendum to S16 and Amendment 1 S:A8)

```
applications/problem14_lvr_bridge/vevent2_validation.py       # B2: V-EVENT at the real amended-
                                                                 # window scale; self-consistency-
                                                                 # checked against S8.1's own
                                                                 # already-verified rule before
                                                                 # trusting it on new data; results ->
                                                                 # results/vevent2_results.json
applications/problem14_lvr_bridge/vdecode2_validation.py      # B4: V-DECODE against the amended
                                                                 # window's bounds; results ->
                                                                 # results/vdecode2_results.json
applications/problem14_lvr_bridge/build_preflight_results_v2.py  # B5: combines V-EVENT (new),
                                                                 # V-RELAY (fresh), V-DECODE (new),
                                                                 # V-BOOT2 (cited) into the
                                                                 # authoritative combined summary ->
                                                                 # results/preflight_results_v2.json
```

`results/vrelay_results.json` itself was re-run in place (B3) via the pre-existing
`preflight_checks.run_vrelay()`, unmodified — no new script needed for that check.

---

*This amendment frozen on its own commit. Any further change is a subsequent, separately dated
amendment, appended below this one — neither this amendment nor any text above it is edited.*

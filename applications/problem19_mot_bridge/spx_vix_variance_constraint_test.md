# Problem 19, applied bridge — round 3: does a real VIX quote tighten the SPX cliquet bound?

**Status: IN PROGRESS (skeleton committed early, per the round's output-management brief).**

Branch `applications/problem19-vix-logcontract-cost`, off round 2's
`applications/problem19-weekly-calendar` (tip `b748fb4`).

---

## 0. What this round does, in outline

Round 1 priced a 4-leg monthly SPX cliquet model-free from four real SPX marginals and got
`[-1.246%, +6.682%]` of notional — 9.06× a naive Black–Scholes estimate. Round 2 **refuted** the
hypothesis that more SPX marginals narrow that: the width grows like `sqrt(n_legs)` and a
confound-free refinement test found adding SPX slices changes the cliquet bound by `0`, with
forward-variance-type payoffs the single exception (`~4%`). Round 2's own closing recommendation
was therefore to test a **different kind** of information. This round does that, with real CBOE
VIX option quotes.

Sections filled in as the round proceeds:

1. §1 The identity, exactly, and the formulation decision (the piece the previous attempt got wrong)
2. §2 Date alignment: which VIX expiry, which SPX legs
3. §3 The VIX-implied law of the conditional log-contract
4. §4 The LP with the auxiliary state coordinate
5. §5 Feasibility: is the joint SPX/VIX problem solvable at all?
6. §6 The bound, side by side with rounds 1–2
7. §7 Sanity checks
8. §8 Honest audit
9. §9 Verdict

---

## 1. The identity, exactly, and the formulation decision

*(to be written)*

## 2. Date alignment

*(to be written)*

## 3. The VIX-implied law

*(to be written)*

## 4. The LP

*(to be written)*

## 5. Feasibility

*(to be written)*

## 6. The bound

*(to be written)*

## 7. Sanity checks

*(to be written)*

## 8. Honest audit

*(to be written)*

## 9. Verdict

*(to be written)*

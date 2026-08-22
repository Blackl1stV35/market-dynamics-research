# Data provenance

Real, free, **unauthenticated** delayed-quote snapshots of the full CBOE SPX and VIX option chains,
pulled by a scouting pass on 2026-08-22 and committed here verbatim so the whole result is
reproducible from inside the repo.

| file | content |
|---|---|
| `spx_cboe_raw.json` | full raw chain response, `_SPX`. 30,320 contracts (roots `SPX`, `SPXW`), 56 expiries with a future expiry date. Snapshot stamp `2026-08-22 06:39:10`; underlying `^SPX` at 7674.3701; last underlying trade `2026-08-21T16:14:59`. |
| `vix_cboe_raw.json` | full raw chain response, VIX. 1,400 contracts (roots `VIX`, `VIXW`), 12 future expiries. Snapshot stamp `2026-08-22 03:44:38`; VIX at 15.13. |
| `spx_sample_near_money.csv` | 3,820-row convenience extract the scouting pass produced: root-`SPX` contracts within ±10% of spot only. **Not used by this round's pipeline** — the ±10% window is far too narrow for Breeden–Litzenberger, so every script here reads the raw JSON. |
| `vix_sample_near_money.csv` | same, VIX, 0.6×–1.8× spot, 592 rows. Also unused. |

## Endpoint and authentication

The endpoint is CBOE's public delayed-quotes JSON feed. It is unauthenticated: no API key, token, or
credential of any kind was used, and none appears in these files. Verified by scanning both JSONs
and every script in this directory for `api[_-]?key|token|passcode|secret|rpa_[a-z0-9]|rvb-|crn`
(case-insensitive) — zero matches, and zero occurrences of `http` anywhere in either JSON. The
records contain only market data fields: `option` (OCC symbol), `bid`/`ask`/sizes, `iv`, the greeks,
`open_interest`, `volume`, `theo`, OHLC, `last_trade_price`/`last_trade_time`, `prev_day_close`.

## What this snapshot is and is not

It is a **weekend snapshot** — the pull stamp is Saturday 2026-08-22 and the last underlying trade is
Friday 2026-08-21 16:14:59. `p19b_inspect.py` establishes that the `bid`/`ask` fields nevertheless
carry Friday's genuine closing two-sided market rather than stale zeros: 96–100% of listed contracts
are two-sided from two weeks out, with median relative spreads under 1% beyond three months, and the
only mostly-dead expiry is 2026-08-21, which had already expired. See `../spx_first_test.md` §1.

It is **one snapshot of one index**. Nothing here supports any claim about stability across dates,
regimes, or underlyings.

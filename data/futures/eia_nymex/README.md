# Per-contract NYMEX settlement prices (front + second contract), free source

**What this is.** For four NYMEX (CME Group) energy futures, the *official daily
settlement price of the nearest-to-expiry contract* and, as a **separate series**, the
*official daily settlement price of the second-nearest contract*, on the same dates.
At any date `t`, `c1[t]` and `c2[t]` are **two different, simultaneously trading
contracts** — so `c2[t] - c1[t]` is a genuine calendar spread, not a splice artifact.
This is exactly the data the round-1 attempt (`applications/futures_execution/attempt1.md`)
could not obtain and was parked for lack of.

## Provenance

| field | value |
|---|---|
| Publisher | U.S. Energy Information Administration (EIA), Petroleum & Natural Gas Navigator |
| Original source | NYMEX / CME Group official daily settlements (EIA republishes them) |
| Access | plain HTTP, no API key, no registration, no rate limit |
| Licence | U.S. Government work, public domain |
| Downloaded | 2026-08-04 |
| Series end | **2024-04-05** — EIA states "Futures prices after April 5, 2024, are not available"; the NYMEX price feed was discontinued at EIA. Everything before that date remains published. |

Download URLs (exactly as fetched):

```
CL c1  https://www.eia.gov/dnav/pet/hist_xls/RCLC1d.xls                    (series RCLC1)
CL c2  https://www.eia.gov/dnav/pet/hist_xls/RCLC2d.xls                    (series RCLC2)
CL c3  https://www.eia.gov/dnav/pet/hist_xls/RCLC3d.xls                    (series RCLC3)
HO c1  https://www.eia.gov/dnav/pet/hist_xls/EER_EPD2F_PE1_Y35NY_DPGd.xls
HO c2  https://www.eia.gov/dnav/pet/hist_xls/EER_EPD2F_PE2_Y35NY_DPGd.xls
RB c1  https://www.eia.gov/dnav/pet/hist_xls/EER_EPMRR_PE1_Y35NY_DPGd.xls
RB c2  https://www.eia.gov/dnav/pet/hist_xls/EER_EPMRR_PE2_Y35NY_DPGd.xls
NG c1  https://www.eia.gov/dnav/ng/hist_xls/RNGC1d.xls                     (series RNGC1)
NG c2  https://www.eia.gov/dnav/ng/hist_xls/RNGC2d.xls                     (series RNGC2)
```

Build script: `applications/futures_execution/round2_build_data.py`.

## Coverage

| inst | contract | units | rows | span | roll events (last trading days) |
|---|---|---|---|---|---|
| CL | NYMEX Light Sweet Crude (WTI), 1000 bbl | $/bbl | 9857 | 1985-01-02 .. 2024-04-05 | 471 |
| HO | NY Harbor ULSD / No.2 heating oil, 42000 gal | $/gal | 7559 | 1994-02-02 .. 2024-04-05 | 362 |
| RB | NY Harbor RBOB gasoline, 42000 gal | $/gal | 4644 | 2005-10-03 .. 2024-04-05 | 222 |
| NG | Henry Hub natural gas, 10000 MMBtu | $/MMBtu | 7591 | 1994-01-13 .. 2024-04-05 | 363 |

All four roll **monthly**, so the requirement of "20–30 historical roll events" is exceeded
by more than an order of magnitude (1418 roll events in total).

## Verification performed (`qc_report.json`)

**1. Known-value spot checks against independently famous public settlements — all exact:**

| date | field | expected (public record) | in file |
|---|---|---|---|
| 2020-04-20 | CL c1 | **−37.63** (CLK20, the negative-price settlement) | −37.63 |
| 2020-04-20 | CL c2 | **20.43** (CLM20 same day) | 20.43 |
| 2020-04-21 | CL c1 | **10.01** (CLK20 final settlement, its last trading day) | 10.01 |
| 2008-07-11 | CL c1 | **145.08** (record-high WTI settlement) | 145.08 |
| 2016-02-11 | CL c1 | **26.21** (2016 cycle low) | 26.21 |

The 2020-04-20 pair alone establishes the two central provenance facts at once: the file
carries **settlement** prices (the negative print was a settlement, not a close), and c1 and
c2 are **different contracts on the same day** (−37.63 vs 20.43 — a $58 spread between May
and June WTI).

**2. Proof that c1/c2 are two separate contract series with a known handover date.**
The last trading day (LTD) of the front contract is computed independently from the CME
rulebook rule on each instrument's own trading calendar (CL: 3 business days before the
25th of the preceding month; NG: 3 business days before the 1st of the delivery month;
HO/RB: last business day of the preceding month). On the trading day *after* a true LTD
the `c1` series must jump by (approximately) the calendar spread, because it now quotes
what was the `c2` contract. Regressing `gap = c1[e+1] − c1[e]` on `spread = c2[e] − c1[e]`:

| inst | slope at computed LTD | R² | slope at control (non-LTD) days | R² |
|---|---|---|---|---|
| CL | **1.000** | 0.460 | −0.002 | 0.000 |
| HO | **0.883** | 0.600 | −0.164 | 0.022 |
| RB | **1.027** | 0.763 | 0.004 | 0.000 |
| NG | **0.860** | 0.568 | 0.058 | 0.004 |

Slope ≈ 1 exactly at the computed LTDs and ≈ 0 everywhere else. If `c1` and `c2` were the
same spliced series, or if the LTD calendar were wrong, this would not happen. (HO/NG
slopes slightly below 1 indicate a small number of holiday-shifted LTDs; the analysis
NaNs out the change on every computed handover day, so a mis-dated handover only costs
events, it cannot inject a splice.)

**3. Continuity / completeness.** Fraction of consecutive-row calendar gaps > 5 days:
≤ 0.0001 for all four (max gap 7 days, i.e. holiday weekends). No interpolation, no
forward-fill; rows where either c1 or c2 is missing are dropped.

## File format

`{CL,HO,RB,NG}.csv`, one row per trading day:

- `date` — trading date
- `c1` — settlement of the nearest-to-expiry contract ($ per unit)
- `c2` — settlement of the second-nearest contract
- `c3` — (CL only) third-nearest
- `is_ltd` — True on the front contract's last trading day
- `is_handover` — True on the first day the c1/c2 labels refer to the *next* pair; the
  change `b_t − b_{t−1}` on this day is a splice and is NaN'd by the analysis
- `spread` — `c2 − c1`, the calendar spread used as the analysis observable `b_t`
- `bdom` — 1-based trading-day-of-month index on this instrument's own calendar

## What this data does NOT contain

Per-contract **volume and open interest**. EIA republishes prices only. The roll-size
regressor needed for hypothesis H4 therefore has to come from elsewhere (CFTC
Commitments of Traders, weekly, free) and is a coarser proxy than per-leg volume.

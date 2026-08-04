# CFTC Commitments of Traders — energy roll-size proxy (for T4 / H4)

Free, public-domain, no key. Fetched 2026-08-04 from the CFTC "Historical Compressed"
archive (Disaggregated, **futures-only**):

```
https://www.cftc.gov/files/dea/history/fut_disagg_txt_hist_2006_2016.zip
https://www.cftc.gov/files/dea/history/fut_disagg_txt_{2017..2024}.zip
```

`cot_energy.csv` extracts, for the four NYMEX instruments used in the round-2 test:

| column | meaning |
|---|---|
| `inst` | CL / HO / RB / NG |
| `date` | `Report_Date_as_YYYY-MM-DD` (Tuesday-dated weekly report) |
| `swap_long` | `Swap_Positions_Long_All` — swap-dealer gross long, the standard public proxy for commodity-index inventory that has to be rolled |
| `oi` | `Open_Interest_All` |

Market names matched: `CRUDE OIL, LIGHT SWEET - NEW YORK MERCANTILE EXCHANGE`,
`NATURAL GAS - NEW YORK MERCANTILE EXCHANGE`,
`GASOLINE BLENDSTOCK (RBOB) - NEW YORK MERCANTILE EXCHANGE`, and the heating-oil
variants. 2998 rows, 2006-06 → 2024.

**Known limitation, and it is decisive for T4:** this is *weekly, aggregate, whole-curve*
positioning, not per-contract roll volume. It measures the size of the index book, not
the size of the roll actually executed in the window. The resulting elasticity estimates
have confidence intervals covering 0, 0.5 and 1 simultaneously (see
`applications/futures_execution/results_round2/t4_and_eras.json`), i.e. the proxy is too
coarse to discriminate linear (zeta≈1) from square-root (zeta≈0.5) impact scaling. Per-leg
daily volume/open interest — which no free source carries — is what H4 actually needs.

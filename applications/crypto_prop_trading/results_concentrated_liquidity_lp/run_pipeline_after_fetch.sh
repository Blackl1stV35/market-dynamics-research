#!/bin/bash
# Post-fetch pipeline for the primary pool: wait for the verified fetch to finish (consolidate runs inside it),
# then build the compact table, sample real gas prices + Aave v2 rates over the FULL span, and run the primary.
# Usage: bash run_pipeline_after_fetch.sh [extra --pools list]
set -u
cd /d/market-dynamics-research/applications/crypto_prop_trading
S=paper_candidate_concentrated_liquidity_optimal_range_lp.py
LOG=/d/market-dynamics-research/data/uniswap_v3_lp/fetch_USDC_WETH_005.log
OUT=results_concentrated_liquidity_lp/pipeline.log
echo "[pipeline] start $(date -u +%FT%TZ)" >> $OUT
while ! grep -q "^\[consolidate USDC_WETH_005\]" $LOG; do
  if tail -1 $LOG | grep -q "^EXIT [1-9]"; then echo "[pipeline] fetch exited with error" >> $OUT; exit 1; fi
  sleep 30
done
echo "[pipeline] fetch+consolidate done $(date -u +%FT%TZ)" >> $OUT
python $S --table USDC_WETH_005 >> $OUT 2>&1 || exit 1
python $S --fees >> $OUT 2>&1 || exit 1
python $S --aave >> $OUT 2>&1 || exit 1
echo "[pipeline] running primary $(date -u +%FT%TZ)" >> $OUT
python $S --run --pools USDC_WETH_005 > results_concentrated_liquidity_lp/run_primary.out 2>&1
echo "[pipeline] primary done $(date -u +%FT%TZ) exit $?" >> $OUT

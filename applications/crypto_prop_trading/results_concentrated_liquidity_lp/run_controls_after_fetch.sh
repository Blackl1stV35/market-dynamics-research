#!/bin/bash
# Control-pool pipeline: chain the remaining verified fetches so at most ~5 workers hit the RPC at once, build their
# tables (they need the PRIMARY table for the ETH/USD leg), then run the three control pools into *_controls outputs.
set -u
cd /d/market-dynamics-research/applications/crypto_prop_trading
S=paper_candidate_concentrated_liquidity_optimal_range_lp.py
D=/d/market-dynamics-research/data/uniswap_v3_lp
OUT=results_concentrated_liquidity_lp/pipeline_controls.log
HEAD=25929241
echo "[controls] start $(date -u +%FT%TZ)" >> $OUT
# 1. USDC_USDT_001 starts when WBTC_WETH_030 has consolidated
until grep -q "^\[consolidate WBTC_WETH_030\]" $D/fetch_WBTC_WETH_030.log; do sleep 30; done
echo "[controls] WBTC done $(date -u +%FT%TZ); starting USDC_USDT_001" >> $OUT
(python $S --fetch USDC_USDT_001 --workers 2 --head $HEAD >> $D/fetch_USDC_USDT_001.log 2>&1; echo "EXIT $?" >> $D/fetch_USDC_USDT_001.log) &
# 2. USDC_WETH_030 starts when the primary has consolidated
until tail -n +16 $D/fetch_USDC_WETH_005.log | grep -q "^\[consolidate USDC_WETH_005\]"; do sleep 30; done
echo "[controls] primary done $(date -u +%FT%TZ); starting USDC_WETH_030" >> $OUT
(python $S --fetch USDC_WETH_030 --workers 3 --head $HEAD >> $D/fetch_USDC_WETH_030.log 2>&1; echo "EXIT $?" >> $D/fetch_USDC_WETH_030.log) &
wait
echo "[controls] all fetches finished $(date -u +%FT%TZ)" >> $OUT
for k in USDC_USDT_001 USDC_WETH_030; do
  grep -q "^\[consolidate $k\]" $D/fetch_$k.log || { echo "[controls] $k fetch did not consolidate" >> $OUT; }
done
# 3. wait for the primary table (built by the primary pipeline), then build the control tables
until [ -f $D/USDC_WETH_005/table/meta.json ]; do sleep 30; done
for k in WBTC_WETH_030 USDC_USDT_001 USDC_WETH_030; do
  if grep -q "^\[consolidate $k\]" $D/fetch_$k.log; then python $S --table $k >> $OUT 2>&1; fi
done
# 4. wait for the primary run to finish (RAM: one simulation at a time), then run the controls
until grep -q "primary done" results_concentrated_liquidity_lp/pipeline.log; do sleep 30; done
POOLS=""
for k in USDC_WETH_030 WBTC_WETH_030 USDC_USDT_001; do
  if [ -f $D/$k/table/meta.json ]; then POOLS="$POOLS,$k"; fi
done
POOLS=${POOLS#,}
echo "[controls] running controls: $POOLS $(date -u +%FT%TZ)" >> $OUT
python $S --run --pools $POOLS --out _controls > results_concentrated_liquidity_lp/run_controls.out 2>&1
echo "[controls] controls done $(date -u +%FT%TZ) exit $?" >> $OUT

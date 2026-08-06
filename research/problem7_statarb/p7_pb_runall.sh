#!/bin/sh
# Run the null simulations to completion (restarting on a transient failure --
# the run is checkpointed to JSONL and resumes where it stopped), then the
# primary read-out, the diagnostics, the robustness arms and the table renderer.
cd "$(dirname "$0")/../.."
R=applications/problem7_statarb_perpbasis/results
i=0
while [ ! -f "$R/pb_null_N4ah.json" ] && [ $i -lt 12 ]; do
  i=$((i+1))
  echo "=== nulls attempt $i ==="
  P7PB_PROCS=${P7PB_PROCS:-3} python research/problem7_statarb/p7_pb_nulls.py \
      >> "$R/pb_nulls.log" 2>&1 || echo "  (nulls exited non-zero; resuming)"
done
if [ ! -f "$R/pb_null_N4ah.json" ]; then echo "NULLS INCOMPLETE"; exit 1; fi
echo "=== N2b (not pre-registered) ==="
P7PB_PROCS=${P7PB_PROCS:-3} python research/problem7_statarb/p7_pb_null_n2b.py \
    > "$R/pb_null_n2b.log" 2>&1 || echo "  (N2b failed)"
echo "=== main ==="
python research/problem7_statarb/p7_pb_main.py > "$R/pb_main.log" 2>&1
echo "=== diagnostics ==="
python research/problem7_statarb/p7_pb_diagnostics.py > "$R/pb_diagnostics.log" 2>&1
echo "=== robustness ==="
python research/problem7_statarb/p7_pb_robustness.py > "$R/pb_robustness.log" 2>&1
echo "=== report ==="
python research/problem7_statarb/p7_pb_report.py > "$R/pb_report.md" 2>&1
echo "ALL DONE"

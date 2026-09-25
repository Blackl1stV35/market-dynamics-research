#!/bin/bash
# waits for the endpoint-fix rerun queue to finish, then runs the remaining scripts (still one python at a time)
cd "$(dirname "$0")"
until grep -q ALL_DONE logs/rerun_progress.log; do sleep 20; done
for s in p29_13_theta_pm_and_width_heuristic p29_14_meanfield_logit_sign_scan p29_15_threshold_payoffs_upset_hunt; do
  echo "=== $s $(date +%T)" >> logs/rerun_progress.log
  python -u $s.py > logs/$s.log 2>&1
  echo "exit $? $(date +%T)" >> logs/rerun_progress.log
done
echo ALL_DONE_2 >> logs/rerun_progress.log

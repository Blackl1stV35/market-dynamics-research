#!/bin/bash
cd "$(dirname "$0")"
# wait until script 13 has finished (its exit line appears)
until grep -A1 "p29_13_theta_pm" logs/rerun_progress.log | grep -q "^exit"; do sleep 8; done
for s in p29_18_verify_largeN_counterexample p29_17_exact_logit_two_channel_law p29_16_survey_logit_numbers_search; do
  echo "=== $s $(date +%T)" >> logs/rerun_progress.log
  python -u $s.py > logs/$s.log 2>&1
  echo "exit $? $(date +%T)" >> logs/rerun_progress.log
done
echo ALL_DONE_3 >> logs/rerun_progress.log

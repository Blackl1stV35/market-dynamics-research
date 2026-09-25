#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALL_DONE_2 logs/rerun_progress.log; do sleep 15; done
for s in p29_13_theta_pm_and_width_heuristic p29_17_exact_logit_two_channel_law p29_16_survey_logit_numbers_search; do
  echo "=== $s $(date +%T)" >> logs/rerun_progress.log
  python -u $s.py > logs/$s.log 2>&1
  echo "exit $? $(date +%T)" >> logs/rerun_progress.log
done
echo ALL_DONE_3 >> logs/rerun_progress.log

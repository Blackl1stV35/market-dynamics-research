#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALL_DONE_3 logs/rerun_progress.log; do sleep 10; done
echo "=== p29_19_upset_in_smooth_families_and_derivative_formula $(date +%T)" >> logs/rerun_progress.log
python -u p29_19_upset_in_smooth_families_and_derivative_formula.py > logs/p29_19_upset_in_smooth_families_and_derivative_formula.log 2>&1
echo "exit $? $(date +%T)" >> logs/rerun_progress.log
echo ALL_DONE_4 >> logs/rerun_progress.log

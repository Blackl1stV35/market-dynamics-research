#!/bin/bash
# Sequential rerun (one python at a time) of every script that used the F_of endpoint fallback, after the endpoint bug fix.
cd "$(dirname "$0")"
for s in p29_04_thmB_sign p29_03_lemma_D_only_and_monotonicity_hunt p29_03b_monotone_recross_hunt p29_03c_F_decrease_hunt p29_12_conjM_F_decrease_targeted p29_05_logit_families p29_07_peano_kernel_and_bounds p29_10_conjM_fixed_z_and_convention_overlap p29_09_adv2_attack; do
  echo "=== $s $(date +%T)" >> logs/rerun_progress.log
  python -u $s.py > logs/$s.log 2>&1
  echo "exit $? $(date +%T)" >> logs/rerun_progress.log
done
echo ALL_DONE >> logs/rerun_progress.log

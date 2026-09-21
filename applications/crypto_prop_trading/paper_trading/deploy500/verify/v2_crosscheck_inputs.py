#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v2: compare my independently parsed inputs (inputs_indep.npz) with the feed crypto_500.build_feed() builds
from the engine's loaders (read-only import).  Prints max abs / rel differences."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D500 = os.path.dirname(HERE)
sys.path.insert(0, D500)
import crypto_500 as c5   # noqa: E402  (import only; main() is not run)

F = c5.build_feed()
Z = np.load(os.path.join(HERE, "inputs_indep.npz"))
out = {}
out["T_engine"], out["T_mine"] = F["T"], int(len(Z["ts"]))
out["dates_equal"] = bool(F["dates"][0] == str(np.datetime_as_string(np.datetime64(int(Z["ts"][0]), "s"), unit="D")))
out["ts_equal"] = bool(np.array_equal(np.array(F["ts"]), Z["ts"]))
for k, mine in (("D", Z["D"]), ("GM", Z["GM"]), ("PX", Z["PX"])):
    eng = np.array(F[k], float)
    out[k + "_max_rel_diff"] = float(np.max(np.abs(eng - mine) / np.maximum(np.abs(eng), 1e-12)))
eng = np.array(F["FU"], float)
out["FU_vs_FA_max_abs_diff_excluding_last_row"] = float(np.nanmax(np.abs(eng[:-1] - Z["FA"][:-1])))
out["FU_vs_FB_max_abs_diff_excluding_last_row"] = float(np.nanmax(np.abs(eng[:-1] - Z["FB"][:-1])))
out["FU_vs_FB_days_differing_gt_1e-9"] = int((np.abs(eng[:-1] - Z["FB"][:-1]) > 1e-9).any(axis=1).sum())
out["FU_vs_FA_days_differing_gt_1e-9"] = int((np.abs(eng[:-1] - Z["FA"][:-1]) > 1e-9).any(axis=1).sum())
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, "inputs_crosscheck.json"), "w"), indent=1)

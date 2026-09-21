#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v8: GM entry/exit rate ee(capital, pool set) from the engine's formula (paper.ee_rate_for, market_params.json cache), for the ladder grid.
This is the only place the engine formula is called; the ledger itself is v3_ledger."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D500 = os.path.dirname(HERE)
sys.path.insert(0, D500)
import crypto_500 as c5   # noqa: E402

PARAMS = c5.pdlp.fetch_market_params()
c5.PARAMS = PARAMS
grid = sorted(set([float(round(x)) for x in np.geomspace(100, 250000, 161)] + [250.0, 500.0, 1000.0, 2000.0, 5000.0, 10000.0, 25000.0, 50000.0, 100000.0, 250000.0]
                  + [434.0, 707.0, 2648.0, 400.0, 420.0, 450.0, 650.0, 700.0, 750.0, 2400.0, 2900.0, 3000.0]))
tab = {}
for sname, pools in c5.SETS.items():
    tab[sname] = {str(int(c)): float(c5.paper.ee_rate_for(PARAMS, pools, c)) for c in grid}
json.dump(dict(grid=grid, ee=tab), open(os.path.join(HERE, "ee_table.json"), "w"), indent=1)
for sname in tab:
    print(sname, {k: round(tab[sname][k] * 1e4, 3) for k in ("100", "434", "500", "707", "2648", "5000", "250000")})

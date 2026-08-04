r"""
EXPLORATORY — NOT PRE-REGISTERED. Read the caveats in cost_model_test.md §5 before
using any number this produces.

Under the corrected column reading the sign of the per-direction edge flips: buys
carry the (small) positive edge and sells do not. "Trade only the long side" is
therefore the obvious next question — and it is exactly the kind of post-hoc subgroup
this program's own discipline says to distrust, doubly so because the buy-side stop
was already widened 1.4x (commit 8ff0d12) in response to the artefact this stage
identifies, i.e. the long subgroup is the one that was previously tuned.

It is computed and reported anyway, against the same F1/F2/F3 gates, because
suppressing the one cut that might survive would be the dishonest option.

Usage: python exploratory_longonly.py SYMBOL
"""
import gc
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import exec_sim              # noqa: E402
import spread_model as sm    # noqa: E402
from cost_model_test import (JOBS, block_bootstrap_p, daily_series,  # noqa: E402
                             session_masks, summarise, usdjpy_lookup_factory)


def run(sym):
    bars_p, sigs_p = JOBS[sym]
    model = sm.SpreadModel(sym)
    sigs = exec_sim.load_signals(sigs_p)
    out = {"symbol": sym, "note": "EXPLORATORY, not pre-registered"}
    for labels in ("as_is", "corrected"):
        bars = exec_sim.load_bars(bars_p, labels=labels)
        keys = (bars[0].astype("datetime64[m]").astype(np.int64) +
                date(1970, 1, 1).toordinal() * 1440)
        spread = model.spread_for_keys(keys)
        comm = sm.commission_series(sym, keys, bars[3],
                                    usdjpy_lookup_factory() if sym == "GBPJPY" else None)
        tr = exec_sim.simulate(bars, sigs, spread=spread)
        buy = tr["dir"] > 0
        c = comm[tr["entry_bi"]]
        blk = {}
        for side, msk in (("long_only", buy), ("short_only", ~buy)):
            blk[side] = {
                "T0": summarise(tr["entry_t"][msk], tr["pnl_px"][msk], with_boot=True),
                "T1": summarise(tr["entry_t"][msk], (tr["pnl_px"] - c)[msk], with_boot=True),
                "frac_of_book": float(msk.mean())}
            # pre-registered session variants applied within the subgroup
            masks = session_masks(keys, tr)
            blk[side]["T1_by_session"] = {
                s: summarise(tr["entry_t"][msk & m], (tr["pnl_px"] - c)[msk & m])
                for s, m in masks.items()}
        out[labels] = blk
        del bars, tr, spread, comm
        gc.collect()
        print(f"  {sym} {labels} long T1 PF "
              f"{out[labels]['long_only']['T1']['profit_factor']:.4f}", flush=True)
    return out


if __name__ == "__main__":
    sym = sys.argv[1]
    r = run(sym)
    Path(__file__).with_name(f"exploratory_longonly_{sym}.json").write_text(json.dumps(r, indent=1))
    print("saved", sym)

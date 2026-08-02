"""Post-hoc data-integrity diagnostic (run AFTER the pre-registered test; see attempt1.md).

Prints the event-aligned mean daily basis change and mean volume by trading-day offset
around each real anchor, split by era. This is what identified:
  - ES=F: vendor switch AT expiry (offset 0): volume collapses into offset -1 then jumps;
    mean db spikes +18bp (pre-2016) / +31bp (2016+) at offset 0 = calendar-spread splice.
  - GC=F: near-zero volume at almost all offsets -> Yahoo tracks the thin SPOT-MONTH
    contract, not the active front; the series cannot see roll flow at all.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import load_basis, real_anchor_indices, ERA_CUT  # noqa: E402

for asset in ("ES", "GC"):
    b, vol = load_basis(asset)
    idx = b.index
    db = b.diff().to_numpy()
    v = vol.to_numpy(float)
    anchors = np.array([i for i in real_anchor_indices(asset, idx) if 80 <= i < len(b) - 10])
    offs = np.arange(-8, 7)
    for era_mask, lab in [(idx[anchors] < ERA_CUT, "pre2016"),
                          (idx[anchors] >= ERA_CUT, "2016+")]:
        aa = anchors[np.array(era_mask)]
        M = db[aa[:, None] + offs[None, :]] * 1e4
        Vm = v[aa[:, None] + offs[None, :]]
        print(f"{asset} {lab} (n={len(aa)}) mean db by offset (bp) / mean volume (k):")
        print("  off:", " ".join(f"{o:+d}".rjust(6) for o in offs))
        print("  db :", " ".join(f"{x:6.1f}" for x in np.nanmean(M, 0)))
        print("  vol:", " ".join(f"{x/1e3:6.0f}" for x in np.nanmean(Vm, 0)))

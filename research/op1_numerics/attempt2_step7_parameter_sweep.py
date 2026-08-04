# Step 7: how much of the empirically plausible parameter box of attempt-1's model
# suffers masking?  (Direction (b): bound the limitation, don't just exhibit it.)
#
# Sweep the full model over (kappa_f, tau_f, tau_G, kappa_v, tau_m) and record, for
# each interior theta-band, whether A(l) carries the band's sign at the band's
# log-centre.  Report the masked fraction and where masking lives.

import json, os, itertools
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel, make_model

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

NM = 2 ** 14 + 1
M = np.linspace(-46.0, 46.0, NM)
H = M[1] - M[0]
SIMP = np.ones(NM); SIMP[1:-1:2] = 4.0; SIMP[2:-1:2] = 2.0; SIMP *= H / 3.0
DIFF = np.arange(-(NM - 1), NM) * H
NTAB = N_kernel(DIFF)


def shift(j):
    return NTAB[(NM - 1) - j: (2 * NM - 1) - j]


GRID = dict(
    kf=[0.15, 0.25, 0.35, 0.45, 0.55, 0.65],
    tau_f=[125.0, 250.0, 500.0],
    tau_G=[10.0, 20.0, 40.0],
    kv=[0.5, 1.0, 2.0],
    tau_m=[2.0, 5.0],
)
keys = list(GRID)
rows = []
for combo in itertools.product(*[GRID[k] for k in keys]):
    cfg = dict(zip(keys, combo))
    cfg = dict(tau_m=cfg["tau_m"], tau_G=cfg["tau_G"], tau_c=4.0 * cfg["tau_G"],
               kf=cfg["kf"], tau_f=cfg["tau_f"], kv=cfg["kv"],
               tau_v=10.0 * cfg["tau_f"], variant="B")
    # stability (Routh-Hurwitz, attempt1 5.1)
    if not (cfg["kf"] < 1 + cfg["kv"] and
            cfg["kf"] < 1 + cfg["tau_f"] / cfg["tau_v"]
            + cfg["kv"] * cfg["tau_f"] / cfg["tau_v"]):
        continue
    S = make_model(**cfg)["S_r"]
    sig = S(np.exp(M))
    th = -np.gradient(np.log(sig), M)
    dsig = np.gradient(sig, M)
    sel = (M > -14) & (M < 8)
    ms, ths = M[sel], th[sel]
    roots = sorted(0.5 * (ms[i] + ms[i - 1]) for i in range(1, len(ths))
                   if ths[i - 1] * ths[i] < 0)
    if len(roots) != 3:
        rows.append(dict(cfg=cfg, n_theta_roots=len(roots), bands=[]))
        continue
    edges = [-np.inf] + roots + [np.inf]
    bands = []
    for j in range(len(edges) - 1):
        b1, b2 = edges[j], edges[j + 1]
        if not (np.isfinite(b1) and np.isfinite(b2)):
            continue
        inb = (M > b1) & (M < b2)
        c = 0.5 * (b1 + b2)
        k = int(np.argmin(np.abs(M - c)))
        Nw = shift(k)
        sgn = 1 if np.mean(th[inb]) > 0 else -1
        r_in = float(np.dot(SIMP, np.where(inb, np.abs(dsig), 0.0) * Nw))
        r_out = float(np.dot(SIMP, np.where(inb, 0.0, np.abs(dsig)) * Nw))
        A = -exp(-c) * float(np.dot(SIMP, dsig * Nw))
        bands.append(dict(kind="momentum" if sgn > 0 else "reversal",
                          width=float(b2 - b1), share_pass=bool(r_in > r_out),
                          A_correct=bool(np.sign(A) == sgn),
                          horizon=float(exp(-c))))
    rows.append(dict(cfg=cfg, n_theta_roots=3, bands=bands))

full = [r for r in rows if r["n_theta_roots"] == 3]
masked_cfgs = [r for r in full if any(not b["A_correct"] for b in r["bands"])]
by_kind = {}
for r in full:
    for b in r["bands"]:
        d = by_kind.setdefault(b["kind"], dict(n=0, masked=0, widths_masked=[],
                                               widths_visible=[]))
        d["n"] += 1
        if not b["A_correct"]:
            d["masked"] += 1
            d["widths_masked"].append(b["width"])
        else:
            d["widths_visible"].append(b["width"])

agree = sum(1 for r in full for b in r["bands"] if b["share_pass"] == b["A_correct"])
tot = sum(1 for r in full for b in r["bands"])

OUT["sweep_size"] = dict(configs_stable=len(rows), configs_with_3_theta_roots=len(full),
                         interior_bands=tot)
OUT["criterion_agreement"] = dict(agree=agree, total=tot, rate=agree / tot)
OUT["masked_config_fraction"] = len(masked_cfgs) / len(full)
OUT["by_band_kind"] = {k: dict(n=v["n"], masked=v["masked"],
                               masked_rate=v["masked"] / v["n"],
                               mean_width_masked=(float(np.mean(v["widths_masked"]))
                                                  if v["widths_masked"] else None),
                               max_width_masked=(float(np.max(v["widths_masked"]))
                                                 if v["widths_masked"] else None),
                               min_width_visible=(float(np.min(v["widths_visible"]))
                                                  if v["widths_visible"] else None))
                       for k, v in by_kind.items()}
# where does masking live?
prof = {}
for r in masked_cfgs:
    for kk in ["kf", "tau_G", "tau_f", "kv", "tau_m"]:
        prof.setdefault(kk, {}).setdefault(r["cfg"][kk], 0)
        prof[kk][r["cfg"][kk]] += 1
allp = {}
for r in full:
    for kk in ["kf", "tau_G", "tau_f", "kv", "tau_m"]:
        allp.setdefault(kk, {}).setdefault(r["cfg"][kk], 0)
        allp[kk][r["cfg"][kk]] += 1
OUT["masking_rate_by_parameter"] = {
    kk: {str(v): prof.get(kk, {}).get(v, 0) / allp[kk][v] for v in sorted(allp[kk])}
    for kk in allp}
OUT["rows"] = rows

print(json.dumps({k: v for k, v in OUT.items() if k != "rows"}, indent=2))
with open(os.path.join(HERE, "attempt2_step7_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)

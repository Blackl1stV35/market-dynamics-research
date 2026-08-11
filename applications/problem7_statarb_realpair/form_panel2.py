"""
Final gate arithmetic and panel formation, on screening data only.

Includes V5: the null distribution of the standardised beta-stability statistic
Z_beta under exact Model M (so its threshold is measured, not chosen).
"""
import json
import os
from collections import Counter

import numpy as np

from synthetic_validation import ols_beta, simulate

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "results")
G1_g, G3_g = 10.758257848201532, 197.129138132965
NB = 3


def z_beta_null(rng, kappa=0.00142, nb=6519, reps=3000, chunk=150):
    """Z_beta = sd(beta_k, k=1..3)/mean(sd_pred) on exact Model M, chi = 0."""
    zs = []
    done = 0
    while done < reps:
        k = min(chunk, reps - done)
        X, PB = simulate(rng, k, nb * NB, kappa, 1.0, 1.0, 0.0)
        bs, sp = [], []
        for j in range(NB):
            xb = PB[:, j * nb:(j + 1) * nb]
            yb = X[:, j * nb:(j + 1) * nb]
            b = ols_beta(yb, xb)
            r = yb - b[:, None] * xb
            s = r.std(axis=1, ddof=1)
            sB = np.diff(xb, axis=1).std(axis=1, ddof=1)
            rho = np.clip((r[:, 1:] * r[:, :-1]).sum(1) / (r * r).sum(1), 1e-9,
                          1 - 1e-12)
            kb = -np.log(rho)
            bs.append(b)
            sp.append(s * np.sqrt(2 * G1_g) / (sB * np.sqrt(kb) * nb))
        bs = np.stack(bs)
        sp = np.stack(sp)
        zs.append(bs.std(axis=0, ddof=1) / sp.mean(axis=0))
        done += k
    z = np.concatenate(zs)
    return dict(med=float(np.median(z)), q90=float(np.quantile(z, .90)),
                q95=float(np.quantile(z, .95)), q99=float(np.quantile(z, .99)),
                reps=int(z.size))


def main():
    rng = np.random.default_rng(20260811 + 5)
    v5 = z_beta_null(rng)
    print("V5 Z_beta null under exact Model M:", v5, flush=True)
    THR = round(v5["q95"], 2)

    rows = json.load(open(os.path.join(OUTD, "screen2.json")))
    old = {(r["A"], r["B"]): r for r in
           json.load(open(os.path.join(OUTD, "screen_all_pairs.json")))}
    T730 = 730 * 24
    fails = Counter()
    ok = []
    for r in rows:
        o = old[(r["A"], r["B"])]
        f = []
        if r["eg_p"] > 0.01:
            f.append("G1")
        if o["adfB_p"] <= 0.10:
            f.append("G1b")
        if o["drift_tn"] > 1.5:
            f.append("G1c")
        if o["corr_u"] < 0.97:
            f.append("G4")
        if r["kappa_mle"] * T730 < 12:
            f.append("G5")
        if r["z_beta"] > THR:
            f.append("G6")
        r["fail"] = f
        for x in f:
            fails[x] += 1
        if not f:
            ok.append(r)
    print(f"\n{len(rows)} pairs screened; fail counts {dict(fails)}")
    print(f"{len(ok)} pass all moment-arm gates (Z_beta threshold {THR})")

    def stratum(r):
        c2 = r["chi"] ** 2
        return 0 if c2 < 0.05 else (1 if c2 < 0.20 else 2)

    for st in (0, 1, 2):
        print(f"  stratum {st}: {sum(1 for r in ok if stratum(r)==st)}")
    panel, used = [], set()
    for st in (0, 1, 2):
        take = 0
        for r in sorted([x for x in ok if stratum(x) == st], key=lambda x: x["eg_t"]):
            if take >= 2:
                break
            if r["A"] in used or r["B"] in used:
                continue
            panel.append(r)
            used.update([r["A"], r["B"]])
            take += 1
    panel.sort(key=lambda r: r["chi"] ** 2)
    print(f"\nPANEL ({len(panel)}):")
    print("| pair | EG t | EG p | beta | s | HL (d) | chi | chi^2 | Theta@730d | "
          "Z_beta | drift t | corr(u,dx) | c@T2 |")
    for r in panel:
        o = old[(r["A"], r["B"])]
        print(f"| {r['A'][:-4]}/{r['B'][:-4]} | {r['eg_t']:.2f} | {r['eg_p']:.4f} | "
              f"{r['beta']:.3f} | {r['s']*100:.1f}% | {r['hl_mle_h']/24:.1f} | "
              f"{r['chi']:+.3f} | {r['chi']**2:.3f} | "
              f"{r['kappa_mle']*T730:.1f} | {r['z_beta']:.2f} | "
              f"{o['drift_tn']:.2f} | {o['corr_u']:.4f} | "
              f"{2*0.00075*(1+abs(r['beta']))/r['s']:.4f} |")
    c2 = [r["chi"] ** 2 for r in panel]
    print(f"\nchi^2 range = {max(c2)-min(c2):.3f} (gate: >= 0.15)")
    json.dump(dict(v5=v5, threshold=THR, n_pass=len(ok), fails=dict(fails),
                   panel=[{k: v for k, v in r.items() if k != "ladder"}
                          for r in panel]),
              open(os.path.join(OUTD, "panel_final.json"), "w"), indent=1)


if __name__ == "__main__":
    main()

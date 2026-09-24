"""Problem 27 summary chart (reads only results/*.json)."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda f: json.load(open(os.path.join(HERE, "results", f)))

e4 = R("p27_exp4_exponent_table.json")
e1 = R("p27_exp1_two_point_exact.json")
e5 = R("p27_exp5_pooling_family_value.json")
rd = R("p27_real_data_check.json")

C = dict(lb="#1b6ca8", H="#d98324", R="#b5443a", ok="#2f7d4f", grey="#666666")
fig, ax = plt.subplots(2, 2, figsize=(12.5, 8.6), dpi=140)
fig.suptitle("Problem 27 -- heavy-tailed, regime-switching bandits with unknown scale: what is proved, what is open", fontsize=12.5, y=0.995)

# (1) exponent bookkeeping, eps = 1 and eps = 0.5
a = ax[0, 0]
for e, ls in (("1.0", "-"), ("0.5", "--")):
    rows = [r for r in e4["exponents"][e] if "beta" in r]
    b = [r["beta"] for r in rows]
    a.plot(b, [r["LB"] for r in rows], ls, color=C["lb"], lw=2, label=f"lower bound (Thm 1), eps={e}")
    a.plot(b, [r["H"] for r in rows], ls, color=C["H"], lw=1.8, label=f"oracle-restart rate H, eps={e}")
    a.plot(b, [r["R"] for r in rows], ls, color=C["R"], lw=2, label=f"proved upper bound (Thm 2), eps={e}")
a.set_xlabel("beta  (Upsilon = T^beta switches)")
a.set_ylabel("exponent of T in the normalised regret")
a.set_title("Proved sandwich: exponents of T", fontsize=10.5)
a.legend(fontsize=7, frameon=False, loc="lower right")
a.grid(alpha=0.25)

# (2) exact two-point value vs theorem bound
a = ax[0, 1]
for e, col in ((1.0, C["lb"]), (0.5, C["H"]), (0.25, C["R"])):
    rows = [r for r in e1["theorem_1a"] if r["eps"] == e]
    T = [r["T"] for r in rows]
    a.loglog(T, [r["F2pt_exact"] for r in rows], "o-", color=col, label=f"exact two-point value, eps={e}")
    a.loglog(T, [r["closed_form_bound"] for r in rows], "s--", color=col, alpha=0.55, label="closed-form bound (Thm 1a)")
a.set_xlabel("horizon T")
a.set_ylabel("normalised regret")
a.set_title("Thm 1(a): exact minimax value on the proof's two instances\nlies 7-9x above the closed-form bound", fontsize=10.5)
a.legend(fontsize=7, frameon=False)
a.grid(alpha=0.25, which="both")

# (3) pooling-learner value on the hidden-event family
a = ax[1, 0]
for e, col in ((1.0, C["lb"]), (0.5, C["H"])):
    rows = [r for r in e5 if r["eps"] == e and r["L"] == 20000]
    m = [r["m"] for r in rows]
    a.semilogx(m, [r["V_over_max_lb_terms"] for r in rows], "o-", color=col, label=f"V / max(T^d, known-scale term), eps={e}")
    a.semilogx(m, [r["V_over_H"] for r in rows], "s--", color=col, alpha=0.6, label=f"V / H-rate, eps={e}")
a.axhline(0, color="k", lw=0.5)
a.set_ylim(0, 0.8)
a.set_xlabel("number of epochs m = Upsilon + 1  (L = 20000)")
a.set_ylabel("ratio")
a.set_title("Barrier certificate: on the hidden-rare-event family the pooling\nlearner stays ~0.4-0.5 x max(lower-bound terms); H-rate is not forced", fontsize=10.5)
a.legend(fontsize=7, frameon=False)
a.grid(alpha=0.25)

# (4) real data: scale and Hill by year
a = ax[1, 1]
for name, col in (("XAUUSD", C["lb"]), ("BTCUSDT", C["H"])):
    yrs = rd[name]["years"]
    x = [int(y["regime"]) for y in yrs]
    sc = np.array([y["scale_e0.5"] for y in yrs])
    a.plot(x, sc / np.median(sc), "o-", color=col, label=f"{name}: moment scale (1.5-th moment) / median year")
a.set_xlabel("calendar year (hourly returns; 2026 partial)")
a.set_ylabel("scale relative to median year")
a2 = a.twinx()
for name, col in (("XAUUSD", C["lb"]), ("BTCUSDT", C["H"])):
    yrs = rd[name]["years"]
    x = [int(y["regime"]) for y in yrs]
    a2.plot(x, [y["hill_5pct"] for y in yrs], "s:", color=col, alpha=0.7)
a2.set_ylabel("Hill tail index of |r| (dotted)")
a.set_title("Real data: moment scale drifts ~2-2.5x across years;\nHill index 2.1-3.0 (heterogeneity Q=17 (df 6), 30 (df 8))", fontsize=10.5)
a.legend(fontsize=7, frameon=False, loc="upper left")
a.grid(alpha=0.25)

fig.tight_layout(rect=(0, 0, 1, 0.97))
fig.savefig(os.path.join(HERE, "p27_summary_2026-09-25.png"))
print("saved")

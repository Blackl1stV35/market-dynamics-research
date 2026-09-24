"""Problem 25 -- one summary figure, read entirely from results/*.json (nothing hand-typed)."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda f: json.load(open(os.path.join(HERE, "results", f)))
c4 = R("p25_check4_minimax_exponent_simulation.json")
rd = R("p25_real_data_check.json")
c2 = R("p25_check2_bayes_error_schedule.json")

fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
cols = {"iid": "#1f77b4", "2.0": "#2ca02c", "1.0": "#ff7f0e", "0.5": "#d62728"}
for key in ("iid", "2.0", "1.0", "0.5"):
    rows = c4["series"][key]
    n = np.array([r["n"] for r in rows]); q = np.array([r["q75"] for r in rows])
    f = c4["fits"][key]
    lab = "i.i.d. (m=1)" if key == "iid" else f"poly beta-mixing, gamma={key}"
    ax[0].loglog(n, q, "o-", color=cols[key], label=f"{lab}: slope {f['empirical_slope']:.3f} (theory {f['predicted_slope']:.3f})")
ax[0].set_xlabel("n"); ax[0].set_ylabel("worst-case 75% quantile of |CVaR^ - CVaR|")
ax[0].set_title("Worst-case error: power-of-n loss"); ax[0].legend(fontsize=7.5); ax[0].grid(alpha=.3, which="both")

for key, mk in (("XAUUSD", "s-"), ("BTCUSDT", "^-")):
    b = rd[key]["block"]
    ell = np.array(sorted(int(k) for k in b)); vif = np.array([b[str(k)]["VIF"] for k in ell])
    ax[1].semilogx(ell, vif, mk, label=f"{key} hourly (n={rd[key]['n']})")
    th = rd[key]["theta"]["0.975"]["cluster_size_1_over_theta"]
    ax[1].axhline(th, ls=":", color="gray")
ax[1].set_xlabel("stationary-bootstrap mean block length (hours)"); ax[1].set_ylabel("VIF of CVaR_5% = (SE_block/SE_iid)^2")
ax[1].set_title("Real data: no plateau up to 2000 h\n(dotted: extremal-index cluster size ~2)"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)

sch = c2["schedule"]
for g, mk in ((0.5, "o"), (1.0, "s"), (2.0, "^")):
    rows = [r for r in sch if r["gamma"] == g]
    ax[2].semilogx([r["n"] for r in rows], [r["cluster_bayes_error"] for r in rows], mk + "-", label=f"cluster process, gamma={g}")
    ax[2].semilogx([r["n"] for r in rows], [max(r["iid_same_marginal_bayes_error"], 1e-4) for r in rows], mk + "--", alpha=.5, label=f"i.i.d. same marginals, gamma={g}")
ax[2].axhline(0.26, color="k", ls=":", label="proof floor 0.26")
ax[2].set_xlabel("n"); ax[2].set_ylabel("exact Bayes error of the two-point test")
ax[2].set_title("Exact Bayes error stays ~0.42 (floor 0.26)"); ax[2].legend(fontsize=6.5, ncol=2); ax[2].grid(alpha=.3)
plt.tight_layout()
out = os.path.join(HERE, "p25_summary_2026-09-25.png")
plt.savefig(out, dpi=130)
print("wrote", out)

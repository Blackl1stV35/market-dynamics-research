"""Summary chart for problem 26 (reads results/*.json only)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = os.path.join(os.path.dirname(__file__), "results")
fig, ax = plt.subplots(1, 3, figsize=(16.5, 4.9))

# (a) SGD-R: simulation vs exact vs Theorem-A bound
d = json.load(open(os.path.join(R, "p26_exp2_sgd_regret.json")))
cols = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#8c564b"]
for (name, r), c in zip(d["results"].items(), cols):
    k = np.array([row["k"] for row in r["rows"]], float)
    ax[0].plot(k, [row["exact_cum"] for row in r["rows"]], color=c, lw=1.6, label=name.replace("_lam1", ""))
    ax[0].plot(k, [row["sim_cum"] for row in r["rows"]], "o", color=c, ms=3, alpha=0.7)
    ax[0].plot(k, [row["thmA_bound"] for row in r["rows"]], "--", color=c, lw=0.8, alpha=0.6)
ax[0].set_xscale("log"); ax[0].set_yscale("log")
ax[0].set_xlabel("episodes K"); ax[0].set_ylabel("cumulative regret")
ax[0].set_title("(a) SGD-R: exact recursion (line), 300-replicate simulation (dots),\nTheorem-A bound (dashed). Linear in ln K.", fontsize=9)
ax[0].legend(fontsize=6.5, loc="upper left")

# (b) Bayes regret of four learners vs the rigorous lower bound (sigma_tau = 0.1, K = 1e5)
d = json.load(open(os.path.join(R, "p26_exp3b_bayes_simulation_sig0.1_seed779.json")))
for name, c in zip(d["algs"], ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e"]):
    rows = d["algs"][name]["rows"]
    k = np.array([r["k"] for r in rows], float)
    ax[1].plot(k, [r["cum"] for r in rows], color=c, lw=1.6, label=name)
k = np.array([r["k"] for r in d["algs"]["SGD-R"]["rows"]], float)
ax[1].plot(k, [r["LB"] for r in d["algs"]["SGD-R"]["rows"]], "k--", lw=1.4, label="Theorem-B lower bound")
ax[1].set_xscale("log"); ax[1].set_yscale("log")
ax[1].set_xlabel("episodes K"); ax[1].set_ylabel("Bayes cumulative regret")
ax[1].set_title("(b) Obizhaeva-Wang, a~cos^2 on [0.6,0.8]: nonparametric SGD-R vs parametric\nlearners vs proved lower bound (sigma_tau=0.1, 200 replicates)", fontsize=9)
ax[1].legend(fontsize=7)

# (c) dimension scaling of the SGD-R constant
d = json.load(open(os.path.join(R, "p26_exp4_dimension_scaling.json")))
for eps, c, lab in ((0.05, "#1f77b4", "temporary impact eps=0.05 (g0=eps/tau+lam)"), (0.0, "#d62728", "pure Obizhaeva-Wang (eps=0)")):
    rows = [r for r in d["rows"] if r["eps"] == eps]
    ax[2].plot([r["m"] for r in rows], [r["c_asym"] for r in rows], "o-", color=c, label=lab)
ax[2].axhline(d["rows"][0]["sigma2T2_over_12eps"], color="#1f77b4", ls=":", label="sigma^2 T^2/(12 eps)")
ax[2].set_xscale("log", base=2); ax[2].set_yscale("log")
ax[2].set_xlabel("number of slices m"); ax[2].set_ylabel("asymptotic regret constant c_SGD (per ln K)")
ax[2].set_title("(c) The SGD-R constant is dimension-free with temporary impact,\ngrows ~ m^2 for pure OW (T=1, sigma=1)", fontsize=9)
ax[2].legend(fontsize=7)
plt.tight_layout()
out = os.path.join(R, "p26_summary_2026-09-25.png")
plt.savefig(out, dpi=130)
print(out)

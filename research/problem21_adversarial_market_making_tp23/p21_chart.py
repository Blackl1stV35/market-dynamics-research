"""Summary chart: ETP vs CR-ETP (small burn-in) log-log regret, for the two cleanest
contrasting instances (beta22__constant: bounded-recurrence, and beta22__ramp:
one-shot monotonic drift), plus ETP vs CR-ETP-safe on the same two instances."""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(__file__)
with open(os.path.join(HERE, "results", "p21_comparison.json")) as f:
    comp = json.load(f)
with open(os.path.join(HERE, "results", "p21_safe_comparison.json")) as f:
    safe = json.load(f)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

for ax, key, title in [
    (axes[0], "beta22__constant", "Constant $M_t$"),
    (axes[1], "beta22__ramp", "Linear-ramp $M_t$ (heavy-tailed, benchmark-confounded)"),
]:
    d = comp[key]
    ds = safe[key]
    T = np.array(d["T_values"])
    ax.plot(T, d["etp_mean_regret"], "o-", color="#333333", label="ETP (published)")
    ax.plot(T, d["cr_etp_mean_regret"], "s-", color="#2166ac",
             label=f"CR-ETP, small burn-in (slope={d['cr_etp_loglog_slope']:.2f})")
    ax.plot(T, ds["cr_etp_safe_mean_regret"], "^--", color="#7fbf7b",
             label=f"CR-ETP-safe, ETP's own burn-in (slope={ds['cr_etp_safe_loglog_slope']:.2f})")
    ax.axhline(0, color="gray", lw=0.5)
    ax.set_xscale("log")
    yv = np.array(d["etp_mean_regret"] + d["cr_etp_mean_regret"] + ds["cr_etp_safe_mean_regret"])
    if np.all(yv[np.isfinite(yv)] > 0):
        ax.set_yscale("log")
    ax.set_xlabel("T")
    ax.set_ylabel("mean regret")
    ax.set_title(title + f"\nETP fitted slope={d['etp_loglog_slope']:.2f} (theory: 2/3=0.667)")
    ax.legend(fontsize=8)

# CORRECTION 2026-09-25 (independent referee round): the original suptitle read "ETP's own
# T^{2/3} burn-in is a design choice, not a universal floor", which over-read 6-seed numerics
# as a proof about rates. Retitled to say only what the plot shows.
fig.suptitle("Problem 21: ETP vs CR-ETP, 6 seeds. Fitted slopes are finite-T local slopes, not proved rates")
fig.tight_layout()
out = os.path.join(HERE, "..", "problem21_etp_vs_cretp_2026-09-24.png")
out = os.path.abspath(out)
fig.savefig(out, dpi=140)
print("saved", out)

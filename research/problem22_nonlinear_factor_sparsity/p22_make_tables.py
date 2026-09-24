"""Generate markdown tables from Experiment 2/3 JSON results, to avoid any
hand-transcription of numbers into the note (project convention)."""
import json
import numpy as np

with open("results/p22_exp2_ae_gauge.json") as f:
    e2 = json.load(f)

print("### Experiment 2 table\n")
print("| N | PCA mse (mean) | PCA contam median (across seeds) | AE mse (mean) | "
      "AE contam median (across seeds) | AE contam range (min-max across seeds) | "
      "AE / PCA contam ratio |")
print("|---|---|---|---|---|---|---|")
for N, entry in e2["by_N"].items():
    pca_mse = np.mean([r["mse"] for r in entry["pca"]])
    pca_contam = np.median([r["contam"]["median"] for r in entry["pca"]])
    ae_mse = np.mean([r["mse"] for r in entry["ae"]])
    ae_contams = [r["contam"]["median"] for r in entry["ae"]]
    ae_contam_med = np.median(ae_contams)
    ratio = ae_contam_med / pca_contam if pca_contam > 0 else float("nan")
    print(f"| {N} | {pca_mse:.4f} | {pca_contam:.4f} | {ae_mse:.4f} | {ae_contam_med:.4f} | "
          f"{min(ae_contams):.4f} - {max(ae_contams):.4f} | {ratio:.2f}x |")

print("\nRaw AE contamination values per seed by N:")
for N, entry in e2["by_N"].items():
    vals = [r["contam"]["median"] for r in entry["ae"]]
    print(f"  N={N}: {[round(v,4) for v in vals]}")

print("\nAlignment correlation quality (max |corr| per AE bottleneck coord with its matched true factor):")
for N, entry in e2["by_N"].items():
    for i, r in enumerate(entry["ae"]):
        corr = np.array(r["align_corr"])
        perm = r["perm"]
        matched = [abs(corr[k, perm[k]]) for k in range(2)]
        print(f"  N={N} seed={i}: matched |corr| = {[round(m,3) for m in matched]}")

try:
    with open("results/p22_exp3_whitening_sweep.json") as f:
        e3 = json.load(f)
    print("\n\n### Experiment 3 table\n")
    print("| delta | mse (mean) | whitening residual (mean) | nonlinear share of variance (mean) | "
          "contam median (across seeds) | contam range |")
    print("|---|---|---|---|---|---|")
    for delta, runs in e3["by_delta"].items():
        mse = np.mean([r["mse"] for r in runs])
        wh = np.mean([r["wh_resid"] for r in runs])
        nls = np.mean([r["nl_share"] for r in runs])
        contams = [r["contam"]["median"] for r in runs]
        print(f"| {delta} | {mse:.4f} | {wh:.4f} | {nls:.4f} | {np.median(contams):.4f} | "
              f"{min(contams):.4f} - {max(contams):.4f} |")
except FileNotFoundError:
    print("\n(Experiment 3 not yet run)")

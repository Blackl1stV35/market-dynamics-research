"""
Resource arithmetic for the synthetic-market-transport survey (problem 8, design stage).

Everything here is closed-form bookkeeping -- no model is trained. It exists so that every
number quoted in `papers/synthetic_market_transport_survey.md` is reproducible rather than
asserted. Run: python p8_resource_arithmetic.py

Machine constants are the ones given in the commissioning brief (measured on the actual box,
not re-derived here):
    CPU  : AMD Ryzen 5 5500U, 6 cores
    RAM  : 7.3 GB total system RAM
    GPU  : NVIDIA GTX 1650 mobile, 4 GB VRAM
GTX 1650 (TU117) reference specs, desktop part: 896 CUDA cores, 1665 MHz boost,
3.0 TFLOP/s FP32, 6.0 TFLOP/s FP16 (128 dedicated FP16 cores/SM, NO tensor cores),
4 GB GDDR5 on a 128-bit bus = 128 GB/s. The mobile part is within ~10-15% of this.
"""

GB = 1024.0**3
MB = 1024.0**2

# ---------------------------------------------------------------- machine
VRAM_GB = 4.0
VRAM_USABLE_GB = 3.6          # after CUDA context + fragmentation
RAM_GB = 7.3
RAM_USABLE_GB = 5.5           # after OS / browser / editor
PEAK_FP32 = 2.8e12            # mobile part, conservative
UTIL_CONV = 0.30              # realistic utilisation, small 1-D convs, no tensor cores
EFF_FLOPS = PEAK_FP32 * UTIL_CONV
BW = 128e9                    # GB/s memory bandwidth
BW_EFF = 0.70 * BW            # achievable fraction on strided statevector kernels


def banner(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# ------------------------------------------------- 1. quantum simulation ceilings
banner("1. QUANTUM SIMULATION CEILINGS  (pure state vs density matrix)")
print(f"{'n':>4} {'statevec c64':>14} {'statevec c128':>15} {'density c64':>16} {'density c128':>16}")
for n in (10, 12, 13, 14, 15, 16, 20, 24, 26, 27, 28, 29):
    sv64 = 8 * 2**n
    sv128 = 16 * 2**n
    dm64 = 8 * 4**n
    dm128 = 16 * 4**n

    def fmt(b):
        if b < MB:
            return f"{b/1024:.1f} KB"
        if b < GB:
            return f"{b/MB:.1f} MB"
        if b < 1024 * GB:
            return f"{b/GB:.2f} GB"
        return f"{b/GB/1024:.2f} TB"

    print(f"{n:>4} {fmt(sv64):>14} {fmt(sv128):>15} {fmt(dm64):>16} {fmt(dm128):>16}")

print()
print("Ceilings (one working copy + one scratch buffer of equal size):")
for label, cap in (("4 GB VRAM (3.6 usable)", VRAM_USABLE_GB), ("7.3 GB RAM (5.5 usable)", RAM_USABLE_GB)):
    for dtype, w in (("complex64", 8), ("complex128", 16)):
        nsv = max(n for n in range(1, 40) if 2 * w * 2**n <= cap * GB)
        ndm = max(n for n in range(1, 40) if 2 * w * 4**n <= cap * GB)
        print(f"  {label:<24} {dtype:<11} statevector n<={nsv:<3} density-matrix n<={ndm}")


# ------------------------------------------------- 2. gate cost / training cost
banner("2. STATEVECTOR GATE COST AND QCBM TRAINING COST (bandwidth-bound)")
print("Each 1-/2-qubit gate streams the whole statevector once in, once out.")
print(f"Effective bandwidth assumed: {BW_EFF/1e9:.0f} GB/s\n")
print(f"{'n':>4} {'gate (ms)':>11} {'circuit L=5 (s)':>17} {'adjoint grad (s)':>18} {'2000 steps (h)':>16} {'param-shift 2000 steps':>24}")
for n in (12, 16, 20, 22, 24, 26):
    state_bytes = 8 * 2**n
    t_gate = 2 * state_bytes / BW_EFF
    L = 5
    n_params = 3 * n * L
    n_gates = L * (3 * n + (n - 1))          # 3 rotations/qubit/layer + ring of CNOTs
    t_circ = n_gates * t_gate
    t_adj = 3.0 * t_circ                      # adjoint diff ~ 3x a forward pass
    t_ps = 2 * n_params * t_circ              # parameter-shift: 2|theta| circuit evals
    print(f"{n:>4} {t_gate*1e3:>11.3f} {t_circ:>17.3f} {t_adj:>18.3f} "
          f"{t_adj*2000/3600:>16.2f} {t_ps*2000/3600:>21.1f} h")


# ------------------------------------------------- 3. exact classical RBM gradient
banner("3. THE CLASSICAL RBM NEGATIVE PHASE IS EXACT AT THIS SCALE")
print("Z = sum_h exp(b.h) * prod_i (1 + exp(a_i + (Wh)_i))   ->  2^{n_h} * n_v flops")
nv = 64
for nh in (10, 14, 20, 25, 28, 30):
    flops = (2.0**nh) * nv
    print(f"  n_v={nv} n_h={nh:>3}: {flops:.3e} flop -> {flops/EFF_FLOPS*1e3:9.3f} ms/exact-gradient "
          f"({'FEASIBLE' if flops/EFF_FLOPS < 1.0 else 'too slow'})")
print("\n=> for n_h <~ 25 there is NO intractable sampling problem for a quantum sampler to solve.")
print("   The locally-simulable QBM ceiling (n<=13-14 total units) sits far BELOW that line.")


# ------------------------------------------------- 4. classical generator budget
banner("4. CLASSICAL CONDITIONAL GENERATOR: MEMORY AND COMPUTE BUDGET")
C, K, LAYERS, T = 128, 3, 24, 300
params = LAYERS * K * C * C + 2 * C * 8 + 4 * C * C
fwd = LAYERS * 2 * T * K * C * C
train = 3.0 * fwd
print(f"  dilated-TCN backbone: C={C}, k={K}, layers={LAYERS}, seq T={T}")
print(f"  parameters                 : {params/1e6:.2f} M")
print(f"  fp32 weights + Adam states  : {params*4*4/MB:.0f} MB")
print(f"  activations, batch 128      : {128*T*C*LAYERS*4/MB:.0f} MB")
print(f"  => peak VRAM well under 1.5 GB; 4 GB is NOT the binding constraint")
print(f"  forward  FLOP/sample        : {fwd/1e9:.3f} GFLOP")
print(f"  fwd+bwd  FLOP/sample        : {train/1e9:.3f} GFLOP")
print(f"  effective throughput        : {EFF_FLOPS/train:.0f} training-samples/s "
      f"(at {EFF_FLOPS/1e12:.2f} TFLOP/s effective)")

WIN_PER_EPOCH, EPOCHS = 60_000, 100
t_run = WIN_PER_EPOCH * EPOCHS * train / EFF_FLOPS
print(f"\n  one training run ({EPOCHS} epochs x {WIN_PER_EPOCH:,} windows): {t_run/3600:.2f} h")

FOLDS, SEEDS, GPU_ARMS = 6, 5, 2
n_runs = FOLDS * SEEDS * GPU_ARMS
print(f"  protocol = {FOLDS} walk-forward folds x {SEEDS} seeds x {GPU_ARMS} GPU-heavy arms = {n_runs} runs")
print(f"  training total              : {n_runs*t_run/3600:.0f} GPU-h")

EVENTS, PATHS, STEPS = 6_200, 256, 8
t_sample = EVENTS * PATHS * STEPS * fwd / EFF_FLOPS
print(f"\n  OOS sampling per fold-seed  : {EVENTS:,} events x {PATHS} paths x {STEPS} solver steps "
      f"= {t_sample/3600:.2f} h")
print(f"  sampling total ({FOLDS*SEEDS} fold-seeds): {FOLDS*SEEDS*t_sample/3600:.0f} GPU-h")
total = (n_runs * t_run + FOLDS * SEEDS * t_sample) / 3600
print(f"\n  TOTAL on GTX 1650           : {total:.0f} GPU-h  =  {total/24:.1f} days continuous")
for name, speedup, lo, hi in (("RunPod RTX 4090 24GB", 15.0, 0.34, 0.69),
                              ("RunPod RTX A5000 24GB", 8.0, 0.22, 0.36)):
    h = total / speedup
    print(f"  {name:<24}: {h:>5.0f} GPU-h  ->  ${h*lo:5.0f} - ${h*hi:5.0f}")


# ------------------------------------------------- 5. statistical power
banner("5. STATISTICAL POWER OF THE PRE-REGISTERED TEST")
from math import sqrt
Z = {0.05: 1.959964, 0.025: 2.241403, 0.0125: 2.497705, 0.01: 2.575829}
z_pow = 0.841621  # 80% power


def n_needed(rho, alpha):
    return (Z[alpha] + z_pow) ** 2 / rho**2


print("  n_eff required to detect a signal-return correlation rho at 80% power:")
print(f"  {'rho':>7} {'OOS R^2':>10} {'alpha=.05':>12} {'alpha=.0125 (Holm, 4 arms)':>28}")
for rho in (0.05, 0.03, 0.025, 0.02, 0.015, 0.01):
    print(f"  {rho:>7.3f} {rho**2*100:>9.3f}% {n_needed(rho,0.05):>12,.0f} {n_needed(rho,0.0125):>28,.0f}")

EV_YR = 24 * 5 * 52          # non-overlapping 60-min events per year on a 24x5 instrument
print(f"\n  non-overlapping 60-min forecast events per year: {EV_YR:,}")
for yrs in (1, 2, 4, 6):
    n = EV_YR * yrs
    for hac in (1.0, 0.6):
        rho_min = sqrt((Z[0.0125] + z_pow) ** 2 / (n * hac))
        print(f"    {yrs} yr OOS ({n:>6,} events, serial-dep factor {hac:.1f}): "
              f"detectable rho >= {rho_min:.4f}  (R^2 {rho_min**2*100:.4f}%)")

print("\n  ECONOMIC vs STATISTICAL: with 60-min sigma ~ 0.12% and round-trip cost c,")
for rho in (0.02, 0.05, 0.10, 0.25):
    edge_bp = rho * 0.12 * 100
    print(f"    rho={rho:.2f} -> expected edge {edge_bp:5.2f} bp/trade vs 1-3 bp round-trip cost "
          f"-> {'TRADEABLE' if edge_bp > 3 else 'NOT tradeable'}")

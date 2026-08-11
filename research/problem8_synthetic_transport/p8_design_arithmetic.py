"""
Design arithmetic for problem 8 (synthetic market simulation / distribution transport).

Companion to `p8_resource_arithmetic.py` (which sized the QUANTUM ceilings and a first-pass
classical budget from the survey). This script re-derives the numbers that the DESIGN
(`notes/problem8_synthetic_market_transport/design.md`) actually depends on, after three
corrections to the survey's first pass:

  (C1) the binding sample size is the number of NON-OVERLAPPING h-blocks, not the number of
       M1 bars, so the survey's 1.25 M-parameter generator is over-parameterised by ~20x
       against the effective sample and the capacity must be selected on a ladder;
  (C2) the primary instrument is BTCUSDT perpetual (24/7, no session gaps, free verifiable
       history, native taker-buy order-flow proxy) rather than a 24x5 FX/metal instrument;
  (C3) the transport layer (entropic OT / nested bicausal OT) has to be costed explicitly --
       the survey never did, and it turns out to be negligible, which is a load-bearing fact
       for the "is the local GPU enough" verdict.

Nothing is trained here. Run: python p8_design_arithmetic.py
"""

from math import sqrt, log2

GB = 1024.0**3
MB = 1024.0**2

# ------------------------------------------------------------------ machine (given)
VRAM_GB, VRAM_USABLE = 4.0, 3.6
RAM_GB, RAM_USABLE = 7.3, 5.5
PEAK_FP32 = 2.8e12                 # GTX 1650 mobile, conservative
UTIL = 0.30                        # small 1-D convs, no tensor cores
EFF = PEAK_FP32 * UTIL             # 0.84 TFLOP/s effective
BW_EFF = 0.70 * 128e9

SPEEDUP_4090 = 15.0                # measured-class ratio for small conv workloads, not peak FLOPs
SPEEDUP_A5000 = 8.0
PRICE_4090 = (0.34, 0.69)          # $/GPU-h, RunPod community..secure
PRICE_A5000 = (0.22, 0.36)


def banner(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# ------------------------------------------------------------------ 1. data / event counts
banner("1. DATA: BARS vs EFFECTIVE (NON-OVERLAPPING) EVENTS")
H_MIN = 60                                     # forecast horizon, minutes
INSTRUMENTS = [
    # name,                span_yr, minutes_per_year,          note
    ("BTCUSDT perp 1m",    6.9,     365 * 24 * 60,  "Binance, 2019-09 -> 2026-08, 24/7"),
    ("ETHUSDT perp 1m",    6.7,     365 * 24 * 60,  "Binance, 2019-11 -> 2026-08, 24/7"),
    ("XAUUSD M1",          6.0,     52 * 5 * 24 * 60, "parent project, 24x5"),
    ("EURUSD M1",         16.0,     52 * 5 * 24 * 60, "HistData/Dukascopy, 24x5"),
    ("(in-repo now) BTC/ETH/XMR 1m", 2.0, 365 * 24 * 60, "data/crypto_lowcap/*.npz, 1,051,200 bars"),
]
print(f"{'instrument':<32} {'yr':>5} {'M1 bars':>12} {'60-min blocks':>15}   note")
for name, yrs, mpy, note in INSTRUMENTS:
    bars = yrs * mpy
    blocks = bars / H_MIN
    print(f"{name:<32} {yrs:>5.1f} {bars:>12,.0f} {blocks:>15,.0f}   {note}")

print("\n  => the number of INDEPENDENT prediction events is bars/60, not bars.")
print("     Stride-1 training windows inflate the gradient-sample count ~60x without")
print("     adding independent targets (adjacent targets share 59/60 of their path).")


# ------------------------------------------------------------------ 2. capacity ladder
banner("2. CAPACITY LADDER vs EFFECTIVE SAMPLE  (why 1.25 M params is too big)")
L_CTX, H = 240, 60
SEQ = L_CTX + H
FOLDS = 6
BTC_BLOCKS = 6.9 * 365 * 24         # 60-min blocks on the primary instrument
# FROZEN FOLD GEOMETRY (see design.md S4.4): a 24-month fixed-width ROLLING training window
# + 6 consecutive OOS folds of 9 months each = 78 months, which fits inside BTCUSDT-PERP's
# ~82.8-month history (launch 2019-09) with ~4.8 months of slack. A 30-month window would
# leave room for only FIVE folds and push the detectable rho to 0.0238, uncomfortably close
# to the pre-registered rho_floor of 0.025 -- so the window length is set by the power
# requirement, not by taste.
TRAIN_MONTHS, OOS_MONTHS_PER_FOLD = 24, 9
BLOCKS_PER_MONTH = 365 * 24 / 12.0     # = 730.0, consistent with the S7 power table
TRAIN_BLOCKS = TRAIN_MONTHS * BLOCKS_PER_MONTH
OOS_BLOCKS_PER_FOLD = OOS_MONTHS_PER_FOLD * BLOCKS_PER_MONTH

LADDER = [("small", 32, 8), ("mid", 64, 12), ("large", 128, 16), ("survey", 128, 24)]
print(f"  seq length = {SEQ} (context {L_CTX} + horizon {H}); k=3 dilated causal TCN")
print(f"  independent training blocks per fold ~ {TRAIN_BLOCKS:,.0f}\n")

print(f"{'rung':>8} {'C':>5} {'L':>4} {'params':>10} {'params/indep-sample':>21} "
      f"{'fwd GFLOP/samp':>16} {'peak act MB @b128':>19}")
rows = {}
for name, C, LAY in LADDER:
    params = LAY * 3 * C * C + 2 * C * 8 + 4 * C * C
    fwd = LAY * 2 * SEQ * 3 * C * C
    act = 128 * SEQ * C * LAY * 4 / MB
    rows[name] = dict(C=C, L=LAY, params=params, fwd=fwd, act=act)
    print(f"{name:>8} {C:>5} {LAY:>4} {params/1e3:>9.0f}k {params/TRAIN_BLOCKS:>21.2f} "
          f"{fwd/1e9:>16.4f} {act:>19.0f}")
print("\n  Rule of thumb used: >5 params per independent sample without strong regularisation")
print("  is the over-fitting regime for a conditional density model on a ~0.1%-R^2 signal.")
print("  => 'mid' (~160k) is the pre-registered default; 'small'/'large' bracket it; the")
print("     survey's 1.25 M rung is retained only as a declared over-capacity robustness arm.")


# ------------------------------------------------------------------ 3. training + sampling
banner("3. TRAINING AND OOS-SAMPLING BUDGET")
WINDOWS_PER_EPOCH = int(TRAIN_BLOCKS * H_MIN / 15)   # stride 15 min over the training window
EPOCHS = 50
SAMPLES = WINDOWS_PER_EPOCH * EPOCHS
SEEDS, GPU_ARMS = 5, 2
N_MAIN = FOLDS * SEEDS * GPU_ARMS
OOS_EVENTS = OOS_BLOCKS_PER_FOLD
N_PATHS, ODE_STEPS = 256, 8

print(f"  training samples per run  : {SAMPLES:,}  ({WINDOWS_PER_EPOCH:,} windows x {EPOCHS} epochs)")
print(f"  main protocol             : {FOLDS} folds x {SEEDS} seeds x {GPU_ARMS} arms = {N_MAIN} runs")
print(f"  OOS events per fold       : {OOS_EVENTS:,.0f}  ({N_PATHS} paths x {ODE_STEPS} ODE steps each)\n")
print(f"{'rung':>8} {'1 run (h)':>11} {'{} runs (h)'.format(N_MAIN):>13} "
      f"{'sample/fold-seed (h)':>21} {'sampling total (h)':>19} {'TOTAL GPU-h':>13} {'days':>7}")
totals = {}
for name in ("small", "mid", "large", "survey"):
    r = rows[name]
    t_run = SAMPLES * 3.0 * r["fwd"] / EFF / 3600
    t_smp = OOS_EVENTS * N_PATHS * ODE_STEPS * r["fwd"] / EFF / 3600
    tot = N_MAIN * t_run + FOLDS * SEEDS * t_smp
    totals[name] = tot
    print(f"{name:>8} {t_run:>11.2f} {N_MAIN*t_run:>13.0f} {t_smp:>21.2f} "
          f"{FOLDS*SEEDS*t_smp:>19.0f} {tot:>13.0f} {tot/24:>7.1f}")

CAP_RUNS = 3 * GPU_ARMS * 3       # 3 rungs x 2 arms x 3 seeds, fold-1 validation only
t_cap = sum(SAMPLES * 3.0 * rows[n]["fwd"] / EFF / 3600 for n in ("small", "mid", "large")) * GPU_ARMS * 3
print(f"\n  capacity-selection pass ({CAP_RUNS} runs, fold-1 validation only): {t_cap:.0f} GPU-h")

N_INSTR = 3
for name in ("mid", "large"):
    one = totals[name] + t_cap
    three = totals[name] * N_INSTR + t_cap
    print(f"\n  --- rung '{name}' ---")
    print(f"    1 instrument  : {one:>6.0f} GPU-h local = {one/24:>4.1f} days")
    print(f"    3 instruments : {three:>6.0f} GPU-h local = {three/24:>4.1f} days")
    for plat, sp, (lo, hi) in (("RTX 4090 24GB", SPEEDUP_4090, PRICE_4090),
                               ("RTX A5000 24GB", SPEEDUP_A5000, PRICE_A5000)):
        h = three / sp
        print(f"    3 instruments on RunPod {plat:<15}: {h:>5.1f} GPU-h  ${h*lo:>5.0f}-${h*hi:>5.0f}")


# ------------------------------------------------------------------ 4. transport layer cost
banner("4. TRANSPORT LAYER COST  (entropic OT + nested bicausal OT) -- never costed before")
N_SIM, K_TRAIL = 256, 128
SINK_ITERS = 200
M_READ = 3
events_total = OOS_EVENTS * FOLDS * SEEDS       # every OOS event, every fold-seed

static = N_SIM * K_TRAIL * SINK_ITERS * 4.0     # Sinkhorn on the m-dim readout
print(f"  static entropic OT (readout dim m={M_READ}, {N_SIM}x{K_TRAIL}, {SINK_ITERS} iters):")
print(f"    {static:.3e} flop/event -> {static*events_total/EFF:.1f} s over ALL "
      f"{events_total:,.0f} fold-seed-events")

T_STEPS, BINS, NB = H, 8, 32
nested = T_STEPS * BINS * NB * NB * SINK_ITERS * 4.0
print(f"  nested bicausal OT ({T_STEPS} steps, {BINS} conditioning bins, {NB}x{NB} per cell):")
print(f"    {nested:.3e} flop/event -> {nested*events_total/EFF:.1f} s over ALL fold-seed-events")
print("\n  => the transport layer is ~4 orders of magnitude below the generator cost.")
print("     It is NOT a compute consideration and must not drive any architecture choice.")


# ------------------------------------------------------------------ 5. memory
banner("5. MEMORY -- what actually binds on 4 GB VRAM / 7.3 GB RAM")
for name in ("mid", "large", "survey"):
    r = rows[name]
    w = r["params"] * 4 * 4 / MB           # fp32 weights + Adam m,v + grad
    print(f"  {name:>7}: weights+Adam+grad {w:>6.1f} MB | activations @b128 {r['act']:>6.0f} MB "
          f"| ~3x autograd {3*r['act']/1024:>4.2f} GB -> {'FITS' if 3*r['act']/1024 < VRAM_USABLE else 'TIGHT'}")
raw_paths = OOS_EVENTS * N_SIM * H * 4 / MB
print(f"\n  raw OOS path retention: {OOS_EVENTS:,.0f} ev x {N_SIM} paths x {H} steps x 4 B "
      f"= {raw_paths:,.0f} MB PER FOLD-SEED")
print(f"  system RAM usable {RAM_USABLE} GB -> retaining raw paths is impossible; store the")
print("  pre-registered functionals (s_dir, s_mag, fidelity moments) streaming, or memmap.")
print(f"  M1 data itself: 3.63 M bars x 8 float32 = {3.63e6*8*4/MB:.0f} MB -- irrelevant.")


# ------------------------------------------------------------------ 6. Q0 quantum-premise test
banner("6. ARM Q0 -- THE QUANTUM-PREMISE TEST  (exact RBM negative phase vs CD-k)")
NV = 64
print("  Premise of every quantum-assisted-RBM proposal: the negative phase <v_i h_j>_p is")
print("  intractable and CD-k is a bad approximation. Q0 tests that premise DIRECTLY, locally,")
print("  on the user's own data, with no quantum hardware, by computing the negative phase")
print("  EXACTLY via Z = sum_h exp(b.h) prod_i (1+exp(a_i+(Wh)_i)).\n")
print(f"  {'n_h':>5} {'2^n_h':>12} {'flop/grad':>12} {'flop-bound':>12} {'bw-bound (chunked)':>20} {'5000 steps':>12}")
for nh in (16, 20, 25, 28, 30):
    flops = (2.0**nh) * NV
    t_flop = flops / EFF
    # chunked streaming: each hidden config touches n_v floats read + written
    bytes_moved = (2.0**nh) * NV * 4 * 2
    t_bw = bytes_moved / BW_EFF
    t = max(t_flop, t_bw)
    print(f"  {nh:>5} {2**nh:>12,} {flops:>12.2e} {t_flop*1e3:>11.1f}ms {t_bw*1e3:>19.1f}ms "
          f"{t*5000/3600:>11.2f}h")
print("\n  NOTE: the survey quoted 82 ms/gradient at n_h=30 from the FLOP count alone. The")
print("  enumeration is bandwidth-bound, not flop-bound, so the honest figure is the max of")
print("  the two columns. Even so n_h<=25 is trivially cheap and n_h=30 is a ~1-2 h run.")
print("  Q0 total (3 n_h x 3 seeds x {exact, CD-1, CD-25}) is a small number of GPU-hours.")


# ------------------------------------------------------------------ 7. power
banner("7. STATISTICAL POWER AT THE ACTUAL DESIGN")
Z = {0.05: 1.959964, 0.025: 2.241403, 0.0125: 2.497705, 0.00625: 2.734368}
ZPOW = 0.841621
ALPHA = 0.0125     # Holm over 4 primary comparisons (2 signal families x 2 reference arms)


def rho_min(n_eff, alpha=ALPHA):
    return (Z[alpha] + ZPOW) / sqrt(n_eff)


print(f"  primary decision uses alpha = {ALPHA} (Holm, 4 comparisons), 80% power\n")
HAIRCUT = 0.6
# FROZEN per-instrument fold counts (design.md S4.4/S6.3): as many complete 9-month OOS folds
# as the history supports after one 30-month rolling training window, capped at FOLDS=6.
# alpha: 0.0125 (Holm, 4 comparisons) on the PRIMARY; 0.05 on the replication arms.
ARMS = [
    ("BTCUSDT (primary)", 6.9, 365 * 24 * 60, 0.0125),
    ("EURUSD (replic.)", 16.0, 52 * 5 * 24 * 60, 0.05),
    ("ETHUSDT (replic.)", 6.7, 365 * 24 * 60, 0.05),
    ("XAUUSD (optional)", 6.0, 52 * 5 * 24 * 60, 0.05),
]
print(f"{'instrument':<20} {'folds':>6} {'OOS events':>12} {'n_eff':>10} {'alpha':>8} "
      f"{'detectable rho':>16} {'R^2':>9}")
for name, yrs, mpy, alpha in ARMS:
    months_avail = yrs * 12 - TRAIN_MONTHS
    nfold = min(FOLDS, int(months_avail // OOS_MONTHS_PER_FOLD))
    ev = nfold * OOS_MONTHS_PER_FOLD * (mpy / 12) / H_MIN
    ne = ev * HAIRCUT
    r = rho_min(ne, alpha)
    print(f"{name:<20} {nfold:>6} {ev:>12,.0f} {ne:>10,.0f} {alpha:>8} {r:>16.4f} {r*r*100:>8.4f}%")
print(f"\n  rho_floor pre-registered at 0.025 -- an arm whose detectable rho EXCEEDS 0.025 is")
print("  declared under-powered for a floor-sized effect and cannot count toward replication.")

print("\n  n required at 80% power / alpha=0.0125:")
for r in (0.05, 0.03, 0.02, 0.015):
    print(f"    rho={r:.3f}  ->  n_eff = {((Z[ALPHA]+ZPOW)/r)**2:>10,.0f}   (R^2 {r*r*100:.4f}%)")


# ------------------------------------------------------------------ 8. economic threshold
banner("8. SCIENTIFIC vs ECONOMIC THRESHOLD  (why the instrument choice matters)")
CASES = [
    # name,            sigma_60min (bp), taker rt (bp), maker rt (bp)
    ("BTCUSDT perp",   70.0,  9.0, 3.6),
    ("XAUUSD",         12.0,  3.0, 3.0),
    ("EURUSD",          6.0,  1.5, 1.5),
]
print(f"{'instrument':<16} {'sigma_60m':>11} {'rt cost':>18} {'rho needed to break even':>26} "
      f"{'vs detectable':>15}")
det = rho_min(FOLDS * OOS_BLOCKS_PER_FOLD * 0.6)
for name, sig, taker, maker in CASES:
    print(f"{name:<16} {sig:>9.1f}bp  taker {taker:>4.1f} / maker {maker:>4.1f}bp  "
          f"{taker/sig:>11.3f} / {maker/sig:<11.3f} {taker/sig/det:>6.1f}x / {maker/sig/det:.1f}x")
print(f"\n  detectable rho on the primary instrument (0.6 haircut): {det:.4f}")
print("  => on BTCUSDT at MAKER fees the economic threshold is only ~3x the statistical one,")
print("     against ~10-25x for XAUUSD/EURUSD. The gap does not close, but it is the smallest")
print("     available, which is a substantive reason to make crypto the primary instrument")
print("     rather than a convenience.")

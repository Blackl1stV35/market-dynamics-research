"""p29_15: does the up-set property of {rho : F_N(rho) > 0} survive sharply non-linear monotone payoffs at LARGE N (n = N-1 up to 80)?
Reason for this test: a hand analysis (note 3.3) shows that at a zero of F the derivative dF/drho = -g'(1-rho) + dT/drho, and g' = B_H' - B_L' can be large when B_H is steep
near q = 1-rho; for a degree-n Bernstein polynomial that needs large n and a sharp step near m = (1-rho) n.
Phase 1: random two-step monotone payoffs (D)(P)(Mon).  Phase 2: (1+1)-ES on integer step positions and heights maximising  min(runmax F, -F)  (> 0 iff a down-crossing).
F by the closed form of C3 with the corrected endpoint Delta(1) = D0 + a - b."""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_15")
rng = np.random.default_rng(1515)
RH = np.linspace(0.505, 0.9995, 110)


def F_curve(piH, piL):
    return np.array([F_of(piH, piL, float(r_)) for r_ in RH])


def build(n, sH, hH, sL, hL, aH, aL):
    m = np.arange(n + 1)
    piH = aH + sum(h * (m >= s) for s, h in zip(sH, hH))
    piL = aL + sum(h * (m >= s) for s, h in zip(sL, hL))
    shift = max(0.0, float(np.max(piH - piL))) + 1e-3
    piL = piL + shift
    return piH.astype(float), piL.astype(float)


def valid(piH, piL):
    return bool(piH[-1] > piL[0] + 1e-4 and np.all(piL > piH))


def score(F):
    return float(np.max(np.minimum(np.maximum.accumulate(F), -F)))


# ---- phase 1: random ----
tot = with_region = downcross = 0
ex = None
for it in range(500):
    N = int(rng.choice([10, 20, 40, 60, 81]))
    n = N - 1
    K = 2
    sH = rng.integers(0, n + 1, K); sL = rng.integers(0, n + 1, K)
    hH = rng.exponential(1.0, K) * rng.choice([0.3, 1.0, 4.0], K); hL = rng.exponential(1.0, K) * rng.choice([0.3, 1.0, 4.0], K)
    piH, piL = build(n, sH, hH, sL, hL, rng.uniform(0, 1), rng.uniform(0, 1))
    if not valid(piH, piL):
        continue
    tot += 1
    F = F_curve(piH, piL)
    pos = F > 0
    if pos.any():
        with_region += 1
        first = int(np.argmax(pos))
        if not np.all(pos[first:]):
            downcross += 1
            if ex is None:
                ex = {"N": N, "piH": piH.tolist(), "piL": piL.tolist()}
print(f"phase 1 (random): arrays {tot}, with a collusive region {with_region}, down-crossings of F {downcross}", flush=True)

# ---- phase 2: ES ----
best = -1e9
best_arr = None
nev = 0
for start_i in range(36):
    N = int(rng.choice([30, 45, 60, 81]))
    n = N - 1
    K = 3
    while True:
        sH = rng.integers(0, n + 1, K); sL = rng.integers(0, n + 1, K)
        hH = rng.exponential(1.0, K) * rng.choice([0.3, 1.0, 4.0], K); hL = rng.exponential(1.0, K) * rng.choice([0.3, 1.0, 4.0], K)
        aH, aL = rng.uniform(0, 1), rng.uniform(0, 1)
        piH, piL = build(n, sH, hH, sL, hL, aH, aL)
        if valid(piH, piL):
            break
    s = score(F_curve(piH, piL))
    step = 0.4
    for g in range(220):
        sH2 = np.clip(sH + (rng.random(K) < 0.3) * rng.integers(-3, 4, K), 0, n)
        sL2 = np.clip(sL + (rng.random(K) < 0.3) * rng.integers(-3, 4, K), 0, n)
        hH2 = np.maximum(hH * np.exp(rng.normal(0, step, K) * (rng.random(K) < 0.5)), 1e-3)
        hL2 = np.maximum(hL * np.exp(rng.normal(0, step, K) * (rng.random(K) < 0.5)), 1e-3)
        p1, p2 = build(n, sH2, hH2, sL2, hL2, aH, aL)
        if not valid(p1, p2):
            continue
        nev += 1
        s2 = score(F_curve(p1, p2))
        if s2 >= s:
            sH, sL, hH, hL, s = sH2, sL2, hH2, hL2, s2
            piH, piL = p1, p2
        step = max(0.03, step * 0.99)
    if s > best:
        best, best_arr = s, (N, piH.copy(), piL.copy())
print(f"phase 2 (ES): 36 starts, {nev} evaluations; best down-crossing score {best:.3e}  (> 0 would falsify Conjecture M)", flush=True)
save_json({"phase1": {"arrays": tot, "with_region": with_region, "down_crossings": downcross, "example": ex},
           "phase2": {"evaluations": nev, "best_score": best, "N": best_arr[0], "piH": best_arr[1].tolist(), "piL": best_arr[2].tolist()}},
          os.path.join(RES, "15_threshold_payoffs_upset_hunt.json"))

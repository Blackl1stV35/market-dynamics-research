"""p29_12: does F(rho) = sup_theta Delta_N decrease anywhere under (D),(P),(Mon)?  p29_11 found that the FIXED-z drift can decrease in rho under (Mon)
(so pointwise monotonicity is false).  Here: (i) F-curve of that array;  (ii) long (1+1)-ES on the largest decrease of F along rho, seeded with
the p29_11 array and with plateau-structured payoffs (flat increments), under (Mon)+(D)+(P).  Score > 0 would falsify Conjecture M."""
from p29_common import *
import numpy as np, json

start("p29_12")
rng = np.random.default_rng(1212)
RH = np.linspace(0.505, 0.9995, 260)


def bern_np(pi, q):
    n = len(pi) - 1
    o = np.zeros_like(q)
    for m in range(n + 1):
        o += pi[m] * comb(n, m) * q**m * (1 - q)**(n - m)
    return o


def F_curve(piH, piL, rho=RH):
    BH1, BH0 = bern_np(piH, rho), bern_np(piH, 1 - rho)
    BL1, BL0 = bern_np(piL, rho), bern_np(piL, 1 - rho)
    D0, a, b = BH0 - BL0, BH1 - BH0, BL1 - BL0
    t = 2 * rho - 1
    ap, bp = np.maximum(a, 0), np.maximum(b, 0)
    ok = (a > 0) & (b > 0) & (rho * np.sqrt(ap) >= (1 - rho) * np.sqrt(bp)) & (rho * np.sqrt(bp) >= (1 - rho) * np.sqrt(ap))
    Fint = D0 + (rho * np.sqrt(ap) - (1 - rho) * np.sqrt(bp))**2 / t
    Fend = np.maximum(D0, D0 + rho * a - (1 - rho) * b)
    return np.where(ok, np.maximum(Fint, Fend), Fend)


def dec_score(piH, piL):
    """largest decrease F(rho1) - F(rho2), rho1 < rho2 (any sign of F); also the largest decrease while F stays > 0"""
    F = F_curve(piH, piL)
    rm = np.maximum.accumulate(F)
    return float(np.max(rm - F)), float(np.max(np.where(F > 0, rm - F, 0.0)))


def valid(piH, piL):
    return (np.all(piL > piH + 1e-6) and piH[-1] > piL[0] + 1e-6 and np.all(np.diff(piH) >= -1e-12) and np.all(np.diff(piL) >= -1e-12))


d = json.load(open(os.path.join(RES, "11_conjM_targeted_search.json")))["Mon"]
pH0, pL0 = np.array(d["piH"]), np.array(d["piL"])
print("(i) p29_11 Mon array valid:", valid(pH0, pL0), "| F decrease (any, while positive):", dec_score(pH0, pL0), flush=True)
F0 = F_curve(pH0, pL0)
print("    F on rho grid:", [(round(float(RH[i]), 3), round(float(F0[i]), 4)) for i in np.linspace(0, len(RH) - 1, 14).astype(int)], flush=True)


def mk_plateau(N):
    incH = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.5, 0.5]) * rng.choice([0.3, 1.0, 5.0])
    incL = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.5, 0.5]) * rng.choice([0.3, 1.0, 5.0])
    piH = np.cumsum(incH)
    piL = np.cumsum(incL)
    piL = piL + max(0.0, float(np.max(piH - piL))) + rng.exponential(0.3) + 1e-3
    return piH, piL


best_any, best_pos, arr = -1e9, -1e9, None
nev = 0
starts = [(pH0.copy(), pL0.copy())]
for _ in range(299):
    N = int(rng.integers(4, 9))
    while True:
        a_, b_ = mk_plateau(N)
        if valid(a_, b_):
            break
    starts.append((a_, b_))
for si, (piH, piL) in enumerate(starts):
    N = len(piH)
    s_any, s_pos = dec_score(piH, piL)
    step = 0.4
    for g in range(400):
        c1 = np.maximum.accumulate(piH + rng.normal(0, step, N) * (rng.random(N) < 0.5))
        c2 = np.maximum.accumulate(piL + rng.normal(0, step, N) * (rng.random(N) < 0.5))
        if not valid(c1, c2):
            continue
        nev += 1
        a2, p2 = dec_score(c1, c2)
        if a2 >= s_any:
            piH, piL, s_any, s_pos = c1, c2, a2, p2
        step = max(0.02, step * 0.993)
    if s_any > best_any:
        best_any, best_pos, arr = s_any, s_pos, (piH.copy(), piL.copy())
print(f"(ii) ES: {len(starts)} starts, {nev} evaluations; largest decrease of F found: any-sign {best_any:.3e}, while positive {best_pos:.3e}", flush=True)
save_json({"p29_11_array_F_decrease": dec_score(pH0, pL0), "ES_evaluations": nev, "largest_F_decrease_any": best_any,
           "largest_F_decrease_while_positive": best_pos, "array": [arr[0].tolist(), arr[1].tolist()]},
          os.path.join(RES, "12_conjM_F_decrease_targeted.json"))

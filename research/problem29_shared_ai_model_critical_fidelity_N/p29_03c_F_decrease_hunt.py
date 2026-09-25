"""p29_03c: under (D),(P),(Mon): is F(rho) nondecreasing in rho? Hunt for arrays where F decreases somewhere while staying positive,
and record the largest decrease. Also record whether (a) G(q)=q B_H/z - (1-q) B_L/(1-z) convexity fails on those arrays."""
from p29_common import *
import numpy as np
start("p29_03c")
rng = np.random.default_rng(29_0303)
RH = np.linspace(0.505, 0.9995, 400)

def bern_np(pi, q):
    n = len(pi) - 1
    out = np.zeros_like(q)
    for m in range(n + 1):
        out += pi[m] * comb(n, m) * q**m * (1 - q)**(n - m)
    return out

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

def mk(incH, incL, gap0):
    piH = np.cumsum(incH); piL = np.cumsum(incL)
    return piH, piL + np.max(piH - piL) + gap0

def valid(piH, piL):
    return np.all(piL > piH + 1e-6) and piH[-1] > piL[0] + 1e-6

def worst_decrease(piH, piL):
    F = F_curve(piH, piL)
    rm = np.maximum.accumulate(F)
    # decrease from the running max, counted only while F stays positive
    dec = np.where(F > 0, rm - F, 0.0)
    return float(dec.max()), F

best = (0.0, None)
for it in range(40000):
    N = int(rng.integers(3, 12))
    incH = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.3, 0.7]) * rng.choice([0.1, 1.0, 5.0])
    incL = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.3, 0.7]) * rng.choice([0.1, 1.0, 5.0])
    piH, piL = mk(incH, incL, rng.exponential(0.5) + 1e-3)
    if not valid(piH, piL):
        continue
    d, F = worst_decrease(piH, piL)
    if d > best[0]:
        best = (d, (piH, piL))
print("random Mon phase: largest decrease of F from its running max while F>0:", best[0], flush=True)
# climb to maximise the decrease
cb = (0.0, None); nev = 0
for st in range(200):
    N = int(rng.integers(3, 9))
    while True:
        incH = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N); incL = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N)
        g0 = rng.exponential(0.5) + 1e-3
        piH, piL = mk(incH, incL, g0)
        if valid(piH, piL): break
    s, _ = worst_decrease(piH, piL); step = 0.5
    for g in range(250):
        i2H = np.maximum(incH + rng.normal(0, step, N) * (rng.random(N) < 0.5), 0)
        i2L = np.maximum(incL + rng.normal(0, step, N) * (rng.random(N) < 0.5), 0)
        g2 = max(g0 + rng.normal(0, step * 0.3), 1e-3)
        p1, p2 = mk(i2H, i2L, g2)
        if not valid(p1, p2): continue
        nev += 1
        s2, _ = worst_decrease(p1, p2)
        if s2 >= s:
            incH, incL, g0, s = i2H, i2L, g2, s2; piH, piL = p1, p2
        step = max(0.02, step * 0.99)
    if s > cb[0]:
        cb = (s, (piH.copy(), piL.copy()))
print("climb Mon phase: evaluations", nev, "largest decrease of F while positive:", cb[0], flush=True)
if cb[1] is None:
    print("no decrease of F while F>0 found under (D),(P),(Mon) (F may still decrease while NEGATIVE, see p29_12)")
    save_json({"random_largest_decrease": best[0], "climb_largest_decrease": cb[0], "array": None,
               "note": "no decrease of F(rho) while F>0 found on a 400-point rho grid (40000 random + ~50000 climb evaluations); F can decrease while negative (p29_12)"},
              os.path.join(RES, "03c_F_decrease_hunt.json"))
else:
    piH, piL = cb[1]
    F = F_curve(piH, piL)
    idx = np.linspace(0, len(RH) - 1, 25).astype(int)
    save_json({"random_largest_decrease": best[0], "climb_largest_decrease": cb[0],
               "array": [piH.tolist(), piL.tolist()], "rho": RH[idx].tolist(), "F": F[idx].tolist()},
              os.path.join(RES, "03c_F_decrease_hunt.json"))

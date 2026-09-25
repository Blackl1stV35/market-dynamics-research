"""p29_11: targeted (1+1)-evolution search for a violation of  'Delta(z;rho) nondecreasing in rho at fixed marginal recommendation rate z'
under (D),(P),(Mon).  Score = largest decrease of Delta(z; .) along rho in [max(z,1-z)+eps, 0.999]; a positive score would falsify pointwise monotonicity.
Also the same search WITHOUT (Mon), as a positive control (the search must find violations there: the N=7 counterexample already shows F itself can decrease)."""
from p29_common import *
import numpy as np

start("p29_11")
rng = np.random.default_rng(1111)


def bern_np(pi, q):
    n = len(pi) - 1
    o = np.zeros_like(q)
    for m in range(n + 1):
        o += pi[m] * comb(n, m) * q**m * (1 - q)**(n - m)
    return o


RHO = np.linspace(0.505, 0.999, 150)


def score(piH, piL, z):
    r = RHO[RHO >= max(z, 1 - z) + 1e-3]
    u, v = 1 - r, r
    GH_u, GH_v = u * bern_np(piH, u) / z - (1 - u) * bern_np(piL, u) / (1 - z), v * bern_np(piH, v) / z - (1 - v) * bern_np(piL, v) / (1 - z)
    d = GH_u + (GH_v - GH_u) * (z - u) / (v - u)
    return float(np.max(-np.diff(d))) if len(d) > 2 else -1e9


def gen(N, mon):
    while True:
        if mon:
            piH = np.cumsum(rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.3, 0.7]))
            piL = piH + rng.exponential(1.0, N) * 0.6 + 1e-3
            if np.any(np.diff(piL) < 0):
                continue
        else:
            piH = rng.normal(0, 1, N).cumsum()
            piL = piH + rng.exponential(1.0, N) * 0.6 + 1e-3
        if piH[-1] > piL[0] + 1e-3:
            return piH, piL


def mon_ok(piH, piL, mon):
    if not (np.all(piL > piH + 1e-6) and piH[-1] > piL[0] + 1e-6):
        return False
    if mon and (np.any(np.diff(piH) < 0) or np.any(np.diff(piL) < 0)):
        return False
    return True


res = {}
for mon in (True, False):
    best = -1e9
    barr = None
    nev = 0
    for st in range(150):
        N = int(rng.integers(3, 10))
        piH, piL = gen(N, mon)
        z = float(rng.uniform(0.15, 0.85))
        s = score(piH, piL, z)
        step = 0.5
        for g in range(250):
            c1 = piH + rng.normal(0, step, N) * (rng.random(N) < 0.5)
            c2 = piL + rng.normal(0, step, N) * (rng.random(N) < 0.5)
            z2 = float(np.clip(z + rng.normal(0, 0.03), 0.05, 0.95))
            if mon:
                c1 = np.maximum.accumulate(c1)
                c2 = np.maximum.accumulate(c2)
            if not mon_ok(c1, c2, mon):
                continue
            nev += 1
            s2 = score(c1, c2, z2)
            if s2 >= s:
                piH, piL, z, s = c1, c2, z2, s2
            step = max(0.02, step * 0.99)
        if s > best:
            best, barr = s, (piH.copy(), piL.copy(), z)
    key = "Mon" if mon else "no_Mon"
    res[key] = {"evaluations": nev, "largest_decrease_found": best, "piH": barr[0].tolist(), "piL": barr[1].tolist(), "z": barr[2]}
    print(f"{key}: evaluations {nev}, largest decrease of Delta(z;rho) along rho found: {best:.3e}  (positive = violation)", flush=True)
save_json(res, os.path.join(RES, "11_conjM_targeted_search.json"))

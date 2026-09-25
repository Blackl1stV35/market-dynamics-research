"""p29_03b: the hunt of p29_03 found a downward re-crossing of F(rho) for an ARBITRARY payoff array satisfying (D),(P) (N=7, non-monotone in m).
Question: does a downward re-crossing exist under (Mon) (Pi_N(a;.) nondecreasing) as well?  Random search + (1+1)-ES restricted to (Mon)."""
from p29_common import *
import numpy as np

start("p29_03b")
rng = np.random.default_rng(29_0302)
RH = np.linspace(0.505, 0.9995, 300)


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


def score(piH, piL):
    F = F_curve(piH, piL)
    return float(np.max(np.minimum(np.maximum.accumulate(F), -F)))


def mk(inc_H, inc_L, base_gap):
    """(Mon)+(D): piH = cumsum(inc_H), piL = piH + gap where gap_m = base_gap + cumulative slack so that piL is nondecreasing."""
    piH = np.cumsum(inc_H)
    # piL nondecreasing with piL > piH: piL = cumsum(inc_L) + c with c chosen so that piL - piH > 0 everywhere
    piL = np.cumsum(inc_L)
    shift = np.max(piH - piL) + base_gap
    return piH, piL + shift


def valid(piH, piL):
    return np.all(piL > piH + 1e-6) and piH[-1] > piL[0] + 1e-6


best = -1e9; best_arr = None
for it in range(60000):
    N = int(rng.integers(3, 12))
    incH = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.3, 0.7]) * rng.choice([0.1, 1.0, 5.0])
    incL = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.3, 0.7]) * rng.choice([0.1, 1.0, 5.0])
    piH, piL = mk(incH, incL, rng.exponential(0.5) + 1e-3)
    if not valid(piH, piL):
        continue
    s = score(piH, piL)
    if s > best:
        best, best_arr = s, (piH, piL)
print("random monotone phase best score:", best, flush=True)

climb_best = -1e9; climb_arr = None; nev = 0
for st in range(400):
    N = int(rng.integers(3, 10))
    while True:
        incH = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N); incL = rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N)
        gapc = rng.exponential(0.5) + 1e-3
        piH, piL = mk(incH, incL, gapc)
        if valid(piH, piL):
            break
    s = score(piH, piL); step = 0.5
    for g in range(300):
        i2H = np.maximum(incH + rng.normal(0, step, N) * (rng.random(N) < 0.5), 0)
        i2L = np.maximum(incL + rng.normal(0, step, N) * (rng.random(N) < 0.5), 0)
        g2 = max(gapc + rng.normal(0, step * 0.3), 1e-3)
        p1, p2 = mk(i2H, i2L, g2)
        if not valid(p1, p2):
            continue
        nev += 1
        s2 = score(p1, p2)
        if s2 >= s:
            incH, incL, gapc, s = i2H, i2L, g2, s2
            piH, piL = p1, p2
        step = max(0.02, step * 0.99)
    if s > climb_best:
        climb_best, climb_arr = s, (piH.copy(), piL.copy())
print("hill-climb monotone phase: evaluations", nev, "best score", climb_best, flush=True)
out = {"random_best": best, "climb_best": climb_best}
if climb_best > 0 or best > 0:
    arr = climb_arr if climb_best >= best else best_arr
    out["array"] = [list(map(float, arr[0])), list(map(float, arr[1]))]
    print("MONOTONE COUNTEREXAMPLE ARRAY:", out["array"], flush=True)
save_json(out, os.path.join(RES, "03b_monotone_recross_hunt.json"))

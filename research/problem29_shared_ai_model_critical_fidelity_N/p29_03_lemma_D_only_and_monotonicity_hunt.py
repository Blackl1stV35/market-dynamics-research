"""p29_03: (i) Lemma found after freezing: under (D) alone, F_N(rho) > 0 forces a > 0 and b > 0 (so (Mon) is not needed).
              Test on random arrays, monotone or not.
          (ii) Adversarial hunt for a payoff array (satisfying D and P) with a DOWNWARD re-crossing of F(rho): F(rho1) > 0 > F(rho2), rho1 < rho2.
              Random search plus (1+1)-evolution hill climbing on the score min(F(rho1), -F(rho2)).
F is computed by the closed form of C3 (validated against grid maxima in p29_02)."""
from p29_common import *
import numpy as np

start("p29_03")
rng = np.random.default_rng(29_03)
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
    Fend = np.maximum(D0, D0 + rho * a - (1 - rho) * b)   # Delta(0), Delta(1)
    return np.where(ok, np.maximum(Fint, Fend), Fend), a, b, D0


def rand_arr(N, kind):
    n = N - 1
    while True:
        if kind == 0:  # monotone
            piH = np.cumsum(rng.exponential(1.0, n + 1) * rng.choice([0.0, 1.0], n + 1, p=[0.2, 0.8]))
        elif kind == 1:  # arbitrary
            piH = rng.normal(0, 1, n + 1) * rng.choice([0.3, 1.0, 3.0])
        else:  # arbitrary, heavy gaps
            piH = rng.standard_cauchy(n + 1).clip(-20, 20)
        gap = rng.exponential(1.0, n + 1) * rng.choice([0.05, 0.5, 3.0]) + 1e-4
        piL = piH + gap
        if piH[-1] > piL[0] + 1e-4:
            return piH, piL


# (i) Lemma: F>0 => a>0,b>0
viol = 0; nF = 0; total = 0
for it in range(60000):
    N = int(rng.integers(2, 11)); kind = it % 3
    piH, piL = rand_arr(N, kind)
    F, a, b, D0 = F_curve(piH, piL)
    total += 1
    pos = F > 1e-12
    nF += int(pos.any())
    if np.any(pos & ~((a > 0) & (b > 0))):
        viol += 1
print(f"(i) arrays {total}, with a collusive region {nF}, violations of 'F>0 => a>0,b>0': {viol}", flush=True)

# (ii) hunt for downward re-crossing
def score(piH, piL):
    F, *_ = F_curve(piH, piL)
    # best pair rho1<rho2 : min(F(rho1), -F(rho2)); use running max of F from the left
    runmax = np.maximum.accumulate(F)
    return float(np.max(np.minimum(runmax, -F))), F


best = -1e9; best_arr = None
n_rand = 0
for it in range(40000):
    N = int(rng.integers(3, 9)); kind = it % 3
    piH, piL = rand_arr(N, kind)
    s, _ = score(piH, piL)
    n_rand += 1
    if s > best:
        best, best_arr = s, (piH.copy(), piL.copy())
print(f"(ii) random phase: {n_rand} arrays, best score {best:.3e}  (>0 would be a downward re-crossing)", flush=True)

# evolutionary phase from many starts
climb_best = -1e9; climb_arr = None; nclimb = 0
for start_i in range(300):
    N = int(rng.integers(3, 8))
    piH, piL = rand_arr(N, 1 + (start_i % 2))
    s, _ = score(piH, piL)
    step = 0.5
    for g in range(400):
        c1 = piH + rng.normal(0, step, N) * (rng.random(N) < 0.5)
        gap = (piL - piH) + rng.normal(0, step, N) * (rng.random(N) < 0.5)
        gap = np.maximum(gap, 1e-4)
        c2 = c1 + gap
        if not (c1[-1] > c2[0] + 1e-4):
            continue
        s2, _ = score(c1, c2)
        nclimb += 1
        if s2 >= s:
            piH, piL, s = c1, c2, s2
        step = max(0.02, step * 0.995)
    if s > climb_best:
        climb_best, climb_arr = s, (piH.copy(), piL.copy())
print(f"(ii) hill-climb phase: 300 starts, {nclimb} evaluations, best score {climb_best:.3e}", flush=True)
res = {"lemma_D_only": {"arrays": total, "with_collusive_region": nF, "violations": viol},
       "recross_hunt": {"random_best_score": best, "climb_best_score": climb_best,
                        "best_array": [list(map(float, climb_arr[0])), list(map(float, climb_arr[1]))]}}
save_json(res, os.path.join(RES, "03_lemma_D_only_and_monotonicity_hunt.json"))

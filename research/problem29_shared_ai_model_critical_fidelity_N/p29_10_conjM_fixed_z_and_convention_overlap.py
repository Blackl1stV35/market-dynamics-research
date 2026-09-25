"""p29_10: (i) Conjecture M diagnostics: under (D),(P),(Mon) is Delta(z;rho) (fixed marginal recommendation rate z = pH) nondecreasing in rho on rho >= max(z,1-z)?
              If not, is it still monotone wherever it is positive?  (ii) overlap of validity of logit conventions A and B and direction agreement.
numpy only; seeds fixed."""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_10")
rng = np.random.default_rng(1010)
out = {}


def bern_np(pi, q):
    n = len(pi) - 1
    q = np.asarray(q, float)
    o = np.zeros_like(q)
    for m in range(n + 1):
        o += pi[m] * comb(n, m) * q**m * (1 - q)**(n - m)
    return o


def delta_z(piH, piL, z, rho):
    """Delta at fixed marginal z (theta = (z-(1-rho))/t) via the chord form: G_z(q) = q B_H/z - (1-q) B_L/(1-z); Delta = chord value at z."""
    u, v = 1 - rho, rho
    G = lambda q: q * bern_np(piH, q) / z - (1 - q) * bern_np(piL, q) / (1 - z)
    Gu, Gv = G(u), G(v)
    return Gu + (Gv - Gu) * (z - u) / (v - u)


# consistency of the chord form with the drift (sanity)
piH = np.cumsum(rng.exponential(1.0, 5)); piL = piH + 0.4
th, rho = 0.37, 0.83
z = th * rho + (1 - th) * (1 - rho)
d_chord = float(delta_z(piH, piL, z, np.array([rho]))[0])
d_ref = delta_mix(list(piH), list(piL), th, rho)
print("chord form vs delta_mix:", d_chord, d_ref, flush=True)
out["chord_sanity"] = abs(d_chord - d_ref)

tot = 0
neg_slope_any = 0
neg_slope_while_positive = 0
neg_slope_while_positive_at_argmax = 0
Fdec = 0
for it in range(6000):
    N = int(rng.integers(3, 13))
    piH = np.cumsum(rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.2, 0.8]) * rng.choice([0.2, 1.0, 4.0]))
    gap = rng.exponential(1.0, N) * 0.6 + 1e-3
    piL = piH + gap
    if np.any(np.diff(piL) < 0) or piH[-1] <= piL[0]:
        continue
    tot += 1
    rhos = np.linspace(0.505, 0.999, 120)
    for z in rng.uniform(0.15, 0.85, 4):
        rr = rhos[rhos >= max(z, 1 - z) + 1e-3]
        if len(rr) < 5:
            continue
        d = np.array([float(delta_z(piH, piL, z, np.array([r_]))[0]) for r_ in rr])
        dd = np.diff(d)
        if np.any(dd < -1e-10):
            neg_slope_any += 1
            if np.any((dd < -1e-10) & (d[1:] > 0)):
                neg_slope_while_positive += 1
print("arrays", tot, "| (z,array) pairs with a decrease of Delta(z;rho) in rho:", neg_slope_any,
      "| decrease while positive:", neg_slope_while_positive, flush=True)
out["fixed_z"] = {"arrays": tot, "pairs_with_decrease": neg_slope_any, "decrease_while_positive": neg_slope_while_positive}

# (ii) convention overlap for logit A vs B
NS = [2, 3, 4, 6, 10, 20, 50]
def fam(name, pH, pL, c):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL
    def arr(N):
        n = N - 1
        m = np.arange(n + 1)
        if name == "A":
            base = c + (m * eH + (n - m) * eL) / N
            return KH / (base + eH / N), KL / (base + eL / N)
        base = c + m * eH + (n - m) * eL
        return KH / (base + eH), KL / (base + eL)
    return arr
def valid(arr, Ns):
    return all(np.all(arr(N)[1] > arr(N)[0]) and arr(N)[0][-1] > arr(N)[1][0] for N in Ns)
cnt = {"A_valid": 0, "B_valid": 0, "both_valid": 0}
rows = []
for pH in (1.3, 1.6, 2.0, 2.6, 3.4, 4.5):
    for pL in (0.4, 0.6, 0.8, 1.0, 1.2):
        if pH <= pL:
            continue
        for c in (0.01, 0.02, 0.05, 0.1, 0.3, 1.0, 3.0):
            aA, aB = fam("A", pH, pL, c), fam("B", pH, pL, c)
            vA, vB = valid(aA, NS), valid(aB, NS)
            cnt["A_valid"] += vA; cnt["B_valid"] += vB; cnt["both_valid"] += (vA and vB)
            if vA and vB:
                rA = [rho_c_first(*aA(N), ngrid=400) for N in NS]
                rB = [rho_c_first(*aB(N), ngrid=400) for N in NS]
                rows.append({"pH": pH, "pL": pL, "c": c, "A": [round(x, 4) for x in rA], "B": [round(x, 4) for x in rB]})
print("logit conventions validity counts:", cnt, flush=True)
for r_ in rows[:12]:
    print("  ", r_, flush=True)
out["convention_overlap"] = {"counts": cnt, "rows": rows}
save_json(out, os.path.join(RES, "10_conjM_fixed_z_and_convention_overlap.json"))

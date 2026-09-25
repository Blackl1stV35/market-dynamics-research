"""p29_19: (i) is {rho : F_N(rho) > 0} an up-set in the SMOOTH families of this note (logit MF/A/B on the p29_05 grid, quadratic family, 160 random cubic families)?
              (the N=81 step-payoff counterexample of p29_15/p29_18 shows it can fail for sharp monotone payoffs)
          (ii) check the derivative formula used in the note (3.3):  at an interior-branch point,
               F'(rho) = -(B_H'(1-rho) - B_L'(1-rho)) + (2X/t) [ alpha + beta - X/t + rho a'/(2 alpha) + (1-rho) b'/(2 beta) ],
               X = rho alpha - (1-rho) beta, alpha = sqrt(a), beta = sqrt(b), a' = B_H'(rho) + B_H'(1-rho), b' = B_L'(rho) + B_L'(1-rho),
               against a central finite difference of F, on random arrays."""
from p29_common import *
from p29_rc import *
import numpy as np
from scipy.stats import binom

start("p29_19")
rng = np.random.default_rng(1919)
RH = np.linspace(0.505, 0.9995, 300)


def upset_ok(piH, piL):
    F = np.array([F_of(piH, piL, float(r_)) for r_ in RH])
    pos = F > 0
    if not pos.any():
        return None
    first = int(np.argmax(pos))
    return bool(np.all(pos[first:]))


out = {}
# (i-a) logit families
NSL = [2, 3, 5, 10, 40, 200]
cnt = {"tested": 0, "upset": 0, "violations": []}
for name in ("MF", "A", "B"):
    for pH in (1.3, 1.6, 2.0, 2.6, 3.4):
        for pL in (0.6, 0.8, 1.0, 1.2):
            for c in (0.02, 0.1, 0.3, 1.0):
                eH, eL = np.exp(-pH), np.exp(-pL)
                KH, KL = pH * eH, pL * eL

                def arr(N):
                    n = N - 1
                    m = np.arange(n + 1)
                    if name == "MF":
                        den = c + (m / n) * eH + (1 - m / n) * eL
                        return KH / den, KL / den
                    if name == "A":
                        base = c + (m * eH + (n - m) * eL) / N
                        return KH / (base + eH / N), KL / (base + eL / N)
                    base = c + m * eH + (n - m) * eL
                    return KH / (base + eH), KL / (base + eL)
                ok = all(np.all(arr(N)[1] > arr(N)[0]) and arr(N)[0][-1] > arr(N)[1][0] for N in NSL)
                if not ok:
                    continue
                for N in NSL:
                    u = upset_ok(*arr(N))
                    if u is None:
                        continue
                    cnt["tested"] += 1
                    cnt["upset"] += int(u)
                    if not u:
                        cnt["violations"].append([name, pH, pL, c, N])
print("logit families (MF/A/B, N in {2,3,5,10,40,200}): tested", cnt["tested"], "up-set", cnt["upset"], "violations", cnt["violations"][:5], flush=True)
out["logit_upset"] = cnt

# (i-b) quadratic family, and random cubic families (mean-field), N in {2,3,6,26,101}
r = 1.5
tested = ups = 0
viol = []
for (CH, CL) in ((0.3, 0.0), (0.0, 0.3), (0.6, 0.4), (0.4, 0.6), (0.5, 0.5), (-0.3, -0.5)):
    for N in (2, 3, 6, 26, 101):
        fH = lambda x, CH=CH: r + r * x + CH * x * x
        fL = lambda x, CL=CL: 2 + r * x + CL * x * x
        u = upset_ok(*mf_pair(fH, fL, N))
        tested += 1; ups += int(bool(u))
        if not u:
            viol.append([CH, CL, N])
for it in range(120):
    while True:
        cH = rng.normal(0, 0.6, 4); cL = rng.normal(0, 0.6, 4)
        cH[0] = rng.uniform(0.5, 2.5); cL[0] = cH[0] + rng.uniform(0.1, 1.0)
        fH = lambda x, cH=cH: cH[0] + cH[1] * x + cH[2] * x**2 + cH[3] * x**3
        fL = lambda x, cL=cL: cL[0] + cL[1] * x + cL[2] * x**2 + cL[3] * x**3
        xs = np.linspace(0, 1, 1001)
        if np.all(fH(xs) < fL(xs)) and fH(1.0) > fL(0.0):
            break
    for N in (2, 4, 10, 40):
        u = upset_ok(*mf_pair(fH, fL, N))
        if u is None:
            continue
        tested += 1; ups += int(u)
        if not u:
            viol.append(["cubic", it, N])
print("quadratic + 120 random cubic mean-field families: tested", tested, "up-set", ups, "violations", viol[:5], flush=True)
out["poly_upset"] = {"tested": tested, "upset": ups, "violations": viol}

# (ii) derivative formula
def bern_d(pi, q):
    n = len(pi) - 1
    m = np.arange(n)
    dpi = np.diff(pi)
    return float(n * np.dot(dpi, binom.pmf(m, n - 1, q))) if n >= 1 else 0.0

errs = []
tested = 0
for it in range(3000):
    N = int(rng.integers(3, 30))
    piH = np.cumsum(rng.exponential(1.0, N) * rng.choice([0.2, 1.0, 3.0]))
    piL = piH + rng.exponential(1.0, N) * 0.6 + 1e-3
    if np.any(np.diff(piL) < 0) or piH[-1] <= piL[0]:
        continue
    rho = float(rng.uniform(0.55, 0.97))
    F, D0, a, b, zs = F_of(piH, piL, rho, return_parts=True)
    if zs is None or not (a > 0 and b > 0):
        continue
    # interior branch only if the interior value is the max (F equals the interior formula)
    t = 2 * rho - 1
    al, be = np.sqrt(a), np.sqrt(b)
    X = rho * al - (1 - rho) * be
    if abs(F - (D0 + X * X / t)) > 1e-12:
        continue
    h = 1e-6
    Fp_fd = (F_of(piH, piL, rho + h) - F_of(piH, piL, rho - h)) / (2 * h)
    A0, A1 = bern_d(piH, 1 - rho), bern_d(piH, rho)
    B0, B1 = bern_d(piL, 1 - rho), bern_d(piL, rho)
    ap, bp = A1 + A0, B1 + B0
    Fp_formula = -(A0 - B0) + (2 * X / t) * (al + be - X / t + rho * ap / (2 * al) + (1 - rho) * bp / (2 * be))
    errs.append(abs(Fp_fd - Fp_formula) / max(1.0, abs(Fp_fd)))
    tested += 1
print("derivative formula vs finite difference: tested", tested, "max relative error", max(errs) if errs else None, flush=True)
out["derivative_formula"] = {"tested": tested, "max_rel_err": max(errs) if errs else None}
save_json(out, os.path.join(RES, "19_upset_in_smooth_families_and_derivative_formula.json"))

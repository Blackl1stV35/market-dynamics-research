"""p29_05: claim C5.5 / C6 for logit payoffs.  Three N-seller logit families with two price points (beta = 1 WLOG: rescale prices):
   e_a = exp(-p_a), K_a = p_a e_a
   MF  (pure mean-field):      Pi_N(a;m) = K_a / (c + x e_H + (1-x) e_L),                       x = m/(N-1)
   A   (per-capita outside c): Pi_N(a;m) = K_a / (c + (1/N)[e_a + m e_H + (n-m) e_L])         (market size ~ N)
   B   (fixed outside v):      Pi_N(a;m) = K_a / (v + e_a + m e_H + (n-m) e_L)                (textbook N-firm logit; = A with c = v/N up to a factor 1/N)
For each family: keep only parameters for which (D) and (P) hold for EVERY N in the scan; compute rho_c(N); classify the direction.
Also the one-parameter MF family phi_H = lambda phi_L (lambda in ((c+eH)/(c+eL), 1)) where the sign switches."""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_05")
NS = [2, 3, 4, 6, 10, 20, 50]


def fam(name, pH, pL, c):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL

    def arr(N):
        n = N - 1
        m = np.arange(n + 1)
        if name == "MF":
            x = m / n
            den = c + x * eH + (1 - x) * eL
            return KH / den, KL / den
        if name == "A":
            base = c + (m * eH + (n - m) * eL) / N
            return KH / (base + eH / N), KL / (base + eL / N)
        if name == "B":
            base = c + m * eH + (n - m) * eL          # here c plays the role of v
            return KH / (base + eH), KL / (base + eL)
    return arr


def valid(arr, Ns):
    for N in Ns:
        H, L = arr(N)
        if not (np.all(L > H) and H[-1] > L[0]):
            return False
    return True


def classify(rc):
    if any(np.isnan(x) for x in rc):
        return "nan"
    d = np.diff(rc)
    if np.all(d > 1e-9):
        return "up"
    if np.all(d < -1e-9):
        return "down"
    if np.all(np.abs(d) <= 1e-9):
        return "flat"
    return "mixed"


results = {}
pHs = [1.3, 1.6, 2.0, 2.6, 3.4]
pLs = [0.6, 0.8, 1.0, 1.2]
cs = [0.02, 0.1, 0.3, 1.0]
example = {}
for name in ("MF", "A", "B"):
    cnt = {"up": 0, "down": 0, "mixed": 0, "flat": 0, "nan": 0, "invalid": 0}
    ex = {"up": None, "down": None, "mixed": None}
    for pH in pHs:
        for pL in pLs:
            if pH <= pL:
                continue
            for c in cs:
                arr = fam(name, pH, pL, c)
                if not valid(arr, NS):
                    cnt["invalid"] += 1
                    continue
                rc = [rho_c_first(*arr(N), ngrid=500) for N in NS]
                k = classify(rc)
                cnt[k] += 1
                if k in ex and ex[k] is None:
                    ex[k] = {"pH": pH, "pL": pL, "c": c, "N": NS, "rho_c": rc}
    results[name] = {"counts": cnt, "examples": ex}
    print(f"family {name}: counts {cnt}", flush=True)
    for k, v in ex.items():
        if v:
            print(f"   e.g. {k}: pH={v['pH']} pL={v['pL']} c={v['c']}  rho_c(N)={[round(x, 4) for x in v['rho_c']]}", flush=True)

# same parameters, two outside-option conventions (A: per-capita c;  B: fixed v = c)
flips = []
for pH in pHs:
    for pL in pLs:
        if pH <= pL:
            continue
        for c in cs:
            aA, aB = fam("A", pH, pL, c), fam("B", pH, pL, c)
            if valid(aA, NS) and valid(aB, NS):
                rA = [rho_c_first(*aA(N), ngrid=500) for N in NS]
                rB = [rho_c_first(*aB(N), ngrid=500) for N in NS]
                kA, kB = classify(rA), classify(rB)
                if kA != kB and {kA, kB} <= {"up", "down"}:
                    flips.append({"pH": pH, "pL": pL, "c": c, "A": kA, "B": kB, "rho_c_A": rA, "rho_c_B": rB})
results["convention_flips"] = flips
print("parameters where (A) and (B) conventions give opposite directions:", len(flips), flush=True)
for f in flips[:4]:
    print("   ", f["pH"], f["pL"], f["c"], "A:", f["A"], [round(x, 4) for x in f["rho_c_A"]], "| B:", f["B"], [round(x, 4) for x in f["rho_c_B"]], flush=True)

# one-parameter MF family phi_H = lam * phi_L: sign of d rho_c/dN as lam varies
pH, pL, c = 1.6, 1.0, 0.05
eH, eL = np.exp(-pH), np.exp(-pL)
lo = (c + eH) / (c + eL)
lam_rows = []
for lam in np.linspace(lo + 0.02, 0.995, 14):
    phiL = lambda x: 1.0 / (c + x * eH + (1 - x) * eL)
    phiH = lambda x, lam=lam: lam * phiL(x)
    NSl = [2, 3, 5, 10, 30, 100]
    assert phiH(1.0) > phiL(0.0)
    rc = [rho_c_first(*mf_pair(phiH, phiL, N), ngrid=800) for N in NSl]
    lam_rows.append({"lambda": float(lam), "rho_c": rc, "dir": classify(rc)})
    print("  lambda=%.3f  rho_c(N)=%s  %s" % (lam, [round(x, 4) for x in rc], classify(rc)), flush=True)
results["lambda_family"] = {"c": c, "pH": pH, "pL": pL, "lambda_lower_bound_from_P": lo, "rows": lam_rows}

# limits N -> infinity of the three families at one parameter set
lim = {}
for (pH, pL, c) in [(1.6, 1.0, 0.1), (2.0, 1.0, 0.3)]:
    for name in ("MF", "A", "B"):
        arr = fam(name, pH, pL, c)
        if not valid(arr, [2, 3, 5, 10, 30, 100, 300, 1000]):
            continue
        seq = [rho_c_first(*arr(N), ngrid=800) for N in (2, 5, 20, 100, 500, 2000)]
        lim[f"{name} pH={pH} pL={pL} c={c}"] = seq
        print(f"limit check {name} pH={pH} pL={pL} c={c}: rho_c(N=2,5,20,100,500,2000) = {[round(x, 5) for x in seq]}", flush=True)
results["limits"] = lim
save_json(results, os.path.join(RES, "05_logit_families.json"))

"""p29_01: (A) exact-arithmetic re-derivation of Cao-Hu's duopoly drift, theta_pm, rho_c, Example 1 numbers.
         (B) claim C2 (Theorem A): N-independence class, exact rational arithmetic; kernel dimension of the linear map Pi_N -> Delta_N.
Run: python p29_01_premise_and_thmA.py   (single process)
"""
import random
from p29_common import *
import sympy as sp
import mpmath as mp

start("p29_01")
out = {}

# ---------------- (A) premise check: the paper's duopoly ----------------
r = Fr(3, 2)
u = table1(r)
piH2 = [u["H"]["L"], u["H"]["H"]]          # Pi(H;m=0), Pi(H;m=1) = r, 2r
piL2 = [u["L"]["L"], u["L"]["H"]]          # 2, 2+r
assert piH2 == [r, 2 * r] and piL2 == [2, 2 + r]

def paper_delta(theta, rho, r):
    """Cao-Hu Delta via their formulas (.3)-(.4): joint probabilities (1)-(3)."""
    pHH = theta * rho**2 + (1 - theta) * (1 - rho)**2
    pHL = rho * (1 - rho)
    pLL = theta * (1 - rho)**2 + (1 - theta) * rho**2
    EH = (pHH * 2 * r + pHL * r) / (pHH + pHL)
    EL = (pHL * (2 + r) + pLL * 2) / (pHL + pLL)
    return EH - EL

def my_closed(theta, rho, r):
    t = 2 * rho - 1
    y = (2 * theta - 1)**2
    return -(2 - r) + r * t * t * (1 - y) / (1 - t * t * y)

bad = 0
n_checked = 0
for rho in [Fr(k, 40) for k in range(21, 40)] + [Fr(99, 100)]:
    for th in [Fr(k, 37) for k in range(1, 37)]:
        d1 = paper_delta(th, rho, r)
        d2 = my_closed(th, rho, r)
        d3 = delta_mix(piH2, piL2, th, rho)
        d4 = delta_brute(piH2, piL2, th, rho)
        n_checked += 1
        if not (d1 == d2 == d3 == d4):
            bad += 1
out["A_exact_equalities"] = {"points": n_checked, "mismatches": bad}
print("A: four exact expressions of Delta_2 agree at", n_checked, "points; mismatches:", bad)

mp.mp.dps = 40
rc = (1 + mp.sqrt((2 - mp.mpf(3) / 2) / (mp.mpf(3) / 2))) / 2
out["A_rho_c_r1.5"] = str(rc)
print("A: rho_c(1.5) =", rc)
# theta_pm at rho=0.85 and their Example 1 numbers
rho = mp.mpf("0.85"); rr = mp.mpf("1.5")
s = 2 * (2 - rr) * rho * (1 - rho) / ((rr - 1) * (2 * rho - 1)**2)
thm = (1 - mp.sqrt(1 - s)) / 2; thp = (1 + mp.sqrt(1 - s)) / 2
pHH = thp * rho**2 + (1 - thp) * (1 - rho)**2
pHL = rho * (1 - rho); pLL = 1 - pHH - 2 * pHL
pay = pHH * 2 * rr + pHL * rr + pHL * (2 + rr) + pLL * 2
out["A_example1"] = {"s": str(s), "theta_minus": str(thm), "theta_plus": str(thp), "pHH": str(pHH), "payoff": str(pay)}
print("A: s=%s theta_-=%s theta_+=%s pHH=%s payoff=%s" % tuple(mp.nstr(x, 8) for x in (s, thm, thp, pHH, pay)))
# Delta vanishes at paper's theta_pm
z1 = paper_delta(thp, rho, rr); z2 = paper_delta(thm, rho, rr)
out["A_delta_at_theta_pm"] = [str(z1), str(z2)]
print("A: Delta(theta_+), Delta(theta_-) =", mp.nstr(z1, 5), mp.nstr(z2, 5))
# symmetry about 1/2
sym = max(abs(my_closed(Fr(k, 41), Fr(17, 20), r) - my_closed(1 - Fr(k, 41), Fr(17, 20), r)) for k in range(1, 41))
out["A_symmetry_max_abs"] = str(sym)
print("A: max |Delta_2(theta)-Delta_2(1-theta)| =", sym)

# ---------------- (B) Theorem A ----------------
# B1: pairwise-average class (survey's family) has Delta_N == Delta_2 exactly, N = 2..9
rows = []
for N in range(2, 10):
    piH, piL = pairwise_average(u, N)
    # survey's own form: Pi(H;l)=2r - r l/(N-1), Pi(L;l)=2+r - r l/(N-1), l = n-m
    n = N - 1
    piH_s = [2 * r - r * Fr(n - m, n) for m in range(n + 1)]
    piL_s = [2 + r - r * Fr(n - m, n) for m in range(n + 1)]
    assert piH == piH_s and piL == piL_s, "survey's family equals the pairwise average of Table 1"
    mism = 0
    for rho in [Fr(3, 5), Fr(17, 20), Fr(19, 20)]:
        for th in [Fr(1, 9), Fr(1, 3), Fr(1, 2), Fr(7, 10), Fr(8, 9)]:
            d2 = delta_mix(piH2, piL2, th, rho)
            dN = delta_mix(piH, piL, th, rho)
            if N <= 7:
                assert dN == delta_brute(piH, piL, th, rho)
            if dN != d2:
                mism += 1
    rows.append({"N": N, "mismatches_vs_N2": mism})
out["B1_pairwise_average"] = rows
print("B1: pairwise-average class, mismatches vs N=2 (all should be 0):", [x["mismatches_vs_N2"] for x in rows])

# general affine (alpha_a, beta_a) with different slopes per own action
rows = []
for N in range(2, 8):
    n = N - 1
    al = {"H": Fr(3, 7), "L": Fr(11, 5)}
    be = {"H": Fr(5, 3), "L": Fr(-2, 9)}
    piH = [al["H"] + be["H"] * Fr(m, n) for m in range(n + 1)]
    piL = [al["L"] + be["L"] * Fr(m, n) for m in range(n + 1)]
    ref = [al["H"], al["H"] + be["H"]], [al["L"], al["L"] + be["L"]]
    mism = sum(delta_mix(piH, piL, th, rho) != delta_mix(ref[0], ref[1], th, rho)
               for rho in [Fr(3, 5), Fr(4, 5)] for th in [Fr(1, 4), Fr(1, 2), Fr(3, 4)])
    rows.append({"N": N, "mismatches": mism})
out["B1b_general_affine"] = rows
print("B1b: general affine class (different slopes per action):", [x["mismatches"] for x in rows])

# B2: adding a common reflection-symmetric psi leaves Delta unchanged; asymmetric psi or one-action psi changes it;
#     un-normalised additive class changes with N.
N = 5; n = N - 1
piH, piL = pairwise_average(u, N)
psi_sym = [Fr(3), Fr(-1), Fr(7, 2), Fr(-1), Fr(3)]
psi_asym = [Fr(0), Fr(1), Fr(0), Fr(0), Fr(0)]
def chk(pH_, pL_):
    return max(abs(delta_mix(pH_, pL_, th, rho) - delta_mix(piH2, piL2, th, rho))
               for rho in [Fr(3, 5), Fr(4, 5)] for th in [Fr(1, 4), Fr(1, 2), Fr(3, 4)])
out["B2"] = {
    "common_symmetric_psi": str(chk([x + p for x, p in zip(piH, psi_sym)], [x + p for x, p in zip(piL, psi_sym)])),
    "common_asymmetric_psi": str(chk([x + p for x, p in zip(piH, psi_asym)], [x + p for x, p in zip(piL, psi_asym)])),
    "symmetric_psi_on_H_only": str(chk([x + p for x, p in zip(piH, psi_sym)], piL)),
}
print("B2: max |Delta_5 - Delta_2|: common symmetric psi:", out["B2"]["common_symmetric_psi"],
      "| common asymmetric psi:", float(Fr(out["B2"]["common_asymmetric_psi"])),
      "| symmetric psi on H only:", float(Fr(out["B2"]["symmetric_psi_on_H_only"])))
# un-normalised additive: Pi(a;m) = alpha_a + beta_a m with N-independent beta
rows = []
for N in range(2, 7):
    n = N - 1
    piH = [r + r * m for m in range(n + 1)]
    piL = [Fr(2) + r * m for m in range(n + 1)]
    D0, a, b = three_numbers(piH, piL, Fr(17, 20))
    rows.append({"N": N, "D0": float(D0), "a": float(a), "b": float(b)})
out["B2_unnormalised_additive"] = rows
print("B2: un-normalised additive (each rival adds fixed externality r): (D0,a,b) at rho=.85:",
      [(x["N"], round(x["D0"], 4), round(x["a"], 4), round(x["b"], 4)) for x in rows])

# B3: kernel of the linear map Pi_N -> Delta_N(.;.) has dimension ceil(N/2)  (exact rational rank)
rows = []
random.seed(20260925)
for N in range(2, 8):
    n = N - 1
    pts = [(Fr(random.randint(1, 96), 97), Fr(random.randint(52, 96), 97)) for _ in range(4 * 2 * N + 12)]
    cols = []
    for a_ in range(2):
        for m in range(N):
            piH = [Fr(0)] * N; piL = [Fr(0)] * N
            (piH if a_ == 0 else piL)[m] = Fr(1)
            cols.append([delta_mix(piH, piL, th, rho) for th, rho in pts])
    M = sp.Matrix(len(pts), 2 * N, lambda i, j: sp.Rational(cols[j][i].numerator, cols[j][i].denominator))
    rank = M.rank()
    ker = 2 * N - rank
    rows.append({"N": N, "n_unknowns": 2 * N, "rank": rank, "kernel_dim": ker, "predicted_ceil(N/2)": (N + 1) // 2})
    print("B3: N=%d rank=%d kernel_dim=%d predicted=%d" % (N, rank, ker, (N + 1) // 2), flush=True)
out["B3_kernel_dimension"] = rows

save_json(out, os.path.join(RES, "01_premise_and_thmA.json"))

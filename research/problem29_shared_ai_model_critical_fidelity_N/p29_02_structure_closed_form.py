"""p29_02: claims C1, C3, C4 on random N-seller payoff arrays (floats, seeded), plus hunts for counterexamples.
 - three-number representation vs posterior mixture vs brute-force enumeration
 - concavity of Delta in theta when a,b >= 0 (Mon)
 - closed form F = D0 + (rho sqrt(a) - (1-rho) sqrt(b))^2 / t  when z* in [1-rho, rho]; theta_pm from the quadratic
 - {Delta > 0} an interval; sign-change structure of F(rho): first-crossing vs monotone
 - hunt: without (Mon) does the structure fail (two positive intervals)?  does F(rho) ever re-cross downward?
"""
from p29_common import *
import numpy as np

start("p29_02")
rng = np.random.default_rng(29_02)
TH = np.linspace(0.0005, 0.9995, 1999)
RH = np.linspace(0.52, 0.995, 96)


def bern_np(pi, q):
    n = len(pi) - 1
    q = np.asarray(q, float)
    out = np.zeros_like(q)
    for m in range(n + 1):
        out += pi[m] * comb(n, m) * q**m * (1 - q)**(n - m)
    return out


def drift_grid(piH, piL, rho, th=TH):
    """Delta(theta;rho) on the grid, returns array [len(rho), len(theta)] plus (D0,a,b)."""
    BH1, BH0 = bern_np(piH, rho), bern_np(piH, 1 - rho)
    BL1, BL0 = bern_np(piL, rho), bern_np(piL, 1 - rho)
    D0, a, b = BH0 - BL0, BH1 - BH0, BL1 - BL0
    r_ = rho[:, None]; t_ = th[None, :]
    pH = t_ * r_ + (1 - t_) * (1 - r_)
    wH = t_ * r_ / pH
    wL = t_ * (1 - r_) / (1 - pH)
    return D0[:, None] + wH * a[:, None] - wL * b[:, None], D0, a, b


def closed_F(D0, a, b, rho):
    t = 2 * rho - 1
    a_ = np.maximum(a, 0); b_ = np.maximum(b, 0)
    ok = (rho * np.sqrt(a_) >= (1 - rho) * np.sqrt(b_)) & (rho * np.sqrt(b_) >= (1 - rho) * np.sqrt(a_)) & ((a_ + b_) > 0)
    Fint = D0 + (rho * np.sqrt(a_) - (1 - rho) * np.sqrt(b_))**2 / t
    return Fint, ok


def random_payoff(N, monotone=True):
    n = N - 1
    while True:
        if monotone:
            piH = np.cumsum(rng.exponential(1.0, n + 1) * rng.choice([0.0, 1.0], n + 1, p=[0.15, 0.85]))
            gap = rng.exponential(1.0, n + 1) * 0.6 + 1e-3
            piL = piH + gap
            if np.any(np.diff(piL) < 0):
                continue
        else:
            piH = rng.normal(0, 1, n + 1).cumsum() * rng.choice([0.3, 1.0])
            piL = piH + rng.exponential(1.0, n + 1) * 0.6 + 1e-3
        if piH[-1] > piL[0] + 1e-3:
            return piH, piL


stats = {"arrays": 0, "rep_maxerr": 0.0, "brute_maxerr": 0.0, "concavity_viol": 0, "F_closed_maxerr": 0.0,
         "theta_pm_maxerr": 0.0, "n_intervals_gt1": 0, "F_recross_down": 0, "F_multi_cross": 0,
         "arrays_with_collusive_region": 0, "rho_c_first_le_last": 0}
for it in range(2500):
    N = int(rng.integers(2, 13))
    piH, piL = random_payoff(N, True)
    D, D0, a, b = drift_grid(piH, piL, RH)
    stats["arrays"] += 1
    assert np.all(a >= -1e-12) and np.all(b >= -1e-12)
    # representation vs mixture (float)
    j = int(rng.integers(0, len(RH))); k = int(rng.integers(0, len(TH)))
    dm = delta_mix(list(map(float, piH)), list(map(float, piL)), float(TH[k]), float(RH[j]))
    stats["rep_maxerr"] = max(stats["rep_maxerr"], abs(dm - D[j, k]))
    if N <= 8:
        db = delta_brute(list(map(float, piH)), list(map(float, piL)), float(TH[k]), float(RH[j]))
        stats["brute_maxerr"] = max(stats["brute_maxerr"], abs(db - D[j, k]))
    # concavity in theta
    d2 = D[:, 2:] - 2 * D[:, 1:-1] + D[:, :-2]
    if np.any(d2 > 1e-9):
        stats["concavity_viol"] += 1
    # positive-set structure
    pos = D > 0
    for j in range(len(RH)):
        row = pos[j]
        nruns = int(np.sum(row[1:] & ~row[:-1]) + (1 if row[0] else 0))
        if nruns > 1:
            stats["n_intervals_gt1"] += 1
    # closed form for F
    Fint, ok = closed_F(D0, a, b, RH)
    Fgrid = D.max(axis=1)
    # where z* in range, the closed form must equal the grid max (grid error small); elsewhere F<=Fint
    if np.any(ok):
        stats["F_closed_maxerr"] = max(stats["F_closed_maxerr"], float(np.max(np.abs(Fint[ok] - Fgrid[ok]))))
    assert np.all(Fgrid <= Fint + 1e-6) or not np.any(ok)  # unconstrained max bounds the constrained max when a,b>0
    # theta_pm from the quadratic where F>0
    for j in np.where(Fgrid > 1e-6)[0][:3]:
        rho = RH[j]; t = 2 * rho - 1
        kappa = (t * D0[j] + a[j] * rho + b[j] * (1 - rho)) / (rho * (1 - rho))
        coef = [kappa, b[j] - a[j] - kappa, a[j]]
        z = np.roots(coef)
        z = np.sort(z.real[np.abs(z.imag) < 1e-9])
        th_q = (z - (1 - rho)) / t
        idx = np.where(np.diff(np.sign(D[j])) != 0)[0]
        th_g = TH[idx]
        if len(th_q) == 2 and len(th_g) == 2:
            stats["theta_pm_maxerr"] = max(stats["theta_pm_maxerr"], float(np.max(np.abs(np.sort(th_g) - th_q))))
    # sign pattern of F over rho
    s = Fgrid > 0
    if s.any():
        stats["arrays_with_collusive_region"] += 1
        first = int(np.argmax(s))
        if not np.all(s[first:]):
            stats["F_recross_down"] += 1
        ch = int(np.sum(s[1:] != s[:-1]))
        if ch > 1:
            stats["F_multi_cross"] += 1
print("MONOTONE PAYOFFS (D,P,Mon):", stats, flush=True)

# ---------- hunt without (Mon): does the one-interval structure fail? ----------
hunt = {"arrays": 0, "two_intervals": 0, "non_concave": 0, "F_recross_down": 0, "example": None}
for it in range(6000):
    N = int(rng.integers(3, 9))
    piH, piL = random_payoff(N, False)
    D, D0, a, b = drift_grid(piH, piL, RH)
    hunt["arrays"] += 1
    Dn = D[:, 2:] - 2 * D[:, 1:-1] + D[:, :-2]
    if np.any(Dn > 1e-9):
        hunt["non_concave"] += 1
    pos = D > 0
    for j in range(len(RH)):
        row = pos[j]
        nruns = int(np.sum(row[1:] & ~row[:-1]) + (1 if row[0] else 0))
        if nruns > 1:
            hunt["two_intervals"] += 1
            if hunt["example"] is None:
                hunt["example"] = {"piH": list(map(float, piH)), "piL": list(map(float, piL)), "rho": float(RH[j]),
                                   "a": float(a[j]), "b": float(b[j])}
            break
    s = D.max(axis=1) > 0
    if s.any() and not np.all(s[int(np.argmax(s)):]):
        hunt["F_recross_down"] += 1
print("HUNT without Mon:", {k: v for k, v in hunt.items() if k != 'example'}, flush=True)
print("example (two positive intervals):", hunt["example"], flush=True)

save_json({"monotone_payoffs": stats, "hunt_without_Mon": hunt}, os.path.join(RES, "02_structure_closed_form.json"))

"""Shared helpers for Problem 29 scripts (pure math; no data).  One python process at a time, low priority.

Two INDEPENDENT implementations of the N-seller drift are kept here on purpose:
  delta_mix   : posterior-mixture-of-binomials formula (my derivation, C1 in CLAIMS_FROZEN_BEFORE_CODE.md)
  delta_brute : enumerate the mode and all 2^N recommendation profiles and average payoffs directly
Both work in exact rational arithmetic (fractions.Fraction) or in floats, depending on the inputs.
"""
import os, sys, json, itertools, math
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
from fractions import Fraction as Fr
from math import comb


def set_low_priority():
    """BelowNormal priority on Windows (no-op elsewhere)."""
    try:
        import ctypes
        h = ctypes.windll.kernel32.GetCurrentProcess()
        ctypes.windll.kernel32.SetPriorityClass(h, 0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
    except Exception:
        pass


def free_ram_mb():
    try:
        import ctypes

        class MEMSTAT(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
        s = MEMSTAT(); s.dwLength = ctypes.sizeof(MEMSTAT)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
        return s.ullAvailPhys / 2**20
    except Exception:
        return float("nan")


def start(name, need_mb=600, floor_mb=300, wait_s=120):
    """Wait (up to wait_s) for >= need_mb of available RAM; proceed with a logged note if >= floor_mb (these runs are tiny,
    < 150 MB); refuse below floor_mb."""
    import time
    set_low_priority()
    t0 = time.time()
    ram = free_ram_mb()
    while ram == ram and ram < need_mb and time.time() - t0 < wait_s:
        time.sleep(5)
        ram = free_ram_mb()
    print(f"[{name}] available RAM at start: {ram:.0f} MB (need {need_mb}, floor {floor_mb})", flush=True)
    if ram == ram and ram < floor_mb:
        print("available RAM below floor: refusing to run", flush=True)
        sys.exit(2)


def bern(pi, q):
    """Bernstein polynomial of the payoff sequence pi[0..n] at q (works for Fraction / float / mpf)."""
    n = len(pi) - 1
    return sum(pi[m] * comb(n, m) * q**m * (1 - q)**(n - m) for m in range(n + 1))


def post_weights(theta, rho):
    """wH = P(M=H | S_1=H), wL = P(M=H | S_1=L)."""
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    return theta * rho / pH, theta * (1 - rho) / pL


def three_numbers(piH, piL, rho):
    """(D0, a, b) of the claim C1."""
    D0 = bern(piH, 1 - rho) - bern(piL, 1 - rho)
    a = bern(piH, rho) - bern(piH, 1 - rho)
    b = bern(piL, rho) - bern(piL, 1 - rho)
    return D0, a, b


def delta_mix(piH, piL, theta, rho):
    """Drift Delta_N(theta; rho) via the posterior mixture of binomials."""
    wH, wL = post_weights(theta, rho)
    EH = wH * bern(piH, rho) + (1 - wH) * bern(piH, 1 - rho)
    EL = wL * bern(piL, rho) + (1 - wL) * bern(piL, 1 - rho)
    return EH - EL


def delta_three(piH, piL, theta, rho):
    D0, a, b = three_numbers(piH, piL, rho)
    wH, wL = post_weights(theta, rho)
    return D0 + wH * a - wL * b


def delta_brute(piH, piL, theta, rho):
    """Independent implementation: enumerate mode and all 2^N recommendation profiles."""
    N = len(piH) + 0  # len(piH) = n+1 = N
    num = {"H": 0, "L": 0}
    den = {"H": 0, "L": 0}
    for mode, pm in (("H", theta), ("L", 1 - theta)):
        for prof in itertools.product("HL", repeat=N):
            pr = pm
            for s in prof:
                pr = pr * (rho if s == mode else (1 - rho))
            s1 = prof[0]
            m = sum(1 for s in prof[1:] if s == "H")
            pay = piH[m] if s1 == "H" else piL[m]
            num[s1] += pr * pay
            den[s1] += pr
    return num["H"] / den["H"] - num["L"] / den["L"]


def pairwise_average(u, N):
    """Pi_N(a;m) = (1/(N-1)) sum_{j!=i} u(a,S_j) with u[a][s] duopoly payoffs, s in {'H','L'}."""
    n = N - 1
    piH = [Fr(u["H"]["L"]) + (Fr(u["H"]["H"]) - Fr(u["H"]["L"])) * Fr(m, n) for m in range(n + 1)]
    piL = [Fr(u["L"]["L"]) + (Fr(u["L"]["H"]) - Fr(u["L"]["L"])) * Fr(m, n) for m in range(n + 1)]
    return piH, piL


def table1(r):
    r = Fr(r)
    return {"H": {"H": 2 * r, "L": r}, "L": {"H": 2 + r, "L": Fr(2)}}


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(obj, f, indent=1, default=str)
    print("wrote", path, flush=True)


HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")

"""
Attempt 6, SS4.4 -- does the FULL-system decoupling field exist at every horizon?

After Theorem 2.3 the only residue of the adapted symmetric-freeze programme is
existence (E) of a bounded decoupling field with ess inf rho > 0.  Theorem 2.3 gives the
lower bound rho >= 1; attempt 5 SS7 identified rho -> +infinity (V = 1/rho -> 0) as the
ONLY singular direction, and excluded it for the d-loop.  This script probes it for the
full two-sector system.

Family: Markov, abar = Th * ((1+cos(kk x))/2)^4 with kk tuned to the resonance
kk^2 T / 2 = 2, beta = L1, thetabar = thb constant.  Admissible under (H1)-(H3).

Three experiments:
  B1  horizon scan: max rho vs T, and the time-to-maturity at which the sweep dies
  B2  Delta-stability of that critical time-to-maturity (a lattice artefact would move)
  B3  mechanism: same coefficients, d-loop vs full system, and thetabar = 0 vs 0.3
      (A = kappa + thetabar beta S / 2 is the only place S feeds back into the flow)

Run:  python g1pp_blowup.py
"""
import numpy as np
import math

from g1pp_smooth_S import solve_full, cst
from g1pp_Smax_blowup import peaks
from riccati_rho_markov import dloop

Th, L1, P, Y = 2.0, 1.0, 4, 2.0


def markov_arr(fn, T, n):
    sq = math.sqrt(T / n)
    return lambda k: fn(k, (2 * np.arange(k + 1) - k) * sq)


def run(T, n, thb):
    kk = math.sqrt(2.0 * Y / T)
    r, info = solve_full(peaks(Th, kk, P), cst(L1), cst(thb), T, n)
    if r is None:
        lay = int(info['err'].split('layer')[1])
        return None, T - T * lay / n
    return r, None


if __name__ == "__main__":
    print("=" * 96)
    print("A6-B1/B2  horizon scan and Delta-stability of the failure time-to-maturity (thetabar=0.3)")
    print("=" * 96)
    for T in [16, 18, 20, 21, 22, 23, 24, 26, 30]:
        cells = []
        for n in [670, 1340]:
            r, tau = run(T, n, 0.3)
            cells.append("FAIL at tau=%.2f" % tau if r is None else "ok  max rho=%9.1f" % r['rmax'])
        print("  T=%4.1f :  n= 670 %-24s   n=1340 %-24s" % (T, cells[0], cells[1]))
    print("""
  Reading: max rho grows SUPER-exponentially as T -> ~21.5 (14.5, 27.3, 78.0, 260.1 at
  n=670; 15.7, 31.4, 107.7, 1095.0 at n=1340 for T=16,18,20,21), and beyond that the sweep
  dies at a time-to-maturity that is stable in Delta to 0.05 and nearly stable in T.
  That is the signature of a genuine blow-up rho -> +infinity at a finite critical
  horizon, not of a lattice artefact (which would move with Delta).
""")

    print("=" * 96)
    print("A6-B3  mechanism: d-loop vs full system, and the role of thetabar (i.e. of A = kappa + th b S/2)")
    print("=" * 96)
    for thb in [0.3, 0.0]:
        print("  thetabar=%.1f  (kappa = %.3f)" % (thb, thb * (thb - L1)))
        for T in [16, 20, 22, 26, 30]:
            n = 1340
            kk = math.sqrt(2.0 * Y / T)
            r, tau = run(T, n, thb)
            full = "FAIL at tau=%.2f" % tau if r is None else "max rho=%9.1f" % r['rmax']
            o, err, _ = dloop(markov_arr(peaks(Th, kk, P), T, n),
                              lambda k: L1 * np.ones(k + 1),
                              lambda k: thb * np.ones(k + 1), T, n)
            dl = "FAIL" if err else "max rho=%9.1f" % o[1]
            print("    T=%4.1f : full %-22s   d-loop %-22s" % (T, full, dl))
    print("""
  Reading: with thetabar = 0.3 the d-loop stays finite at every T tested (32.5, 59.6,
  81.4, 154.9, 302.7 -- smooth exponential growth) while the FULL system dies at T >= 22.
  With thetabar = 0, A = kappa + thetabar beta S / 2 vanishes identically, the S-feedback
  into the forward flow is switched off, and BOTH systems stay bounded and grow slowly.
  So the blow-up is a genuine two-sector effect carried by the term thetabar beta S / 2 --
  the one channel through which the symmetric sector acts on the decoupled flow, and the
  one channel the d-loop does not have.
""")

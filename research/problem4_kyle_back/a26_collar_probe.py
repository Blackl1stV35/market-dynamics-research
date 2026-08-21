"""
Attempt 26 -- collar probe: the tau=0.5 quad row's Om_NT/G_NT columns print
0.0000 because the early near-touch set (zeta >= 1.5*max zeta with max zeta
still far from 0) reaches the near-line collar, where every touch quantity
vanishes.  This probe re-runs the quad model at coarse resolution and prints
the minimum of Omega_1 and G_1 over the near-touch set with 6 digits plus
the location of the minimizer, confirming the values are positive underflow
(collar limit), not sign crossings.

Run: python a26_collar_probe.py  -> a26_collar_probe_out.txt
"""
import numpy as np
from a26_touch_numerics import model_ext, solve_touch  # reuse the solver
from scipy.linalg import solve_banded


def probe(Y=14.0, N=2401, dtau=2.0e-4, taus=(0.25, 0.5, 1.0)):
    dH, d2H, Hf = model_ext('quad')
    y = np.linspace(-Y, Y, N)
    dy_ = y[1] - y[0]
    xx = 1.0/(1.0 + np.exp(-y))
    chi = xx*(1.0 - xx)
    chip = 1.0 - 2.0*xx
    A1 = 2*(1.0 - xx)
    A2 = -2.0*xx
    th_y = np.tanh(y/2)
    q0 = float(dH(np.array([2.0]))[0])
    qt = float(-dH(np.array([-2.0]))[0])
    H2 = float(Hf(np.array([2.0]))[0])
    Hm2 = float(Hf(np.array([-2.0]))[0])
    u1 = np.zeros(N)
    u2 = np.zeros(N)
    q = np.zeros(N)
    nsteps = int(round(taus[-1]/dtau))
    out_steps = {int(round(t/dtau)): t for t in taus}

    def grad_y(u):
        g = np.empty_like(u)
        g[1:-1] = (u[2:] - u[:-2])/(2*dy_)
        g[0] = (u[1] - u[0])/dy_
        g[-1] = (u[-1] - u[-2])/dy_
        return g

    def solve_q(g1, g2, q_init):
        qq = q_init.copy()
        for _ in range(60):
            Z1 = A1 + qq*g1
            Z2 = A2 + qq*g2
            G = qq - (dH(Z1) - dH(Z2))
            Gp = 1.0 - (d2H(Z1)*g1 - d2H(Z2)*g2)
            Gp = np.where(np.abs(Gp) < 1e-12, 1e-12, Gp)
            qn = qq - G/Gp
            if np.max(np.abs(qn - qq)) < 1e-13:
                return qn
            qq = qn
        return qq

    for n in range(1, nsteps + 1):
        tau = n*dtau
        g1 = grad_y(u1)
        g2 = grad_y(u2)
        q = solve_q(g1, g2, q)
        Z1 = A1 + q*g1
        Z2 = A2 + q*g2
        Xbar = xx*dH(Z1) + (1.0 - xx)*dH(Z2)
        b = 0.5*q**2*th_y - q*Xbar
        w1_0 = (2.0/q0)*(1.0 - np.exp(q0**2*tau))
        w2_1 = (2.0/qt)*(np.exp(qt**2*tau) - 1.0)
        q2 = q*q
        r = dtau*0.5*q2/dy_**2
        for (uu, rhs_e, lo, hi) in ((u1, b*g1 + Hf(Z1),
                                     tau*H2 + xx[0]*w1_0, 0.0),
                                    (u2, b*g2 + Hf(Z2),
                                     0.0, tau*Hm2 - (1 - xx[-1])*w2_1)):
            ab = np.zeros((3, N))
            ab[0, 1:] = -r[:-1]
            ab[1, :] = 1.0 + 2.0*r
            ab[2, :-1] = -r[1:]
            rhs = uu + dtau*rhs_e
            ab[1, 0] = 1.0
            ab[0, 1] = 0.0
            rhs[0] = lo
            ab[1, -1] = 1.0
            ab[2, -2] = 0.0
            rhs[-1] = hi
            new = solve_banded((1, 1), ab, rhs)
            if uu is u1:
                u1 = new
            else:
                u2 = new
        if n in out_steps:
            g1 = grad_y(u1)
            g2 = grad_y(u2)
            q = solve_q(g1, g2, q)
            Z1 = A1 + q*g1
            Z2 = A2 + q*g2
            eta1 = -2.0*chi + grad_y(q*g1)
            D = Z1 - Z2
            av = Z1
            bv = -Z2
            Zb = xx*Z1 + (1.0 - xx)*Z2
            dlt = grad_y(D)
            SP = chip*Zb + chi*D
            C = 2.0*(1.0 - xx)*D - av
            m = (chi >= 1e-8)
            m[:3] = False
            m[-3:] = False
            idx = np.where(m)[0]
            zeta = eta1[idx]/chi[idx]
            zmax = float(np.max(zeta))
            NT = idx[zeta >= 1.5*zmax]
            Om = (D*SP - C*dlt)[NT]
            jm = int(np.argmin(Om))
            kap = 0.25
            G1 = (2.0*D*SP - 2.0*C*dlt - 2.0*kap*chi*D**3
                  + kap*(1.0 - xx)*(1.0 - 3.0*xx)*D**4
                  + 6.0*kap*(1.0 - xx)*D**3*dlt
                  + 3.0*kap*D**2*dlt**2 + 2.0*kap**2*chi*D**5)[NT]
            jg = int(np.argmin(G1))
            print(f"tau={tau:5.2f}  max zeta1={zmax:9.4f}  |NT|={len(NT)}")
            print(f"   min Omega_1 over NT = {Om[jm]:12.6e} "
                  f"at x={xx[NT[jm]]:9.6f}")
            print(f"   min G_1(k=1/4)  NT  = {G1[jg]:12.6e} "
                  f"at x={xx[NT[jg]]:9.6f}")
            print(f"   sign check: min Omega_1 > 0: {Om[jm] > 0};  "
                  f"min G_1 > 0: {G1[jg] > 0}", flush=True)


if __name__ == '__main__':
    probe()

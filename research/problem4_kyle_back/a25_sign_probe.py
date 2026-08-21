"""
Attempt 25 -- float-robust sign probe for the deep-tail artifact seen in
a25_cap_numerics.py's quad Y=30 config at tau <= 1.

Mechanism of the artifact: zeta_i = -2 + (1/chi)*dy(q*g_i); at y ~ -29.7,
chi ~ 2.5e-13, and the absolute float noise in dy(q*g_i) (~1e-12) divided
by chi produces O(10-100) spurious values of either sign, while the true
zeta there is the boundary trace -2 e^{4 tau}.  The chi-WEIGHTED
diagnostics (max chi|z|, max s) are computed without the division and are
unaffected (they agree across Y = 22/26/30 to 5 digits).

This probe re-runs the quad Y=30 grid to tau = 1 and prints, alongside
the naive max zeta_i:
    max eta_i = max_x [ -2*chi + dy(q*g_i) ]   (NO chi-division: noise
                floor ~1e-12 absolute)
    max zeta_i over {chi >= 1e-8}              (the division is safe there)
so the sign conjecture is probed at the correct float scale.

Run:  python a25_sign_probe.py
"""
import numpy as np
from scipy.linalg import solve_banded

from a25_cap_numerics import model_ext


def probe(kind, Y, N, dtau, tau_out):
    dH, d2H, Hf = model_ext(kind)
    y = np.linspace(-Y, Y, N)
    dy = y[1] - y[0]
    xx = 1.0/(1.0 + np.exp(-y))
    chi = xx*(1.0 - xx)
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
    nsteps = int(round(tau_out[-1]/dtau))
    out_steps = {int(round(t/dtau)): t for t in tau_out}

    def grad_y(u):
        g = np.empty_like(u)
        g[1:-1] = (u[2:] - u[:-2])/(2*dy)
        g[0] = (u[1] - u[0])/dy
        g[-1] = (u[-1] - u[-2])/dy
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

    def implicit_step(u, q2, rhs_expl, bc_lo, bc_hi):
        r = dtau*0.5*q2/dy**2
        ab = np.zeros((3, N))
        ab[0, 1:] = -r[:-1]
        ab[1, :] = 1.0 + 2.0*r
        ab[2, :-1] = -r[1:]
        rhs = u + dtau*rhs_expl
        ab[1, 0] = 1.0
        ab[0, 1] = 0.0
        rhs[0] = bc_lo
        ab[1, -1] = 1.0
        ab[2, -2] = 0.0
        rhs[-1] = bc_hi
        return solve_banded((1, 1), ab, rhs)

    print(f"  --- sign probe: {kind}  Y={Y} N={N} dtau={dtau:g} ---")
    print(f"   {'tau':>5} {'max eta1':>12} {'max eta2':>12} "
          f"{'max z1|chi>=1e-8':>17} {'max z2|chi>=1e-8':>17} "
          f"{'max z1 (naive)':>15}")
    for n in range(1, nsteps + 1):
        tau = n*dtau
        g1 = grad_y(u1)
        g2 = grad_y(u2)
        q = solve_q(g1, g2, q)
        Z1 = A1 + q*g1
        Z2 = A2 + q*g2
        Xbar = xx*dH(Z1) + (1.0 - xx)*dH(Z2)
        bdr = 0.5*q**2*th_y - q*Xbar
        w1_0 = (2.0/q0)*(1.0 - np.exp(q0**2*tau)) if q0 > 0 else 0.0
        w2_1 = (2.0/qt)*(np.exp(qt**2*tau) - 1.0) if qt > 0 else 0.0
        u1 = implicit_step(u1, q*q, bdr*g1 + Hf(Z1),
                           tau*H2 + xx[0]*w1_0, 0.0)
        u2 = implicit_step(u2, q*q, bdr*g2 + Hf(Z2),
                           0.0, tau*Hm2 - (1.0 - xx[-1])*w2_1)
        if n in out_steps:
            g1 = grad_y(u1)
            g2 = grad_y(u2)
            q = solve_q(g1, g2, q)
            eta1 = -2.0*chi + grad_y(q*g1)
            eta2 = -2.0*chi + grad_y(q*g2)
            zeta1 = eta1/chi
            zeta2 = eta2/chi
            m = slice(3, N - 3)
            safe = chi >= 1e-8
            safe[:3] = False
            safe[-3:] = False
            print(f"   {tau:5.2f} {np.max(eta1[m]):12.4e} "
                  f"{np.max(eta2[m]):12.4e} "
                  f"{np.max(zeta1[safe]):17.5g} {np.max(zeta2[safe]):17.5g} "
                  f"{np.max(zeta1[m]):15.5g}", flush=True)


if __name__ == '__main__':
    probe('quad', 30.0, 7001, 5.0e-5, [0.25, 0.5, 1.0])

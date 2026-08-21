"""
Attempt 25 -- extended stress-test of (CAP), the level-2 sign conjecture
(SGN2): zeta_i <= 0, the weaker single-scalar invariant s := eta1+eta2 =
dy(Zhat1+Zhat2) <= 0 (the exact hypothesis of Theorem Q.3'), and the
order-preservation gap D = Zhat1 - Zhat2 (whose positive lower bound is
Corollary Q.5's a priori estimate), on longer horizons and off the
benchmark pair.

Solver: attempt 23 S4's logit-grid update loop (imported pattern,
re-instantiated verbatim as in a24_zeta_numerics.py), with diagnostics:
    max_z1, max_z2      : max_x zeta_i        -- (SGN2) holds iff <= 0
    sup|z1| / bnd_z1    : trace tracking      (bnd = 2 e^{q0^2 tau})
    max chi|z|, sig|z|  : the (CAP) quantities
    max_s               : max_x (eta1+eta2)   -- Q.3' hypothesis iff <= 0
    min_D               : min_x (Zhat1-Zhat2) -- interior nondegeneracy
    y@sup               : location of sup|z1| (boundary-layer tracking)

Models:
    ref      -- attempt 1's reference H (Theta=1)              tau <= 8
    quad     -- Q(1,3): beta=1, boundary exponent 4            tau <= 2.5
    quadB05  -- Q(2,4): beta=1/2 (rescaling guard: by a25's P7,
                Q(2,4) at tau equals Q(1,3) at tau/4)          tau <= 6
    asym     -- H'(z) = tanh z + (gamma/2) tanh^2 z, gamma=1/2 (smooth,
                convex, ASYMMETRIC: H3 != 0, no mirror symmetry;
                q0 = 1.1966 (q0^2 = 1.432), qt = 0.7315)       tau <= 4

Run:  python a25_cap_numerics.py [ref|quad|quadB05|asym|all]
"""
import sys
import numpy as np
from scipy.linalg import solve_banded


def model_ext(kind):
    if kind == 'ref':
        dH = lambda z: z/np.sqrt(1.0 + z*z)
        d2H = lambda z: (1.0 + z*z)**(-1.5)
        Hf = lambda z: np.sqrt(1.0 + z*z) - 1.0
    elif kind == 'quad':                      # Q(1,3)
        R = 3.0
        dH = lambda z: np.clip(z, -R, R)
        d2H = lambda z: (np.abs(z) < R).astype(float)
        Hf = lambda z: np.where(np.abs(z) <= R, 0.5*z*z,
                                R*np.abs(z) - 0.5*R*R)
    elif kind == 'quadB05':                   # Q(2,4): beta = 1/2
        R, be = 4.0, 0.5
        dH = lambda z: be*np.clip(z, -R, R)
        d2H = lambda z: be*(np.abs(z) < R).astype(float)
        Hf = lambda z: be*np.where(np.abs(z) <= R, 0.5*z*z,
                                   R*np.abs(z) - 0.5*R*R)
    elif kind == 'asym':                      # gamma = 1/2
        g = 0.5
        dH = lambda z: np.tanh(z) + 0.5*g*np.tanh(z)**2
        d2H = lambda z: (1.0/np.cosh(z)**2)*(1.0 + g*np.tanh(z))
        Hf = lambda z: np.log(np.cosh(z)) + 0.5*g*(z - np.tanh(z))
    else:
        raise ValueError(kind)
    return dH, d2H, Hf


def solve_logit_cap(kind, Y, N, dtau, tau_out):
    """attempt 23 S4 update loop + attempt 25 diagnostics."""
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
    rows = []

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

    def bvals(tau):
        w1_0 = (2.0/q0)*(1.0 - np.exp(q0**2*tau)) if q0 > 0 else 0.0
        w2_1 = (2.0/qt)*(np.exp(qt**2*tau) - 1.0) if qt > 0 else 0.0
        return w1_0, w2_1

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

    for n in range(1, nsteps + 1):
        tau = n*dtau
        g1 = grad_y(u1)
        g2 = grad_y(u2)
        q = solve_q(g1, g2, q)
        Z1 = A1 + q*g1
        Z2 = A2 + q*g2
        th1, th2 = dH(Z1), dH(Z2)
        Xbar = xx*th1 + (1.0 - xx)*th2
        b = 0.5*q**2*th_y - q*Xbar
        w1_0, w2_1 = bvals(tau)
        xL = xx[0]
        xR = xx[-1]
        q2 = q*q
        u1 = implicit_step(u1, q2, b*g1 + Hf(Z1),
                           tau*H2 + xL*w1_0, 0.0)
        u2 = implicit_step(u2, q2, b*g2 + Hf(Z2),
                           0.0, tau*Hm2 - (1.0 - xR)*w2_1)
        if n in out_steps:
            g1 = grad_y(u1)
            g2 = grad_y(u2)
            q = solve_q(g1, g2, q)
            Z1 = A1 + q*g1
            Z2 = A2 + q*g2
            sig = chi*q
            zeta1 = -2.0 + grad_y(q*g1)/chi
            zeta2 = -2.0 + grad_y(q*g2)/chi
            eta1 = chi*zeta1
            eta2 = chi*zeta2
            m = slice(3, N - 3)
            rows.append(dict(
                tau=tau,
                max_z1=float(np.max(zeta1[m])), max_z2=float(np.max(zeta2[m])),
                sup_z1=float(np.max(np.abs(zeta1[m]))),
                bnd_z1=2.0*np.exp(q0**2*tau),
                y_z1=float(y[m][int(np.argmax(np.abs(zeta1[m])))]),
                max_chiz=float(max(np.max(chi[m]*np.abs(zeta1[m])),
                                   np.max(chi[m]*np.abs(zeta2[m])))),
                max_sigz=float(max(np.max(sig[m]*np.abs(zeta1[m])),
                                   np.max(sig[m]*np.abs(zeta2[m])))),
                max_s=float(np.max((eta1 + eta2)[m])),
                min_D=float(np.min((Z1 - Z2)[m])),
            ))
    return rows


def run(kind):
    configs = {
        'ref':     [(16.0, 3201, 2.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0]),
                    (20.0, 4001, 1.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0]),
                    (24.0, 5601, 1.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0])],
        'quad':    [(22.0, 5201, 5.0e-5, [0.5, 1.0, 1.5, 2.0]),
                    (26.0, 6001, 2.5e-5, [0.5, 1.0, 1.5, 2.0, 2.5]),
                    (30.0, 7001, 2.5e-5, [0.5, 1.0, 1.5, 2.0, 2.5])],
        'quadB05': [(14.0, 2401, 2.0e-4, [2.0, 4.0, 6.0]),
                    (18.0, 3201, 1.0e-4, [2.0, 4.0, 6.0])],
        'asym':    [(14.0, 3201, 2.0e-4, [1.0, 2.0, 3.0, 4.0]),
                    (18.0, 4001, 1.0e-4, [1.0, 2.0, 3.0, 4.0])],
    }
    print(f"  --- model {kind} ---", flush=True)
    for (Y, N, dtau, taus) in configs[kind]:
        rows = solve_logit_cap(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}")
        print(f"   {'tau':>5} {'max z1':>11} {'max z2':>11} {'sup|z1|':>11} "
              f"{'bnd_z1':>11} {'ratio':>7} {'y@sup':>7} "
              f"{'max chi|z|':>11} {'max sig|z|':>11} {'max s':>11} "
              f"{'min D':>9}")
        for r in rows:
            ratio = r['sup_z1']/r['bnd_z1']
            print(f"   {r['tau']:5.2f} {r['max_z1']:11.4e} {r['max_z2']:11.4e} "
                  f"{r['sup_z1']:11.5g} {r['bnd_z1']:11.5g} {ratio:7.4f} "
                  f"{r['y_z1']:7.2f} {r['max_chiz']:11.5g} "
                  f"{r['max_sigz']:11.5g} {r['max_s']:11.4e} "
                  f"{r['min_D']:9.5f}", flush=True)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    kinds = ('ref', 'quad', 'quadB05', 'asym') if what == 'all' else (what,)
    for kind in kinds:
        run(kind)

"""
Attempt 24 -- numerical probe of the second-derivative-level variable
zeta_i := dx(Zhat_i) along both benchmark equilibrium branches.

Motivation (see attempt24 note): in the variables (Zhat1, Zhat2) the
system is a diagonal quasilinear parabolic system on the COMPACT state
space [-2,2]^2 (Lemma G.1(ii)), and the whole of Gap (REG'')(ii) --
the intrinsic second-derivative bound ||sigma*dx^2 u||_inf = ||p||_inf --
is equivalent (given Theorem G.6) to a FIRST-derivative bound for the
Zhat-system, via the exact affine dictionary
    S = chi'*q + chi*(b1*zeta1 - b2*zeta2),
    R = q + x*b1*zeta1 + (1-x)*b2*zeta2,
    p_i = zeta_i + 2 - w_i*S.

This probe measures, on the boundary-layer-resolving logit grids of
attempt 23 S4 (same solver, imported unmodified):

  (Z1) sign structure:  max_x zeta_i  -- is zeta_i <= 0 (rate
       monotonicity dx(theta^i) = beta^i*zeta_i <= 0) an invariant?
  (Z2) growth: sup_x |zeta_i| against the exact boundary traces
       zeta1(tau,0) = -2 e^{q0^2 tau},  zeta2(tau,1) = -2 e^{qt^2 tau},
       zeta1(tau,1) = zeta2(tau,0) = -2   (derived in the note, Lemma Z.1)
  (Z3) cap candidates: max_x sigma*|zeta_i|, max_x chi*|zeta_i|
       -- is there a level-2 analogue of the order-preservation cap
       M*sigma < 2?
  (Z4) the dictionary check: max_x |p_i - (zeta_i + 2 - w_i*S)| with
       p_i = sigma*dx(w_i) computed independently by finite differences
       (a guard that the zeta diagnostics are consistent).

Chart formulas (y = logit(x), g_i = chi*w_i, q the chart consistency
root): Zhat_i = A_i + q*g_i, zeta_i = -2 + (1/chi)*dy(q*g_i),
sigma = chi*q.

Run:  python a24_zeta_numerics.py [ref|quad|all]
"""
import sys
import numpy as np
from scipy.linalg import solve_banded

from a23_bernstein_check import model


def solve_logit_zeta(kind, Y, N, dtau, tau_out):
    """attempt 23 S4 solver (verbatim update loop) + zeta diagnostics."""
    dH, d2H, Hf, Theta, L1, beta0 = model(kind)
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
            w1 = g1/chi
            w2 = g2/chi
            sig = chi*q
            b1c, b2c = d2H(Z1), d2H(Z2)
            qv = th1 = None  # avoid accidental reuse
            # zeta_i = dx(Zhat_i) = -2 + (1/chi) dy(q*g_i)
            zeta1 = -2.0 + grad_y(q*g1)/chi
            zeta2 = -2.0 + grad_y(q*g2)/chi
            # interior mask: drop 3 points at each end (one-sided stencils
            # + Taylor-anchored Dirichlet rows)
            m = slice(3, N - 3)
            # dictionary: S affine in zeta, p from dictionary vs direct FD
            qq = q
            chip = 1.0 - 2.0*xx
            S_dict = chip*qq + chi*(b1c*zeta1 - b2c*zeta2)
            p1_dict = zeta1 + 2.0 - w1*S_dict
            p2_dict = zeta2 + 2.0 - w2*S_dict
            p1_fd = qq*grad_y(g1/chi)          # sigma*dx(w1) = q*dy(w1)
            p2_fd = qq*grad_y(g2/chi)
            rows.append(dict(
                tau=tau,
                max_z1=float(np.max(zeta1[m])), max_z2=float(np.max(zeta2[m])),
                sup_z1=float(np.max(np.abs(zeta1[m]))),
                sup_z2=float(np.max(np.abs(zeta2[m]))),
                bnd_z1=2.0*np.exp(q0**2*tau), bnd_z2=2.0*np.exp(qt**2*tau),
                y_z1=float(y[m][int(np.argmax(np.abs(zeta1[m])))]),
                max_sigz=float(max(np.max(sig[m]*np.abs(zeta1[m])),
                                   np.max(sig[m]*np.abs(zeta2[m])))),
                max_chiz=float(max(np.max(chi[m]*np.abs(zeta1[m])),
                                   np.max(chi[m]*np.abs(zeta2[m])))),
                dict_err=float(max(np.max(np.abs(p1_dict[m] - p1_fd[m])),
                                   np.max(np.abs(p2_dict[m] - p2_fd[m])))),
                sup_p=float(max(np.max(np.abs(p1_fd[m])),
                                np.max(np.abs(p2_fd[m])))),
            ))
    return rows


def run(kind):
    configs = {
        'ref':  [(10.0, 1601, 4.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0]),
                 (12.0, 2401, 2.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0]),
                 (14.0, 3201, 1.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0])],
        'quad': [(12.0, 2401, 1.0e-4, [0.25, 0.5, 1.0, 1.5]),
                 (14.0, 3201, 5.0e-5, [0.25, 0.5, 1.0, 1.5]),
                 (18.0, 4501, 5.0e-5, [0.25, 0.5, 1.0, 1.25, 1.5])],
    }
    print(f"  --- model {kind} ---")
    for (Y, N, dtau, taus) in configs[kind]:
        rows = solve_logit_zeta(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}")
        print(f"   {'tau':>5} {'max z1':>10} {'max z2':>10} {'sup|z1|':>11} "
              f"{'bnd_z1':>11} {'ratio':>7} {'y@sup':>7} {'sup|z2|':>11} "
              f"{'max sig|z|':>11} {'max chi|z|':>11} {'sup|p|':>10} {'dict_err':>10}")
        for r in rows:
            ratio = r['sup_z1']/r['bnd_z1']
            print(f"   {r['tau']:5.2f} {r['max_z1']:10.3e} {r['max_z2']:10.3e} "
                  f"{r['sup_z1']:11.5g} {r['bnd_z1']:11.5g} {ratio:7.4f} "
                  f"{r['y_z1']:7.2f} {r['sup_z2']:11.5g} "
                  f"{r['max_sigz']:11.5g} {r['max_chiz']:11.5g} "
                  f"{r['sup_p']:10.5g} {r['dict_err']:10.3g}", flush=True)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for kind in (('ref', 'quad') if what == 'all' else (what,)):
        run(kind)

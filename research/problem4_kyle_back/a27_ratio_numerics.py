"""
Attempt 27 -- measuring the ratio fields u = delta/D = dy(log D) and
v = s/D along the real branches, against the corner's requirements.

Solver: attempt 23 S4's logit-grid update loop (re-instantiated verbatim,
as in a24/a25/a26).  Diagnostics per output tau (interior mask
chi >= 1e-8 plus 3-point end margin; eta_i computed WITHOUT the
chi-division, a25-probe style):

  umax, x_u    max_x |u| and its location (the global ratio bound the
               corner exclusion needs: slice-corner requires
               u >= g_-(D) which is >= g_crit ~ 0.484-0.496, R6)
  vmax         max_x |v|
  Dmin, x_D    min_x D and its location
  x*, D*, g*   argmax of zeta_1 (near-touch point), D there, u there
  coloc        |x* - x_D|  (touch/dip co-location gap; the corner needs
               the touch AT a small-D point)
  nu49         nu = [SP - kappa chi D^2 - (kappa/6) D^3]_+ / C at the
               near-touch point, kappa = 0.49 (the J.3 lower bound on
               the touch ratio; exclusion margin = nu49 - g*; only
               meaningful where the bracket is positive and C > 0)
  edge*        the slice-edge value g_-(D*) at the near-touch D* for
               kappa = 0.49 if D* <= D_sym, else '-' (is the branch
               anywhere near the corner's delta-window?)

Models/resolutions as a26 (primary + guard):
  ref  (Y=20,N=4001,dt=1e-4; Y=16,N=3201,dt=2e-4)    tau <= 8
  quad (Y=26,N=6001,dt=2.5e-5; Y=22,N=5201,dt=5e-5)  tau <= 2.5
  asym (Y=18,N=4001,dt=1e-4; Y=14,N=3201,dt=2e-4)    tau <= 4

The u/v/D columns are exact model-independent profile readings on all
three models; the nu-column rides the Q(c,R) touch reduction and is the
exact obstruction bound only for quad (a26 s10.3's scope caveat).

Run:  python a27_ratio_numerics.py [ref|quad|asym|all]
"""
import sys
import numpy as np
from scipy.linalg import solve_banded

KAPPA = 0.49
D_SYM = 0.462965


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
    elif kind == 'asym':                      # gamma = 1/2
        g = 0.5
        dH = lambda z: np.tanh(z) + 0.5*g*np.tanh(z)**2
        d2H = lambda z: (1.0/np.cosh(z)**2)*(1.0 + g*np.tanh(z))
        Hf = lambda z: np.log(np.cosh(z)) + 0.5*g*(z - np.tanh(z))
    else:
        raise ValueError(kind)
    return dH, d2H, Hf


def slice_edge(Dv, kap=KAPPA):
    """smaller root g_-(D) of the slice quadratic (R4), or None."""
    Aq = 3.0*kap*Dv*Dv
    Bq = -1.0 + 3.0*kap*Dv*Dv
    Cq = 0.5 - kap*Dv/2.0 - kap*Dv*Dv/4.0 + kap*kap*Dv**3/2.0
    disc = Bq*Bq - 4.0*Aq*Cq
    if disc < 0:
        return None
    return (-Bq - np.sqrt(disc))/(2.0*Aq)


def solve_ratio(kind, Y, N, dtau, tau_out):
    dH, d2H, Hf = model_ext(kind)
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
    nsteps = int(round(tau_out[-1]/dtau))
    out_steps = {int(round(t/dtau)): t for t in tau_out}
    rows = []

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

    def bvals(tau):
        w1_0 = (2.0/q0)*(1.0 - np.exp(q0**2*tau)) if q0 > 0 else 0.0
        w2_1 = (2.0/qt)*(np.exp(qt**2*tau) - 1.0) if qt > 0 else 0.0
        return w1_0, w2_1

    def implicit_step(u, q2, rhs_expl, bc_lo, bc_hi):
        r = dtau*0.5*q2/dy_**2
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

    def diagnostics(tau, g1, g2, qv):
        Z1 = A1 + qv*g1
        Z2 = A2 + qv*g2
        eta1 = -2.0*chi + grad_y(qv*g1)
        eta2 = -2.0*chi + grad_y(qv*g2)
        D = Z1 - Z2
        av = Z1
        Zb = xx*Z1 + (1.0 - xx)*Z2
        dlt = eta1 - eta2
        s = eta1 + eta2
        SP = chip*Zb + chi*D
        C = 2.0*(1.0 - xx)*D - av
        m = (chi >= 1e-8)
        m[:3] = False
        m[-3:] = False
        idx = np.where(m)[0]

        uu = dlt[idx]/D[idx]
        vv = s[idx]/D[idx]
        ju = int(np.argmax(np.abs(uu)))
        jD = int(np.argmin(D[idx]))

        zeta = eta1[idx]/chi[idx]
        jz = int(np.argmax(zeta))
        j = idx[jz]
        Dstar = float(D[j])
        gstar = float(dlt[j]/D[j])
        # nu at the near-touch point, kappa = 0.49 (component 1)
        brk = SP[j] - KAPPA*chi[j]*D[j]**2 - (KAPPA/6.0)*D[j]**3
        nu49 = float(brk/C[j]) if (brk > 0 and C[j] > 0) else float('nan')
        edge = slice_edge(Dstar) if Dstar <= D_SYM else None

        return dict(
            tau=tau,
            umax=float(np.abs(uu).max()), x_u=float(xx[idx[ju]]),
            vmax=float(np.abs(vv).max()),
            Dmin=float(D[idx].min()), x_D=float(xx[idx[jD]]),
            xs=float(xx[j]), Ds=Dstar, gs=gstar,
            coloc=float(abs(xx[j] - xx[idx[jD]])),
            nu49=nu49,
            edge=(float(edge) if edge is not None else float('nan')),
        )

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
            rows.append(diagnostics(tau, g1, g2, q))
    return rows


def run(kind):
    configs = {
        'ref':  [(20.0, 4001, 1.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0]),
                 (16.0, 3201, 2.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0])],
        'quad': [(26.0, 6001, 2.5e-5, [0.5, 1.0, 1.5, 2.0, 2.5]),
                 (22.0, 5201, 5.0e-5, [0.5, 1.0, 1.5, 2.0, 2.5])],
        'asym': [(18.0, 4001, 1.0e-4, [1.0, 2.0, 3.0, 4.0]),
                 (14.0, 3201, 2.0e-4, [1.0, 2.0, 3.0, 4.0])],
    }
    print(f"  --- model {kind} ---", flush=True)
    hdr = (f"   {'tau':>5} {'umax':>7} {'x_u':>6} {'vmax':>7} "
           f"{'Dmin':>6} {'x_D':>6} {'x*':>6} {'D*':>6} {'g*':>7} "
           f"{'coloc':>6} {'nu49':>7} {'edge*':>7}")
    for (Y, N, dtau, taus) in configs[kind]:
        rows = solve_ratio(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}")
        print(hdr)
        for r in rows:
            print(f"   {r['tau']:5.2f} {r['umax']:7.4f} {r['x_u']:6.3f} "
                  f"{r['vmax']:7.4f} {r['Dmin']:6.3f} {r['x_D']:6.3f} "
                  f"{r['xs']:6.3f} {r['Ds']:6.3f} {r['gs']:7.4f} "
                  f"{r['coloc']:6.3f} {r['nu49']:7.4f} "
                  f"{r['edge']:7.4f}", flush=True)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    kinds = ('ref', 'quad', 'asym') if what == 'all' else (what,)
    for kind in kinds:
        run(kind)

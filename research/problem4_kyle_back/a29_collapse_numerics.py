"""
Attempt 29 -- the martingale-collapse diagnostics along the real branches,
with the long-horizon extension of the exact model (task item 3).

Solver: attempt 23 S4's logit-grid update loop, re-instantiated verbatim
(as in a24-a28).  The solver evolves the PRIMITIVE w-system (implicit
q-solve, H-model, exact w-traces) -- it does NOT evolve the (Zhat_y)
chart system, so the Zbar-diagnostic below is an INDEPENDENT end-to-end
test of Theorem R.2's collapse Zbar == 0 (not a re-check of the same
algebra).

Diagnostics per output tau (interior mask chi >= 1e-8 + 3-point margin):

  mass1,2  int zeta_i dx  (must be -2.0000; solver-fidelity guard)
  maxZb    max |Zbar| = max |a - (1-x)D|      [R.2: -> 0 with resolution
           on quad; O(1e-2) and growing on ref/asym]
  Dmin     min D
  kapeff   min(-zeta_i)/D^2   [R.5: = 1/2 exactly on quad]
  maxmv    max(-s/D) = max(-v) [R.4-dictionary: = 1/2 exactly on quad,
           attained at x = 1/2 (-v = 2chi - chi'u)]
  maxu     max |dy log D|      [Conjecture (RATIO)'s record: vs
           g_crit(49/100) = 0.4842 -- now moot for the corner, kept
           for the record at long horizon]
  x*,D*,a* argmax zeta1 (near-touch), D and a there
  colr     a* / ((1-x*) D*)    [R.2: = 1.0000 on quad]
  theta    a* / min{2(1-x*), m0 - (1/4) A2}  (a28 s7 item 2's measured
           theta) and Dhf = D*/2  [R.2 predicts theta ~ D*/2 exactly
           when the envelope binds: a = (1-x)D, envelope 2(1-x)]

Models/resolutions:
  quad (Q(1,3), the exact model): Y=36, N=8401, dt=5e-5   tau <= 8
                           guard: Y=30, N=7001, dt=1e-4   tau <= 8
       (Y raised from a27's 26 so the left trace layer q0^2*tau = 32
        stays inside the grid at tau = 8)
  ref  : Y=16, N=3201, dt=2e-4   tau <= 4   (Zbar contrast only)
  asym : Y=14, N=3201, dt=2e-4   tau <= 4   (Zbar contrast only)

By Theorem Q.1(iv), the quad table at horizon tau is the Q(c,R) table at
horizon c^2*tau: the long-horizon run covers the whole family.

Run:  python a29_collapse_numerics.py [quad|ref|asym|all]
      ->  a29_collapse_quad.txt / a29_collapse_refasym.txt
"""
import sys
import numpy as np
from scipy.linalg import solve_banded

KAP = 0.25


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


def solve_collapse(kind, Y, N, dtau, tau_out):
    dH, d2H, Hf = model_ext(kind)
    y = np.linspace(-Y, Y, N)
    dy_ = y[1] - y[0]
    xx = 1.0/(1.0 + np.exp(-y))
    chi = xx*(1.0 - xx)
    A1 = 2*(1.0 - xx)
    A2c = -2.0*xx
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
            Z2 = A2c + qq*g2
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
        Z2 = A2c + qv*g2
        eta1 = -2.0*chi + grad_y(qv*g1)
        eta2 = -2.0*chi + grad_y(qv*g2)
        D = Z1 - Z2
        av = Z1
        Zb = xx*Z1 + (1.0 - xx)*Z2
        dlt = eta1 - eta2
        sfl = eta1 + eta2

        mass1 = np.trapezoid(eta1, dx=dy_)
        mass2 = np.trapezoid(eta2, dx=dy_)
        integrand = D*D*chi
        A2cum = np.concatenate([[0.0], np.cumsum(
            0.5*(integrand[1:] + integrand[:-1])*dy_)])
        m0 = np.minimum.accumulate(D)

        m = (chi >= 1e-8)
        m[:3] = False
        m[-3:] = False
        idx = np.where(m)[0]

        zeta1 = eta1[idx]/chi[idx]
        zeta2 = eta2[idx]/chi[idx]
        kapeff = min(np.min(-zeta1/D[idx]**2), np.min(-zeta2/D[idx]**2))
        maxZb = float(np.max(np.abs(Zb[idx])))
        maxmv = float(np.max(-sfl[idx]/D[idx]))
        maxu = float(np.max(np.abs(dlt[idx]/D[idx])))

        jz = int(np.argmax(zeta1))
        j = idx[jz]
        xs, Ds, as_ = float(xx[j]), float(D[j]), float(av[j])
        colr = as_/((1.0 - xs)*Ds)
        amax = min(2.0*(1 - xs), float(m0[j] - KAP*A2cum[j]))
        theta = as_/amax

        return dict(tau=tau, mass1=float(mass1), mass2=float(mass2),
                    maxZb=maxZb, Dmin=float(np.min(D[idx])),
                    kapeff=float(kapeff), maxmv=maxmv, maxu=maxu,
                    xs=xs, Ds=Ds, a=as_, colr=colr, theta=theta,
                    Dhf=Ds/2.0)

    for n in range(1, nsteps + 1):
        tau = n*dtau
        g1 = grad_y(u1)
        g2 = grad_y(u2)
        q = solve_q(g1, g2, q)
        Z1 = A1 + q*g1
        Z2 = A2c + q*g2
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
        'quad': [(36.0, 8401, 5.0e-5,
                  [0.5, 1.0, 1.5, 2.0, 2.5, 4.0, 6.0, 8.0]),
                 (30.0, 7001, 1.0e-4,
                  [0.5, 1.0, 1.5, 2.0, 2.5, 4.0, 6.0, 8.0])],
        'ref':  [(16.0, 3201, 2.0e-4, [1.0, 2.0, 3.0, 4.0])],
        'asym': [(14.0, 3201, 2.0e-4, [1.0, 2.0, 3.0, 4.0])],
    }
    print(f"  --- model {kind} ---", flush=True)
    hdr = (f"   {'tau':>5} {'mass1':>8} {'mass2':>8} {'maxZb':>9} "
           f"{'Dmin':>6} {'kapeff':>7} {'maxmv':>7} {'maxu':>7} "
           f"{'x*':>6} {'D*':>6} {'a*':>6} {'colr':>7} {'theta':>6} "
           f"{'D*/2':>6}")
    for cfg in configs[kind]:
        Y, N, dtau, taus = cfg
        rows = solve_collapse(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}")
        print(hdr)
        for r in rows:
            print(f"   {r['tau']:5.2f} {r['mass1']:8.4f} {r['mass2']:8.4f} "
                  f"{r['maxZb']:9.2e} {r['Dmin']:6.3f} {r['kapeff']:7.4f} "
                  f"{r['maxmv']:7.4f} {r['maxu']:7.4f} {r['xs']:6.3f} "
                  f"{r['Ds']:6.3f} {r['a']:6.3f} {r['colr']:7.4f} "
                  f"{r['theta']:6.3f} {r['Dhf']:6.3f}", flush=True)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for k in (['quad', 'ref', 'asym'] if which == 'all' else [which]):
        run(k)

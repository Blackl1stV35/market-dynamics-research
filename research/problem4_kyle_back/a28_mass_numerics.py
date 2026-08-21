"""
Attempt 28 -- mass/descent diagnostics along the real branches.

Solver: attempt 23 S4's logit-grid update loop, re-instantiated verbatim
(as in a24-a27).  New diagnostics per output tau (component 1; interior
mask chi >= 1e-8 plus 3-point end margin):

  mass1, mass2   int_0^1 zeta_i dx = int eta_i dy  (Lemma Q.2(v): must
                 be -2; solver-fidelity guard)
  Dmin, L2       min_x D and ||D||_{L^2(0,1)}^2 = int D^2 chi dy
  kapeff         min_{i,x} (-zeta_i)/D^2 (the effective barrier const;
                 a26's kappa_eff)
  flr            kapeff*L2  (Theorem M.2's mass floor: must be <= Dmin)
  x*, D*, a*     argmax zeta_1 (near-touch), D and a = Zhat^1 there
  dbnd           descent bound m0(x*) - (1/4)*A2(x*)   [kappa = 1/4,
                 barrier-proven level on all 3 models]  >= a* required
  aenv           (SGN)-envelope 2(1-x*)  (S.1: a <= 2(1-x))  >= a*
  SP*            SP at x*
  LB*            Theorem M.4 combined lower bound at x* (kappa = 1/4):
                 (1-x)(3x-1)D - (2x-1)*min{2(1-x), m0 - kappa*A2}
                 [x* >= 1/2]
  thr*           nu-item threshold kappa*chi*D^2 + (kappa/6)*D^3 at x*
  cov            min over outer window x in [2/3, 0.98] of SP - LB
                 (Theorem M.4 validity check: >= 0 up to grid error)
  excl           min over outer window of LB - thr (where > 0, the
                 mass route excludes SP-degenerate touches throughout
                 the window at kappa = 1/4, tau-free)

Models/resolutions as a26/a27 (primary + guard):
  ref  (Y=20,N=4001,dt=1e-4; Y=16,N=3201,dt=2e-4)    tau <= 8
  quad (Y=26,N=6001,dt=2.5e-5; Y=22,N=5201,dt=5e-5)  tau <= 2.5
  asym (Y=18,N=4001,dt=1e-4; Y=14,N=3201,dt=2e-4)    tau <= 4

The SP/LB/thr columns ride the Q(c,R) touch reduction and are exact
obstruction quantities only for quad (a26 s10.3's scope caveat); on
ref/asym they are structural profile diagnostics.  mass/D/a columns are
exact model-independent profile readings on all three.

Run:  python a28_mass_numerics.py [ref|quad|asym|all]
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


def solve_mass(kind, Y, N, dtau, tau_out):
    dH, d2H, Hf = model_ext(kind)
    y = np.linspace(-Y, Y, N)
    dy_ = y[1] - y[0]
    xx = 1.0/(1.0 + np.exp(-y))
    chi = xx*(1.0 - xx)
    chip = 1.0 - 2.0*xx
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
        bv = -Z2
        Zb = xx*Z1 + (1.0 - xx)*Z2
        dlt = eta1 - eta2
        SP = chip*Zb + chi*D

        # exact-in-y integrals (trapezoid on the uniform y grid)
        mass1 = np.trapezoid(eta1, dx=dy_)
        mass2 = np.trapezoid(eta2, dx=dy_)
        L2 = np.trapezoid(D*D*chi, dx=dy_)
        # cumulative A2(x) = int_0^x D^2 dx' and running min m0(x)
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

        jz = int(np.argmax(zeta1))
        j = idx[jz]
        xs, Ds, as_ = float(xx[j]), float(D[j]), float(av[j])
        dbnd = float(m0[j] - KAP*A2cum[j])
        aenv = float(2.0*(1 - xx[j]))
        amax = np.minimum(2.0*(1 - xx), m0 - KAP*A2cum)
        SPs = float(SP[j])
        LBs = float((1 - xx[j])*(3*xx[j] - 1)*D[j]
                    - (2*xx[j] - 1)*amax[j])
        thrs = float(KAP*chi[j]*D[j]**2 + (KAP/6.0)*D[j]**3)

        # outer window
        win = m & (xx >= 2.0/3.0) & (xx <= 0.98)
        iw = np.where(win)[0]
        LBw = ((1 - xx[iw])*(3*xx[iw] - 1)*D[iw]
               - (2*xx[iw] - 1)*amax[iw])
        thrw = KAP*chi[iw]*D[iw]**2 + (KAP/6.0)*D[iw]**3
        cov = float(np.min(SP[iw] - LBw))
        excl = float(np.min(LBw - thrw))

        return dict(tau=tau, mass1=float(mass1), mass2=float(mass2),
                    Dmin=float(np.min(D[idx])), L2=float(L2),
                    kapeff=float(kapeff), flr=float(kapeff*L2),
                    xs=xs, Ds=Ds, a=as_, dbnd=dbnd, aenv=aenv, SPs=SPs,
                    LBs=LBs, thrs=thrs, cov=cov, excl=excl)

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
        'ref':  [(20.0, 4001, 1.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0]),
                 (16.0, 3201, 2.0e-4, [1.0, 2.0, 4.0, 6.0, 8.0])],
        'quad': [(26.0, 6001, 2.5e-5, [0.5, 1.0, 1.5, 2.0, 2.5]),
                 (22.0, 5201, 5.0e-5, [0.5, 1.0, 1.5, 2.0, 2.5])],
        'asym': [(18.0, 4001, 1.0e-4, [1.0, 2.0, 3.0, 4.0]),
                 (14.0, 3201, 2.0e-4, [1.0, 2.0, 3.0, 4.0])],
    }
    print(f"  --- model {kind} ---", flush=True)
    hdr = (f"   {'tau':>5} {'mass1':>7} {'mass2':>7} {'Dmin':>6} "
           f"{'L2':>6} {'kapeff':>7} {'flr':>6} {'x*':>6} {'D*':>6} "
           f"{'a*':>6} {'dbnd':>6} {'aenv':>6} {'SP*':>7} {'LB*':>7} "
           f"{'thr*':>7} {'cov':>8} {'excl':>8}")
    for (Y, N, dtau, taus) in configs[kind]:
        rows = solve_mass(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}   [kappa = {KAP}]")
        print(hdr)
        for r in rows:
            print(f"   {r['tau']:5.2f} {r['mass1']:7.4f} {r['mass2']:7.4f} "
                  f"{r['Dmin']:6.3f} {r['L2']:6.3f} {r['kapeff']:7.4f} "
                  f"{r['flr']:6.3f} {r['xs']:6.3f} {r['Ds']:6.3f} "
                  f"{r['a']:6.3f} {r['dbnd']:6.3f} {r['aenv']:6.3f} "
                  f"{r['SPs']:7.4f} {r['LBs']:7.4f} {r['thrs']:7.4f} "
                  f"{r['cov']:8.4f} {r['excl']:8.4f}", flush=True)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for k in (['ref', 'quad', 'asym'] if which == 'all' else [which]):
        run(k)

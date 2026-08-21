"""
Attempt 26 -- measuring the touch functionals along the real branches.

Solver: attempt 23 S4's logit-grid update loop (re-instantiated verbatim,
as in a24/a25).  New diagnostics, all evaluated on the chart profile at
each output tau (interior mask chi >= 1e-8 plus 3-point end margin;
eta_i computed WITHOUT the chi-division, a25-probe style:
eta_i = -2chi + dy(q g_i)):

  per component i (touch dossier quantities, at the spatial argmax of
  zeta_i -- the point closest to an (SGN2)-violation; the margin is
  measured in zeta-scale because zeta stays <= -2 on the lines, so the
  near-touch set is genuinely interior, while eta = chi*zeta vanishes
  at the lines and its sup is a tail artifact, not a touch precursor):
    x*        location (in x) of the argmax
    zeta_max  max_x zeta_i  (< 0 iff (SGN2) holds with margin)
    D*, dlt*  D and delta = dy(D) at the argmax (dossier: component-1
              touches need delta >= 0, component-2 need delta <= 0)
    DSP*      D*SP at the argmax (SP = chi'*Zbar + chi*D)
    Cd*       C*delta (comp 1) resp. -Ct*delta (comp 2) at the argmax
    Om*       Omega_i at the argmax  (= DSP* - Cd*)
    Om_NT     min of Omega_i over the near-touch set
              N_i := {zeta_i >= 1.5 * max zeta_i} (within 50% of the max)
    G18, G14  min over N_i of the barrier touch functional G_i at
              kappa = 1/8, 1/4  (>0 = outside the failure set B(kappa))
    kap_eff   min_x (-eta_i)/(chi D^2)  (largest constant-kappa barrier
              the profile respects; = 1/2 exactly at tau = 0)
    band      argmax in [1/3, 2/3]?

Models/resolutions: primary + one coarser guard each,
  ref  (Y=20,N=4001,dt=1e-4; guard Y=16,N=3201,dt=2e-4)   tau <= 8
  quad (Y=26,N=6001,dt=2.5e-5; guard Y=22,N=5201,dt=5e-5) tau <= 2.5
  asym (Y=18,N=4001,dt=1e-4; guard Y=14,N=3201,dt=2e-4)   tau <= 4

Run:  python a26_touch_numerics.py [ref|quad|asym|all]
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
    elif kind == 'asym':                      # gamma = 1/2
        g = 0.5
        dH = lambda z: np.tanh(z) + 0.5*g*np.tanh(z)**2
        d2H = lambda z: (1.0/np.cosh(z)**2)*(1.0 + g*np.tanh(z))
        Hf = lambda z: np.log(np.cosh(z)) + 0.5*g*(z - np.tanh(z))
    else:
        raise ValueError(kind)
    return dH, d2H, Hf


def beta_of(kind):
    # beta enters G only for quad (beta=1); for ref/asym G is evaluated
    # with the same formula (the touch reduction is exact only for
    # Q(c,R); for ref/asym the G-columns are heuristic H3!=0 readings,
    # flagged in the note).
    return 1.0


def solve_touch(kind, Y, N, dtau, tau_out):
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
        # eta without chi-division (float-safe; a25 sign-probe style)
        eta1 = -2.0*chi + grad_y(qv*g1)
        eta2 = -2.0*chi + grad_y(qv*g2)
        D = Z1 - Z2
        av = Z1
        bv = -Z2
        Zb = xx*Z1 + (1.0 - xx)*Z2
        dlt = grad_y(D)
        SP = chip*Zb + chi*D
        C = 2.0*(1.0 - xx)*D - av
        Ct = 2.0*xx*D - bv
        m = (chi >= 1e-8)
        m[:3] = False
        m[-3:] = False
        idx = np.where(m)[0]

        kb = beta_of(kind)

        def G_of(kap, comp):
            if comp == 1:
                return (2.0*D*SP - 2.0*C*dlt - 2.0*kap*chi*D**3
                        + kap*(1.0 - xx)*(1.0 - 3.0*xx)*D**4
                        + 6.0*kap*(1.0 - xx)*D**3*dlt
                        + 3.0*kap*D**2*dlt**2 + 2.0*kap**2*chi*D**5)
            return (2.0*D*SP + 2.0*Ct*dlt - 2.0*kap*chi*D**3
                    + kap*xx*(3.0*xx - 2.0)*D**4
                    - 6.0*kap*xx*D**3*dlt
                    + 3.0*kap*D**2*dlt**2 + 2.0*kap**2*chi*D**5)

        # zeta on the safe mask (chi-division only where chi >= 1e-8):
        # the margin to an (SGN2)-violation is measured in zeta-scale
        # (zeta stays <= -2 on the lines, so the near-touch set is
        # genuinely interior; eta = chi*zeta vanishes at the lines and
        # its argmax is a tail artifact, not a touch precursor).
        out = {}
        for comp, eta, Om in ((1, eta1, D*SP - C*dlt),
                              (2, eta2, D*SP + Ct*dlt)):
            zeta = eta[idx]/chi[idx]
            jrel = int(np.argmax(zeta))
            j = idx[jrel]
            zmax = float(zeta[jrel])
            NT = idx[zeta >= 1.5*zmax] if zmax < 0 else idx[zeta >= 0.5*zmax]
            keff = float(np.min((-eta[idx])/(chi[idx]*D[idx]**2)))
            out[comp] = dict(
                zmax=zmax, xs=float(xx[j]), Ds=float(D[j]),
                dls=float(dlt[j]), DSP=float(D[j]*SP[j]),
                Cd=float((C[j]*dlt[j]) if comp == 1 else (-Ct[j]*dlt[j])),
                Om=float(Om[j]),
                OmNT=float(np.min(Om[NT])),
                G18=float(np.min(G_of(0.125, comp)[NT])),
                G14=float(np.min(G_of(0.25, comp)[NT])),
                keff=keff,
                band=bool(1.0/3.0 <= xx[j] <= 2.0/3.0),
                nNT=int(len(NT)),
            )
        out['tau'] = tau
        return out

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
    hdr = (f"   {'tau':>5} c {'zeta_max':>10} {'x*':>6} {'D*':>6} "
           f"{'dlt*':>8} {'DSP*':>8} {'Cd*':>8} {'Om*':>8} {'Om_NT':>8} "
           f"{'G18_NT':>8} {'G14_NT':>8} {'kapeff':>7} {'band':>5} "
           f"{'#NT':>4}")
    for (Y, N, dtau, taus) in configs[kind]:
        rows = solve_touch(kind, Y, N, dtau, taus)
        print(f"   Y={Y} N={N} dtau={dtau:g}")
        print(hdr)
        for r in rows:
            for comp in (1, 2):
                d = r[comp]
                print(f"   {r['tau']:5.2f} {comp} {d['zmax']:10.4f} "
                      f"{d['xs']:6.3f} {d['Ds']:6.3f} {d['dls']:8.4f} "
                      f"{d['DSP']:8.4f} {d['Cd']:8.4f} {d['Om']:8.4f} "
                      f"{d['OmNT']:8.4f} {d['G18']:8.4f} {d['G14']:8.4f} "
                      f"{d['keff']:7.4f} {str(d['band']):>5} "
                      f"{d['nNT']:4d}", flush=True)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    kinds = ('ref', 'quad', 'asym') if what == 'all' else (what,)
    for kind in kinds:
        run(kind)

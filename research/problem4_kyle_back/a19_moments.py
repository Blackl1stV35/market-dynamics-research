"""Attempt 19 -- exact continuum evaluation of the connected moments c2, c3, c4
(attempt 18 Sec 6.4's closing criterion) by the iterated-adjoint martingale ansatz.

Mathematical scheme (attempt19 note, Lemmas Q.1-Q.3):

  mu_j := <1, T^j 1> = E[(T*)^j 1],   T = A o M_{Wtilde},   T* = M_{Wtilde} o A*,
  (T*)^j 1 = Wtilde(B_t1) * Y1^{(j)}(t1),

where Y^{(j)} is the level-j dual cascade (a16 Theorem Y.1 / Y.4 Step 1):

  dY1^(j) = (h1^(j) + aV Y2^(j)) dB,   dY2^(j) = (h2^(j) + phi Y1^(j)) dB,
  h1^(1) = 0,  h2^(1) = -(th b/2) K            (the resonant level),
  h1^(j) = (b/2) K V Z^{X_{j-1}},  h2^(j) = -(th b/2) K E_u[X_{j-1}]   (j >= 2),
  X_j := Wtilde_M(B_t1) * Y1^(j)(t1).

Every E_u[X_j] closes in the finite algebra spanned by monomials
e_nu(u) * P(u), e_nu := exp(i nu kw B_u), P in {1, Y1^(1), Y2^(1), ..., Y2^(j)},
with deterministic coefficient functions alpha^{(j)}_{P,nu}(u) solving the linear
backward system (in u; here integrated in tau = t1 - u forward):

  d alpha_{P',mu}/dtau = -1/2 mu^2 kw^2 alpha_{P',mu}
                         + i kw sum_{P,nu} nu alpha_{P,nu} s_{P;P',mu-nu}(u),

where sigma_P = sum s_{P;P',nu'} e_{nu'} P' are the dB-integrands of the cascade
processes.  The Clark integrand of X_j is algebraic in alpha^{(j)}:

  z^{(j)}_{P',mu} = i mu kw alpha_{P',mu} + sum_{P,nu} alpha_{P,nu} s_{P;P',mu-nu}.

Terminal data (tau = 0):  alpha^{(j)}_{Y1^(j), nu} = w_nu
(w_0 = A0 - cbar, w_{+-m} = A_m/2, m <= M -- the M-mode truncation Wtilde_M,
with the PROVEN tail bound of the note's Lemma Q.4), all other components 0.

  mu_j = sum_nu alpha^{(j)}_{const, nu}(tau = t1).

Then  c2 = mu2 - mu1^2,  c3 = mu3 - 2 mu1 mu2 + mu1^3,
      c4 = mu4 - 2 mu1 mu3 - mu2^2 + 3 mu1^2 mu2 - mu1^4   (Lemma Q.3),
and the closing criterion (a18 Sec 6.4, PROVEN reduction) is
      c2 + c3 + c4 > -(lambda*(t1) - 1)/2   at one t1 in [1.7, 2.05].

Validation gates (each printed by the corresponding stage):
  G1: level-1 value mu1 == lambda*(t1) from a17's committed (twice-verified)
      lambda_star ODE, to ~1e-9.
  G2: the composition formula of Lemma Q.3 vs the direct Neumann iteration on the
      tree operator (exact matrix arithmetic, machine precision), plus the tree's
      own c_j (N7) for context.
  G3: Monte-Carlo validation of mu2 and mu3 through DIFFERENT exact identities
      (mu2 = E[(T1)*X_1], mu3 = E[(T1)*X_2]) with the forward (p_m, q_m)
      representation of T1 -- independent path-level machinery.
  G4: martingale-invariant check: I_j(u) = sum alpha^{(j)}_{P,nu}(u) E[e_nu P](u)
      must be constant in u (forward moments from an independently derived ODE).
  G5: integrator refinement (RK4 step halving) and M-mode sweep.

Run:  python a19_moments.py [stage]  with stage in
      {gate1, gate2, gate3, gate4, sweep, main, tail, all}.
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a17_spectral import REF, family, coeffs, UF, fourier_coeffs_UF, \
    lambda_star, build_T
from a18_feshbach import C_F, q_bound, P11, s_W, OMEGA

F = REF
A_, B_, TH = F['a'], F['b'], F['th']
AK = F['ak']            # |kappa| = 3
KW = F['kw']            # profile wavenumber 1.4
CBAR = F['cbar']
RINF = 0.5 * B_ * (abs(CBAR) + 2 * A_ / AK)
R0 = A_ * B_ / AK - 1.0
S_ = np.sqrt(1 - F['eta'] ** 2)
W0 = (2.0 / (B_ * F['v0'])) * (1.0 / S_ ** 2 - 1.0 / S_)   # A0 - cbar
RGEO = (1 - S_) / F['eta']                                  # Fourier ratio r


def wcoef(M):
    """Complex-exponential coefficients of Wtilde_M: w_0 = A0-cbar, w_{+-m}=A_m/2."""
    Am = fourier_coeffs_UF(F, M)
    w = {0: W0}
    for m in range(1, M + 1):
        w[m] = 0.5 * Am[m - 1]
        w[-m] = 0.5 * Am[m - 1]
    return w


def det_coeffs(u, t1):
    """K, V, phi, aV at time u (tau = t1-u), exact frozen-flow closed forms."""
    tau = t1 - u
    x = np.exp(AK * tau)
    rho = RINF * x - R0
    return dict(K=x, V=1.0 / rho, phi=A_ + TH * (rho - 1.0), aV=A_ / rho)


# ---------------------------------------------------------------- the engine
class Engine:
    """Joint backward solve of levels 1..J (J <= 4) at horizon t1, M modes.

    Frequency layout: level-j solve uses processes 0..2j
    (0 = const, 2i-1 = Y1^(i), 2i = Y2^(i)) and frequency range |nu| <= NU[j],
    NU = [-, M, 2M, 4M, 8M] (proven support bounds, note Lemma Q.2'').
    State: complex arrays alpha[j] of shape (2j+1, 2*NU[j]+1).
    """

    def __init__(self, t1, M=14, J=4):
        self.t1, self.M, self.J = t1, M, J
        self.NU = [0, M, 2 * M, 4 * M, 8 * M][:J + 1]
        self.shapes = [(2 * j + 1, 2 * self.NU[j] + 1) for j in
                       range(J + 1)]  # shapes[0] unused
        self.w = wcoef(M)

    # ---- state pack/unpack
    def init_state(self):
        st = []
        for j in range(1, self.J + 1):
            a = np.zeros(self.shapes[j], dtype=complex)
            NU = self.NU[j]
            for nu, wv in self.w.items():
                a[2 * j - 1, nu + NU] = wv       # terminal: w_nu on Y1^(j)
            st.append(a)
        return st

    # ---- frequency-space convolution: (arr over nu) * (s over nu') -> over mu
    @staticmethod
    def conv(dst, arr, s_arr, off_a, off_s, off_d):
        """dst[mu+off_d] += sum_nu arr[nu+off_a] s_arr[mu-nu+off_s].
        Exact full convolution, then aligned add; entries falling outside dst
        must be exact zeros (frequency-support lemma Q.2'') and are checked."""
        full = np.convolve(arr, s_arr)
        # full[i0] corresponds to mu = i0 - off_a - off_s
        n_d = dst.shape[0]
        i0_min = off_a + off_s - off_d          # mu = -off_d
        i0_max = i0_min + n_d - 1
        lo = max(i0_min, 0)
        hi = min(i0_max, full.shape[0] - 1)
        if lo > 0 and np.max(np.abs(full[:lo])) > 1e-250:
            raise RuntimeError("frequency support overflow (low)")
        if hi < full.shape[0] - 1 and np.max(np.abs(full[hi + 1:])) > 1e-250:
            raise RuntimeError("frequency support overflow (high)")
        if hi >= lo:
            dst[lo - i0_min: hi - i0_min + 1] += full[lo: hi + 1]
        return dst

    def sigma_tables(self, u, alphas):
        """s-coefficient tables for all cascade processes of all levels <= J at
        time u.  Returns list sig with sig[p] = list of (p_dst, s_array, off_s)
        giving sigma_{P_p} = sum_dst s_array[nu'] e_{nu'} P_{p_dst}.
        alphas: current alpha arrays (levels 1..J).  Also returns the z-tables
        (Clark integrands) z[j] as arrays over (proc, mu) for levels 1..J-1."""
        c = det_coeffs(u, self.t1)
        Ktil = -(TH * B_ / 2.0) * c['K']
        KVh = (B_ / 2.0) * c['K'] * c['V']
        one0 = np.array([1.0 + 0j])          # frequency-0 delta array, off_s = 0
        sig = {}
        # level 1
        sig[1] = [(2, np.array([c['aV'] + 0j]), 0)]      # Y1^1: aV Y2^1
        sig[2] = [(1, np.array([c['phi'] + 0j]), 0),     # Y2^1: phi Y1^1
                  (0, np.array([Ktil + 0j]), 0)]         # + Ktil * 1
        z = {}
        for j in range(2, self.J + 1):
            # Clark integrand of X_{j-1} from alpha^{(j-1)}:
            a = alphas[j - 2]
            NUj = self.NU[j - 1]
            nproc = 2 * (j - 1) + 1
            NZ = self.NU[j - 1]              # proven support: z_{j-1} <= NU[j-1]
            zz = np.zeros((nproc, 2 * NZ + 1), dtype=complex)
            nu_vec = np.arange(-NUj, NUj + 1)
            for p in range(nproc):
                # i mu kw alpha_{p,mu} part
                self.conv(zz[p], 1j * KW * nu_vec * a[p], one0, NUj, 0, NZ)
            for p in range(1, nproc):        # const has sigma = 0
                for (pd, s_arr, offs) in sig[p]:
                    self.conv(zz[pd], a[p], s_arr, NUj, offs, NZ)
            z[j - 1] = zz
            # sigma of level-j cascade
            sig[2 * j - 1] = [(2 * j, np.array([c['aV'] + 0j]), 0)]
            sig[2 * j] = [(2 * j - 1, np.array([c['phi'] + 0j]), 0)]
            for p in range(nproc):
                sig[2 * j - 1].append((p, KVh * zz[p], NZ))
                sig[2 * j].append((p, Ktil * a[p], NUj))
        return sig, z

    def rhs(self, tau, alphas):
        """d alpha / d tau for all levels (joint backward system)."""
        u = self.t1 - tau
        sig, _ = self.sigma_tables(u, alphas)
        out = []
        for j in range(1, self.J + 1):
            a = alphas[j - 1]
            NU = self.NU[j]
            nproc = 2 * j + 1
            nu_vec = np.arange(-NU, NU + 1)
            d = np.zeros_like(a)
            # diagonal decay
            d -= 0.5 * (nu_vec * KW) ** 2 * a
            # couplings: for each source process p (in 0..2j) with sigma table
            for p in range(1, nproc):
                arr = 1j * KW * nu_vec * a[p]
                for (pd, s_arr, offs) in sig[p]:
                    self.conv(d[pd], arr, s_arr, NU, offs, NU)
            out.append(d)
        return out

    def run(self, nsteps=40000, want_alpha=False, store_traj=False):
        h = self.t1 / nsteps
        al = self.init_state()
        traj = [ [a.copy() for a in al] ] if store_traj else None
        for i in range(nsteps):
            tau = i * h
            k1 = self.rhs(tau, al)
            a2 = [al[j] + 0.5 * h * k1[j] for j in range(self.J)]
            k2 = self.rhs(tau + 0.5 * h, a2)
            a3 = [al[j] + 0.5 * h * k2[j] for j in range(self.J)]
            k3 = self.rhs(tau + 0.5 * h, a3)
            a4 = [al[j] + h * k3[j] for j in range(self.J)]
            k4 = self.rhs(tau + h, a4)
            al = [al[j] + (h / 6.0) * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j])
                  for j in range(self.J)]
            if store_traj:
                traj.append([a.copy() for a in al])
        mus = []
        for j in range(1, self.J + 1):
            mu = al[j - 1][0].sum()          # sum over nu of const-component
            mus.append(mu)
        if store_traj:
            return mus, traj
        if want_alpha:
            return mus, al
        return mus


def connected(mus):
    m1, m2, m3, m4 = [np.real(m) for m in mus[:4]]
    c2 = m2 - m1 ** 2
    c3 = m3 - 2 * m1 * m2 + m1 ** 3
    c4 = m4 - 2 * m1 * m3 - m2 ** 2 + 3 * m1 ** 2 * m2 - m1 ** 4
    return c2, c3, c4


# ================================================================ gates
def gate1():
    print("=" * 78)
    print("G1: level-1 value mu1 vs a17's committed lambda_star ODE"
          " (twice adversarially verified)")
    print("=" * 78)
    for t1 in (1.0, 1.57, 1.8, 2.0):
        eng = Engine(t1, M=8, J=1)
        mus = eng.run(nsteps=20000)
        ls = lambda_star([t1], F=F, Mmax=8, nsteps=40000)[0]
        m1 = np.real(mus[0])
        im = abs(np.imag(mus[0]))
        print(f"  t1={t1:5.2f}: mu1 = {m1:.10f}   lambda*_a17 = {ls:.10f}"
              f"   |diff| = {abs(m1 - ls):.2e}   |Im| = {im:.1e}")


def gate2():
    print("=" * 78)
    print("G2: Lemma Q.3 composition formula vs direct Neumann iteration"
          " (tree, exact arithmetic)")
    print("=" * 78)
    for (n, t1) in ((6, 1.57), (6, 2.0), (8, 2.0)):
        T, _ = build_T(n, t1, F)
        m = 2 ** n
        one = np.ones(m)
        P0 = np.ones((m, m)) / m
        Q = np.eye(m) - P0
        # direct: c_j = <1,(TQ)^{j-1} T 1>
        TQ = T @ Q
        v = T @ one
        cs_direct = [(one @ v) / m]
        for j in range(2, 5):
            v = TQ @ v
            cs_direct.append((one @ v) / m)
        # moments route
        mus = []
        w = one.copy()
        for j in range(1, 5):
            w = T @ w
            mus.append((one @ w) / m)
        c2, c3, c4 = connected(mus)
        print(f"  n={n} t1={t1}:  direct c2,c3,c4 = "
              f"{cs_direct[1]:+.8f} {cs_direct[2]:+.8f} {cs_direct[3]:+.8f}")
        print(f"            moment-route      = {c2:+.8f} {c3:+.8f} {c4:+.8f}"
              f"   max|diff| = "
              f"{max(abs(c2-cs_direct[1]), abs(c3-cs_direct[2]), abs(c4-cs_direct[3])):.1e}")


def _level1_funcs(t1, M, nst):
    """Level-1 real ansatz functions (A_m, B_m, C_m)(tau) on the tau-grid
    (folded cascade: Ktil = -(th b/2) K), by RK4.  Independent real-arithmetic
    implementation of the S.3 mode system (fresh code, not the Engine).
    Returns arrays [M, nst+1] indexed by tau-step."""
    h = t1 / nst
    A = np.zeros((M, nst + 1)); Bf = np.zeros((M, nst + 1))
    C = np.zeros((M, nst + 1))
    A[:, 0] = 1.0
    for m in range(1, M + 1):
        mk = m * KW
        hk2 = 0.5 * mk ** 2

        def rhs(tau, y):
            c = det_coeffs(t1 - tau, t1)
            Ktil = -(TH * B_ / 2.0) * c['K']
            return np.array([
                -hk2 * y[0] + mk * c['phi'] * y[1],
                -hk2 * y[1] - mk * c['aV'] * y[0],
                -hk2 * y[2] + mk * Ktil * y[1]])

        y = np.array([1.0, 0.0, 0.0])
        for i in range(nst):
            tau = i * h
            k1 = rhs(tau, y); k2 = rhs(tau + h / 2, y + h / 2 * k1)
            k3 = rhs(tau + h / 2, y + h / 2 * k2); k4 = rhs(tau + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            A[m - 1, i + 1], Bf[m - 1, i + 1], C[m - 1, i + 1] = y
        A[m - 1, 0], Bf[m - 1, 0], C[m - 1, 0] = 1.0, 0.0, 0.0
    return A, Bf, C


def gate3(t1s=(1.57, 2.0), M=8, Np=200000, seed=20260819):
    """Monte-Carlo validation of mu1, mu2 (two identities) and mu3 through the
    forward (p_m,q_m) representation of T1 and pathwise level-1/2 cascades --
    independent path-level machinery (fresh formulas, not the Engine)."""
    print("=" * 78)
    print("G3: Monte-Carlo validation of mu1, mu2, mu3 (independent identities:")
    print("    mu2 = E[X2] AND mu2 = E[(T1)X1];  mu3 = E[(T1)X2])")
    print("=" * 78)
    Amc = fourier_coeffs_UF(F, M)
    for t1 in t1s:
        # per-horizon reseeding: the (t1s=(1.57,)) + (t1s=(2.0,)) invocation
        # pair reproduces a single (t1s=(1.57, 2.0)) run bit-for-bit
        rng = np.random.default_rng(seed + int(round(100 * t1)))
        eng = Engine(t1, M=M, J=3)
        mus_e = [np.real(m) for m in eng.run(nsteps=12000)]
        for nst in (2000, 8000):
            h = t1 / nst
            sdt = np.sqrt(h)
            Af, Bf, Cf = _level1_funcs(t1, M, nst)
            Bp = np.zeros(Np)
            Y11 = np.zeros(Np); Y21 = np.zeros(Np)
            Y12 = np.zeros(Np); Y22 = np.zeros(Np)
            D = np.zeros(Np)
            for i in range(nst):
                u = i * h
                tau_idx = nst - i          # tau = t1 - u on the tau-grid
                c = det_coeffs(u, t1)
                Ktil = -(TH * B_ / 2.0) * c['K']
                KVh = (B_ / 2.0) * c['K'] * c['V']
                z1c = np.exp(1j * KW * Bp)
                zm = np.ones(Np, dtype=complex)
                N1 = W0 * Y11
                Z1 = W0 * c['aV'] * Y21
                dD = np.zeros(Np)
                dB = sdt * rng.standard_normal(Np // 2)
                dB = np.concatenate([dB, -dB])       # antithetic
                for m in range(1, M + 1):
                    zm = zm * z1c
                    cm, sm = zm.real, zm.imag
                    mk = m * KW
                    Aa = Af[m - 1, tau_idx]; Bb = Bf[m - 1, tau_idx]
                    Cc = Cf[m - 1, tau_idx]
                    N1 += Amc[m - 1] * (Aa * cm * Y11 + Bb * sm * Y21 + Cc * cm)
                    Z1 += Amc[m - 1] * (-mk * Aa * sm * Y11 + mk * Bb * cm * Y21
                                        - mk * Cc * sm + Aa * cm * c['aV'] * Y21
                                        + Bb * sm * (Ktil + c['phi'] * Y11))
                    # T1 forward representation: p_m = A_m, q_m = B_m
                    dD += Amc[m - 1] * (-(B_ / 2) * mk * c['K'] * c['V'] * Aa
                                        * sm * dB
                                        - (TH * B_ / 2) * mk * c['K'] * Bb
                                        * cm * h)
                dY11 = c['aV'] * Y21 * dB
                dY21 = (Ktil + c['phi'] * Y11) * dB
                dY12 = (KVh * Z1 + c['aV'] * Y22) * dB
                dY22 = (Ktil * N1 + c['phi'] * Y12) * dB
                Y11 += dY11; Y21 += dY21; Y12 += dY12; Y22 += dY22
                D += dD; Bp += dB
            Wt = W0 + np.zeros(Np)
            zm = np.ones(Np, dtype=complex)
            z1c = np.exp(1j * KW * Bp)
            for m in range(1, M + 1):
                zm = zm * z1c
                Wt += Amc[m - 1] * zm.real
            X1 = Wt * Y11; X2 = Wt * Y12
            ests = [np.mean(X1), np.mean(X2), np.mean(D * X1), np.mean(D * X2)]
            ses = [np.std(x) / np.sqrt(Np) for x in
                   (X1, X2, D * X1, D * X2)]
            print(f"  t1={t1} nst={nst}:")
            print(f"    mu1: MC {ests[0]:+.5f}+-{ses[0]:.5f}  engine"
                  f" {mus_e[0]:+.6f}   pull {(ests[0]-mus_e[0])/ses[0]:+.2f}")
            print(f"    mu2: MC(X2) {ests[1]:+.5f}+-{ses[1]:.5f}  MC(T1*X1)"
                  f" {ests[2]:+.5f}+-{ses[2]:.5f}  engine {mus_e[1]:+.6f}"
                  f"   pulls {(ests[1]-mus_e[1])/ses[1]:+.2f}"
                  f" {(ests[2]-mus_e[1])/ses[2]:+.2f}")
            print(f"    mu3: MC(T1*X2) {ests[3]:+.5f}+-{ses[3]:.5f}  engine"
                  f" {mus_e[2]:+.6f}   pull {(ests[3]-mus_e[2])/ses[3]:+.2f}")


def gate4(t1=1.8, M=8, J=3, nsteps=4000):
    """Martingale-invariant check: I_j(u) = sum alpha^{(j)}(u) . n(u) must be
    constant (= mu_j) in u, where n_{P,nu}(u) = E[e_nu(u) P(u)] solves the
    independently-derived forward moment system.  Also gives a pure-forward
    computation of mu_j at u = t1 that bypasses the level-j backward solve."""
    print("=" * 78)
    print(f"G4: martingale-invariant check (t1={t1}, M={M}, J={J})")
    print("=" * 78)
    eng = Engine(t1, M=M, J=J)
    mus, traj = eng.run(nsteps=nsteps, store_traj=True)
    h = t1 / nsteps
    NUN = eng.NU[J] + 2 * M
    nproc = 2 * J + 1
    n = np.zeros((nproc, 2 * NUN + 1), dtype=complex)
    n[0, :] = 1.0

    def alpha_at(iu):
        # u-index iu -> tau-index nsteps - iu
        return traj[nsteps - iu]

    def n_rhs(u, nn, alph):
        sig, _ = eng.sigma_tables(u, alph)
        nu_vec = np.arange(-NUN, NUN + 1)
        d = -0.5 * (nu_vec * KW) ** 2 * nn
        for p in range(1, nproc):
            for (pd, s_arr, offs) in sig[p]:
                srev = s_arr[::-1]
                full = np.convolve(nn[pd], srev)
                # full[i] at freq = i - NUN - offs ; want freq range [-NUN..NUN]
                lo = offs                       # index of freq -NUN
                d[p] += 1j * KW * nu_vec * full[lo: lo + 2 * NUN + 1]
        return d

    checkpoints = [0, nsteps // 4, nsteps // 2, 3 * nsteps // 4, nsteps]
    print("  invariants I_j(u) (must be constant = mu_j):")
    for i in range(nsteps + 1):
        if i in checkpoints:
            als = alpha_at(i)
            vals = []
            for j in range(1, J + 1):
                a = als[j - 1]
                NU = eng.NU[j]
                sl = n[: 2 * j + 1, NUN - NU: NUN + NU + 1]
                vals.append(np.real(np.sum(a * sl)))
            print(f"    u={i * h:6.3f}: " +
                  "  ".join(f"I_{j}={v:+.8f}" for j, v in enumerate(vals, 1)))
        if i == nsteps:
            break
        u = i * h
        a0 = alpha_at(i)
        a1 = alpha_at(i + 1)
        ah = [(x + y) / 2 for x, y in zip(a0, a1)]
        k1 = n_rhs(u, n, a0)
        k2 = n_rhs(u + h / 2, n + h / 2 * k1, ah)
        k3 = n_rhs(u + h / 2, n + h / 2 * k2, ah)
        k4 = n_rhs(u + h, n + h * k3, a1)
        n = n + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    print("  engine mu_j (backward route): " +
          "  ".join(f"mu_{j}={np.real(m):+.8f}" for j, m in enumerate(mus, 1)))
    print(f"  n-array boundary bins (must be ~0): "
          f"{np.max(np.abs(n[:, 0])):.1e} / {np.max(np.abs(n[:, -1])):.1e}")


def gate5(t1=1.9):
    print("=" * 78)
    print(f"G5: integrator refinement and M-mode sweep at t1={t1}")
    print("=" * 78)
    print("  (a) RK4 step refinement, M=12:")
    ref = {}
    for nst in (10000, 20000, 40000):
        eng = Engine(t1, M=12, J=4)
        mus = eng.run(nsteps=nst)
        c2, c3, c4 = connected(mus)
        ref[nst] = (c2, c3, c4)
        print(f"    nsteps={nst:6d}: c2={c2:+.9f} c3={c3:+.9f} c4={c4:+.9f}"
              f"  sum={c2+c3+c4:+.9f}")
    d1 = max(abs(ref[20000][i] - ref[10000][i]) for i in range(3))
    d2 = max(abs(ref[40000][i] - ref[20000][i]) for i in range(3))
    print(f"    max|delta| 10k->20k: {d1:.2e};  20k->40k: {d2:.2e}"
          f"  (RK4: ratio ~16 expected)")
    print("  (b) M-mode sweep, nsteps=20000:")
    for M in (8, 10, 12, 14):
        eng = Engine(t1, M=M, J=4)
        mus = eng.run(nsteps=20000)
        c2, c3, c4 = connected(mus)
        print(f"    M={M:2d}: c2={c2:+.9f} c3={c3:+.9f} c4={c4:+.9f}"
              f"  sum={c2+c3+c4:+.9f}")


def gate6(t1s=(1.57, 1.8, 2.0), M=10, nst=40000):
    """Independent deterministic route for c2: forward quadratic-moment ODE
    system for <T1, g> = E[D(t1) Wtilde_M(B_t1) Y1(t1)] with the explicit
    (p_m, q_m) = (A_m, B_m) representation of T1 (a18 Sec 6.4's display) --
    forward Kolmogorov with hand-derived couplings, no Engine code shared.
    c2 = <T1,g> - mu1^2."""
    print("=" * 78)
    print("G6: independent forward-moment computation of c2")
    print("=" * 78)
    Amc = fourier_coeffs_UF(F, M)
    w = wcoef(M)
    NUF = 4 * M                      # frequency truncation (boundary-checked)
    nu = np.arange(-NUF, NUF + 1)
    for t1 in t1s:
        h = t1 / nst
        Af2, Bf2, _ = _level1_funcs(t1, M, 2 * nst)   # doubled grid: exact
        Af, Bf = Af2[:, ::2], Bf2[:, ::2]             # mid-values at odd idx

        def rhs(u, ti, y, half=False):
            n1 = np.exp(-0.5 * (nu * KW) ** 2 * u)
            nY1, nY2, nD, nDY1, nDY2 = y
            c = det_coeffs(u, t1)
            Ktil = -(TH * B_ / 2.0) * c['K']
            base = -0.5 * (nu * KW) ** 2
            # helper: S[f](arr)_nu = sum_m Am fm (arr_{nu+m} - arr_{nu-m})/(2i)
            #         C[g](arr)_nu = sum_m Am gm (arr_{nu+m} + arr_{nu-m})/2
            def shift(arr, m):
                out = np.zeros_like(arr)
                if m >= 0:
                    out[:len(arr) - m] = arr[m:]
                else:
                    out[-m:] = arr[:len(arr) + m]
                return out
            Sf = np.zeros_like(nD); Cg = np.zeros_like(nD)
            Sf1 = np.zeros_like(nD); Cg1 = np.zeros_like(nD)
            SfY1 = np.zeros_like(nD); CgY1 = np.zeros_like(nD)
            SfY2 = np.zeros_like(nD); CgY2 = np.zeros_like(nD)
            for m in range(1, M + 1):
                idx2 = 2 * nst - (2 * ti + 1 if half else 2 * ti)
                Aval = Af2[m - 1, idx2]
                Bval = Bf2[m - 1, idx2]
                fm = -(B_ / 2) * m * KW * c['K'] * c['V'] * Aval
                gm = -(TH * B_ / 2) * m * KW * c['K'] * Bval
                for (arr, S_acc, C_acc) in ((n1, Sf1, Cg1), (nY1, SfY1, CgY1),
                                            (nY2, SfY2, CgY2)):
                    S_acc += Amc[m - 1] * fm * (shift(arr, m)
                                                - shift(arr, -m)) / (2j)
                    C_acc += Amc[m - 1] * gm * (shift(arr, m)
                                                + shift(arr, -m)) / 2
            ik = 1j * nu * KW
            dY1 = base * nY1 + ik * (c['aV'] * nY2)
            dY2 = base * nY2 + ik * (Ktil * n1 + c['phi'] * nY1)
            dD = base * nD + ik * Sf1 + Cg1
            dDY1 = (base * nDY1 + ik * (c['aV'] * nDY2 + SfY1) + CgY1
                    + c['aV'] * SfY2)
            dDY2 = (base * nDY2 + ik * (Ktil * nD + c['phi'] * nDY1 + SfY2)
                    + CgY2 + Ktil * Sf1 + c['phi'] * SfY1)
            return [dY1, dY2, dD, dDY1, dDY2]

        y = [np.zeros(2 * NUF + 1, dtype=complex) for _ in range(5)]
        for i in range(nst):
            u = i * h
            k1 = rhs(u, i, y)
            k2 = rhs(u + h / 2, i, [y[j] + h / 2 * k1[j] for j in range(5)],
                     half=True)
            k3 = rhs(u + h / 2, i, [y[j] + h / 2 * k2[j] for j in range(5)],
                     half=True)
            k4 = rhs(u + h, i + 1, [y[j] + h * k3[j] for j in range(5)])
            y = [y[j] + h / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j])
                 for j in range(5)]
        nDY1 = y[3]
        t1g = sum(np.real(wv * nDY1[nv + NUF]) for nv, wv in w.items())
        eng = Engine(t1, M=M, J=2)
        mus = eng.run(nsteps=20000)
        mu1, mu2 = np.real(mus[0]), np.real(mus[1])
        c2_fwd = t1g - mu1 ** 2
        c2_eng = mu2 - mu1 ** 2
        bmax = max(np.max(np.abs(y[j][[0, -1]])) for j in range(5))
        print(f"  t1={t1}: c2(forward) = {c2_fwd:+.9f}   c2(engine) ="
              f" {c2_eng:+.9f}   |diff| = {abs(c2_fwd - c2_eng):.2e}"
              f"   boundary bins {bmax:.1e}")


# ---------------------------------------------- proven error-control arithmetic
def trunc_bound(t1, M):
    """Lemma Q.4: |c_j(T) - c_j(T_M)| bounds from the proven norm machinery
    (a16 Y.2 exact ||y||; a18 F.2 ||A|| <= ||y||+C_F; a18 F.4(iii) factors)."""
    eps = (4.0 / (B_ * F['v0'] * S_)) * RGEO ** (M + 1) / (1 - RGEO)
    Ny = 0.5 * TH * B_ * np.sqrt(P11(t1))       # ||y||, exact ODE (a16 Y.2)
    cf = C_F(t1)
    NA = Ny + cf                                 # ||A|| upper (a18 F.2)
    om = OMEGA + eps                             # ||W_M||_inf <= omega + eps
    beta = om * Ny                               # ||Qg||, ||Qg_M|| <= beta
    b1 = cf * (s_W(t1) + eps)                    # ||QT1||, ||QT_M 1|| <= b1
    qb = om * cf                                 # ||QTQ||, ||QT_M Q|| <= qb
    dg = eps * Ny                                # ||Q(g - g_M)||
    dv = eps * NA                                # ||Q(T-T_M)1||
    dR = eps * NA                                # ||Q(T-T_M)Q||
    dc2 = dg * b1 + beta * dv
    dc3 = dg * qb * b1 + beta * dR * b1 + beta * qb * dv
    dc4 = dg * qb ** 2 * b1 + 2 * beta * qb * dR * b1 + beta * qb ** 2 * dv
    return eps, dc2 + dc3 + dc4


def neumann_tail(t1):
    """Proven j>=5 Neumann tail (a18 Sec 6.4): beta q^3 b1/(1-q)."""
    Ny = 0.5 * TH * B_ * np.sqrt(P11(t1))
    beta = OMEGA * Ny
    b1 = C_F(t1) * s_W(t1)
    q = q_bound(t1)
    return beta * q ** 3 * b1 / (1 - q)


def stage_tail(t1s=(1.7, 1.8, 1.9, 2.0, 2.05)):
    print("=" * 78)
    print("TAIL: proven error control -- mode truncation (Lemma Q.4) and the")
    print("      j>=5 Neumann tail (a18 Sec 6.4), vs the margin (lam*-1)/2")
    print("=" * 78)
    lams = lambda_star(list(t1s), F=F, Mmax=12, nsteps=60000)
    for t1, lam in zip(t1s, lams):
        e12, tb12 = trunc_bound(t1, 12)
        e14, tb14 = trunc_bound(t1, 14)
        nt = neumann_tail(t1)
        half = 0.5 * (lam - 1)
        print(f"  t1={t1:5.2f}: lam*={lam:.6f}  (lam*-1)/2={half:.6f}")
        print(f"    mode-trunc: eps_12={e12:.2e} -> |dc|<= {tb12:.2e};"
              f"  eps_14={e14:.2e} -> |dc|<= {tb14:.2e}")
        print(f"    Neumann tail j>=5: {nt:.6f}  "
              f"({'OK < half-margin' if nt < half else 'FAILS'})")


def stage_main(t1s=(1.70, 1.75, 1.80, 1.85, 1.90, 1.95, 2.00, 2.05),
               M=12, nsteps=20000):
    print("=" * 78)
    print(f"MAIN: exact continuum c2, c3, c4 sweep (M={M}, J=4, RK4"
          f" nsteps={nsteps})")
    print("=" * 78)
    lams = lambda_star(list(t1s), F=F, Mmax=12, nsteps=60000)
    rows = []
    for t1, lam in zip(t1s, lams):
        eng = Engine(t1, M=M, J=4)
        mus = eng.run(nsteps=nsteps)
        c2, c3, c4 = connected(mus)
        s = c2 + c3 + c4
        thr = -(lam - 1) / 2
        eps, tb = trunc_bound(t1, M)
        nt = neumann_tail(t1)
        ok = (s - tb > thr) and (nt < 0.5 * (lam - 1))
        rows.append((t1, mus, c2, c3, c4, s, thr, tb, nt, ok))
        print(f"  t1={t1:5.2f}: mu1..4 = "
              + " ".join(f"{np.real(m):+.7f}" for m in mus))
        print(f"    c2={c2:+.7f} c3={c3:+.7f} c4={c4:+.7f}  sum={s:+.7f}")
        print(f"    threshold -(lam*-1)/2 = {thr:+.7f}   margin ="
              f" {s - thr:+.7f}   trunc<= {tb:.1e}  tail5={nt:.4f}"
              f"   {'*** CRITERION HOLDS ***' if ok else 'not conclusive'}")
    print()
    print("  summary: criterion c2+c3+c4 > -(lam*-1)/2 with proven tail/trunc:")
    for (t1, _, _, _, _, s, thr, tb, nt, ok) in rows:
        print(f"    t1={t1:5.2f}: sum={s:+.6f} > thr={thr:+.6f} ?"
              f"  {'YES' if ok else 'no'}   (margin {s-thr:+.6f})")


def stage_ctx(t1=1.57, M=12, nsteps=20000):
    """Below-window context point (for the tree-comparison stress test only;
    1.57 < 1.7 is outside the closing window and the criterion is NOT claimed
    there)."""
    print("=" * 78)
    print(f"CTX: t1={t1} (below-window context for the tree comparison)")
    print("=" * 78)
    eng = Engine(t1, M=M, J=4)
    mus = eng.run(nsteps=nsteps)
    c2, c3, c4 = connected(mus)
    lam = lambda_star([t1], F=F, Mmax=12, nsteps=60000)[0]
    print(f"  mu1..4 = " + " ".join(f"{np.real(m):+.7f}" for m in mus))
    print(f"  c2={c2:+.7f} c3={c3:+.7f} c4={c4:+.7f}  sum={c2+c3+c4:+.7f}")
    print(f"  (threshold at 1.57 would be {-(lam-1)/2:+.7f}; tree sums n=10/11/12:"
          f" -0.0497/-0.0452/-0.0478)")


def stage_headline(t1=1.90, M=14, nsteps=40000):
    print("=" * 78)
    print(f"HEADLINE: t1' = {t1}, M={M}, nsteps={nsteps} (finest run)")
    print("=" * 78)
    lam = lambda_star([t1], F=F, Mmax=14, nsteps=80000)[0]
    eng = Engine(t1, M=M, J=4)
    mus = eng.run(nsteps=nsteps)
    c2, c3, c4 = connected(mus)
    s = c2 + c3 + c4
    thr = -(lam - 1) / 2
    eps, tb = trunc_bound(t1, M)
    nt = neumann_tail(t1)
    print(f"  mu1..4 = " + " ".join(f"{np.real(m):+.10f}" for m in mus))
    print(f"  imag residuals: " + " ".join(f"{abs(np.imag(m)):.1e}"
                                           for m in mus))
    print(f"  c2 = {c2:+.10f}")
    print(f"  c3 = {c3:+.10f}")
    print(f"  c4 = {c4:+.10f}")
    print(f"  c2+c3+c4 = {s:+.10f}")
    print(f"  lambda*({t1}) = {lam:.10f}; threshold = {thr:+.10f}")
    print(f"  margin = {s - thr:+.10f}")
    print(f"  mode-truncation bound (Lemma Q.4): {tb:.2e}")
    print(f"  Neumann tail j>=5 (proven): {nt:.6f} vs half-margin"
          f" {0.5 * (lam - 1):.6f}: {'OK' if nt < 0.5 * (lam - 1) else 'FAIL'}")
    verdict = (s - tb > thr) and (nt < 0.5 * (lam - 1))
    print(f"  ==> G({t1}) > 0 criterion: "
          f"{'ESTABLISHED' if verdict else 'NOT established'}")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("gate1", "all"):
        gate1()
    if stage in ("gate2", "all"):
        gate2()
    if stage in ("gate3", "all"):
        gate3()
    if stage == "gate3a":
        gate3(t1s=(1.57,))
    if stage == "gate3b":
        gate3(t1s=(2.0,))
    if stage in ("gate4", "all"):
        gate4()
    if stage in ("gate5", "all"):
        gate5()
    if stage in ("gate6", "all"):
        gate6()
    if stage in ("tail", "all"):
        stage_tail()
    if stage in ("main", "all"):
        stage_main()
    if stage in ("headline", "all"):
        stage_headline()
    if stage in ("ctx", "all"):
        stage_ctx()
    print("done.")

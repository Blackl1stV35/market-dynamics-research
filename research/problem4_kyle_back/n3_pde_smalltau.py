"""
N=3 Kyle-Back (Qiao-Zhang FBSDE, Markov field) small-tau solve on the 2-simplex.

Purpose (attempt 3, Gap G2): test the perturbative prediction that for N >= 3 the
EXACT per-type no-bluffing property  sgn(Zhat^i) = sgn(A_i),  A_i = v_i - P,
fails at order tau^2 on the middle type's interior indifference surface
S_2 = {A_2 = 0}, with on-slice value

    Zhat^2|_{S_2} = Z^2|_{S_2} = tau^2 * c(x) + O(tau^3),
    c(x) = -1/4 H'''(0) sigP^3 + 1/2 L0 sigP (sig.grad)sigP - 1/2 L0 Xbar sigP^2,

all quantities at the myopic (tau=0) equilibrium:
    theta_k^0 = dH(A_k),  Xbar^0 = sum x_k theta_k^0,
    sig_k^0 = x_k (theta_k^0 - Xbar^0),  sigP^0 = sum v_k sig_k^0 = Cov_x(v, theta^0).

Model: H(z) = sqrt(1+z^2)-1 (QZ Ex 4.6; L0 = 1, H'''(0) = 0), v = (1, 0.5, -1)
(asymmetric middle => S_2 not a symmetry set => c != 0 predicted; for v=(1,0,-1)
all three terms of c cancel on S_2 by mirror symmetry).

State coords (x1,x2), x3 = 1-x1-x2. One Brownian motion:
  dX_k = sig_k (dB - Xbar dt),  sig_k = x_k(dH(Zhat_k) - Xbar)
  du_i/dtau = 1/2 sum_{kl} sig_k sig_l u_i,kl - Xbar sum_k sig_k u_i,k + H(Zhat_i)
  Zhat_i = A_i + Z_i,  Z_i = sum_k u_i,k sig_k    (k,l in {1,2}),  u_i(0,.) = 0.

Checks:
 1. analytic c(x*) at three on-grid points of S_2 (FD directional derivatives of
    the explicit myopic fields);
 2. PDE solve; Z2 on S_2 vs c*tau^2 (scaling fit);
 3. O(tau) validation at a generic point: (Zhat_i - A_i)/tau -> -dH(A_i)*sigP0;
 4. global sign scan: points with sgn(Zhat_2) != sgn(A_2) off a one-cell band;
    extreme types should satisfy Zhat_1 >= 0 >= Zhat_3 up to FD error.
"""
import numpy as np

v = np.array([1.0, 0.5, -1.0])

def dH(z):  return z / np.sqrt(1.0 + z * z)
def d2H(z): return (1.0 + z * z) ** (-1.5)
def Hfun(z): return np.sqrt(1.0 + z * z) - 1.0
L0, H3 = 1.0, 0.0

# ---------------- grid ----------------
M = 121
h = 1.0 / (M - 1)
idx = np.arange(M)
X1, X2 = np.meshgrid(idx * h, idx * h, indexing="ij")
X3r = 1.0 - X1 - X2
mask = X3r >= -1e-12
X3 = np.maximum(X3r, 0.0)

P = v[0] * X1 + v[1] * X2 + v[2] * X3
A = np.stack([v[i] - P for i in range(3)])          # (3,M,M)

# ---------------- myopic fields + analytic c ----------------
def myopic(x1, x2):
    x3 = 1.0 - x1 - x2
    a = [v[k] - (v[0] * x1 + v[1] * x2 + v[2] * x3) for k in range(3)]
    th = [dH(a[k]) for k in range(3)]
    xb = x1 * th[0] + x2 * th[1] + x3 * th[2]
    s = np.array([x1 * (th[0] - xb), x2 * (th[1] - xb), x3 * (th[2] - xb)])
    sp = float(v @ s)
    return s, sp, xb

def c_analytic(x1, x2):
    s, sp, xb = myopic(x1, x2)
    eps = 1e-6
    _, sp_p, _ = myopic(x1 + eps * s[0], x2 + eps * s[1])
    _, sp_m, _ = myopic(x1 - eps * s[0], x2 - eps * s[1])
    dsp = (sp_p - sp_m) / (2 * eps)
    return -0.25 * H3 * sp**3 + 0.5 * L0 * sp * dsp - 0.5 * L0 * xb * sp**2

S2pts = [(0.5, 1.0 / 3.0), (0.6, 0.2), (0.375, 0.5)]
print("analytic on-slice coefficients c(x*)  [prediction: Z2 = c*tau^2 on S_2]:")
cvals = {}
for (a1, a2) in S2pts:
    cvals[(a1, a2)] = c_analytic(a1, a2)
    _, sp, xb = myopic(a1, a2)
    print(f"  x*=({a1:.4f},{a2:.4f},{1-a1-a2:.4f}): c = {cvals[(a1,a2)]:+.6f}"
          f"   (sigP0={sp:+.5f}, Xbar0={xb:+.5f})", flush=True)

# ---------------- masked-flat machinery for the consistency fixed point ----------------
mi, mj = np.where(mask)
x1f, x2f, x3f = X1[mi, mj], X2[mi, mj], X3[mi, mj]
Af = A[:, mi, mj]                                   # (3,npts)
xf = np.stack([x1f, x2f, x3f])                      # (3,npts)
npts = x1f.size

def fixed_point(Wf):
    """Newton solve of z_i = A_i + sum_k W_ik sig_k(z) on flat mask points.
    Wf: (3,2,npts) with W[i,0]=du_i/dx1, W[i,1]=du_i/dx2. Returns z (3,npts),
    sig (3,npts), Xbar (npts), residual max."""
    z = Af.copy()
    for _ in range(8):
        th = dH(z)                                  # (3,npts)
        xb = np.einsum("kn,kn->n", xf, th)
        sig = xf * (th - xb)                        # (3,npts)
        F = z - Af - np.einsum("idn,dn->in", Wf, sig[:2])
        # dsig_k/dz_j = x_k d2H(z_j) (delta_kj - x_j)   (k restricted to 1,2)
        d2 = d2H(z)                                 # (3,npts)
        dS = (xf[:2, None, :] * d2[None, :, :]
              * (np.eye(3)[:2, :, None] - xf[None, :, :]))   # (2,3,npts)
        J = (np.eye(3)[:, :, None].repeat(npts, axis=2)
             - np.einsum("idn,djn->ijn", Wf, dS))   # (3,3,npts)
        Jt = np.moveaxis(J, -1, 0)                  # (npts,3,3)
        Ft = np.moveaxis(F, -1, 0)[:, :, None]      # (npts,3,1)
        dz = np.linalg.solve(Jt, Ft)[:, :, 0]
        z = z - np.moveaxis(dz, 0, -1)
        if np.max(np.abs(dz)) < 1e-13:
            break
    th = dH(z)
    xb = np.einsum("kn,kn->n", xf, th)
    sig = xf * (th - xb)
    res = np.max(np.abs(z - Af - np.einsum("idn,dn->in", Wf, sig[:2])))
    return z, sig, xb, res

# ---------------- finite differences (2-d arrays) ----------------
NEG = np.nan

def grad(f):
    """centered where both neighbors on mask, else one-sided; 0 where neither
    (only at vertices, where the matching sig component vanishes exactly)."""
    fp = np.full((M + 2, M + 2), np.nan)
    fp[1:-1, 1:-1] = np.where(mask, f, np.nan)
    c = fp[1:-1, 1:-1]
    up, dn = fp[2:, 1:-1], fp[:-2, 1:-1]
    rt, lt = fp[1:-1, 2:], fp[1:-1, :-2]
    g1 = np.where(~np.isnan(up) & ~np.isnan(dn), (up - dn) / (2 * h),
         np.where(~np.isnan(up), (up - c) / h,
         np.where(~np.isnan(dn), (c - dn) / h, 0.0)))
    g2 = np.where(~np.isnan(rt) & ~np.isnan(lt), (rt - lt) / (2 * h),
         np.where(~np.isnan(rt), (rt - c) / h,
         np.where(~np.isnan(lt), (c - lt) / h, 0.0)))
    return np.where(mask, g1, 0.0), np.where(mask, g2, 0.0)

inner = mask.copy()
inner[0, :] = inner[-1, :] = False; inner[:, 0] = inner[:, -1] = False
sh = lambda b, di, dj: np.pad(b, 1)[1 + di:M + 1 + di, 1 + dj:M + 1 + dj]
inner &= sh(mask, 1, 0) & sh(mask, -1, 0) & sh(mask, 0, 1) & sh(mask, 0, -1)
hyp = mask & ~inner & (np.abs(X3r) < 1e-9) & (X1 > 1e-9) & (X2 > 1e-9)
edge1 = mask & ~inner & (X1 < 1e-9) & (X2 > 1e-9) & (X2 < 1 - 1e-9)
edge2 = mask & ~inner & (X2 < 1e-9) & (X1 > 1e-9) & (X1 < 1 - 1e-9)

def diffusion(f, g2f, s1, s2):
    """1/2 sum sig_k sig_l f_kl with boundary-adapted stencils."""
    fp = np.full((M + 2, M + 2), np.nan)
    fp[1:-1, 1:-1] = np.where(mask, f, np.nan)
    c = fp[1:-1, 1:-1]
    u11 = (fp[2:, 1:-1] - 2 * c + fp[:-2, 1:-1]) / h**2
    u22 = (fp[1:-1, 2:] - 2 * c + fp[1:-1, :-2]) / h**2
    u12 = grad(g2f)[0]                      # d/dx1 of du/dx2 (robust near hyp)
    dfull = 0.5 * (s1 * s1 * u11 + 2 * s1 * s2 * u12 + s2 * s2 * u22)
    # hypotenuse: sig2 = -sig1; 1/2 s1^2 (u11 - 2u12 + u22) = s1^2 * dirder
    dh_ = (fp[2:, :-2] - 2 * c + fp[:-2, 2:]) / (2 * h**2)
    out = np.where(inner, dfull, 0.0)
    out = np.where(hyp, s1 * s1 * dh_, out)
    out = np.where(edge1, 0.5 * s2 * s2 * u22, out)
    out = np.where(edge2, 0.5 * s1 * s1 * u11, out)
    return np.where(np.isnan(out), 0.0, out)

# ---------------- time stepping ----------------
dt = 2.5e-5
tau_max = 1.00
nsteps = int(round(tau_max / dt))
checks = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00]
check_steps = {int(round(t / dt)): t for t in checks}

u = [np.zeros((M, M)) for _ in range(3)]
ij = lambda p: (int(round(p[0] / h)), int(round(p[1] / h)))
gen = (0.55, 0.25)
records = []

for n in range(1, nsteps + 1):
    G = [grad(u[i]) for i in range(3)]                       # [(g1,g2)]*3
    Wf = np.stack([np.stack([G[i][0][mi, mj], G[i][1][mi, mj]]) for i in range(3)])
    z, sig, xb, res = fixed_point(Wf)
    s1 = np.zeros((M, M)); s2 = np.zeros((M, M)); xb2 = np.zeros((M, M))
    s1[mi, mj], s2[mi, mj], xb2[mi, mj] = sig[0], sig[1], xb
    Hz = [np.zeros((M, M)) for _ in range(3)]
    for i in range(3):
        Hz[i][mi, mj] = Hfun(z[i])
    for i in range(3):
        diff = diffusion(u[i], G[i][1], s1, s2)
        drift = -xb2 * (s1 * G[i][0] + s2 * G[i][1])
        u[i] = np.where(mask, u[i] + dt * (diff + drift + Hz[i]), 0.0)

    if n in check_steps:
        tau = check_steps[n]
        G = [grad(u[i]) for i in range(3)]
        Wf = np.stack([np.stack([G[i][0][mi, mj], G[i][1][mi, mj]]) for i in range(3)])
        z, sig, xb, res = fixed_point(Wf)
        line = {"tau": tau}
        Z2g = np.full((M, M), np.nan); Z2g[mi, mj] = z[1] - Af[1]
        Zh = [np.full((M, M), np.nan) for _ in range(3)]
        for i in range(3):
            Zh[i][mi, mj] = z[i]
        for p in S2pts:
            line[p] = Z2g[ij(p)]
        I, J = ij(gen)
        _, spg, _ = myopic(*gen)
        line["otau"] = [(Zh[i][I, J] - A[i][I, J]) / tau / (-dH(A[i][I, J]) * spg)
                        for i in range(3)]
        band = np.abs(A[1]) < 2.75 * h * 2.5          # ~ one cell of |grad A2|*h
        viol = mask & ~band & (np.sign(Zh[1]) * np.sign(A[1]) < -0.5)
        nv = int(np.sum(viol))
        worst = float(np.nanmin(np.where(viol, -np.abs(Zh[1]), np.nan))) if nv else 0.0
        line["viol"] = (nv, worst)
        line["extremes"] = (float(np.nanmin(Zh[0])), float(np.nanmax(Zh[2])))
        records.append(line)
        zs = " ".join(f"Z2@{p[0]:.3f}={line[p]:+.3e}" for p in S2pts)
        print(f"tau={tau:4.2f} {zs} otau2={line['otau'][1]:+.4f} "
              f"viol#={nv} worst={worst:+.2e} minZh1={line['extremes'][0]:+.2e} "
              f"maxZh3={line['extremes'][1]:+.2e} fpres={res:.1e}", flush=True)

print("\n--- tau^2 scaling: Z2/tau^2 on S_2 vs analytic c ---")
for p in S2pts:
    print(f"x*=({p[0]:.4f},{p[1]:.4f}): c_analytic = {cvals[p]:+.6f}")
    for r in records:
        print(f"   tau={r['tau']:4.2f}  Z2/tau^2 = {r[p] / r['tau']**2:+.6f}")
print("\nO(tau) ratio check at generic point (want -> 1 for all 3 types):")
for r in records[:4]:
    print(f"  tau={r['tau']:4.2f}: ", ["%+.4f" % q for q in r["otau"]])

# transect through x* = (0.5, 1/3) along x1 at final tau: shows the sign flip
G = [grad(u[i]) for i in range(3)]
Wf = np.stack([np.stack([G[i][0][mi, mj], G[i][1][mi, mj]]) for i in range(3)])
z, sig, xb, res = fixed_point(Wf)
Zh2 = np.full((M, M), np.nan); Zh2[mi, mj] = z[1]
J0 = ij((0.5, 1.0 / 3.0))[1]
print(f"\ntransect x2=1/3, tau={tau_max}: (x1, A2, Zhat2) "
      f"[no-bluffing wants sgn Zhat2 = sgn A2]")
for I in range(ij((0.5, 1.0 / 3.0))[0] - 8, ij((0.5, 1.0 / 3.0))[0] + 9):
    print(f"  x1={I * h:.5f}  A2={A[1][I, J0]:+.5f}  Zhat2={Zh2[I, J0]:+.6f}")

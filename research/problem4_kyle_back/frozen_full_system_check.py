"""
Numerical verification for Problem 4, attempt 2 (symmetric-sector completion).

Frozen-coefficient full linearized system (N=2 symmetric freeze), variables
  e   = v . dX          (forward; e_0 = 0)
  d   = dZ1 - dZ2, s = dZ1 + dZ2
  dY1, dY2 with terminal 0.
System (derived in notes/problem4_kyle_back_uniqueness/attempt2_symmetric_sector.md):
  de   = 0.5*beta*d dB - kappa*e dt - 0.5*theta*beta*s dt,   kappa = theta*(theta-beta)
  ddY1 = -albar*(dZ1 - e) dt + dZ1 dB,   dY1_T = 0
  ddY2 = +albar*(dZ2 - e) dt + dZ2 dB,   dY2_T = 0

Checks performed:
1. Theorem B explicit multiplicity (perverse sign albar < 0 somewhere,
   h = 1 + beta*Gamma == 0 on [0,t1]): the closed-form nonzero tuple solves the
   full frozen system pathwise (Euler residuals -> 0 as dt -> 0). Two families:
     A: kappa = 0 (theta = beta = 1), albar = 0 on [0,t1], -c on (t1,T],
        c = 1/(T-t1); d random ADAPTED (sign of B) supported on [0,t1];
        sigma_Y == 0.
     B: kappa = 2 (theta = 2, beta = 1), albar = -2 on [0,t1], -c' on (t1,T],
        c' = kappa/(1-exp(-kappa*(T-t1))); d deterministic = 1 on [0,t1];
        sigma_Y != 0 (exercises the symmetric-sector coupling -albar*d dt).
2. Pathwise stochastic-Fubini identity:
     int_0^T albar*e dt  ==  int_0^T 0.5*beta*Gamma * d dB.
3. Resonance tuning: h = 1 + beta*Gamma == 0 on supp(d), h > 0 on (t1, T].
4. Sign lemma: h >= 1 for randomly sampled NONNEGATIVE (albar, beta, theta)
   (the no-bluffing regime of Theorem A).
"""
import numpy as np

T, t1 = 3.0, 1.0


def gamma_h(tg, albar, kappa, beta, dt):
    """Gamma(u) = int_u^T albar(t) exp(-int_u^t kappa) dt by right-sum quadrature."""
    n = len(albar)
    G = np.zeros(n + 1)
    for k in range(n - 1, -1, -1):          # G[k] = albar[k]*dt + exp(-kappa*dt)*G[k+1]
        G[k] = albar[k] * dt + np.exp(-kappa[k] * dt) * G[k + 1]
    return G[:-1], 1.0 + beta * G[:-1]      # Gamma, h at left points


def run_variant(name, dt, seed):
    n = int(round(T / dt))
    t = np.arange(n) * dt                   # left points
    rng = np.random.default_rng(seed)
    dB = rng.normal(0.0, np.sqrt(dt), n)
    B = np.concatenate([[0.0], np.cumsum(dB)])

    if name == "A":
        theta, beta = 1.0, 1.0
        c = 1.0 / (T - t1)
        albar = np.where(t <= t1, 0.0, -c)
        dproc = np.where(t <= t1, np.sign(B[:-1]), 0.0)   # adapted, random
        Gamma_exact = np.where(t <= t1, -1.0, -c * (T - t))
    else:
        theta, beta = 2.0, 1.0
        kap = theta * (theta - beta)
        cp = kap / (1.0 - np.exp(-kap * (T - t1)))
        albar = np.where(t <= t1, -2.0, -cp)
        dproc = np.where(t <= t1, 1.0, 0.0)               # deterministic
        Gamma_exact = np.where(t <= t1, -1.0,
                               -cp * (1.0 - np.exp(-kap * (T - t))) / kap)
    kappa = np.full(n, theta * (theta - beta))

    Gamma_q, h_q = gamma_h(t, albar, kappa, beta, dt)
    gamma_err = np.max(np.abs(Gamma_q - Gamma_exact))
    h = 1.0 + beta * Gamma_exact
    h_on_supp = np.max(np.abs(h[t <= t1]))
    h_min_after = np.min(h[t > t1]) if np.any(t > t1) else np.nan

    # forward e: exponential-Euler (closed form of the linear SDE, s = 0)
    e = np.zeros(n + 1)
    for k in range(n):
        e[k + 1] = e[k] * np.exp(-kappa[k] * dt) + 0.5 * beta * dproc[k] * dB[k]
    # plain Euler cross-check of the forward equation
    ee = np.zeros(n + 1)
    for k in range(n):
        ee[k + 1] = ee[k] - kappa[k] * ee[k] * dt + 0.5 * beta * dproc[k] * dB[k]
    res_forward = np.max(np.abs(ee - e))

    # Fubini identity: int albar*e dt (left point) vs int 0.5*beta*Gamma*d dB
    I_ae = np.concatenate([[0.0], np.cumsum(albar * e[:-1] * dt)])
    M = np.concatenate([[0.0], np.cumsum(0.5 * beta * Gamma_exact * dproc * dB)])
    fubini_res = np.abs(I_ae[-1] - M[-1])

    # closed-form solution components
    sigY_left = np.array([np.sum(albar[k:] * dproc[k:]) * dt for k in range(n)])
    sigY = np.concatenate([sigY_left, [0.0]])
    dY_diff = -2.0 * (M - I_ae)
    dY1 = 0.5 * (dY_diff + sigY)
    dY2 = 0.5 * (sigY - dY_diff)

    # Euler integration of the two backward equations from the formula's t=0 value
    Y1 = np.zeros(n + 1); Y1[0] = dY1[0]
    Y2 = np.zeros(n + 1); Y2[0] = dY2[0]
    for k in range(n):
        z1, z2 = 0.5 * dproc[k], -0.5 * dproc[k]
        Y1[k + 1] = Y1[k] - albar[k] * (z1 - e[k]) * dt + z1 * dB[k]
        Y2[k + 1] = Y2[k] + albar[k] * (z2 - e[k]) * dt + z2 * dB[k]
    res_b1 = np.max(np.abs(Y1 - dY1))
    res_b2 = np.max(np.abs(Y2 - dY2))
    term = max(abs(Y1[-1]), abs(Y2[-1]))

    extra = ""
    if name == "A":  # independent shortcut formula dY1 = c*(T - max(t,t1))*e_t
        tt = np.concatenate([t, [T]])
        short = (1.0 / (T - t1)) * (T - np.maximum(tt, t1)) * e
        extra = f" shortcut_res={np.max(np.abs(short - dY1)):.2e}"

    size = max(np.max(np.abs(dY1)), np.max(np.abs(e)))
    print(f"[{name}] dt={dt:.0e} seed={seed}: |sol|_max={size:.3f} "
          f"gamma_err={gamma_err:.1e} h_on_supp={h_on_supp:.1e} "
          f"h_min_after={h_min_after:.3f} fubini={fubini_res:.2e} "
          f"fwd={res_forward:.2e} bwd1={res_b1:.2e} bwd2={res_b2:.2e} "
          f"terminal={term:.2e}{extra}")
    return res_b1, res_b2


print("== Theorem B explicit multiplicity: closed form solves the frozen system ==")
for name in ("A", "B"):
    for dt in (4e-4, 1e-4):
        for seed in (0, 1):
            run_variant(name, dt, seed)

print("\n== Sign lemma: h >= 1 under no-bluffing signs (200 random draws) ==")
rng = np.random.default_rng(7)
dtq = 1e-3
nq = int(round(T / dtq))
tq = np.arange(nq) * dtq
hmin = np.inf
for _ in range(200):
    edges = np.sort(rng.uniform(0, T, 9))
    idx = np.searchsorted(edges, tq)
    al = rng.uniform(0, 3, 10)[idx]         # albar >= 0
    be = rng.uniform(0, 3, 10)[idx]         # beta  >= 0
    th = rng.uniform(0, 3, 10)[idx]         # theta >= 0 (sign irrelevant to h)
    kq = th * (th - be)                     # any sign
    _, hq = gamma_h(tq, al, kq, be, dtq)
    hmin = min(hmin, np.min(hq))
print(f"min h over all draws = {hmin:.6f}  (Theorem A predicts >= 1)")

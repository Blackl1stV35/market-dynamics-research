"""
ADVERSARIAL VERIFICATION of notes/problem7_statistical_arbitrage/attempt1.md -- PART B
(Monte-Carlo).  Written from scratch; imports NOTHING from op1_*.py.

B1  Lemma 2:  Var(log s_hat) = phi_s(kD)/(2 kT),  Var(mu_hat)/s^2 = 2 phi_mu(kD)/(kT)
B2  Theorem 3: R/Pi~* and A_emp = (1 - R/Pi~*) kT  vs  A(c,kD)      [the main claim]
B3  Theorem 4: 2A - c > 0 in every draw, including absurd spans
B4  Lemma 1 vs a direct simulation of the traded OU (fine grid, exact transitions)
B5  part (d): the null lemma E[gross]=0, the tail rate lambda, and the SCALING of the
    null's trade count in sigma0 sqrt(tau)/H  (the note claims order sigma0 sqrt(tau)/H;
    a random walk crosses a band of width H about (sigma0^2 tau)/H^2 times -- check which)
B6  part (d): monotonicity of selected-basket PnL in N (spot check, independent code)

usage:  python verify_attempt1_partB.py [B1 B2 ...]
"""
import json
import os
import sys
import numpy as np
from scipy.special import erfi
from scipy.optimize import brentq

SQ2PI = np.sqrt(2.0 * np.pi)
rng = np.random.default_rng(987654321)
OUT = {}
SECT = set(sys.argv[1:]) or {"B1", "B2", "B3", "B4", "B5", "B6"}


# ---------------------------------------------------------------- closed forms (erfi route)
def G(a):
    return np.sqrt(np.pi / 2.0) * erfi(np.asarray(a, dtype=float) / np.sqrt(2.0))


def Dfun(a):
    """D(a) = G(a)e^{-a^2/2}.  Direct below 12, asymptotic series sum_k (2k-1)!!/a^{2k+1}
    above (truncation error ~ e^{-a^2/2} < 1e-31 there)."""
    a = np.asarray(a, dtype=float)
    out = np.empty(a.shape, dtype=float)
    sm = a < 12.0
    if sm.any():
        out[sm] = G(a[sm]) * np.exp(-a[sm] * a[sm] / 2.0)
    lg = ~sm
    if lg.any():
        al = a[lg]
        t = 1.0 / al
        tot = np.zeros_like(al)
        for k in range(1, 45):
            tot += t
            t = t * (2 * k - 1) / (al * al)
        out[lg] = tot
    return out


_AG = np.concatenate([np.geomspace(1e-8, 1.0, 400000),
                      np.geomspace(1.0, 1e4, 600000)[1:]])
_CG = 2 * _AG - 2 * Dfun(_AG)
_LA, _LC = np.log(_AG), np.log(_CG)


def a_star_vec(c):
    """vectorised a*(c) = root of c = 2a - 2D(a): log-log interpolation + 2 Newton steps
    (dc/da = 2 a D(a), exact)."""
    c = np.asarray(c, dtype=float)
    a = np.exp(np.interp(np.log(np.clip(c, _CG[0], _CG[-1])), _LC, _LA))
    for _ in range(3):
        d = Dfun(a)
        f = 2 * a - 2 * d - c
        fp = 2 * a * d
        a = a - f / np.maximum(fp, 1e-300)
    return np.maximum(a, c / 2 + 1e-300)


def a_star(c):
    return float(a_star_vec(np.array([c]))[0])


def Pi_star(c):
    a = a_star(c)
    return np.sqrt(2 / np.pi) * np.exp(-a * a / 2)


def Phi_vec(A, m, c):
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        v = 2.0 * (2.0 * A - c) / (SQ2PI * (G(m + A) - G(m - A)))
    bad = ~np.isfinite(v)
    v = np.where(bad, 0.0, v)
    return v, int(bad.sum())


def phi_s(x):
    return 1.0 if x == 0 else x / np.tanh(x)


def phi_mu(x):
    return phi_s(x / 2.0)


def A_const(c, kD=0.0):
    a = a_star(c)
    Q = 2 * a / (2 * a - c)
    Pp = a - c / (a * (2 * a - c))
    return Q * (0.25 * Pp ** 2 * phi_s(kD) + phi_mu(kD))


# ---------------------------------------------------------------- OU training simulation
def train_estimates(kappa, sigma, mu, T, Delta, reps, rng, block=25000):
    """Exact-transition stationary OU on [-T,0]; returns (s_ar1, s_samp, mu_bar, kappa_hat).
    s_ar1 = MLE plug-in sigma_hat/sqrt(2 kappa_hat); s_samp = plain sample sd."""
    n = int(round(T / Delta))
    rho = np.exp(-kappa * Delta)
    s = sigma / np.sqrt(2 * kappa)
    sd = s * np.sqrt(1 - rho * rho)
    o = {k: [] for k in ("s_ar1", "s_samp", "mu_bar", "kap")}
    done = 0
    while done < reps:
        r = min(block, reps - done)
        x = mu + s * rng.standard_normal(r)
        Sx = np.zeros(r); Sy = np.zeros(r)
        Sxx = np.zeros(r); Sxy = np.zeros(r); Syy = np.zeros(r)
        for _ in range(n):
            y = mu + rho * (x - mu) + sd * rng.standard_normal(r)
            Sx += x; Sy += y; Sxx += x * x; Sxy += x * y; Syy += y * y
            x = y
        N = float(n)
        cxx = Sxx - Sx * Sx / N
        cxy = Sxy - Sx * Sy / N
        b = cxy / cxx                                   # OLS slope = AR(1) rho-hat
        b = np.clip(b, 1e-12, 1 - 1e-12)
        c0 = Sy / N - b * Sx / N
        rss = (Syy - 2 * b * Sxy - 2 * c0 * Sy + b * b * Sxx + 2 * b * c0 * Sx + N * c0 * c0)
        v2 = np.maximum(rss / N, 1e-300)
        o["s_ar1"].append(np.sqrt(v2 / (1 - b * b)))
        o["kap"].append(-np.log(b) / Delta)
        tot = Sx + x                                    # x_0..x_n  (n+1 points)
        totsq = Sxx + x * x
        mb = tot / (N + 1)
        o["mu_bar"].append(mb)
        o["s_samp"].append(np.sqrt(np.maximum(totsq / (N + 1) - mb * mb, 1e-300)))
        done += r
    return {k: np.concatenate(v) for k, v in o.items()}


# =========================================================================== B1
if "B1" in SECT:
    print("=" * 100)
    print("B1  Lemma 2 -- estimator variances (independent simulation, kappa=sigma=1, mu=0)")
    kappa = sigma = 1.0; mu = 0.0; s = 1 / np.sqrt(2)
    print(f"    {'T':>6} {'Delta':>7} {'Var(ln s_ar1)':>14} {'Var(ln s_samp)':>15} {'pred':>11} "
          f"{'Var(mu)/s^2':>12} {'pred':>10} {'bias k*T':>9}")
    rows = []
    for T, Dl in ((100, 1.0), (100, 0.25), (400, 0.25), (400, 0.0625), (200, 0.5)):
        e = train_estimates(kappa, sigma, mu, T, Dl, 60000, rng)
        v1 = np.var(np.log(e["s_ar1"]), ddof=1)
        v2 = np.var(np.log(e["s_samp"]), ddof=1)
        pv = phi_s(kappa * Dl) / (2 * kappa * T)
        vm = np.var(e["mu_bar"], ddof=1) / s ** 2
        pm = 2 * phi_mu(kappa * Dl) / (kappa * T)
        bk = (e["kap"].mean() - kappa) * T
        rows.append(dict(T=T, Delta=Dl, v_ar1=v1, v_samp=v2, pred=pv, v_mu=vm, pred_mu=pm,
                         bias_kT=bk))
        print(f"    {T:6.0f} {Dl:7.4f} {v1:14.6f} {v2:15.6f} {pv:11.6f} {vm:12.6f} {pm:10.6f} "
              f"{bk:9.3f}")
    OUT["B1"] = rows

# =========================================================================== B2
if "B2" in SECT:
    print("\n" + "=" * 100)
    print("B2  Theorem 3 -- R/Pi~* vs 1 - A(c,kD)/(kT)   [MAIN CLAIM]")
    kappa = sigma = 1.0; mu = 0.0; s = 1 / np.sqrt(2)
    REPS = 60000
    print(f"    reps={REPS} per cell; estimator = AR(1) MLE s_hat + sample mean")
    print(f"    {'c':>5} {'Delta':>7} {'kT':>6} {'R/Pi*':>10} {'se':>9} {'pred':>10} "
          f"{'A':>8} {'A_emp':>8} {'ratio':>7} {'#nonfin':>8}")
    rows = []
    for c in (0.3, 1.0, 3.0):
        ct = c * s
        Por = kappa * s * Pi_star(c)
        for Dl in (0.25, 1.0):
            for T in (100.0, 200.0, 400.0):
                e = train_estimates(kappa, sigma, mu, T, Dl, REPS, rng)
                rho = e["s_ar1"] / s
                A = rho * a_star_vec(c / rho)
                m = (e["mu_bar"] - mu) / s
                val, nbad = Phi_vec(A, m, c)
                R = kappa * s * val.mean()
                se = kappa * s * val.std(ddof=1) / np.sqrt(len(val))
                Ac = A_const(c, kappa * Dl)
                Aemp = (1 - R / Por) * kappa * T
                rows.append(dict(c=c, Delta=Dl, kT=kappa * T, R_over=R / Por, se=se / Por,
                                 pred=1 - Ac / (kappa * T), A=Ac, A_emp=Aemp, ratio=Aemp / Ac,
                                 n_nonfinite=nbad, min_margin=float((2 * A - c).min())))
                print(f"    {c:5.2f} {Dl:7.3f} {T:6.0f} {R/Por:10.6f} {se/Por:9.6f} "
                      f"{1-Ac/(kappa*T):10.6f} {Ac:8.4f} {Aemp:8.4f} {Aemp/Ac:7.4f} {nbad:8d}")
            # Richardson over the last three
            sub = rows[-3:]
            for i in range(2):
                r1, r2 = sub[i], sub[i + 1]
                rich = 2 * r2["A_emp"] - r1["A_emp"]
                sd = np.hypot(2 * r2["se"] * r2["kT"], r1["se"] * r1["kT"])
                print(f"        Richardson T={r1['kT']:.0f},{r2['kT']:.0f}: {rich:8.4f} "
                      f"+-{sd:.4f}   vs A={r1['A']:.4f}   z={(rich-r1['A'])/sd:+.2f}")
            print()
    OUT["B2"] = rows

# =========================================================================== B3
if "B3" in SECT:
    print("=" * 100)
    print("B3  Theorem 4 -- self-protection at absurd spans")
    kappa = sigma = 1.0; mu = 0.0; s = 1 / np.sqrt(2)
    rows = []
    for c in (0.3, 3.0):
        for T in (2.0, 5.0, 20.0):
            e = train_estimates(kappa, sigma, mu, T, 0.25, 40000, rng)
            rho = e["s_ar1"] / s
            A = rho * a_star_vec(c / rho)
            marg = 2 * A - c
            m = (e["mu_bar"] - mu) / s
            val, nbad = Phi_vec(A, m, c)
            rows.append(dict(c=c, kT=T, min_margin=float(marg.min()), n_neg=int((marg <= 0).sum()),
                             n_nonfinite=nbad, R_over=float(val.mean() / Pi_star(c))))
            print(f"    c={c:4.1f} kT={T:5.1f}:  min(2A-c) = {marg.min():.3e}  "
                  f"#(2A-c<=0) = {int((marg<=0).sum())}   #float64-underflow = {nbad}   "
                  f"R/Pi* = {val.mean()/Pi_star(c):.4f}")
    OUT["B3"] = rows

# =========================================================================== B4
if "B4" in SECT:
    print("\n" + "=" * 100)
    print("B4  Lemma 1 vs direct simulation of the traded OU  (exact transitions, fine grid)")
    print(f"    {'alpha':>7} {'beta':>7} {'dt':>8} {'MC E[T]':>11} {'se':>8} {'Lemma1':>11} "
          f"{'ratio':>8}")
    rows = []
    print("    ('corr' = Broadie-Glasserman-Kou: a DISCRETELY monitored barrier acts as a")
    print("     continuous one displaced outward by 0.5826*sqrt(2)*sqrt(dt), so to emulate the")
    print("     continuous (alpha,beta) we monitor the NARROWED pair (alpha-d, beta+d).)")
    for al, be, horiz in ((1.0, -1.0, 60.0), (1.5, -0.5, 70.0), (0.7, -1.9, 110.0)):
        pred = SQ2PI * (float(G(al)) - float(G(be)))
        for dt in (4e-3, 1e-3):
            for corr in (False, True):
                sh = 0.5826 * np.sqrt(2.0) * np.sqrt(dt) if corr else 0.0
                A_, B_ = al - sh, be + sh
                NP = 6000
                rr = np.exp(-dt)                  # dY = -Y dt + sqrt2 dB -> exact AR(1)
                sd = np.sqrt(1 - rr * rr)         # stationary var 1
                y = np.full(NP, A_)
                state = np.zeros(NP, dtype=int)   # 0: heading down to beta, 1: back up
                t = np.zeros(NP); done = np.zeros(NP, dtype=bool); tot = np.zeros(NP)
                for _ in range(int(horiz / dt)):
                    if done.all():
                        break
                    y = rr * y + sd * rng.standard_normal(NP)
                    t += dt
                    state[(state == 0) & (y <= B_) & ~done] = 1
                    hu = (state == 1) & (y >= A_) & ~done
                    tot[hu] = t[hu]
                    done |= hu
                mc = tot[done].mean(); se = tot[done].std(ddof=1) / np.sqrt(done.sum())
                rows.append(dict(alpha=al, beta=be, dt=dt, bgk=corr, mc=float(mc), se=float(se),
                                 lemma1=pred, ratio=float(mc / pred),
                                 frac_done=float(done.mean())))
                print(f"    {al:7.2f} {be:7.2f} {dt:8.1e} {'corr' if corr else 'raw ':>5} "
                      f"{mc:11.5f} {se:8.5f} {pred:11.5f} {mc/pred:8.4f} "
                      f"(finished {100*done.mean():.1f}%)")
    OUT["B4"] = rows

# =========================================================================== B5
if "B5" in SECT:
    print("\n" + "=" * 100)
    print("B5  part (d): null lemma, tail rate lambda, and the null trade-count SCALING")

    # ---- B5a: null lemma, E[gross] = 0
    print("\n  B5a  E[gross PnL] = 0 for a driftless random-walk spread with a fixed band")
    rows = []
    for (T, tau, ct) in ((100.0, 100.0, 0.05), (100.0, 400.0, 0.05), (400.0, 100.0, 0.20)):
        NR = 200000
        dt = 0.25
        nT, ntau = int(T / dt), int(tau / dt)
        x = np.zeros(NR)
        Sx = np.zeros(NR); Sxx = np.zeros(NR); Sxy = np.zeros(NR); Sy = np.zeros(NR)
        Syy = np.zeros(NR)
        for _ in range(nT):
            y = x + np.sqrt(dt) * rng.standard_normal(NR)
            Sx += x; Sy += y; Sxx += x * x; Sxy += x * y; Syy += y * y
            x = y
        N = float(nT)
        cxx = Sxx - Sx * Sx / N
        b = np.clip((Sxy - Sx * Sy / N) / cxx, 1e-12, 1 - 1e-12)
        c0 = Sy / N - b * Sx / N
        rss = Syy - 2 * b * Sxy - 2 * c0 * Sy + b * b * Sxx + 2 * b * c0 * Sx + N * c0 * c0
        sh = np.sqrt(np.maximum(rss / N, 1e-300) / (1 - b * b))
        mh = (Sx + x) / (N + 1)
        H = sh * a_star_vec(ct / sh)
        up, dn = mh + H, mh - H
        pos = np.zeros(NR); pnl = np.zeros(NR); units = np.zeros(NR)
        for _ in range(ntau):
            y = x + np.sqrt(dt) * rng.standard_normal(NR)
            pnl += pos * (y - x)
            npos = pos.copy()
            npos[y >= up] = -1.0
            npos[y <= dn] = +1.0
            units += np.abs(npos - pos)
            pos = npos
            x = y
        units += np.abs(pos)
        gross = pnl.copy()
        net = pnl - 0.5 * ct * units
        rows.append(dict(T=T, tau=tau, c=ct, E_gross=float(gross.mean()),
                         se_gross=float(gross.std(ddof=1) / np.sqrt(NR)),
                         E_net=float(net.mean()), minus_cost=float(-0.5 * ct * units.mean()),
                         E_units=float(units.mean()), med_H=float(np.median(H))))
        print(f"    T={T:5.0f} tau={tau:5.0f} c={ct:5.2f}: E[gross]={gross.mean():+.5f} "
              f"+-{gross.std(ddof=1)/np.sqrt(NR):.5f} ({gross.mean()/(gross.std(ddof=1)/np.sqrt(NR)):+.2f} se), "
              f"E[net]={net.mean():+.5f}  -(c/2)E[units]={-0.5*ct*units.mean():+.5f}  "
              f"med H={np.median(H):.3f}")
    OUT["B5a"] = rows

    # ---- B5b: tail rate of T*kappa_hat under the null
    print("\n  B5b  right-tail rate lambda of T*kappa_hat under the null (random walk)")
    rows = []
    for T in (50.0, 100.0, 200.0):
        dt = 0.25
        NR = 300000
        nT = int(T / dt)
        x = np.zeros(NR)
        Sx = np.zeros(NR); Sy = np.zeros(NR); Sxx = np.zeros(NR); Sxy = np.zeros(NR)
        for _ in range(nT):
            y = x + np.sqrt(dt) * rng.standard_normal(NR)
            Sx += x; Sy += y; Sxx += x * x; Sxy += x * y
            x = y
        N = float(nT)
        b = np.clip((Sxy - Sx * Sy / N) / (Sxx - Sx * Sx / N), 1e-12, 1 - 1e-12)
        z = np.sort(-np.log(b) / dt * T)
        q95 = np.quantile(z, 0.95)
        lam_me = 1.0 / (z[z > q95] - q95).mean()
        lo, hi = np.quantile(z, 0.98), np.quantile(z, 0.9999)
        xs = np.linspace(lo, hi, 40)
        sv = np.array([(z > u).mean() for u in xs])
        ok = sv > 0
        lam_fit = -np.polyfit(xs[ok], np.log(sv[ok]), 1)[0]
        rows.append(dict(T=T, median=float(np.median(z)), q99=float(np.quantile(z, 0.99)),
                         lam_meanexcess=float(lam_me), lam_survfit=float(lam_fit)))
        print(f"    T={T:5.0f}: median={np.median(z):7.3f}  q99={np.quantile(z,0.99):8.3f}  "
              f"lambda(mean-excess)={lam_me:.4f}  lambda(survival-fit)={lam_fit:.4f}")
    OUT["B5b"] = rows

    # ---- B5c: how does the null's trade count scale with x := sigma0 sqrt(tau)/H ?
    print("\n  B5c  null trade count vs x = sigma0 sqrt(tau)/H   (note claims 'of order x';")
    print("       a random walk crosses a band of half-width H about x^2 times)")
    rows = []
    dt = 4e-4
    tau = 20.0
    sh = 0.5826 * np.sqrt(dt)                   # BGK correction, sigma0 = 1
    for H in (0.25, 0.5, 1.0, 2.0, 4.0):
        NR = 4000
        nt = int(tau / dt)
        He = H + sh
        x = np.zeros(NR); pos = np.zeros(NR); units = np.zeros(NR)
        for _ in range(nt):
            x = x + np.sqrt(dt) * rng.standard_normal(NR)
            npos = pos.copy()
            npos[x >= He] = -1.0
            npos[x <= -He] = +1.0
            units += np.abs(npos - pos)
            pos = npos
        xx = 1.0 * np.sqrt(tau) / H
        rows.append(dict(H=H, x=float(xx), E_units=float(units.mean())))
        print(f"    H={H:5.2f}:  x = sqrt(tau)/H = {xx:7.3f}   E[units] = {units.mean():9.3f}"
              f"   E[units]/x = {units.mean()/xx:8.3f}   E[units]/x^2 = {units.mean()/xx**2:8.4f}")
    ls = np.log([r["x"] for r in rows]); lu = np.log([r["E_units"] for r in rows])
    slope = np.polyfit(ls, lu, 1)[0]
    print(f"    ==> log-log slope of E[units] vs x  =  {slope:.4f}   "
          f"(1.0 would confirm the note, 2.0 refutes it)")
    OUT["B5c"] = {"rows": rows, "loglog_slope": float(slope)}

# =========================================================================== B6
if "B6" in SECT:
    print("\n" + "=" * 100)
    print("B6  part (d): is expected selected-basket PnL monotone increasing in N?")
    print("    pool = pi0 nulls (random walks) + (1-pi0) OU(kappa_sig); select top-k by kappa_hat")
    dt = 0.25
    T, tau, ct, K, pi0 = 100.0, 100.0, 0.05, 5, 0.99
    REPS = 250
    rows = []
    for ks in (0.10, 0.20):
        for N in (30, 300, 3000, 10000):
            tot = 0.0; tot2 = 0.0; cnt = 0; nn = 0
            for _ in range(REPS):
                isnull = rng.random(N) < pi0
                kap = np.where(isnull, 0.0, ks)
                # ---- train
                nT = int(T / dt)
                a_ = np.where(isnull, 1.0, np.exp(-ks * dt))
                vs = np.where(isnull, 1.0, 1.0 / (2 * np.maximum(ks, 1e-12)))
                sdi = np.where(isnull, np.sqrt(dt), np.sqrt(vs * (1 - a_ ** 2)))
                x = np.where(isnull, 0.0, np.sqrt(vs) * rng.standard_normal(N))
                Sx = np.zeros(N); Sy = np.zeros(N); Sxx = np.zeros(N); Sxy = np.zeros(N)
                Syy = np.zeros(N)
                for _ in range(nT):
                    y = a_ * x + sdi * rng.standard_normal(N)
                    Sx += x; Sy += y; Sxx += x * x; Sxy += x * y; Syy += y * y
                    x = y
                M = float(nT)
                b = np.clip((Sxy - Sx * Sy / M) / (Sxx - Sx * Sx / M), 1e-12, 1 - 1e-12)
                c0 = Sy / M - b * Sx / M
                rss = Syy - 2 * b * Sxy - 2 * c0 * Sy + b * b * Sxx + 2 * b * c0 * Sx + M * c0 * c0
                sh = np.sqrt(np.maximum(rss / M, 1e-300) / (1 - b * b))
                mh = (Sx + x) / (M + 1)
                kh = -np.log(b) / dt
                sel = np.argpartition(-kh, K)[:K]
                # ---- trade
                H = sh[sel] * a_star_vec(ct / sh[sel])
                up, dn = mh[sel] + H, mh[sel] - H
                xs = x[sel].copy(); pos = np.zeros(K); pnl = np.zeros(K); un = np.zeros(K)
                aa, ss = a_[sel], sdi[sel]
                for _ in range(int(tau / dt)):
                    y = aa * xs + ss * rng.standard_normal(K)
                    pnl += pos * (y - xs)
                    np_ = pos.copy()
                    np_[y >= up] = -1.0
                    np_[y <= dn] = +1.0
                    un += np.abs(np_ - pos)
                    pos = np_; xs = y
                un += np.abs(pos)
                pnl -= 0.5 * ct * un
                tot += pnl.sum(); tot2 += (pnl ** 2).sum(); cnt += K
                nn += int(isnull[sel].sum())
            mn = tot / cnt
            se = np.sqrt(max(tot2 / cnt - mn ** 2, 0) / cnt)
            rows.append(dict(kappaT_sig=ks * T, N=N, E_pnl=float(mn), se=float(se),
                             null_frac=nn / cnt))
            print(f"    kT_sig={ks*T:5.1f}  N={N:6d}:  E[PnL/name] = {mn:8.3f} +- {se:.3f}   "
                  f"null fraction of selection = {nn/cnt:.3f}")
        print()
    OUT["B6"] = rows

p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "verify_attempt1_partB_results_%s.json" % "_".join(sorted(SECT)))
with open(p, "w", encoding="utf8") as fh:
    json.dump(OUT, fh, indent=2, default=float)
print(f"\nwritten to {p}")

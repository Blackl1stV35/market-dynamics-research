"""
OP1(d), large-N regime.  Locating N* (if it exists) by an order-statistics resampling design
that makes N up to 10^9 feasible.

Design.  Pre-simulate a LIBRARY of training-window outcomes (kappa_hat, s_hat, mu_hat, x_end)
separately for nulls (random walks) and for signals (OU with kappa_sig), each of size L.
For a pool of N candidates with a fraction pi0 null, the top-m kappa_hat values among the
N0 = pi0*N nulls are, in distribution, the library entries at empirical ranks given by the
top-m order statistics of N0 uniforms -- which can be sampled directly in O(m) via the
exponential-spacing construction.  Same for the N1 signals.  Merge, take the global top-k,
and simulate the trading window only for those k.

This is exact up to the library discretisation (the top-m of N0 draws are resolved only to
1/L in probability, so the design is reliable while  m/N0 >> 1/L  is false, i.e. while
N0 >~ L -- for N0 << L the ranks are distinct with high probability and the resampling is
essentially exact; for N0 >> L the extreme tail is truncated at the library max, which makes
the null side CONSERVATIVE, i.e. it under-states the winner's curse).
"""
import json
import os
import numpy as np

from op1_core import Pi_star
from op1_selection import simulate_paths, fit_ar1, trade


def build_library(kappa, sigma, T, Delta, L, rng, chunk=50000):
    ks, ss, ms, xs = [], [], [], []
    done = 0
    while done < L:
        r = min(chunk, L - done)
        st = simulate_paths(np.full(r, kappa), sigma, T, Delta, rng)
        kh, sh, mh = fit_ar1(st, Delta)
        ks.append(kh); ss.append(sh); ms.append(mh); xs.append(st["x_end"])
        done += r
    k = np.concatenate(ks); s = np.concatenate(ss); m = np.concatenate(ms); x = np.concatenate(xs)
    o = np.argsort(k)                      # ascending in kappa_hat
    return k[o], s[o], m[o], x[o]


def top_m_ranks(n_draws, m, L, rng):
    """Library indices (0-based, ascending-sorted library) of the top-m of n_draws draws."""
    if n_draws <= 0:
        return np.array([], dtype=int)
    m = min(m, n_draws)
    # top-m order statistics of n uniforms: U_(n) >= ... ; use  U_(n-j+1) = prod of Beta's
    e = rng.exponential(size=m)
    denom = n_draws - np.arange(m)
    logU = -np.cumsum(e / denom)           # log of the j-th largest uniform
    u = np.exp(logU)
    idx = np.clip((u * L).astype(int), 0, L - 1)
    return idx


if __name__ == "__main__":
    rng = np.random.default_rng(4242)
    sigma = 1.0
    T, Delta, tau = 100.0, 0.25, 100.0
    c_tilde, K, pi0 = 0.05, 5, 0.99
    L = 200000
    REPS = 3000
    out = {"config": dict(T=T, Delta=Delta, tau=tau, c_tilde=c_tilde, k=K, pi0=pi0,
                          library=L, reps=REPS)}

    print("Building libraries ...")
    nulls = build_library(0.0, sigma, T, Delta, L, rng)
    print(f"    null library: median T*kappa_hat = {np.median(T*nulls[0]):.2f}, "
          f"max = {T*nulls[0][-1]:.2f}, median s_hat = {np.median(nulls[1]):.3f}")

    print("\nD-large  E[PnL per selected name] vs N, over MANY decades of N.")
    print(f"    T={T} Delta={Delta} tau={tau} c_tilde={c_tilde} k={K} pi0={pi0} reps={REPS}")
    rows = []
    for kappa_sig in (0.0, 0.10, 0.20):
        sig = build_library(kappa_sig, sigma, T, Delta, L, rng) if kappa_sig > 0 else None
        if kappa_sig > 0:
            s_sig = sigma / np.sqrt(2 * kappa_sig)
            G = tau * kappa_sig * s_sig * Pi_star(c_tilde / s_sig)
            print(f"\n    kappa_sig*T = {kappa_sig*T:.0f}   oracle gain per signal over tau "
                  f"= {G:.3f}")
        else:
            print("\n    kappa_sig = 0  (PURE-NULL pool: isolates the winner's curse)")
        print(f"    {'N':>10} {'E[PnL/name]':>12} {'+-se':>8} {'null frac':>10} "
              f"{'E[PnL|sig]':>11} {'E[PnL|null]':>12} {'max Tk^ null':>13} {'max Tk^ sig':>12}")
        for N in (10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9):
            N0 = int(round(pi0 * N)) if kappa_sig > 0 else N
            N1 = N - N0 if kappa_sig > 0 else 0
            tot, tot2, cnt, nnull = 0.0, 0.0, 0, 0
            psig, pnull, nsig, nnul = 0.0, 0.0, 0, 0
            mxn, mxs, nmx = 0.0, 0.0, 0
            for _ in range(REPS):
                i0 = top_m_ranks(N0, K, L, rng)
                kh = list(nulls[0][i0]); tags = [0] * len(i0)
                sh = list(nulls[1][i0]); mh = list(nulls[2][i0]); xe = list(nulls[3][i0])
                if N1 > 0:
                    i1 = top_m_ranks(N1, K, L, rng)
                    kh += list(sig[0][i1]); tags += [1] * len(i1)
                    sh += list(sig[1][i1]); mh += list(sig[2][i1]); xe += list(sig[3][i1])
                    if len(i1):
                        mxs += T * sig[0][i1].max()
                if len(i0):
                    mxn += T * nulls[0][i0].max()
                nmx += 1
                kh = np.array(kh); tags = np.array(tags)
                order = np.argsort(-kh)[:K]
                kk = np.where(tags[order] == 1, kappa_sig, 0.0)
                pnl, units, H = trade(np.array(xe)[order], kk, sigma, np.array(mh)[order],
                                      np.array(sh)[order], c_tilde, tau, Delta, rng)
                tot += pnl.sum(); tot2 += (pnl ** 2).sum(); cnt += len(pnl)
                msk = tags[order] == 0
                nnull += int(msk.sum())
                pnull += pnl[msk].sum(); nnul += int(msk.sum())
                psig += pnl[~msk].sum(); nsig += int((~msk).sum())
            mean = tot / cnt
            se = np.sqrt(max(tot2 / cnt - mean ** 2, 0.0) / cnt)
            rows.append({"kappaT_sig": kappa_sig * T, "N": N, "E_pnl_per_name": float(mean),
                         "se": float(se), "frac_null": nnull / cnt,
                         "E_pnl_signal": (psig / nsig if nsig else None),
                         "E_pnl_null": (pnull / nnul if nnul else None),
                         "max_Tk_null": mxn / nmx, "max_Tk_sig": (mxs / nmx if N1 else None)})
            print(f"    {N:10d} {mean:12.4f} {se:8.4f} {nnull/cnt:10.3f} "
                  f"{(psig/nsig if nsig else float('nan')):11.4f} "
                  f"{(pnull/nnul if nnul else float('nan')):12.4f} {mxn/nmx:13.2f} "
                  f"{(mxs/nmx if N1 else float('nan')):12.2f}")
    out["D_large"] = rows
    print("\n    CAVEAT: for N0 >> library size the null tail is truncated at the library max,")
    print("    which UNDER-states the winner's curse; those rows are conservative.")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "op1_selection_large_results.json")
    with open(p, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nwritten to {p}")

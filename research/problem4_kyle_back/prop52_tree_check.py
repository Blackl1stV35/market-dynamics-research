"""
Attempt 4, Proposition 5.2 -- independent check of the OPERATOR identity

    <(I - T)d, d> / ||d||^2  =  1 - Theta*L1*T*c0

on an exact discrete (binomial) filtration, as dt -> 0.  This checks the step
<T d, d> = -2 int E[alphabar_u e_u D_u] du (where adaptedness of alphabar is used via
E_u[D_T] = D_u) together with the loop recursion -- neither of which the Gaussian
quadrature/Monte-Carlo routes in c0_constant.py touch.

Family (Prop 5.2):  thetabar == 0, beta = L1 on [0, theta* T) and 0 after, d == 1,
                    alphabar_u = Theta * 1{e_u D_u < 0}  (adapted, in [0, Theta]).
"""

import numpy as np
from adapted_g1_tree import loop_operator_apply, h2_inner

C0 = 0.027201          # from c0_constant.py, route A (MC route B: 0.027272)
THETA_STAR = 0.0859


def family(n, dt, T, Theta, L1, th_star):
    d = [np.ones(2 ** k) for k in range(n)]
    be = [np.full(2 ** k, L1 if k * dt < th_star * T - 1e-12 else 0.0) for k in range(n)]
    th = [np.zeros(2 ** k) for k in range(n)]
    e = [np.zeros(1)]
    D = [np.zeros(1)]
    for k in range(n):
        ve = 0.5 * be[k] * d[k] * np.sqrt(dt)
        ne = np.empty(2 ** (k + 1)); ne[0::2] = e[k] - ve; ne[1::2] = e[k] + ve
        e.append(ne)
        vD = d[k] * np.sqrt(dt)
        nD = np.empty(2 ** (k + 1)); nD[0::2] = D[k] - vD; nD[1::2] = D[k] + vD
        D.append(nD)
    ab = [np.where(e[k] * D[k] < 0, Theta, 0.0) for k in range(n)]
    return {"alphabar": ab, "beta": be, "thetabar": th}, d


def ratio(n, T, Theta, L1, th_star=THETA_STAR):
    dt = T / n
    cf, d = family(n, dt, T, Theta, L1, th_star)
    Td = loop_operator_apply(d, cf, n, dt)
    num = h2_inner([d[k] - Td[k] for k in range(n)], d, n, dt)
    return num / h2_inner(d, d, n, dt)


if __name__ == "__main__":
    from c0_constant import J

    print("Proposition 5.2 -- convergence of the tree value of <(I-T)d,d>/||d||^2")
    print("to the closed form  1 - Theta*L1*T*c(theta),  c(theta) = theta^2 J((1-theta)/theta).")
    print()
    print("NOTE: at the OPTIMAL theta* = 0.0859 the beta-plateau occupies only 8.6% of")
    print("[0,T], i.e. 1-2 tree steps at n <= 16, so the tree cannot resolve it (table 2).")
    print("Tables 1a/1b use well-resolved theta = 0.5 and 0.25 instead: the closed form is")
    print("the same formula, only evaluated away from the maximiser.")
    print()
    for th_s in [0.5, 0.25]:
        c_th = th_s ** 2 * J((1 - th_s) / th_s)
        print(f"  --- theta = {th_s}:  c(theta) = {c_th:.6f} ---")
        print("   Theta  L1     T    n     dt      tree        closed      diff")
        for (Th, L1, T) in [(1.0, 1.0, 3.0), (1.0, 2.0, 3.0), (2.0, 2.0, 3.0)]:
            closed = 1.0 - Th * L1 * T * c_th
            for n in [8, 12, 16, 20]:
                r = ratio(n, T, Th, L1, th_s)
                print(f"   {Th:4.1f}  {L1:4.1f} {T:5.1f}  {n:3d}  {T/n:.4f}  {r:10.6f}  "
                      f"{closed:10.6f}  {r-closed:+.6f}")
            print()

    print("  --- table 2: the (unresolvable) optimal theta* = 0.0859, c0 = %.6f ---" % C0)
    print("   Theta  L1     T    n     dt      tree        closed      diff")
    for (Th, L1, T) in [(1.0, 1.0, 1.0), (1.0, 1.0, 3.0)]:
        closed = 1.0 - Th * L1 * T * C0
        for n in [8, 12, 16]:
            r = ratio(n, T, Th, L1)
            print(f"   {Th:4.1f}  {L1:4.1f} {T:5.1f}  {n:3d}  {T/n:.4f}  {r:10.6f}  "
                  f"{closed:10.6f}  {r-closed:+.6f}")
        print()

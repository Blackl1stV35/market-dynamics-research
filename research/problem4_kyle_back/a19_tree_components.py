"""Attempt 19 -- component-level tree connected moments at n = 11, 12.

Verifier #2 of attempt 18 extended N7's c2+c3+c4 to n = 11, 12 but reported only
the sums.  This prints the components, (a) as an independent handshake with that
report (the sums must match), and (b) to document that the tree's *individual*
c_j at accessible depths oscillate non-monotonically around the exact continuum
values computed by a19_moments.py, while the sum converges more cleanly -- the
component-level discretization errors partially cancel in the sum.

Run: python a19_tree_components.py   (foreground, ~4 min, ~1.5 GB peak at n=12)
"""
import numpy as np
from a17_spectral import build_T

for n in (6, 8, 10, 11, 12):
    for t1 in (1.57, 2.0):
        T, _ = build_T(n, t1)
        m = 2 ** n
        one = np.ones(m)
        Q = np.eye(m) - np.ones((m, m)) / m
        TQ = T @ Q
        v = T @ one
        cs = [(one @ v) / m]
        for j in range(2, 5):
            v = TQ @ v
            cs.append((one @ v) / m)
        print(f"n={n:2d} t1={t1}: c2={cs[1]:+.6f} c3={cs[2]:+.6f}"
              f" c4={cs[3]:+.6f} sum={cs[1]+cs[2]+cs[3]:+.6f}")
        del T, TQ, Q
print("done.")

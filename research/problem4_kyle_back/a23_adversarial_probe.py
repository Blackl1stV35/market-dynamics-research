"""
Attempt 23 -- standalone adversarial probe of Theorem G.6's assembled
interior-max inequality, INDEPENDENT of a23_bernstein_check.py (no import;
the EX expression, the closed forms of S and R, and the consistency-root
solver are re-implemented from the note's displays).

Design differences from a23_bernstein_check.py S3 (deliberate):
  * the gradient-derivative direction is chosen ADVERSARIALLY, aligned with
    the S1-numerator (w1' = +-mag*beta1, w2' = -+mag*beta2 maximizes
    |beta1 w1' - beta2 w2'| at fixed magnitude);
  * dedicated mismatched-beta families (|w1| tiny vs w2 huge and vice versa
    -- the corner where the 1/beta0 constants are consumed);
  * x concentrated near the edges half the time;
  * derivative magnitudes up to 1e9;
  * reports the worst RELATIVE margin  [(C0+C1*Phi) - EX] / max(1, C0+C1*Phi).

PASS criterion: worst relative margin > 0 (the proven inequality holds).
Run: python a23_adversarial_probe.py
"""
import numpy as np


def dH(z):
    return z/np.sqrt(1.0 + z*z)


def d2H(z):
    return (1.0 + z*z)**(-1.5)


Theta, L1, beta0 = 1.0, 1.0, 5.0**(-1.5)
C_S = 2*Theta + L1/2
sq2 = np.sqrt(2.0)
Sc = Theta + 2*sq2*L1 + (2*sq2*L1/beta0)*(Theta + L1)
C1 = 4*Sc**2 + 4*C_S*(Theta + L1) + 2*Theta*(Theta + L1) + 4*Theta
C0 = Theta


def sigma_root(x, w1, w2):
    chi = x*(1 - x)
    A1, A2 = 2*(1 - x), -2*x
    F = lambda s: s - chi*(dH(A1 + w1*s) - dH(A2 + w2*s))
    lo, hi = 0.0, 2*Theta*chi + 1e-12
    if F(lo) > 0:
        return 0.0
    for _ in range(300):
        mid = 0.5*(lo + hi)
        if F(mid) <= 0:
            lo = mid
        else:
            hi = mid
    return 0.5*(lo + hi)


def main(ndraw=200000, seed=123):
    rng = np.random.default_rng(seed)
    worst = np.inf
    worst_cfg = None
    for trial in range(ndraw):
        x = rng.choice([rng.uniform(0.001, 0.999), rng.uniform(0.001, 0.05),
                        rng.uniform(0.95, 0.999)])
        kind = trial % 4
        if kind == 0:
            w1, w2 = -10**rng.uniform(-2, 7), 10**rng.uniform(-2, 7)
        elif kind == 1:
            w1, w2 = -10**rng.uniform(-2, 1), 10**rng.uniform(3, 7)
        elif kind == 2:
            w1, w2 = -10**rng.uniform(3, 7), 10**rng.uniform(-2, 1)
        else:
            w1 = -10**rng.uniform(2, 6)
            w2 = -w1
        s = sigma_root(x, w1, w2)
        chi = x*(1 - x)
        A1, A2 = 2*(1 - x), -2*x
        Z1, Z2 = A1 + w1*s, A2 + w2*s
        th1, th2 = dH(Z1), dH(Z2)
        b1, b2 = d2H(Z1), d2H(Z2)
        q = th1 - th2
        Xbar = x*th1 + (1 - x)*th2
        rho = 1 - chi*(b1*w1 - b2*w2)
        mag = 10**rng.uniform(-2, 9)
        sgn = 1 if rng.random() < 0.5 else -1
        w1p, w2p = sgn*mag*b1, -sgn*mag*b2     # adversarial alignment
        S = ((1 - 2*x)*q - 2*chi*(b1 - b2) + chi*s*(b1*w1p - b2*w2p))/rho
        Rv = (q - 2*(x*b1 + (1 - x)*b2) + s*(x*b1*w1p + (1 - x)*b2*w2p)
              + (x*b1*w1 + (1 - x)*b2*w2)*S)
        p1, p2 = s*w1p, s*w2p
        Phi = 0.5*(w1*w1 + w2*w2)
        J = th1*w1*w1 + th2*w2*w2 - 2*Xbar*Phi
        EX = (-0.5*(p1*p1 + p2*p2) + th1*w1*p1 + th2*w2*p2 + S*J
              - 2*Phi*s*Rv - 2*(th1*w1 + th2*w2))
        margin = (C0 + C1*Phi) - EX
        rel = margin/max(1.0, C0 + C1*Phi)
        if rel < worst:
            worst = rel
            worst_cfg = (x, w1, w2, w1p, w2p, s, margin)
    print(f"draws = {ndraw} (reference model, adversarial p-alignment)")
    print(f"worst RELATIVE margin = {worst:.6f}")
    print(f"worst config (x, w1, w2, w1', w2', sigma, abs margin) = {worst_cfg}")
    print("PASS" if worst > 0 else "FAIL")


if __name__ == '__main__':
    main()

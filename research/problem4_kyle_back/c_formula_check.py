"""
Independent algebra check of the on-slice tau^2 coefficient c(x) (attempt 3, sec 3.3).

Route A (the note's closed form):
    c = -1/4 H'''(0) sigP^3 + 1/2 L0 sigP (sig.grad)sigP - 1/2 L0 Xbar sigP^2  on S_i.
Route B (independent): build the SECOND-ORDER field r_i(x) directly from the matched
expansion  2 r_i = 1/2 d2H(A_i) sigP^2 + (th_i - Xbar)*zeta_i,  zeta_i = -th_i*sigP,
as an explicit function on the simplex, and evaluate (sig0 . grad) r_i at x* in S_i by
finite differences. The two routes share only the expansion of the PDE, not the on-slice
gradient algebra (product rule, theta_i = 0, grad theta_i = L0 grad A_i, (sig.grad)A_i
= -sigP), which is what this validates.

Also validates on the SYMMETRIC model v = (1,0,-1) that both routes give ~0 on the
mirror slice (the cancellation law).
"""
import numpy as np

def dH(z):  return z / np.sqrt(1.0 + z * z)
def d2H(z): return (1.0 + z * z) ** (-1.5)
L0, H3 = 1.0, 0.0

def make(vv):
    v = np.array(vv)
    def myopic(x1, x2):
        x3 = 1.0 - x1 - x2
        a = [v[k] - (v[0] * x1 + v[1] * x2 + v[2] * x3) for k in range(3)]
        th = [dH(a[k]) for k in range(3)]
        xb = x1 * th[0] + x2 * th[1] + x3 * th[2]
        s = np.array([x1 * (th[0] - xb), x2 * (th[1] - xb), x3 * (th[2] - xb)])
        sp = float(v @ s)
        return a, th, xb, s, sp
    def r(i, x1, x2):
        a, th, xb, s, sp = myopic(x1, x2)
        zeta = -th[i] * sp
        return 0.5 * (0.5 * d2H(a[i]) * sp**2 + (th[i] - xb) * zeta)
    def routeA(x1, x2):
        a, th, xb, s, sp = myopic(x1, x2)
        eps = 1e-6
        _, _, _, _, spp = myopic(x1 + eps * s[0], x2 + eps * s[1])
        _, _, _, _, spm = myopic(x1 - eps * s[0], x2 - eps * s[1])
        dsp = (spp - spm) / (2 * eps)
        return -0.25 * H3 * sp**3 + 0.5 * L0 * sp * dsp - 0.5 * L0 * xb * sp**2
    def routeB(i, x1, x2):
        a, th, xb, s, sp = myopic(x1, x2)
        eps = 1e-6
        rp = r(i, x1 + eps * s[0], x2 + eps * s[1])
        rm = r(i, x1 - eps * s[0], x2 - eps * s[1])
        return (rp - rm) / (2 * eps)
    return routeA, routeB

# asymmetric model, middle type i=1 (0-indexed), on-grid S_2 points
rA, rB = make([1.0, 0.5, -1.0])
print("asymmetric v=(1,0.5,-1), on S_2:")
for (x1, x2) in [(0.5, 1/3), (0.6, 0.2), (0.375, 0.5)]:
    print(f"  x*=({x1:.4f},{x2:.4f}):  routeA c = {rA(x1,x2):+.6f}   "
          f"routeB (sig.grad)r_2 = {rB(1,x1,x2):+.6f}")

# symmetric model: mirror slice x1 = x3, i.e. x1 = (1-x2)/2
rA, rB = make([1.0, 0.0, -1.0])
print("symmetric v=(1,0,-1), on mirror slice (expect ~0 both routes):")
for x2 in [0.2, 1/3, 0.5]:
    x1 = (1 - x2) / 2
    print(f"  x*=({x1:.4f},{x2:.4f}):  routeA c = {rA(x1,x2):+.2e}   "
          f"routeB = {rB(1,x1,x2):+.2e}")

"""Attempt 30 — L6 boundary-series checks (fast, degree-truncated polynomial form).

Every expansion coefficient is a power of A := e^{2 b2 tau} (mode k carries
e^{2 k^2 b2 tau} = A^{k^2}), so the computation is polynomial algebra in (x, A)
with d/dtau acting as 2*b2*A*d/dA.  Series are held as coefficient lists
[c0, c1, ..., c_{N-1}] (coeff of x^j is a sympy expression in A, beta), and all
products are truncated at degree N-1: exact arithmetic, no blowup.

Checks:
  L6a  c1 = d_x D(0) = 2 - 2 A^2   (= 2 - 2 e^{4 b2 tau}; Z.1's trace via dictionary)
  L6b  the D-series satisfies the x-chart scalar law order by order (through x^{K-2})
  L6c  w1(tau,0) = (1 - A^2)/beta  (Lemma B.1's trace, q0 = 2 beta)
  L6d  zeta1(tau,0) = -2 A^2       (Lemma Z.1's trace)
"""
import sympy as sp

K = 6          # trusted order of the inversion
N = K + 2      # series length (coefficients of x^0 .. x^{N-1})
A, beta = sp.symbols('A beta', positive=True)
b2 = beta**2

def pmul(p, q):
    out = [sp.Integer(0)]*N
    for i, pi in enumerate(p):
        if pi == 0:
            continue
        for j in range(N - i):
            qj = q[j]
            if qj != 0:
                out[i + j] += pi*qj
    return [sp.expand(c) for c in out]

def padd(p, q):
    return [sp.expand(pi + qi) for pi, qi in zip(p, q)]

def pscale(p, s):
    return [sp.expand(s*pi) for pi in p]

def ppow(p, k):
    out = [sp.Integer(1)] + [sp.Integer(0)]*(N - 1)
    for _ in range(k):
        out = pmul(out, p)
    return out

def pcompose(outer, inner):
    """outer(inner(x)) where outer is a list of coefficients in xi, inner has
    zero constant term."""
    res = [sp.Integer(0)]*N
    ip = [sp.Integer(1)] + [sp.Integer(0)]*(N - 1)   # inner^0
    for k, ck in enumerate(outer):
        if k > 0:
            ip = pmul(ip, inner)
        if ck != 0:
            res = padd(res, pscale(ip, ck))
    return res

def pdiff_x(p):
    return [sp.expand((j + 1)*p[j + 1]) for j in range(N - 1)] + [sp.Integer(0)]

def pdtau(p):
    return [sp.expand(2*b2*A*sp.diff(c, A)) for c in p]

# U(xi) and x(xi) as series in xi
U_in_xi = [sp.Integer(0)] + [2*k*(-1)**(k + 1)*A**(k**2) for k in range(1, N)]
X_in_xi = [sp.Integer(0)] + [(-1)**(k + 1)*A**(k**2) for k in range(1, N)]

# invert x = X(xi): xi = sum_{n>=1} e_n x^n, solved order by order
xi_in_x = [sp.Integer(0)]*N
for n in range(1, N):
    en = sp.symbols(f'e{n}')
    trial = list(xi_in_x)
    trial[n] = en
    comp = pcompose(X_in_xi, trial)
    eq = sp.expand(comp[n] - (1 if n == 1 else 0))
    sol = sp.solve(eq, en)[0]
    xi_in_x[n] = sp.expand(sol)

u_ser = pcompose(U_in_xi, xi_in_x)          # u as series in x

# D = (u/x) * 1/(1-x): shift down by one, multiply by geometric series
u_over_x = u_ser[1:] + [sp.Integer(0)]
geom = [sp.Integer(1)]*N
D_ser = pmul(u_over_x, geom)

ok = True
def report(name, expr):
    global ok
    r = sp.expand(expr)
    passed = (r == 0)
    ok = ok and passed
    print(f"{name}: {'PASS (residual 0)' if passed else 'FAIL: ' + str(r)}", flush=True)

report("L6a  c1 == 2 - 2 A^2", D_ser[1] - (2 - 2*A**2))

# L6b: scalar law d_tau D = (1/2) b2 D^2 chi (chi D)'' order by order
chi = [sp.Integer(0), sp.Integer(1), sp.Integer(-1)] + [sp.Integer(0)]*(N - 3)
chiD = pmul(chi, D_ser)
rhs = pscale(pmul(pmul(D_ser, D_ser), pmul(chi, pdiff_x(pdiff_x(chiD)))), sp.Rational(1, 2)*b2)
law = [sp.expand(l - r) for l, r in zip(pdtau(D_ser), rhs)]
resid = sum(sp.expand(law[j]) != 0 for j in range(K - 1))   # trusted through x^{K-2}
report(f"L6b  scalar law through O(x^{K-2})",
       sp.Integer(0) if resid == 0 else sp.Integer(1))

# L6c: w1(tau,0) = lim (u - 2chi)/(beta x u).  numerator series /x^2, denom /x^2:
num = [sp.expand(us - 2*ch) for us, ch in zip(u_ser, chi)]       # u - 2chi, starts at x^2
den = pscale(pmul([sp.Integer(0), sp.Integer(1)] + [sp.Integer(0)]*(N - 2), u_ser), beta)  # beta x u
w1_0 = sp.cancel(num[2]/den[2])
report("L6c  w1(tau,0) == (1 - A^2)/beta", sp.together(w1_0 - (1 - A**2)/beta))

# L6d: zeta1(tau,0) = -D(0) + D'(0) = -2 + c1
report("L6d  zeta1(tau,0) == -2 A^2", (-D_ser[0] + D_ser[1]) + 2*A**2)

# L6e: u-series coefficients: u = 2x - 2A^2 x^2 + (4A^6 - 4A^4) x^3 + ...
report("L6e  u-series: u2 == -2 A^2, u3 == 4A^6 - 4A^4",
       (u_ser[2] + 2*A**2) + (u_ser[3] - (4*A**6 - 4*A**4))*sp.Integer(1)
       if sp.expand(u_ser[2] + 2*A**2) == 0 and sp.expand(u_ser[3] - 4*A**6 + 4*A**4) == 0
       else sp.Integer(1))

print()
print("D-series coefficients (A = e^{2 b2 tau}):")
for n in range(1, 4):
    print(f"  c{n}(tau) =", sp.factor(D_ser[n]))
print()
print("ALL SERIES CHECKS PASS" if ok else "SOME CHECKS FAILED")

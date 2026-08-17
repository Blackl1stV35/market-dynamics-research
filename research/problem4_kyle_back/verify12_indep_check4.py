"""
Independent verification #4: diagonal Mehler identity (Lemma H.3(i)) and the
strip growth bound (Lemma H.3(ii)), with FRESH random parameters (not the
note's own E5 test points), using mpmath for high precision (avoids the
float overflow issues of a naive implementation).
"""
import mpmath as mp
mp.mp.dps = 30

def hhat_c(n, z):
    # normalized probabilists' Hermite: hhat_0=1, hhat_1=z,
    # hhat_{n+1} = (z*hhat_n - sqrt(n)*hhat_{n-1})/sqrt(n+1)
    h = [mp.mpf(1), z]
    for j in range(1, n):
        h.append((z*h[j] - mp.sqrt(j)*h[j-1])/mp.sqrt(j+1))
    return h[:n+1]

import random
random.seed(777)
print("Diagonal Mehler identity: sum_n s^n |hhat_n(x+iy)|^2 = "
      "(1-s^2)^{-1/2} exp(x^2 s/(1+s) + y^2 s/(1-s))")
print("Fresh random (s,x,y), N=3000 terms, dps=30:")
for _ in range(6):
    s = random.uniform(0.2, 0.95)
    x = random.uniform(-3, 3)
    y = random.uniform(-2.5, 2.5)
    sM, xM, yM = mp.mpf(s), mp.mpf(x), mp.mpf(y)
    N = 3000
    h = hhat_c(N, xM + 1j*yM)
    lhs = mp.mpf(0)
    sp = mp.mpf(1)
    for n in range(N+1):
        lhs += sp * (abs(h[n]))**2
        sp *= sM
    rhs = (1-sM**2)**mp.mpf('-0.5') * mp.e**(xM*xM*sM/(1+sM) + yM*yM*sM/(1-sM))
    ratio = lhs/rhs
    print(f"  s={s:.4f}, x={x:.4f}, y={y:.4f}: series/closed = {float(ratio):.12f}")

print()
print("Strip growth bound |hhat_n(x+iy)| <= C(y) (1+n)^{1/4} e^{x^2/4} e^{|y| sqrt(n)}:")
print("check the normalized quantity |hhat_n(x+iy)| e^{-x^2/4 - |y| sqrt(n)} / (1+n)^{1/4}")
print("stays BOUNDED (not growing) as n increases, at fresh (x,y) points:")
for (x, y) in [(1.7, 0.8), (-2.3, 1.5), (0.0, 2.0)]:
    xM, yM = mp.mpf(x), mp.mpf(y)
    vals = []
    for n in (5, 20, 80, 320, 1280):
        h = hhat_c(n, xM + 1j*yM)
        val = abs(h[n]) * mp.e**(-xM*xM/4 - abs(yM)*mp.sqrt(n)) / (1+n)**mp.mpf('0.25')
        vals.append(float(val))
    print(f"  x={x}, y={y}: n=5,20,80,320,1280 -> " + ", ".join(f"{v:.5f}" for v in vals))

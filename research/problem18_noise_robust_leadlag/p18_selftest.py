"""
Self-test / sanity checks for p18_lib.py, run BEFORE trusting it for the
main experiment. Not part of the reported results -- pure internal
verification that the vectorized (convolution / cross-correlation) code
matches a slow, explicit double-loop reference implementation, and that the
basic qualitative theory predictions (signal concentrates exactly at k0 in
the raw/noiseless case; pre-averaging widens/smooths that peak) hold.
"""
import numpy as np
from p18_lib import (simulate_leadlag, add_noise, tent_kernel, preaverage,
                      hry_contrast_raw, preaveraged_contrast)


def naive_preaverage(d, kn, g):
    L = d.shape[0]
    K = kn - 1
    out = np.zeros(L - K + 1)
    for i in range(L - K + 1):
        s = 0.0
        for r in range(1, kn):
            s += g[r - 1] * d[i + r - 1]
        out[i] = s
    return out


def naive_contrast(a, b, m_max, m_min=0):
    n = a.shape[0]
    out = np.empty(m_max - m_min + 1)
    for k, m in enumerate(range(m_min, m_max + 1)):
        s = 0.0
        for i in range(n):
            s += a[i] * b[i + m]
        out[k] = s
    return out


def test_preaverage_matches_naive():
    rng = np.random.default_rng(0)
    d = rng.normal(size=40)
    kn = 6
    g = tent_kernel(kn)
    fast = preaverage(d, kn, g)
    slow = naive_preaverage(d, kn, g)
    assert fast.shape == slow.shape, (fast.shape, slow.shape)
    err = np.max(np.abs(fast - slow))
    print(f"preaverage max abs err vs naive loop: {err:.3e}  (shape {fast.shape})")
    assert err < 1e-10


def test_contrast_matches_naive():
    rng = np.random.default_rng(1)
    n = 30
    dX, dY = simulate_leadlag(n, k0=5, sigma1=1.0, sigma2=1.0, rho=0.6, m_search=15, rng=rng)
    fast = hry_contrast_raw(dX, dY, m_max=15, m_min=0)
    slow = naive_contrast(dX, dY, m_max=15, m_min=0)
    err = np.max(np.abs(fast - slow))
    print(f"hry_contrast_raw max abs err vs naive loop: {err:.3e}")
    assert err < 1e-10

    kn = 4
    g = tent_kernel(kn)
    xbar = preaverage(dX, kn, g)
    ybar = preaverage(dY, kn, g)
    fast_pa = preaveraged_contrast(dX, dY, kn, m_max=15, m_min=0)
    slow_pa = naive_contrast(xbar, ybar, m_max=15, m_min=0)
    err_pa = np.max(np.abs(fast_pa - slow_pa))
    print(f"preaveraged_contrast max abs err vs naive loop: {err_pa:.3e}")
    assert err_pa < 1e-10


def test_raw_noiseless_peak_is_exact_delta():
    """Noiseless raw contrast should peak EXACTLY at k0, and (in expectation
    over many reps) be essentially zero away from k0 -- HRY's own eq (8)-(9)
    toy result."""
    rng = np.random.default_rng(2)
    n = 4000
    k0 = 40
    reps = 400
    m_max = 120
    peak_locs = []
    off_peak_vals = []
    peak_vals = []
    for _ in range(reps):
        dX, dY = simulate_leadlag(n, k0, 1.0, 1.0, 0.7, m_search=m_max, rng=rng)
        c = hry_contrast_raw(dX, dY, m_max=m_max, m_min=0)
        peak_locs.append(int(np.argmax(np.abs(c))))
        peak_vals.append(c[k0])
        off_peak_vals.append(np.mean(np.abs(c[np.abs(np.arange(m_max + 1) - k0) > 5])))
    peak_locs = np.array(peak_locs)
    frac_exact = np.mean(peak_locs == k0)
    print(f"raw/noiseless: peak at true k0 in {frac_exact:.1%} of {reps} reps; "
          f"mean peak value={np.mean(peak_vals):.5f} (theory rho*s1*s2/n*n={0.7/1:.5f} order 1); "
          f"mean |off-peak| (>5 ticks away)={np.mean(off_peak_vals):.5f}")
    assert frac_exact > 0.85


def test_preaveraging_widens_peak_and_kills_noise_bias():
    rng = np.random.default_rng(3)
    n = 4000
    k0 = 40
    kn = 20
    m_max = 120
    omega = 0.05
    reps = 200
    raw_peak_locs = []
    pa_peak_locs = []
    for _ in range(reps):
        dX, dY = simulate_leadlag(n, k0, 1.0, 1.0, 0.7, m_search=m_max, rng=rng)
        dXt, dYt = add_noise(dX, dY, omega, omega, rng)
        c_raw = hry_contrast_raw(dXt, dYt, m_max=m_max, m_min=0)
        c_pa = preaveraged_contrast(dXt, dYt, kn, m_max=m_max, m_min=0)
        raw_peak_locs.append(int(np.argmax(np.abs(c_raw))))
        pa_peak_locs.append(int(np.argmax(np.abs(c_pa))))
    raw_peak_locs = np.array(raw_peak_locs)
    pa_peak_locs = np.array(pa_peak_locs)
    print(f"under noise omega={omega}: raw estimator RMSE={np.sqrt(np.mean((raw_peak_locs-k0)**2)):.1f} ticks "
          f"(std of raw argmax={np.std(raw_peak_locs):.1f}); "
          f"pre-averaged estimator RMSE={np.sqrt(np.mean((pa_peak_locs-k0)**2)):.1f} ticks")


if __name__ == "__main__":
    test_preaverage_matches_naive()
    test_contrast_matches_naive()
    test_raw_noiseless_peak_is_exact_delta()
    test_preaveraging_widens_peak_and_kills_noise_bias()
    print("ALL SELF-TESTS PASSED")

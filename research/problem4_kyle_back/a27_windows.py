"""
Attempt 27 -- explicit exclusion windows for the small-D/steep-delta
corner of B(kappa), from the two proven routes (beta = 1 throughout;
Theorem Q.1(iv)'s rescaling carries all numbers to general beta as
tau -> tau/beta^2).

Route 1 (floor):  Corollary Q.7's a priori floor
    min D >= D_Q7(tau) = [1/2 + (5/64)(e^{8 tau} - 1)]^{-1}
  vs the PROVEN slice-failure threshold D_sym(kappa) (R4: slice failure
  <=> D <= D_sym).  Slice-corner empty while D_Q7(tau) > D_sym(kappa):
    tau_flr(kappa) = (1/8) ln(1 + (64/5)(1/D_sym - 1/2)).

Route 2 (ratio):  Theorem J.2's coupling estimate.  With
  P := (u^2 + w v^2)/2, u = delta/D, v = s/D, weight w in (0, 1/4], the
  interior maximum of P obeys (under (SGN2) up to tau, |delta|,|s| <=
  2c(tau) with c = (5/8) e^{8 tau} from Theorem Q.3):
    dG/dtau <= (1/2) A(c) G + B(c),   G := sqrt(2P), G(0) = sqrt(w)/2,
    A = 16 c^2 + 5 + 2/w,  B = 4 c^2/sqrt(w) + 8 c^2 + c + 5/2.
  Then |u| <= G(tau) =: Gamma_w(tau); slice-corner empty while
  Gamma_w(tau) < g_crit(kappa) (R6).  tau_ratio = crossing time,
  maximized over a grid of w in (0, 1/4] (the proven range of Theorem J.2).  Variants: unconditional cap Ybar(tau) (Prop Q.6,
  tau < 0.22432) and the measured-cap calibration c = 1/2 (NUMERICAL,
  labeled -- what the same constants would give if the observed cap
  decay were proven).

Run: python a27_windows.py  -> a27_windows_out.txt
"""
import numpy as np

D_SYM = {0.125: 0.884387, 0.25: 0.634477, 0.49: 0.462965}   # R4, exact
G_CRIT = {0.125: 0.4961, 0.25: 0.4921, 0.49: 0.4842}        # R6 scan

print("="*72)
print("Route 1 (floor): tau_flr(kappa) = (1/8) ln(1 + 12.8 (1/D_sym - 1/2))")
for k, Ds in D_SYM.items():
    tau_flr = (1.0/8.0)*np.log(1.0 + (64.0/5.0)*(1.0/Ds - 0.5))
    print(f"  kappa = {k}:  D_sym = {Ds:.6f}  ->  tau_flr = {tau_flr:.4f}")

print("="*72)
print("Route 2 (ratio): Gamma_w crossing of g_crit")


def cap_q3(tau):
    return 0.625*np.exp(8.0*tau)


def cap_q6(tau):
    # Prop Q.6: Ybar = (a/2) tan(2 a tau + phi0) - 1/2, a = sqrt(3/2)
    aa = np.sqrt(1.5)
    phi0 = np.arctan(2.0/aa)
    arg = 2.0*aa*tau + phi0
    return np.where(arg < np.pi/2, (aa/2.0)*np.tan(arg) - 0.5, np.inf)


def cap_meas(tau):
    return 0.5 + 0.0*tau


def crossing(capf, target, w, tmax=1.0, dt=1e-6):
    G = np.sqrt(w)/2.0
    t = 0.0
    while t < tmax:
        c = float(capf(t))
        if not np.isfinite(c):
            return None
        A = 16.0*c*c + 5.0 + 2.0/w
        B = 4.0*c*c/np.sqrt(w) + 8.0*c*c + c + 2.5
        G += dt*(0.5*A*G + B)
        t += dt
        if G >= target:
            return t
    return None


for name, capf in (("Q.3 cap (PROVEN, under SGN2)", cap_q3),
                   ("Q.6 cap (PROVEN, unconditional)", cap_q6),
                   ("measured cap c=1/2 (NUMERICAL calib.)", cap_meas)):
    print(f"  -- {name} --")
    for k in D_SYM:
        best = (None, None)
        for w in (0.25, 0.1, 0.05, 0.02, 0.01):
            tc = crossing(capf, G_CRIT[k], w)
            if tc is not None and (best[0] is None or tc > best[0]):
                best = (tc, w)
        print(f"    kappa = {k}: tau_ratio = {best[0]:.4f} "
              f"(best w = {best[1]})" if best[0] else
              f"    kappa = {k}: no crossing found below tmax")

print("="*72)
print("Combined slice-corner exclusion window per kappa = max(routes):")
for k, Ds in D_SYM.items():
    tau_flr = (1.0/8.0)*np.log(1.0 + (64.0/5.0)*(1.0/Ds - 0.5))
    best = None
    for w in (0.25, 0.1, 0.05, 0.02, 0.01):
        tc = crossing(cap_q3, G_CRIT[k], w)
        if tc is not None and (best is None or tc > best):
            best = tc
    print(f"  kappa = {k}: floor {tau_flr:.4f} vs ratio {best:.4f} "
          f"->  window tau* <= {max(tau_flr, best):.4f}  "
          f"({'floor' if tau_flr > best else 'ratio'}-dominated)")

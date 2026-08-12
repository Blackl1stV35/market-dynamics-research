"""
Problem 9, Gate 1 -- the general-channel QAE bound, derived and checked.

Survey section 7.1 asks for three things.  This module supplies (a) and (b) exactly,
and supplies the *inputs* to (c) from problem 8's measured device numbers.

MODEL.  After m Grover iterates of Q = A S0 A^dag S_chi, measuring the marker
qubit of Q^m A|0> returns "good" with probability

    p_m = 1/2 - (1/2) * D_m * cos( 2*(2m+1)*theta + 2*phi_m )                (M)

with an arbitrary decay envelope D_m in [0,1] and an arbitrary phase phi_m.
Depolarizing is D_m = exp(-gamma*(2m+1)), phi_m = 0 (Tanaka et al. 2021);
Herbert et al. 2024's Gaussian model is D_m = exp(-2 k sigma_m), phi_m = k mu_m.
Noiseless is D_m = 1, phi_m = 0, giving p_m = sin^2((2m+1) theta).

Write x = 2m+1 = the number of applications of A inside Q^m A.  That is the
unit in which the classical competitor is counted too: one classical Monte
Carlo sample is one application of A followed by reading the marker.

-------------------------------------------------------------------------------
(a) DECAY: the maximum attainable speedup, for an ARBITRARY decay envelope
-------------------------------------------------------------------------------
Fisher information of one shot at power m, from (M):

    I_m(theta) = (dp/dtheta)^2 / (p(1-p))
               = 4 x^2 D^2 sin^2(u) / (1 - D^2 cos^2(u)),   u = 2 x theta + 2 phi_m.

For c = cos^2(u) in [0,1] the map c -> (1-c)/(1-D^2 c) is strictly decreasing,
so I_m <= 4 x^2 D_m^2, attained at u = pi/2.  Information PER APPLICATION OF A
is therefore at most 4 x D_m^2.  A classical sample is the x = 1, D = 1 case,
whose Fisher information in theta is EXACTLY 4 for every theta
(dp/dtheta = sin 2theta, p(1-p) = sin^2(2theta)/4).  Hence for any schedule
{(m_k, N_k)} and any regular estimator, by Cramer-Rao,

    S_max  =  sup_{m >= 0}  (2m+1) * D_m^2                                    (S)

is the largest achievable ratio of quantum to classical Fisher information per
application of A -- i.e. the maximum speedup factor in oracle calls, over EVERY
QAE variant that samples the family (M): MLAE, IQAE, power-law, QoPrime, csAE,
QSP-AE, canonical BHMT.

Collapse check: D_m = exp(-gamma x) gives sup_x x exp(-2 gamma x) = 1/(2 e gamma)
at x* = 1/(2 gamma).  That is the survey's section 5.2 formula, recovered.

-------------------------------------------------------------------------------
(b) PHASE: an unknown per-iterate coherent phase removes the speedup ENTIRELY
-------------------------------------------------------------------------------
Physically, a coherent over-rotation adds a phase eps_c per Grover iterate and
eps_A from the A/A^dag pair, so phi_m = m*eps_c + eps_A and (M) becomes

    p_m = 1/2 - (1/2) D_m cos( 2(2m+1)theta + 2 m eps_c + 2 eps_A ).

THEOREM 1 (non-identifiability).  2(2m+1)theta + 2m eps_c + 2 eps_A
         = 2(2m+1)(theta + eps_c/2) + 2(eps_A - eps_c/2).
So the three parameters (theta, eps_c, eps_A) enter only through the two
combinations (theta + eps_c/2, eps_A - eps_c/2): the 3x3 Fisher matrix has rank
at most 2 and theta is NOT identifiable when both coherent phases are unknown.
Equivalently d p/d theta = 2 dp/d eps_c + dp/d eps_A identically.

THEOREM 2 (the rate collapses to classical).  Take eps_A known (= 0), so only
(theta, eps_c) are unknown -- the most favourable case in which theta is
identifiable at all.  The information about theta after profiling out eps_c is

    I_theta^eff = min_s  sum_k N_k w_k ( (a_k - 1) s + 1 )^2,
        a_k = 2 m_k + 1,   w_k = 4 D_k^2 sin^2(u_k)/(1 - D_k^2 cos^2(u_k)) <= 4.

Since the s = 0 evaluation gives sum_k N_k w_k, and w_k <= 4, and a_k >= 1,

    I_theta^eff  <=  sum_k N_k w_k  <=  4 sum_k N_k  <=  4 sum_k N_k a_k
                 =  4 * (total applications of A)                             (T2)

which is EXACTLY the Fisher information of the same number of classical
samples.  Therefore: **if the per-Grover-iterate coherent phase is unknown, QAE
has no asymptotic speedup at all, for any schedule, any depth, any decay, any
shot count.**  Equality needs every a_k = 1 (all shots at m = 0, i.e. classical
sampling) with D = 1: any use of depth makes it strictly worse.

COROLLARY (the bias floor, if eps_c is ignored rather than estimated).  Standard
QAE assumes eps_c = 0 and converges to theta + eps_c/2, hence to

    a_hat = sin^2(theta + eps_c/2),   |a_hat - a| = |sin(2 theta + eps_c) sin(eps_c/2)|

a bias independent of shots AND of depth, maximised at theta = pi/4 (a = 1/2),
where it equals |sin(eps_c/2)| ~ eps_c/2.  No target tolerance below that is
reachable.

-------------------------------------------------------------------------------
(c) INSTANTIATION -- how large can eps_c plausibly be on measured hardware?
-------------------------------------------------------------------------------
A coherent over-rotation of angle delta on a two-qubit gate costs average gate
infidelity ~ delta^2 * const.  For the standard SU(4) average-fidelity formula
with a single-axis over-rotation, 1 - F_avg = (4/5) sin^2(delta/2) ~ delta^2/5;
we use the conservative two-level value 1 - F = sin^2(delta/2) ~ delta^2/4,
i.e. delta ~ 2 sqrt(eta * p_2q) where eta is the COHERENT FRACTION of the
measured per-gate infidelity p_2q.  Over G two-qubit gates in a Grover iterate,
coherent errors add either in phase (worst case, G * delta) or with random signs
(sqrt(G) * delta).  Both are reported.

Problem 8 measured a LOWER bound on eta on this very device: two circuits of
IDENTICAL depth (106 CZ) but different angles returned depolarizing fractions
0.399 and 0.476 by XEB, an 8.3-SE separation.  A purely incoherent channel
cannot be angle-dependent, so the difference in per-CZ infidelity implied by
those two lambdas is a lower bound on the coherent (angle-dependent) part.

Run:  python p9_bound.py
Writes results/p9_bound.json
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RESD = os.path.join(HERE, "results")

# problem 8, ibm_marrakesh, notes/problem8_synthetic_market_transport/nisq_validation_design.md
CZ_ERR_CALIBRATED = 0.00233     # section 5, mean CZ error on the chosen 12 edges
CZ_ERR_MEASURED = 0.00737       # section 11.5, mirror-control effective per-CZ infidelity
LAMBDA_XEB_PRIMARY = 0.399      # section 11.5, XEB depolarizing fraction, 106-CZ circuit
LAMBDA_XEB_LAYDEN = 0.476       # section 11.5, same depth, different angles
CZ_IN_THAT_CIRCUIT = 106


# ---------------------------------------------------------------------------
# (a) exact Fisher information, the bound, and S_max
# ---------------------------------------------------------------------------
def fisher_exact(x, D, theta, phi=0.0):
    """I_m(theta) for the general channel.

    I = (dp/dtheta)^2 / (p(1-p)) = 4 x^2 D^2 sin^2 u / (1 - D^2 cos^2 u).
    The denominator is written as sin^2 u + (1-D^2) cos^2 u -- algebraically
    identical, but free of the catastrophic cancellation that 1 - D^2 cos^2 u
    suffers as D -> 1, u -> 0 (where the true limit is 4 x^2).
    """
    u = 2.0 * x * theta + 2.0 * phi
    s2, c2 = np.sin(u) ** 2, np.cos(u) ** 2
    den = s2 + (1.0 - D * D) * c2
    num = 4.0 * x * x * D * D * s2
    return np.where(den > 0.0, num / np.maximum(den, 1e-300), 4.0 * x * x * D * D)


def check_bound(ngrid=241):
    """max over a dense (D, theta, phi, x) grid of [I_exact - 4 x^2 D^2]."""
    worst = -np.inf
    argworst = None
    xs = [1, 3, 5, 9, 17, 33, 65, 129]
    Ds = np.linspace(1e-6, 1.0, 61)
    ths = np.linspace(1e-9, math.pi / 2 - 1e-9, ngrid)
    phs = np.linspace(0.0, math.pi, 13)
    for x in xs:
        for D in Ds:
            for ph in phs:
                I = fisher_exact(x, D, ths, ph)
                ex = float(np.max(I) - 4.0 * x * x * D * D)
                if ex > worst:
                    worst, argworst = ex, (x, float(D), float(ph))
    return worst, argworst


def s_max_general(D_of_x, x_list):
    """S_max = sup_x x D_x^2 over an explicit list of achievable x = 2m+1."""
    vals = [(x, x * D_of_x(x) ** 2) for x in x_list]
    x_star, s = max(vals, key=lambda t: t[1])
    return s, x_star, vals


def s_max_depolarizing_closed(gamma):
    return 1.0 / (2.0 * math.e * gamma)


# ---------------------------------------------------------------------------
# (b) the Fisher matrix with an unknown coherent per-iterate phase
# ---------------------------------------------------------------------------
def _w(x, D, theta, phi):
    """w = (dp/d(phase))^2 / (p(1-p)) per unit phase-derivative-squared.

    With p = 1/2 - (1/2) D cos(u), dp/du = (1/2) D sin u and
    p(1-p) = (1 - D^2 cos^2 u)/4, so (dp/du)^2/(p(1-p)) = D^2 sin^2 u /
    (sin^2 u + (1-D^2) cos^2 u), which is <= 1 and is stable at D -> 1.
    Any score is (d u / d param) times sqrt(w) in this normalisation.
    """
    u = 2.0 * x * theta + 2.0 * phi
    s2, c2 = math.sin(u) ** 2, math.cos(u) ** 2
    den = s2 + (1.0 - D * D) * c2
    return (D * D * s2 / den) if den > 0.0 else D * D


def fim_three(ms, Ns, D_of_x, theta, eps_c=0.0, eps_A=0.0):
    """3x3 FIM for (theta, eps_c, eps_A).  Should have rank <= 2 (Theorem 1)."""
    F = np.zeros((3, 3))
    for m, N in zip(ms, Ns):
        x = 2 * m + 1
        D = D_of_x(x)
        w = _w(x, D, theta, m * eps_c + eps_A)
        # u = 2 x theta + 2 m eps_c + 2 eps_A  ->  du/d(.) = (2x, 2m, 2)
        g = np.array([2.0 * x, 2.0 * m, 2.0])
        F += N * w * np.outer(g, g)
    return F


def fim_two(ms, Ns, D_of_x, theta, eps_c=0.0):
    """2x2 FIM for (theta, eps_c) with eps_A known."""
    F = np.zeros((2, 2))
    for m, N in zip(ms, Ns):
        x = 2 * m + 1
        D = D_of_x(x)
        w = _w(x, D, theta, m * eps_c)
        g = np.array([2.0 * x, 2.0 * m])
        F += N * w * np.outer(g, g)
    return F


def profiled_info_theta(ms, Ns, D_of_x, theta, eps_c=0.0):
    """I_theta^eff, computed two independent ways.

    (i) by inverting the 2x2 FIM:  I_eff = det(F)/F_{eps eps};
    (ii) by the variational form   I_eff = 4 * min_s sum_k N_k w_k ((x_k-1) s + 1)^2
         = 4 * (P - Q^2/R),  P = sum N w,  Q = sum N w (x-1),  R = sum N w (x-1)^2.
    (ii) is the form in which Theorem 2 is proved: s = 0 gives 4P, w <= 1, x >= 1.
    """
    F = fim_two(ms, Ns, D_of_x, theta, eps_c)
    det = F[0, 0] * F[1, 1] - F[0, 1] ** 2
    by_inv = det / F[1, 1] if F[1, 1] > 0 else F[0, 0]
    P = Q = R = 0.0
    for m, N in zip(ms, Ns):
        x = 2 * m + 1
        w = _w(x, D_of_x(x), theta, m * eps_c)
        P += N * w
        Q += N * w * (x - 1)
        R += N * w * (x - 1) ** 2
    by_var = 4.0 * (P - (Q * Q / R if R > 0 else 0.0))
    return by_inv, by_var, 4.0 * P


# ---------------------------------------------------------------------------
# (c) coherent-phase magnitude from measured infidelity
# ---------------------------------------------------------------------------
def coherent_angle_from_infidelity(p_2q, eta):
    """delta such that a single-axis over-rotation of delta costs eta*p_2q infidelity.

    Conservative two-level convention 1 - F = sin^2(delta/2)  ->  delta = 2 asin(sqrt(.)).
    """
    v = min(max(eta * p_2q, 0.0), 1.0)
    return 2.0 * math.asin(math.sqrt(v))


def eta_lower_bound_from_problem8():
    """Angle-dependent (hence coherent) fraction of the per-CZ infidelity."""
    def per_cz(lam):
        return 1.0 - (1.0 - lam) ** (1.0 / CZ_IN_THAT_CIRCUIT)
    lo, hi = per_cz(LAMBDA_XEB_PRIMARY), per_cz(LAMBDA_XEB_LAYDEN)
    return dict(per_cz_infid_primary=lo, per_cz_infid_layden=hi,
                angle_dependent_part=hi - lo,
                eta_lower_bound=(hi - lo) / hi)


def main():
    os.makedirs(RESD, exist_ok=True)
    out = {}

    # ---- (a1) the Fisher bound I <= 4 x^2 D^2, checked numerically ----
    worst, arg = check_bound()
    out["fisher_bound_max_excess"] = worst
    out["fisher_bound_argmax"] = arg
    assert worst < 1e-9, worst

    # ---- (a2) S_max collapses to 1/(2 e gamma) in the depolarizing case ----
    xs_odd = [2 * m + 1 for m in range(0, 200001)]
    coll = []
    for gamma in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        s_num, x_star, _ = s_max_general(lambda x, g=gamma: math.exp(-g * x), xs_odd)
        s_cf = s_max_depolarizing_closed(gamma)
        coll.append(dict(gamma=gamma, S_numeric_integer_x=s_num, S_closed_form=s_cf,
                         x_star_numeric=x_star, x_star_closed=1.0 / (2 * gamma),
                         rel_diff=abs(s_num - s_cf) / s_cf))
    out["depolarizing_collapse_check"] = coll

    # ---- (a3) non-exponential envelopes: does a slower decay help? ----
    fam = []
    for alpha in (0.5, 0.75, 1.0, 1.5, 2.0):
        for gamma in (1e-2, 1e-3):
            s_num, x_star, _ = s_max_general(
                lambda x, a=alpha, g=gamma: math.exp(-g * x ** a), xs_odd)
            # closed form: sup_x x exp(-2 g x^a) at x* = (2 a g)^(-1/a), value x* e^{-1/a}
            x_cf = (2 * alpha * gamma) ** (-1.0 / alpha)
            s_cf = x_cf * math.exp(-1.0 / alpha)
            fam.append(dict(alpha=alpha, gamma=gamma, S_numeric=s_num,
                            S_closed=s_cf, x_star=x_star))
    out["stretched_exponential_family"] = fam

    # ---- (b1) THEOREM 1: rank of the 3-parameter FIM ----
    rng = np.random.default_rng(9)
    ranks, dets = [], []
    for _ in range(200):
        nm = int(rng.integers(3, 9))
        ms = sorted(set(int(v) for v in rng.integers(0, 64, nm)))
        Ns = [int(v) for v in rng.integers(100, 5000, len(ms))]
        g = float(rng.uniform(1e-4, 0.2))
        th = float(rng.uniform(0.05, math.pi / 2 - 0.05))
        F = fim_three(ms, Ns, lambda x, gg=g: math.exp(-gg * x), th,
                      eps_c=float(rng.uniform(-0.1, 0.1)),
                      eps_A=float(rng.uniform(-0.1, 0.1)))
        sv = np.linalg.svd(F, compute_uv=False)
        ranks.append(int(np.sum(sv > sv[0] * 1e-10)))
        dets.append(float(abs(np.linalg.det(F)) / max(sv[0], 1e-300) ** 3))
    out["theorem1_fim3_ranks"] = dict(max_rank=int(max(ranks)), min_rank=int(min(ranks)),
                                      n_trials=len(ranks),
                                      max_normalised_abs_det=float(max(dets)))
    assert max(ranks) <= 2, ranks

    # ---- (b2) THEOREM 2: I_theta^eff <= 4 * (total A-applications) ----
    viol = 0.0
    worst_case = None
    ratios = []
    for _ in range(3000):
        nm = int(rng.integers(1, 10))
        ms = sorted(set(int(v) for v in rng.integers(0, 200, nm)))
        Ns = [int(v) for v in rng.integers(1, 20000, len(ms))]
        g = float(rng.uniform(0.0, 0.3))
        th = float(rng.uniform(1e-3, math.pi / 2 - 1e-3))
        ec = float(rng.uniform(-0.3, 0.3))
        by_inv, by_var, P = profiled_info_theta(
            ms, Ns, lambda x, gg=g: math.exp(-gg * x), th, ec)
        n_calls = sum(N * (2 * m + 1) for m, N in zip(ms, Ns))
        r = by_var / (4.0 * n_calls)
        ratios.append(r)
        if r > 1.0 + 1e-12 and r - 1.0 > viol:
            viol, worst_case = r - 1.0, (ms, Ns, g, th, ec)
        # the two computations of I_theta^eff must agree
        if abs(by_inv - by_var) > 1e-6 * max(1.0, abs(by_var)):
            raise AssertionError((by_inv, by_var))
    out["theorem2"] = dict(n_trials=len(ratios),
                           max_ratio_Ieff_over_4Ncalls=float(max(ratios)),
                           mean_ratio=float(np.mean(ratios)),
                           violations=float(viol),
                           note="ratio <= 1 for every schedule is Theorem 2")
    assert viol == 0.0, worst_case

    # exact 2-point illustration: variance is set entirely by the m=0 shots
    ill = []
    for A in (3, 9, 33, 129):
        for N0 in (100, 1000):
            for N1 in (1000, 100000):
                m1 = (A - 1) // 2
                by_inv, by_var, _ = profiled_info_theta(
                    [0, m1], [N0, N1], lambda x: 1.0, math.pi / 4, 0.0)
                ill.append(dict(A=A, N0=N0, N1=N1, I_eff=by_var,
                                predicted_4N0=4.0 * N0,
                                var_theta=1.0 / by_var,
                                predicted_var=1.0 / (4.0 * N0)))
    out["theorem2_two_point_exact"] = ill

    # ---- (b3) the bias floor if eps_c is ignored ----
    floors = []
    for ec in (1e-1, 3e-2, 1e-2, 3e-3, 1e-3, 1e-4):
        th = math.pi / 4
        floors.append(dict(eps_c=ec,
                           bias_in_a_at_theta_pi4=abs(math.sin(2 * th + ec)
                                                      * math.sin(ec / 2)),
                           worst_bias_in_a=abs(math.sin(ec / 2))))
    out["bias_floor"] = floors

    # ---- (c) how big is eps_c likely to be on measured hardware? ----
    eta_lb = eta_lower_bound_from_problem8()
    out["eta_lower_bound_problem8"] = eta_lb
    tab = []
    for eta in (1.0, eta_lb["eta_lower_bound"], 1e-2, 1e-3, 1e-4, 1e-5, 1e-6):
        for p2q, tag in ((CZ_ERR_MEASURED, "measured"), (CZ_ERR_CALIBRATED, "calibrated")):
            delta = coherent_angle_from_infidelity(p2q, eta)
            for G in (3, 14, 27, 106):
                tab.append(dict(eta=eta, p_2q=p2q, which=tag, delta_per_gate_rad=delta,
                                G_2q_per_iterate=G,
                                eps_c_random_sign=math.sqrt(G) * delta,
                                eps_c_in_phase=G * delta,
                                bias_floor_random_sign=abs(math.sin(
                                    min(math.sqrt(G) * delta, math.pi) / 2))))
    out["coherent_phase_table"] = tab

    # what coherent fraction would a target eps = 0.01 tolerate?
    req = []
    for eps_t in (0.05, 0.01, 1e-3, 1e-4):
        for G in (3, 14, 27):
            # need |sin(eps_c/2)| <= eps_t  ->  eps_c <= 2 asin(eps_t)
            ec_max = 2.0 * math.asin(min(eps_t, 1.0))
            for p2q, tag in ((CZ_ERR_MEASURED, "measured"),
                             (CZ_ERR_CALIBRATED, "calibrated")):
                # random-sign accumulation: eps_c = sqrt(G) delta, delta = 2 asin(sqrt(eta p))
                delta_max = ec_max / math.sqrt(G)
                eta_max = (math.sin(delta_max / 2.0) ** 2) / p2q
                req.append(dict(eps_target=eps_t, G_2q_per_iterate=G, which=tag,
                                p_2q=p2q, eps_c_max_rad=ec_max,
                                max_coherent_fraction_eta=eta_max))
    out["coherent_fraction_required"] = req

    with open(os.path.join(RESD, "p9_bound.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    # ---------------- console ----------------
    print(f"(a1) max excess of I over 4 x^2 D^2 : {worst:.3e}  at {arg}   [<= 0 required]")
    print("(a2) depolarizing collapse S_max -> 1/(2 e gamma):")
    for c in coll:
        print(f"     gamma={c['gamma']:.0e}  numeric {c['S_numeric_integer_x']:12.4f}"
              f"   closed {c['S_closed_form']:12.4f}   rel {c['rel_diff']:.2e}")
    print(f"(b1) 3-parameter FIM rank over {out['theorem1_fim3_ranks']['n_trials']} random "
          f"schedules: max rank {out['theorem1_fim3_ranks']['max_rank']} (must be <= 2), "
          f"max |det|/smax^3 = {out['theorem1_fim3_ranks']['max_normalised_abs_det']:.2e}")
    print(f"(b2) THEOREM 2 over {out['theorem2']['n_trials']} random schedules: "
          f"max I_eff/(4 N_calls) = {out['theorem2']['max_ratio_Ieff_over_4Ncalls']:.6f}  "
          f"(must be <= 1); violations {out['theorem2']['violations']}")
    e = ill[0]
    print(f"     2-point exact: A={e['A']} N0={e['N0']} N1={e['N1']}  I_eff={e['I_eff']:.1f}"
          f"  = 4*N0 = {e['predicted_4N0']:.1f}  -> deep shots add NOTHING")
    print("(b3) bias floor in `a` if eps_c ignored:")
    for f in floors:
        print(f"     eps_c={f['eps_c']:.0e}  ->  |da| <= {f['worst_bias_in_a']:.3e}")
    print(f"(c) problem-8 angle-dependence => coherent fraction eta >= "
          f"{eta_lb['eta_lower_bound']:.3f}")
    for r in tab:
        if r["which"] == "measured" and abs(r["eta"] - eta_lb["eta_lower_bound"]) < 1e-12 \
                and r["G_2q_per_iterate"] in (3, 27):
            print(f"     eta={r['eta']:.3f} G={r['G_2q_per_iterate']:3d}: "
                  f"delta={r['delta_per_gate_rad']:.4f} rad -> eps_c(random sign)="
                  f"{r['eps_c_random_sign']:.4f} rad, bias floor in a = "
                  f"{r['bias_floor_random_sign']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

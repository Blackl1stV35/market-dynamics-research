# P4 addendum: instability window in beta for Model N with c0 > d (run after sims.py; appends to results.txt)
# Reproduces: window edges for c0=3, three-point sims, and the near-critical fat-tail caveat at beta=40.
import sims

def main():
    rho = 2.0/1.5
    print("="*80)
    print("P4-addendum: Model N instability window, R=1.5 g=2.0 d=1.0 c0=3.0 (c0>d), eta~N(0,1)")
    prev, edges = None, []
    for i in range(1, 401):
        b = i*0.1
        gm = sims.gamma_beta(rho, b, 2.0)
        if prev is not None and (prev < 0) != (gm < 0):
            edges.append(round(b, 2))
        prev = gm
    print(f"  gamma(beta) sign changes at beta ~ {edges}  => gamma>0 window ({edges[0]}, {edges[1]})")
    for b in (0.5, 4.0, 30.0, 40.0):
        gm = sims.gamma_beta(rho, b, 2.0)
        kp = sims.kappa_beta(rho, b, 2.0)
        ks = "None(gamma>=0)" if kp is None else f"{kp:.4f}"
        print(f"  beta={b:5.1f}: gamma={gm:+.4f} kappa={ks}")
    for b, seed in ((0.5, 911), (4.0, 912), (30.0, 913), (40.0, 914)):
        res = sims.sim_modelN(1.5, 2.0, b, 1.0, 3.0, 1.0, 1.0, 1_000_000, seed)
        print(f"  sim beta={b}: escape_t={res['escape']} (cap 1e13)")
    print("  NOTE: beta=40 has gamma<0 (recurrent) but kappa=0.014 -- stationary tail index ~0.014")
    print("  (infinite mean; kappa_inf=log(1/P(eta>-2))/log(rho)=0.081), so excursions cross any finite")
    print("  cap: the sim 'escape' at beta=40 is a near-critical fat tail, not transience. Finite-cap")
    print("  simulation cannot discriminate recurrence near the window edge, exactly as kappa->0+ predicts.")

if __name__ == "__main__":
    main()

"""
Round 3, step 4: the sanity checks.

K1  cross-round identity: does this round's control reproduce round 1's own
    published leg-attribution shape on the shifted chain?
K2  WHY the left side bites: the law of m(u) = E[ln(X_E/X_W)|X_W=u] under the
    UNCONSTRAINED optimal plans, side by side with nu
K3  LP duality gap on the constrained leg (primal vs dual objective)
K4  leg 1 must have zero width (round 1's K3, reproduced on this chain)
K5  the VIX numbers themselves: extracted E[VIX_W] vs the quoted VIX future
"""
import json, os, sys
from datetime import date
import numpy as np
import p19d_logcontract as LC, p19d_vixmarg as VM
from p19b_chain import cliquet_leg, two_marginal_mot
from p19b_inspect import RES
from p19c_slices import forwards, load_slices_for
from p19d_grids import log_uniform_grids

SEL = [(date(2026,9,16),"SPXW"),(date(2026,10,16),"SPX"),(date(2026,12,18),"SPX"),(date(2027,3,19),"SPX")]
CAP, FLOOR, K_CAP, M_ATOMS = 0.05, -0.05, 2.0, 24
LOG=[]
def log(m=""):
    print(m, flush=True); LOG.append(str(m))

def main():
    out={}
    sls=load_slices_for(SEL, verbose=False); F=forwards(sls)
    vsl=VM.load_vix_slices([(date(2026,9,16),"VIX")], verbose=False)[0]
    th,Fv=vsl["svi"]["theta"],vsl["F"]
    y0,nu0,ni=LC.nu_from_vix(th,Fv,M_ATOMS,k_cap=K_CAP)
    n=96
    gq=log_uniform_grids(sls,n)
    u,qu=gq[0][0],gq[0][1]; v,qv=gq[1][0],gq[1][1]
    fm=cliquet_leg(F,CAP,FLOOR)(2,u,v)
    md=float(qv@np.log(v))-float(qu@np.log(u))
    y2,_=LC.rescale_nu(y0,nu0,md,"mult")

    log("="*78); log("K2  WHY THE LEFT SIDE BITES: law(m(X_W)) under the UNCONSTRAINED optima"); log("="*78)
    r=np.log(v)[None,:]-np.log(u)[:,None]
    k2={}
    for maxi in (True,False):
        p0=two_marginal_mot(u,qu,v,qv,fm,maximise=maxi)["plan"]
        with np.errstate(invalid="ignore",divide="ignore"):
            mi=(p0*r).sum(1)/np.maximum(qu,1e-300)
        keep=qu>1e-12
        mm,ww=mi[keep],qu[keep]; ww=ww/ww.sum()
        o=np.argsort(mm); mm,ww=mm[o],ww[o]; c=np.cumsum(ww)
        qs=[float(np.interp(x,c,mm)) for x in (0.01,0.1,0.5,0.9,0.99)]
        on=np.argsort(y2); yy,nn=y2[on],nu0[on]; cn=np.cumsum(nn)
        qn=[float(np.interp(x,cn,yy)) for x in (0.01,0.1,0.5,0.9,0.99)]
        sdm=float(np.sqrt(ww@(mm-ww@mm)**2)); sdn=float(np.sqrt(nu0@(y2-nu0@y2)**2))
        # worst convex-order violation over nu's atoms
        vio=max(float(ww@np.maximum(mm-a,0.0) - nn@np.maximum(yy-a,0.0)) for a in yy)
        k2["sup" if maxi else "inf"]=dict(m_quantiles=qs,nu_quantiles=qn,sd_m=sdm,sd_nu=sdn,
                                          mean_m=float(ww@mm),mean_nu=float(nu0@y2),max_violation=vio)
        log(f"  {'sup' if maxi else 'inf'} plan:  mass-weighted m(u) quantiles "
            f"[1%,10%,50%,90%,99%] = {[round(x,6) for x in qs]}")
        log(f"            nu quantiles                              = {[round(x,6) for x in qn]}")
        log(f"            sd(m)={sdm:.6f}  sd(nu)={sdn:.6f}   ratio {sdm/sdn:.3f}   "
            f"means {float(ww@mm):+.7f} / {float(nu0@y2):+.7f}")
        log(f"            worst convex-order violation over nu's atoms: {vio:+.3e}")
        sys.stdout.flush()
    out["K2"]=k2

    log(); log("="*78); log("K3  LP DUALITY GAP ON THE CONSTRAINED LEG"); log("="*78)
    k3={}
    for nn_ in (48,64,96):
        gq2=log_uniform_grids(sls,nn_); uu,q1=gq2[0][0],gq2[0][1]; vv,q2=gq2[1][0],gq2[1][1]
        f2=cliquet_leg(F,CAP,FLOOR)(2,uu,vv)
        m2=float(q2@np.log(vv))-float(q1@np.log(uu)); yz,_=LC.rescale_nu(y0,nu0,m2,"mult")
        row={}
        for maxi in (True,False):
            rr=LC.leg_lp_sandwich(uu,q1,vv,q2,yz,nu0,f2,maximise=maxi)
            row["sup" if maxi else "inf"]=dict(primal=rr["value"],dual=rr["dual_value"],gap=rr["dual_gap"])
        k3[nn_]=row
        log(f"  n={nn_:>4}  sup primal {row['sup']['primal']:.12f} dual {row['sup']['dual']:.12f} "
            f"gap {row['sup']['gap']:+.2e}   |  inf primal {row['inf']['primal']:.12f} "
            f"dual {row['inf']['dual']:.12f} gap {row['inf']['gap']:+.2e}")
        sys.stdout.flush()
    out["K3"]=k3

    log(); log("="*78); log("K4  LEG 1 MUST HAVE ZERO WIDTH (S(T_0) is today's spot)"); log("="*78)
    x0,q0=np.array([1.0]),np.array([1.0])
    f1=cliquet_leg(F,CAP,FLOOR)(1,x0,u)
    a=two_marginal_mot(x0,q0,u,qu,f1,maximise=True)["value"]
    b=two_marginal_mot(x0,q0,u,qu,f1,maximise=False)["value"]
    log(f"  leg 1 sup {a:.12f}  inf {b:.12f}  width {a-b:.3e}")
    out["K4"]=dict(sup=a,inf=b,width=a-b)

    log(); log("="*78); log("K5  ARE THE VIX-DERIVED NUMBERS SANE?"); log("="*78)
    mom=VM.vix_moments(th,Fv)
    log(f"  extracted E[VIX_W] {mom['E_vix']:.5f}  vs quoted VIX future {Fv:.5f}  "
        f"(rel {mom['E_vix']/Fv-1:+.2e})")
    log(f"  sqrt(E[VIX^2]) {np.sqrt(mom['E_vix2']):.4f}  >= future by Jensen: "
        f"{np.sqrt(mom['E_vix2'])>=Fv}")
    log(f"  spot VIX in the snapshot 15.13 -> Sep future {Fv:.2f}: contango, as round 1 s8.4 found")
    log(f"  nu base case: E[V] {ni['EV_cont']:.8f} -> implied 30d fwd vol "
        f"{100*np.sqrt(ni['EV_cont']/LC.TAU):.4f}, VIX support [{ni['vix_min']:.2f},{ni['vix_max']:.2f}]")
    out["K5"]=dict(E_vix=mom["E_vix"],F_vix=Fv,E_vix2=mom["E_vix2"],nu_info=ni)

    with open(os.path.join(RES,"vix_checks.json"),"w") as f: json.dump(out,f,indent=1,default=str)
    with open(os.path.join(RES,"vix_checks_log.txt"),"w") as f: f.write("\n".join(LOG)+"\n")
    log(); log("wrote results/vix_checks.json, results/vix_checks_log.txt")

if __name__=="__main__":
    main()

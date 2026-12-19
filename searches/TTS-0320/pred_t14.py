"""For each star: from the from-scratch orbit fit (free e), the predicted crossing length at conjunctions A and B for a Jupiter-size
companion (same formulas as TTS-0229 s13 describe()), to compare with the dip's measured length. python pred_t14.py"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'/home/user/transit-trials/searches/TTS-0229/scripts'); sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G, wobble_gates as W
from s10_orbit_fit import load, fit, conj
S=pd.read_csv('/home/user/transit-trials/searches/TTS-0229/data/sample.csv').set_index('tic')
dips={155947147:1979.1587,13344668:1445.0472,42812945:2397.1082}
sid={155947147:1393703422831117824,13344668:2954369296952014976,42812945:2044341077844180736}
out={}
for tic,dip in dips.items():
    D=load(f'data/epochs_{sid[tic]}.parquet'); r=S.loc[tic]; Rs,Ms=r['rad'],r['mass']
    b=G.fit_orbit(D,n_starts=20,seed=1); t_ref=float(np.mean(D['t']));best=None
    for e0 in(-3.0,-1.0,0.5):
        for ph in np.linspace(0,2*np.pi,8,endpoint=False):
            f=fit(D,[np.log(b['period']),e0,ph],False)
            if best is None or f['chi2']<best['chi2']:best=f
    P,e,tp,beta=best['P'],best['e'],best['tp'],best['beta']
    a0,inc,w,_=W.campbell(*beta[5:9]); plx=beta[4]
    res={}
    for name,nu in(('A',np.pi/2-w),('B',3*np.pi/2-w)):
        q=a0/plx/((Ms*(P/365.25)**2)**(1/3)); m2=Ms*q/(1-q)
        aR=((Ms+m2)*(P/365.25)**2)**(1/3)*215.032/Rs
        rfac=(1-e*e)/(1+e*np.cos(nu)); vf=np.sqrt(max(1+e*e+2*e*np.cos(nu),0)/(1-e*e))
        b_imp=aR*rfac*abs(np.cos(inc))
        res[name]=dict(nu_deg=float(np.degrees(nu)%360),m2_mjup=float(m2*W.MJ_PER_MSUN),rel_orbit_rstar=float(aR),sep_at_conj_rstar=float(aR*rfac),speed_factor=float(vf),
                       t14_central_h=float(P*24/np.pi*1.097/aR/vf),impact_b_at_best_tilt=float(b_imp),incl_deg=float(np.degrees(inc)))
    (ta,tb),_,_=conj(P,e,tp,beta,t_ref,dip)
    out[tic]=dict(P=P,e=e,chi2=best['chi2'],conjA=ta,conjB=tb,dip=dip,A=res['A'],B=res['B'])
    print(tic,json.dumps(out[tic]))
json.dump(out,open('data/pred_t14.json','w'),indent=1)

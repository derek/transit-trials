import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/scripts')
import wobble_gates as W, wobble_transits as WT
from predict import lcdata, SID, side
L=lcdata()
spoc_t=np.sort(L['tess-spoc'][0]); q=L['qlp']; qlp_t=np.sort(q[0][np.isin(q[2],[89,90])])
orb=pd.read_csv('edge_on_short2.csv'); orb=orb[orb.source_id==SID]
out={}
for _,r in orb.iterrows():
    s=dict(r); s.update(side); s['MG']=s['phot_g_mean_mag']+5*np.log10(s['parallax']/100)
    thr=dict(W.V_GP); thr['n_draws']=4000; mp=W.mass_posterior(s,thr)
    ks=('a_thiele_innes','b_thiele_innes','f_thiele_innes','g_thiele_innes')
    rs=np.random.default_rng(7); n=40000
    TI=[rs.normal(s[k],s[k+'_error'],n) for k in ks]
    P=rs.normal(s['period'],s['period_error'],n); tp=rs.normal(s['t_periastron'],s['t_periastron_error'],n)
    e=np.clip(rs.normal(s['eccentricity'],s['eccentricity_error'],n),0,0.95)
    R=WT.radius_star(s); M1=rs.normal(mp['m1'],0.1*mp['m1'],n); m2=mp['med']
    a0,inc,w,_=W.campbell(*TI)
    a_rel=((M1+m2/W.MJ_PER_MSUN)*(P/W.YR)**2)**(1/3)*WT.AU_RSUN
    k=WT.RJ_RSUN/R
    res={}
    for name,nu in (('A',np.pi/2-w),('B',3*np.pi/2-w)):
        rr=a_rel*(1-e**2)/(1+e*np.cos(nu)); b=rr*np.cos(inc)/R; tr=np.abs(b)<1+k
        t0=WT.J2010_BJD+tp+WT._true_to_time(nu,e,P)-2457000.0
        t14=P/np.pi*np.arcsin(np.clip(R/rr*np.sqrt(np.clip((1+k)**2-b**2,0,None)),0,1))*np.sqrt(1-e**2)/(1+e*np.cos(nu))
        def seen(tt):
            seen=np.zeros(n,bool)
            for cyc in range(0,40):
                tc=t0+cyc*P
                for arr in (spoc_t,):
                    i=np.searchsorted(arr,tc-t14/2); j=np.searchsorted(arr,tc+t14/2)
                    # need >= half the transit's expected cadences (30-min-ish: count points)
                    npts=j-i; exp=np.maximum(t14*24*6*0.5,3)  # 200s/600s/1800s mixed; demand modest count
                    seen|=(npts>=np.minimum(exp,20))
            return seen
        sp=seen(spoc_t)
        # with QLP 89-90 too
        allt=np.sort(np.concatenate([spoc_t,qlp_t]))
        spq=np.zeros(n,bool)
        for cyc in range(0,40):
            tc=t0+cyc*P; i=np.searchsorted(allt,tc-t14/2); j=np.searchsorted(allt,tc+t14/2); spq|=(j-i)>=20
        res[name]=dict(P_geo=float(tr.mean()), P_seen_given_transit_spoc=float(sp[tr].mean()), P_seen_given_transit_spoc_qlp=float(spq[tr].mean()), t14_h_med=float(np.median(t14[tr])*24))
    print(r.solution_type, 'm2', round(mp['med'],1), json.dumps(res,indent=0))
    out[r.solution_type]=dict(m2=mp,conj=res)
json.dump(out,open('coverage.json','w'),default=float,indent=1)

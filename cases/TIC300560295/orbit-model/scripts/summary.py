"""Posterior summary (medians and 16-84% ranges) from the chain, with derived quantities and the
Gaia back-cast for a subsample. Writes posterior_summary.json."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, gaia_check as G
tag=sys.argv[1]; z=np.load(WORK+f'/chain_{tag}.npz'); ch=z['chain']; lp=z['lp']; base=z['base']; sc=z['sc']
n=len(ch); burn=n//2; X=(base+ch[burn:]*sc).reshape(-1,len(base)); N=PD.NAMES
d={k:X[:,i] for i,k in enumerate(N)}
rad=np.radians
d['e1']=d['h1']**2+d['k1']**2; d['w1']=np.degrees(np.arctan2(d['h1'],d['k1']))
d['e2']=d['h2']**2+d['k2']**2; d['w2']=np.degrees(np.arctan2(d['h2'],d['k2']))%360
d['mutual']=np.degrees(np.arccos(np.cos(rad(d['i1']))*np.cos(rad(d['i2']))+np.sin(rad(d['i1']))*np.sin(rad(d['i2']))*np.cos(rad(d['O2']))))
d['M12']=d['m1']+d['m2']; d['Mtot']=d['M12']+d['m3']; d['q_out']=d['m3']/d['M12']
d['a1_AU']=(PD.G*d['M12']*(d['P1']/(2*np.pi))**2)**(1/3); d['a2_AU']=(PD.G*d['Mtot']*(d['P2']/(2*np.pi))**2)**(1/3)
d['a1_Rsun']=d['a1_AU']/PD.RSUN; d['P2_yr']=d['P2']/365.25
d['m3_from_light']=10**((4.26-(3.62-2.5*np.log10(d['l3'])))/11)   # mass a main-sequence star of the third light's brightness would have
out={'n_steps':int(n),'burn':int(burn),'n_walkers':int(ch.shape[1]),'n_samples':int(len(X)),'params':{}}
for k,v in d.items():
    q=np.percentile(v,[16,50,84]); out['params'][k]=dict(median=float(q[1]),lo=float(q[1]-q[0]),hi=float(q[2]-q[1]))
# convergence diagnostic: split-chain R-hat over walkers (rough)
c=ch[burn:]; h=len(c)//2; a,b=c[:h].reshape(-1,c.shape[2]),c[h:2*h].reshape(-1,c.shape[2])
W=0.5*(a.var(0)+b.var(0)); B=0.5*((a.mean(0)-b.mean(0))**2)*2; out['split_rhat']={k:float(np.sqrt((W+B)/W)[i]) for i,k in enumerate(N)}
try:
    import emcee; tau=emcee.autocorr.integrated_time(ch[burn:],quiet=True); out['autocorr_steps']={k:float(tau[i]) for i,k in enumerate(N)}
except Exception as ex: out['autocorr_steps']=repr(ex)
rng=np.random.default_rng(0); idx=rng.choice(len(X),60,replace=False); P=[G.predict(X[i],l3G=min(0.99,1-(1-X[i][N.index('l3')])*10**(-0.4*0.4))) for i in idx]
out['gaia_backcast']={k:dict(median=float(np.median([p[k] for p in P])),lo=float(np.median([p[k] for p in P])-np.percentile([p[k] for p in P],16)),hi=float(np.percentile([p[k] for p in P],84)-np.median([p[k] for p in P])),observed=G.OBS.get(k)) for k in P[0]}
out['gaia_backcast_note']='G-band third-light fraction taken as 1-(1-l3_TESS)*10^(-0.4*0.4): the two cool dwarfs are about 0.4 mag fainter in G than in the TESS band relative to the bright star'
json.dump(out,open(WORK+f'/posterior_summary_{tag}.json','w'),indent=1)
for k in ['m1','m2','m3','M12','Mtot','R1','R2','fr','l3','P1','e1','w1','i1','a1_Rsun','P2','P2_yr','e2','w2','i2','O2','mutual','a2_AU','m3_from_light']:
    v=out['params'][k]; print(f"{k:14s} {v['median']:.5f} +{v['hi']:.5f} -{v['lo']:.5f}")
print('rhat max',max(out['split_rhat'].values())); print('autocorr',out['autocorr_steps'])
for k,v in out['gaia_backcast'].items(): print(k,{a:(round(b,2) if b is not None else None) for a,b in v.items()})

"""By-eye look at TIC 116759515 at 0.68838 d: folded light curve, between-dip bins, per-sector flatness, and the
same flatness number at 300 nearby trial periods with no dip (how flat this star's folded light is anyway).
Information only; no test or cutoff changes."""
import sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from transit import data, periodic
tic=116759515; P=0.6883812059553256; t0=1791.3648252375433; D=1.1574133069277592/24
L=data.load(tic); st=data.star(tic)
t,f,sd,_=periodic.prep(L,star=st)
print('points',len(t),'span',t.min(),t.max(),'sd',sd)
def flat(t,f,P,t0,D):
    xs=((t-t0)/P+0.5)%1-0.5; xs=xs%1
    nb=max(int(P/D),10); b=np.floor(xs*nb).astype(int)
    S=np.bincount(b,1-f,nb);C=np.bincount(b,None,nb);g=C>3
    v=np.where(g,S/np.maximum(C,1),0);e=sd/np.sqrt(np.maximum(C,1))
    ph=(np.arange(nb)+0.5)/nb; away=g&(np.abs(((ph+0.5)%1)-0.5)>1.5*D/P)
    return float(np.mean((v[away]/e[away])**2)), ph, v, e, away
# compute with toolkit convention check: phase 0 at transit
x0=((t-t0)/P)%1
c,ph,v,e,away=flat(t,f,P,t0,D); print('oot_chi2 (my copy)',round(c,3),'nbins',len(ph))
for i,(a,b_,cc,aw) in enumerate(zip(ph,v*1e6,e*1e6,away)): print(f'  bin {a:.3f} depth {b_:7.1f} ppm err {cc:5.1f} {"away" if aw else "dip/edge"} z={b_/cc:5.2f}')
# per sector / season
seg=[]
gaps=np.where(np.diff(t)>5)[0]; starts=np.r_[0,gaps+1]; ends=np.r_[gaps+1,len(t)]
for s,e_ in zip(starts,ends):
    if e_-s<500: continue
    cc=flat(t[s:e_],f[s:e_],P,t0,D)[0]; seg.append((round(float(t[s]),1),int(e_-s),round(float(cc),2)))
print('per-chunk oot_chi2:',seg)
# null distribution at trial periods with no signal
rng=np.random.default_rng(1); vals=[]
for Pt in rng.uniform(0.5,0.95,300):
    if abs(Pt/P-1)<0.01: continue
    vals.append(flat(t,f,Pt,rng.uniform(t.min(),t.min()+Pt),D)[0])
vals=np.array(vals); print('trial-period oot_chi2: median %.2f, 16-84%% %.2f-%.2f, frac>=3 %.3f (n=%d), frac>=%.2f %.3f'%(np.median(vals),*np.percentile(vals,[16,84]),np.mean(vals>=3),len(vals),c,np.mean(vals>=c)))
# flares: count points > 5 sd above
print('points >5 sd high',int(np.sum(f-1>5*sd)),' >5 sd low',int(np.sum(1-f>5*sd)))
# plots
fig,ax=plt.subplots(2,1,figsize=(9,7))
xp=((t-t0)/P+0.5)%1-0.5
bins=np.linspace(-0.5,0.5,101); idx=np.digitize(xp,bins)-1
bm=np.array([np.mean(f[idx==k]) if np.any(idx==k) else np.nan for k in range(100)])
ax[0].plot(xp*P*24,(f-1)*1e6,',',color='0.75'); ax[0].plot((bins[:-1]+0.005)*P*24,(bm-1)*1e6,'o-',ms=3)
ax[0].set_ylim(-1500,1000); ax[0].set_xlabel('hours from dip'); ax[0].set_ylabel('ppm'); ax[0].set_title(f'TIC {tic} folded at {P:.5f} d')
ax[1].hist(vals,40); ax[1].axvline(c,color='r',label=f'at the signal period ({c:.2f})'); ax[1].axvline(3,color='k',ls='--',label='cutoff 3')
ax[1].set_xlabel('flatness score at random trial periods (no dip)'); ax[1].legend()
plt.tight_layout(); plt.savefig('fold_116759515.png',dpi=110)
json.dump(dict(tic=tic,P=P,oot_chi2_copy=c,chunks=seg,trial_median=float(np.median(vals)),trial_p16_84=list(map(float,np.percentile(vals,[16,84]))),trial_frac_ge3=float(np.mean(vals>=3)),trial_frac_ge_obs=float(np.mean(vals>=c)),n_trials=int(len(vals)),bins=[dict(phase=float(a),ppm=float(b_*1e6),err=float(cc*1e6),away=bool(aw)) for a,b_,cc,aw in zip(ph,v,e,away)]),open('look_116759515.json','w'),indent=1)

import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'/home/user/transit-trial/tools'); from transit import data, periodic
STAR=dict(rad=2.0,mass=2.0,teff=float('nan'))
rows={}
for f in ('tri_bright_0.jsonl','tri_bright_1.jsonl'):
    for l in open(f):
        s=json.loads(l)
        for r in s['rows']:
            if 'vet' in r: rows[(r['tic'],round(r['vet']['P'],5))]=r
pick=[(167416766,3.10027),(167249549,0.57027),(179575669,1.19996),(179575669,0.56469)]
fig,ax=plt.subplots(len(pick),2,figsize=(10,2.6*len(pick)))
for i,(tic,P) in enumerate(pick):
    r=rows[(tic,P)]; t0=r['vet']['t0']
    L=data.load(tic); t,y,sd,_=periodic.prep(L,invert=False,star=STAR,derotate=False)
    ph=((t-t0)/P+0.25)%1-0.25
    b=np.linspace(-0.25,0.75,201); idx=np.digitize(ph,b); m=[np.median(y[idx==k]) if (idx==k).sum()>5 else np.nan for k in range(1,len(b))]
    ax[i,0].plot(ph,(y-1)*1e6,',',alpha=0.15,color='0.5'); ax[i,0].plot(0.5*(b[1:]+b[:-1]),(np.array(m)-1)*1e6,'r-')
    lo,hi=np.nanpercentile((np.array(m)-1)*1e6,[0,100]); ax[i,0].set_ylim(lo-3*(hi-lo)-200,hi+3*(hi-lo)+200)
    ax[i,0].set_title(f'TIC {tic} folded at {P} d (flash at phase 0)',fontsize=9); ax[i,0].set_ylabel('ppm')
    from astropy.timeseries import LombScargle
    fr=np.linspace(0.05,8,20000); pw=LombScargle(t,y).power(fr)
    ax[i,1].plot(fr,pw,'k-',lw=0.6); ax[i,1].axvline(1/P,color='r',lw=0.8,alpha=0.6); ax[i,1].set_title('frequency spectrum (cycles/day); red = 1/P',fontsize=9)
plt.tight_layout(); plt.savefig('passing_heartbeat_set.png',dpi=90)

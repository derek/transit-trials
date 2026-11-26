import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
import search
d=pd.read_csv('xm.csv')
cand=d[(d.snr2>15)&(d.sde>7)&(d.vsx.isna())&(d.gaiavar.isna())&(~d.toi)&(~d.tessEB)].sort_values('snr2',ascending=False)
sl=slice(int(sys.argv[1]),int(sys.argv[2]))
c=cand.iloc[sl]
fig,ax=plt.subplots(6,4,figsize=(16,18)); ax=ax.ravel()
for k,(_,r) in enumerate(c.iterrows()):
    t,f,h=search.load(search.bytic[int(r.tic)]); o=np.argsort(t); t,f=t[o],f[o]
    # choose period: if half-depth significant, BLS found half period -> double
    P=r.P*2 if (r.depth_half>0.3*r.depth) else r.P
    if abs(r.lsP/r.P-2)<0.02: P=r.lsP
    ph=((t-r.t0)/P+0.25)%1-0.25
    ax[k].plot(ph,f,'k.',ms=1,alpha=.3)
    tb,fb=search.binlc(np.sort(ph),f[np.argsort(ph)],0.005); ax[k].plot(tb,fb,'r-',lw=1)
    ax[k].set_title(f"TIC {int(r.tic)} T={r.tmag:.1f} P={P:.4f}",fontsize=9)
plt.tight_layout(); plt.savefig(f'fold_{sl.start}.png',dpi=60)

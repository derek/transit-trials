import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, search
v=pd.read_csv('vet.csv')
fig,ax=plt.subplots(10,1,figsize=(18,26))
for a,(_,r) in zip(ax,v.iterrows()):
    for fn in search.bytic[int(r.tic)]:
        t,f,h=search.load([fn]); a.plot(t,f,'.',ms=1.5)
    tt=r.t0+r.P*np.arange(-20,20); a.vlines(tt,0.95,0.96,color='r'); a.vlines(tt+r.P/2,0.95,0.955,color='b')
    a.set_xlim(2200,2260); a.set_ylim(min(0.95,1-1.6*r.pri),1+0.8*r.pri+0.005); a.set_title(f"TIC {int(r.tic)} P={r.P:.4f}",fontsize=10)
plt.tight_layout(); plt.savefig('raw.png',dpi=50)

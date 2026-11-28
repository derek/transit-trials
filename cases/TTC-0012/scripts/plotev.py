import sys,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'scripts'); import ses
def plot(rows,fn):
    n=len(rows); fig,ax=plt.subplots(n,2,figsize=(13,2.3*n),squeeze=False)
    for i,r in enumerate(rows):
        L=ses.load(f'lc/{int(r.tic)}.npz'); S=L['s']==r.sector; g=S&(L['q']==0)
        t=L['t'][g]; f=L['f'][g]; b=L['b'][g]
        a=ax[i,0]; a.plot(t,f,',k'); a.axvline(r.t,color='r',alpha=.3); a.set_title(f"TIC {int(r.tic)} {r.run} s{int(r.sector)} SES {r.ses:.1f} {r.dur_h}h",fontsize=8)
        m=np.abs(t-r.t)<1.5; a=ax[i,1]
        tb=np.arange(r.t-1.5,r.t+1.5,1/48.); k=np.digitize(t[m],tb)
        fb=[np.mean(f[m][k==j]) if (k==j).sum() else np.nan for j in range(1,len(tb))]
        a.plot(t[m]-r.t,f[m],'.',color='0.7',ms=2); a.plot(tb[:-1]+1/96-r.t,fb,'o-',ms=3)
        a2=a.twinx(); a2.plot(t[m]-r.t,b[m],'g-',lw=.5,alpha=.5); a2.set_yticks([])
        bad=S&(L['q']!=0)&(np.abs(L['t']-r.t)<1.5)
        for x in L['t'][bad]: a.axvline(x-r.t,color='orange',alpha=.2,lw=.5)
        a.set_title(f"depth {r.depth*1e6:.0f} ppm dep_z {r.dep_z:.1f} bkg_z {r.bkg_z:.1f} cen_z {r.cen_z:.1f}",fontsize=8)
    plt.tight_layout(); plt.savefig(fn,dpi=70)
if __name__=='__main__':
    R=pd.read_csv('triage_all.csv'); P=R[R.fail=='PASS']
    plot(list(P[P.run=='dip'].sort_values('ses',ascending=False).head(12).itertuples()),'fig/top_dip.png')
    plot(list(P[P.run=='inv'].sort_values('ses',ascending=False).head(8).itertuples()),'fig/top_inv.png')

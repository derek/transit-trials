import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, srch2, sys, json
def fig(tic,P,t0,D,out):
    t,f,sd=srch2.prep(f'lcs/{tic}.npz')
    ph=((t-t0)/P+0.5)%1-0.5; x=ph*P*24
    fig,ax=plt.subplots(2,2,figsize=(12,7))
    def bp(a,xx,ff,w,c='k',lab=None):
        bins=np.arange(xx.min(),xx.max()+w,w); k=np.digitize(xx,bins); 
        m=np.array([np.mean(ff[k==i]) if (k==i).sum()>3 else np.nan for i in range(1,len(bins))]); a.plot(0.5*(bins[1:]+bins[:-1]),m,'o-',color=c,ms=3,label=lab)
    a=ax[0,0]; w=np.abs(x)<8*D*24; a.plot(x[w],f[w],',',color='0.7'); bp(a,x[w],f[w],D*24/4); a.set_xlabel('hours from mid-transit'); a.set_title(f'TIC {tic}  P={P:.5f} d')
    a.set_ylim(1-4*max(sd/3,(1-np.mean(f[np.abs(x)<D*12]))),1+3*sd/3)
    a=ax[0,1]; ep=np.round((t-t0)/P).astype(int)
    for k,c in [(0,'C0'),(1,'C3')]:
        m=w&(ep%2==k); bp(a,x[m],f[m],D*24/3,c,['even','odd'][k])
    a.legend(); a.set_title('odd vs even transits')
    a=ax[1,0]; ph2=((t-t0)/P)%1; bp(a,ph2,f,max(D/P/2,0.002)); a.set_xlabel('phase (0=transit, 0.5=where a secondary eclipse would be)'); a.set_title('full orbit')
    a=ax[1,1]; seas=srch2.seasons(t)
    for i,ii in enumerate(seas):
        m=w[ii]; bp(a,x[ii][m],f[ii][m]-i*0.0*1,D*24/3,f'C{i}',f'{t[ii][0]:.0f}-{t[ii][-1]:.0f}')
    a.legend(fontsize=7); a.set_title('each observing season separately')
    plt.tight_layout(); plt.savefig(out,dpi=90)
if __name__=='__main__':
    import pandas as pd
    for _,r in pd.read_csv(sys.argv[1]).iterrows(): fig(int(r.tic),r.P,r.t0,r.dur_h/24,f'fig/{int(r.tic)}.png')

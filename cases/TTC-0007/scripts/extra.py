import numpy as np, srch3, json, warnings; warnings.filterwarnings('ignore')
from astropy.timeseries import BoxLeastSquares
tic=38699429; P0=11.718181; T0=1329.5262; D=1.40/24
t,f,sd=srch3.prep(f'lcs/{tic}.npz')
S=srch3.seasons(t)
print('== leave-one-season-out holdout')
for k,i in enumerate(S):
    m=np.ones(len(t),bool); m[i]=False
    bls=BoxLeastSquares(t[m],f[m]); P=np.linspace(P0-0.002,P0+0.002,801)
    r=bls.power(P,[0.045,0.055],objective='snr'); j=np.argmax(r.power); Pf,tf=r.period[j],r.transit_time[j]
    th=t[i]; fh=f[i]; x=(((th-tf)/Pf+0.5)%1-0.5)*Pf
    a=np.abs(x)<0.35*D; c=np.abs(np.abs(x)-Pf/2)<0.35*D; b=(np.abs(x)>D)&(np.abs(x)<4*D)
    dep=np.mean(fh[b])-np.mean(fh[a]); e=sd/np.sqrt(a.sum()); ctl=np.mean(fh[b])-np.mean(fh[c]) if c.sum() else np.nan
    print(f'hidden {th.min():.0f}-{th.max():.0f}: P_fit={Pf:.5f}  predicted-window depth {dep*100:.2f}+-{e*100:.2f}%  ({dep/e:.1f} sigma); phase-0.5 control {ctl*100:.2f}%')
print('== period aliases (depth folded at alternatives)')
for lab,P in [('P',P0),('P/2',P0/2),('2P odd',2*P0),('P/3',P0/3)]:
    x=(((t-T0)/P+0.5)%1-0.5)*P; a=np.abs(x)<0.35*D; b=(np.abs(x)>D)&(np.abs(x)<4*D)
    print(lab, 'depth %.3f%%  n_in %d'%((np.mean(f[b])-np.mean(f[a]))*100,a.sum()))
# half-period: depth in windows at phase 0.5 only
x=(((t-T0)/P0)%1-0.5)*P0; a=np.abs(x)<0.35*D; b=(np.abs(x)>D)&(np.abs(x)<4*D)
print('windows at phase 0.5 only (would carry half the transits if true P were P/2): %.3f%% +- %.3f'%((np.mean(f[b])-np.mean(f[a]))*100, sd/np.sqrt(a.sum())*100))

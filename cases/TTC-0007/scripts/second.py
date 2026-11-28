import numpy as np, srch3, warnings; warnings.filterwarnings('ignore')
P0,T0,D=11.718181,1329.5262,1.40/24
t,f,sd=srch3.prep('lcs/38699429.npz')
x=(((t-T0)/P0+0.5)%1-0.5)*P0; m=np.abs(x)>1.5*D
t2,f2=t[m],f[m]
for lab,ff in [('data',f2),('inverted',2-f2)]:
    P,tot,per=srch3.search(t2,ff,sd); z=srch3.sde(tot); pk=srch3.peaks(P,z,5)
    print(lab,[(round(P[j],4),round(z[j],1),round(tot[j],1)) for j in pk])
# TTV: per-season transit time
from astropy.timeseries import BoxLeastSquares
for i in srch3.seasons(t):
    tt,fs=t[i],f[i]; bls=BoxLeastSquares(tt,fs)
    n=np.round((np.median(tt)-T0)/P0); tc=T0+n*P0
    grid=np.linspace(-0.02,0.02,161); best=[]
    for dt in grid:
        xx=(((tt-tc-dt)/P0+0.5)%1-0.5)*P0; a=np.abs(xx)<0.35*D
        best.append(np.mean(fs[a]) if a.sum() else 1)
    j=int(np.argmin(best)); print('season',int(tt.min()),'-',int(tt.max()),'timing offset %.1f min'%(grid[j]*1440))

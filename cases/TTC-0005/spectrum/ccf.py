import numpy as np, json
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c=299792.458
def load(p,F):
    h=fits.open(f"{p}_{F}.fits")[0]; d=h.data.astype(float); hd=h.header
    w=hd['CRVAL1']+hd['CDELT1']*np.arange(len(d)); return w,d,hd
def ccf(F,vmax=300,dv=2.0,tp='tpl'):
    w,d,_=load('galah',F); wt,t,_=load(tp,F)
    lo=max(w[0],wt[0])+6; hi=min(w[-1],wt[-1])-6
    lw=np.arange(np.log(lo),np.log(hi),dv/c)
    ok=np.isfinite(d); okt=np.isfinite(t)
    a=1-np.interp(lw,np.log(w[ok]),d[ok]); b=1-np.interp(lw,np.log(wt[okt]),t[okt])
    if F=='R':  # mask H-alpha core region
        m=np.abs(np.exp(lw)-6562.8)<12; a[m]=0; b[m]=0
    if F=='B':
        m=np.abs(np.exp(lw)-4861.3)<12; a[m]=0; b[m]=0
    if F=='I':
        m=(np.exp(lw)>7590)&(np.exp(lw)<7700); a[m]=0;b[m]=0
    a-=a.mean(); b-=b.mean()
    n=int(vmax/dv); vs=np.arange(-n,n+1)*dv
    cc=np.array([np.sum(a[max(0,k):len(a)+min(0,k)]*b[max(0,-k):len(b)+min(0,-k)]) for k in range(-n,n+1)])
    return vs,cc/np.sqrt(np.sum(a*a)*np.sum(b*b))
if __name__=="__main__":
    fig,ax=plt.subplots(1,2,figsize=(11,4)); out={}
    for F in "BVRI":
        vs,cc=ccf(F); ax[0].plot(vs,cc,label=F); out[F]=dict(v=vs.tolist(),cc=cc.tolist())
        print(F,"peak v",vs[np.argmax(cc)],"height",cc.max().round(3))
    ax[0].legend(); ax[0].set_xlabel('velocity relative to template (km/s)'); ax[0].set_title('TIC 167304040 x template')
    json.dump(out,open('ccf.json','w'))
    fig.savefig('ccf.png',dpi=110)

import numpy as np, glob, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
S={'F':(53820968,4.992027,2202.2618,0.0,11.6448),'A':(64143368,6.620050,2203.9768,0.5248,11.3238)}
for k,(tic,P,t0,sp,Tm) in S.items():
    for fn in sorted(glob.glob(f'cut/{tic}_oos_s*.fits')):
        h=fits.open(fn); d=h[1].data
        t=d['TIME']; fl=d['FLUX']; q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
        if len(t)<100: continue
        out=[]
        for ph0 in (0.0, sp if sp else 0.5):
            ph=((t-t0)/P-ph0+0.5)%1-0.5; hw=0.012/P*1.0
            ine=np.abs(ph)<hw; oot=(np.abs(ph)>0.2/P)&(np.abs(ph)<0.45/P)
            if ine.sum()<3: out.append(np.nan); continue
            D=np.median(fl[oot],0)-np.median(fl[ine],0)
            # sum within 3 px of peak to limit noise
            y0,x0=np.unravel_index(np.argmax(D),D.shape); yy,xx=np.mgrid[:D.shape[0],:D.shape[1]]
            dF=D[np.hypot(yy-y0,xx-x0)<3.0].sum()/0.93   # ~93% of PRF within r=3px (approx)
            out.append(dF/10**(-0.4*(Tm-20.44)))
        print(k,fn[-8:-5],'primary depth %.3f  secondary depth %.3f'%tuple(out))

import sys, numpy as np, json
from astropy.io import fits
from astropy.timeseries import LombScargle
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fn, out = sys.argv[1], sys.argv[2]
h = fits.open(fn); d = h[1].data; hd=h[1].header
t = d['TIME']; f = d['FLUX']; q = d['QUALITY']
ok = np.isfinite(t) & (q==0)
t=t[ok]; f=f[ok]
ny,nx = f.shape[1:]; cy,cx = ny//2, nx//2
print('cube',f.shape,'cadence min',np.median(np.diff(t))*1440, 'span',t.max()-t.min())
yy,xx=np.mgrid[:ny,:nx]; r=np.hypot(yy-cy,xx-cx)
med = np.nanmedian(f,axis=0)
print('median image center 7x7 (e/s):'); print(np.round(med[cy-3:cy+4,cx-3:cx+4]).astype(int))
res={}
for rad in (1.5,2.0,2.5):
    ap = r<=rad
    # background: pixels with r>6 below median-ish
    bgmask = (r>6)
    bg = np.nanmedian(np.where(bgmask[None],f,np.nan).reshape(len(t),-1),axis=1)
    lc = np.nansum(f[:,ap],axis=1) - ap.sum()*bg
    # per-time detrend: remove slow trend with median filter 2 d? keep raw & normalized
    lc = lc/np.nanmedian(lc)
    res[rad]=lc
    ls = LombScargle(t,lc)
    fr = np.linspace(1/20,12,40000); p=ls.power(fr)
    top = np.argsort(p)[::-1]
    # unique peaks
    peaks=[];
    for i in top:
        if all(abs(fr[i]-fr[j])>0.03 for j in peaks): peaks.append(i)
        if len(peaks)==5: break
    print('rad',rad,'npix',ap.sum(),'rms %.4f'%np.nanstd(lc),'mean flux e/s %.1f'%np.nanmedian(np.nansum(f[:,ap],axis=1)-ap.sum()*bg),
          [(round(1/fr[i],3),round(float(p[i]),3),'FAP %.2g'%ls.false_alarm_probability(p[i])) for i in peaks])
lc=res[2.0]
np.savetxt(out+'_lc_r2.csv',np.c_[t,lc],delimiter=',',header='btjd,norm_flux')
fig,ax=plt.subplots(2,1,figsize=(11,6))
ax[0].plot(t,lc,'.',ms=2); ax[0].set_xlabel('BTJD'); ax[0].set_ylabel('flux')
fr=np.linspace(1/20,12,40000); ax[1].plot(1/fr,LombScargle(t,lc).power(fr)); ax[1].set_xscale('log'); ax[1].set_xlabel('period d')
plt.tight_layout(); plt.savefig(out+'_tess_s48.png',dpi=90)

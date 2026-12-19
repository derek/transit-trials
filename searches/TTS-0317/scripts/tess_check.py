import numpy as np
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h=fits.open('/tmp/cut/tess-s0048-1-4_156.444960_27.054530_15x15_astrocut.fits'); d=h[1].data
t=d['TIME'];f=d['FLUX'];q=d['QUALITY']; ok=np.isfinite(t)&(q==0); t=t[ok];f=f[ok]
yy,xx=np.mgrid[:15,:15]
def ap(cy,cx,rad=2.0): return np.hypot(yy-cy,xx-cx)<=rad
bgm=np.hypot(yy-7,xx-7)>6
bg=np.nanmedian(np.where(bgm[None],f,np.nan).reshape(len(t),-1),axis=1)
fig,ax=plt.subplots(3,1,figsize=(11,8),sharex=True)
def lc(a): return np.nansum(f[:,a],axis=1)-a.sum()*bg
target=lc(ap(7,7)); ax[0].plot(t,target,'.',ms=2); ax[0].set_ylabel('target e/s (bg-subtracted)')
ax[1].plot(t,bg,'.',ms=2,color='k'); ax[1].set_ylabel('background level e/s/pix')
for (cy,cx,c) in [(3,4,'r'),(2,1,'g'),(11,11,'b'),(12,3,'m')]:
    ax[2].plot(t,lc(ap(cy,cx)),'.',ms=2,color=c,label=f'aperture at ({cy},{cx})')
ax[2].legend(fontsize=7); ax[2].set_xlabel('BTJD')
plt.tight_layout(); plt.savefig('/mnt/project-files/dr4-explore/728670102601913728/tess_systematics_check.png',dpi=85)
# dip depth in target vs others between t~2627.5-2628.5 and reference 2626.5-2627
def stat(a,name):
    L=lc(a); r=np.nanmedian(L[(t>2626.4)&(t<2627)]); dp=np.nanmedian(L[(t>2628.1)&(t<2628.7)])
    print(name,'ref %.1f dip %.1f diff %.1f'%(r,dp,dp-r))
stat(ap(7,7),'target'); stat(ap(3,4),'nbr(3,4)'); stat(ap(2,1),'nbr(2,1)'); stat(ap(11,11),'empty(11,11)'); stat(ap(12,3),'empty(12,3)')
print('bg ref %.2f dip %.2f'%(np.nanmedian(bg[(t>2626.4)&(t<2627)]),np.nanmedian(bg[(t>2628.1)&(t<2628.7)])))

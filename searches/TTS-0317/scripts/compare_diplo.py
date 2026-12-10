import numpy as np
from astropy.io import fits
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='/mnt/project-files/dr4-explore/728670102601913728/'
v=np.load('/tmp/diplo-run/diplo_lc.npz'); t=v['t'];f=v['f'];q=v['q']
print('DIPLO: n',len(t),'q==0',(q==0).sum(),'t range',t.min(),t.max(),'median f',np.nanmedian(f))
ok=(q==0)&np.isfinite(f); td,fd=t[ok],f[ok]/np.nanmedian(f[ok])
def rms(tt,ff,a,b):
    m=(tt>a)&(tt<b); return np.nanstd(ff[m]-np.polyval(np.polyfit(tt[m],ff[m],1),tt[m])), m.sum()
print('DIPLO orbit1 rms %.4f n %d'%rms(td,fd,2609,2621.6))
def lvl(tt,ff,a,b): 
    m=(tt>a)&(tt<b); return np.nanmedian(ff[m]) if m.sum() else np.nan, m.sum()
for nm,(a,b) in {'ref 2626.4-2627':(2626.4,2627),'dip1 2628.1-2628.7':(2628.1,2628.7),'mid 2631-2634':(2631,2634),'end 2635.6-2636.2':(2635.6,2636.2)}.items():
    print('DIPLO',nm,'level %.3f n %d'%lvl(td,fd,a,b))
# hand, recentred on the true brightest pixel (8,8)
h=fits.open('/tmp/cut/tess-s0048-1-4_156.444960_27.054530_15x15_astrocut.fits'); d=h[1].data
T=d['TIME'];F=d['FLUX'];Q=d['QUALITY']; k=np.isfinite(T)&(Q==0); T=T[k];F=F[k]
yy,xx=np.mgrid[:15,:15]
out={}
for (cy,cx,lab) in [(7,7,'hand, off-centre (first try)'),(8,8,'hand, centred on the star')]:
    ap=np.hypot(yy-cy,xx-cx)<=2.0; bgm=np.hypot(yy-8,xx-8)>5.5
    bg=np.nanmedian(np.where(bgm[None],F,np.nan).reshape(len(T),-1),axis=1)
    lc=np.nansum(F[:,ap],axis=1)-ap.sum()*bg; lc/=np.nanmedian(lc); out[lab]=lc
    print(lab,'orbit1 rms %.4f'%rms(T,lc,2609,2621.6)[0], {nm:round(float(lvl(T,lc,a,b)[0]),3) for nm,(a,b) in {'ref':(2626.4,2627),'dip1':(2628.1,2628.7),'end':(2635.6,2636.2)}.items()})
fig,ax=plt.subplots(3,1,figsize=(11,9),sharex=True)
ax[0].plot(td,fd,'.',ms=2,color='k'); ax[0].set_title('DIPLO 0.20.1 image-built light curve (TIC 165281735, Sector 48)')
for a,(lab,lc) in zip(ax[1:],out.items()): a.plot(T,lc,'.',ms=2); a.set_title(lab)
for a in ax: a.set_ylim(0.8,1.15); a.set_ylabel('relative brightness')
ax[2].set_xlabel('BTJD (days)'); plt.tight_layout(); plt.savefig(D+'diplo_vs_hand_tess.png',dpi=85)
np.savetxt(D+'diplo_tess_s48_lc.csv',np.c_[td,fd],delimiter=',',header='btjd,norm_flux (DIPLO 0.20.1 pixel_lightcurve_v1)')

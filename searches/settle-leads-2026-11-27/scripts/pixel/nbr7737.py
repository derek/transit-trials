import sys,json,numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from common import phase
from astropy.io import fits; from astropy.wcs import WCS; from astropy.coordinates import SkyCoord; import astropy.units as u
from astropy.timeseries import LombScargle
tg=json.load(open('/root/work/rv/targets.json'))['7737.01']; P,T0,D=tg['P'],tg['T0'],tg['dur_h']/24
tic=238334340; ti=lc.tic_info(tic)
cuts=lc.tesscut(tic,sectors=lc.sectors_observed(tic),size=11,workers=3); print(sorted(cuts))
T=[];F=[];S=[];out={}
for sec,p in sorted(cuts.items()):
    h=fits.open(p); d=h[1].data; w=WCS(h[2].header)
    q=(d['QUALITY']==0)&np.isfinite(d['TIME']); t=d['TIME'][q]; im=d['FLUX'][q]
    x,y=[float(v) for v in w.world_to_pixel(SkyCoord(ti['ra']*u.deg,ti['dec']*u.deg))]; xi,yi=int(round(x)),int(round(y))
    ap=im[:,yi-1:yi+2,xi-1:xi+2].sum((1,2)); bkg=np.nanmedian(im.reshape(len(t),-1),1)*9
    f=ap-bkg; ok=np.isfinite(f)&(f>0)
    if ok.sum()<200: continue
    t,f=t[ok],f[ok]; f=f/np.median(f)
    # clip scattered-light extremes
    k=np.abs(f-1)<5*1.4826*np.median(np.abs(f-1)); t,f=t[k],f[k]
    T.append(t);F.append(f);S.append(np.full(len(t),sec))
    fr=np.linspace(1/13,1/0.5,8000); pw=LombScargle(t,f).power(fr); i=np.argmax(pw)
    xx=phase(t,P,T0); ine=np.abs(xx)<0.35*D; near=(np.abs(xx)>0.7*D)&(np.abs(xx)<3*D)
    dep=float(np.median(f[near])-np.median(f[ine]))*1e6 if ine.sum()>5 else None
    out[int(sec)]=dict(n=int(len(t)),ls_P=float(1/fr[i]),ls_power=float(pw[i]),rms_ppm=float(np.std(f)*1e6),dip_at_toi_times_ppm=dep,n_in=int(ine.sum()))
    print(sec,out[int(sec)])
json.dump(dict(tic=tic,note='TESScut 3x3 aperture, median background; LS 0.5-13 d per sector; depth at TOI-7737.01 times',Tmag=float(ti['Tmag']),sep_arcsec=238,sectors=out),open('/root/work/rv/238334463/asassn_neighbour_v2.json','w'),indent=1)

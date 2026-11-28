import json, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
ev=json.load(open('flares_5.0.json'))
paths={s:f'/root/.cache/lccache/tesscut/0038/tic38699429/s{s:04d}_11x11.fits' for s in [29,31,33,39,65,67,68]}
res=[]
for kind in ['real','inv']:
  for e in ev[kind]:
    h=fits.open(paths[e['sector']]); d=h[1].data; w=WCS(h[2].header)
    tt=d['TIME']; fl=d['FLUX']; q=d['QUALITY']
    x0,y0=w.all_world2pix([[66.18978863+(2020-2016)*0, -62.00845505]],0)[0]  # target pixel (approx; pm 0.16"/yr negligible vs 21" pixels)
    i=np.nanargmin(np.abs(tt-e['t']))
    nb=[j for j in list(range(i-12,i-2))+list(range(i+3,i+13)) if 0<=j<len(tt) and np.isfinite(fl[j]).all()]
    ref=np.nanmedian(fl[nb],axis=0); sd=np.nanstd(fl[nb],axis=0)
    diff=fl[i]-ref
    yy,xx=np.unravel_index(np.nanargmax(diff),diff.shape)
    tot=np.nansum(diff[max(yy-1,0):yy+2,max(xx-1,0):xx+2])
    frac_peakpix=float(diff[yy,xx]/tot) if tot>0 else np.nan
    sig=diff/np.where(sd>0,sd,np.nan)
    # flux-weighted centroid of positive diff in 5x5 around target
    yc,xc=int(round(y0)),int(round(x0))
    sub=np.clip(diff[yc-2:yc+3,xc-2:xc+3],0,None); Y,X=np.mgrid[yc-2:yc+3,xc-2:xc+3]
    cx=float((sub*X).sum()/sub.sum()); cy=float((sub*Y).sum()/sub.sum())
    r=dict(kind=kind,sector=e['sector'],t=round(e['t'],4),dt_match_min=round(abs(tt[i]-e['t'])*1440,1),peak_sig_lc=round(e['peak_sig'],1),
           target_pix=(round(float(x0),2),round(float(y0),2)),maxdiff_pix=(int(xx),int(yy)),offset_pix=round(float(np.hypot(xx-x0,yy-y0)),2),
           centroid_offset_pix=round(float(np.hypot(cx-x0,cy-y0)),2),peakpix_share_of_3x3=round(frac_peakpix,2),maxpix_sig=round(float(np.nanmax(sig)),1),q=int(q[i]))
    res.append(r); print(r)
json.dump(res,open('flarepix.json','w'),indent=1)

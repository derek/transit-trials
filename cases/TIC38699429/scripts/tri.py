import numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
import triceratops.triceratops as tr, srch3
ra,de,P,t0=66.188279,-62.008524,11.718181,1329.5262
secs=[31,64,90]
T=tr.target(ID=38699429,sectors=np.array(secs),search_radius=10)
print(T.stars[['ID','Tmag','Teff','rad','mass','plx','sep (arcsec)']].head(8).to_string())
aps=[]
for i,s_ in enumerate(secs):
    tx,ty=T.pix_coords[i][0]
    aps.append(np.array([[int(np.floor(tx+0.5))+dx,int(np.floor(ty+0.5))+dy] for dx in range(-2,3) for dy in range(-2,3) if np.hypot(int(np.floor(tx+0.5))+dx-tx,int(np.floor(ty+0.5))+dy-ty)<1.5]))
    print('sector',s_,'target pix',tx,ty,'aperture',aps[-1].tolist())
T.calc_depths(tdepth=0.0236,all_ap_pixels=aps)
print(T.stars[['ID','sep (arcsec)','tdepth']].head(10).to_string())
t,f,sd=srch3.prep('lcs/38699429.npz'); x=(((t-t0)/P+0.5)%1-0.5)*P; m=np.abs(x)<0.25
# bin to 10-min in phase for speed
b=np.round(x/0.007); u_,inv=np.unique(b,return_inverse=True); c=np.bincount(inv)
xb=np.bincount(inv,x[m] if False else x)[:len(u_)]
xx=x[m]; ff=f[m]; bb=np.round(xx/0.007); uu,iv=np.unique(bb,return_inverse=True); cc=np.bincount(iv)
xb=np.bincount(iv,xx)/cc; fb=np.bincount(iv,ff)/cc; eb=sd/np.sqrt(cc)
T.calc_probs(time=xb,flux_0=fb,flux_err_0=float(np.median(eb)),P_orb=P,parallel=True)
print('FPP',T.FPP,'NFPP',T.NFPP,flush=True)
print(T.probs.sort_values('prob',ascending=False).head(8)[['ID','scenario','prob']].to_string())

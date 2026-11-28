import sys, json, numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import lccache as lc, apdepth as A, skymap as SM
from astropy.io import fits; from astropy.wcs import WCS
tic=235057120; eph=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
g=lc.gaia_for_tic(tic); cuts=lc.tesscut(tic); win=0.75; half=5; n=11; bin_as=21.0
SD=np.zeros((n,n)); ND=np.zeros((n,n)); SM_=np.zeros((n,n)); WM=np.zeros((n,n)); rows=[]
for s,p in sorted(cuts.items()):
    r=SM.pixmaps(p,eph,g,win)
    if r is None: continue
    D,E,dx,dy=r
    with fits.open(p) as h: d=h[1].data; fl=np.asarray(d['FLUX'],float); q=np.asarray(d['QUALITY'])
    med=np.nanmedian(fl[q==0],axis=0); med=med-np.percentile(med,25)
    ix=np.round(dx/bin_as).astype(int)+half; iy=np.round(dy/bin_as).astype(int)+half; ok=np.isfinite(D)&(ix>=0)&(ix<n)&(iy>=0)&(iy<n)
    np.add.at(SD,(iy[ok],ix[ok]),med[ok]); np.add.at(ND,(iy[ok],ix[ok]),1)
    np.add.at(SM_,(iy[ok],ix[ok]),D[ok]); np.add.at(WM,(iy[ok],ix[ok]),1)   # unweighted, like the direct image
    core=(np.hypot(dx,dy)<=1.6*21)&np.isfinite(D)
    cdir=((dx[core]*med[core]).sum()/med[core].sum(),(dy[core]*med[core]).sum()/med[core].sum())
    cdip=((dx[core]*D[core]).sum()/D[core].sum(),(dy[core]*D[core]).sum()/D[core].sum())
    rows.append((s,cdir[0],cdir[1],cdip[0],cdip[1],D[core].sum()))
np.set_printoptions(linewidth=200,precision=3,suppress=True)
Dm=SD/ND; Mm=SM_/WM
print('direct image, row 0, cols -3..+3 (fraction of centre):',(Dm[5,2:9]/Dm[5,5]).round(3))
print('missing light, row 0, cols -3..+3 (fraction of centre):',(Mm[5,2:9]/Mm[5,5]).round(3))
print('direct image, col 0, rows -3..+3:',(Dm[2:9,5]/Dm[5,5]).round(3))
print('missing light, col 0, rows -3..+3:',(Mm[2:9,5]/Mm[5,5]).round(3))
R=np.array(rows); 
print('per-sector core centroids (arcsec): direct dx,dy | dip dx,dy | dip sum')
for r in R: print(int(r[0]),'%.1f %.1f | %.1f %.1f | %.2f'%tuple(r[1:]))
w=np.clip(R[:,5],0.3,None)
off=R[:,3:5]-R[:,1:3]; good=R[:,5]>1.0
print('mean (dip - direct) centroid offset, sectors with dip sum>1: dx %.1f +- %.1f, dy %.1f +- %.1f arcsec (n=%d)'%(off[good,0].mean(),off[good,0].std()/np.sqrt(good.sum()),off[good,1].mean(),off[good,1].std()/np.sqrt(good.sum()),good.sum()))
print('median: dx %.1f dy %.1f'%(np.median(off[good,0]),np.median(off[good,1])))

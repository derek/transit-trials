import numpy as np, json, sys
sys.path.insert(0,'scripts'); from common import *
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
g=gaia(); info=json.load(open('psfinfo.json'))
secs=[int(k) for k in info]
shift=float(sys.argv[1]) if len(sys.argv)>1 else 0.0   # ephemeris shift in days for null tests
rows=[]; stack=np.zeros((9,9)); wsum=0
for s in secs:
    t,fl,q,w,hd=load(s); ok=q==0; t,fl=t[ok],fl[ok]
    I=info[str(s)]; sg=min(max(I['sig'],0.6),1.0) if s not in (3,) else 0.75
    dx,dy=(I['dx'],I['dy']) if s!=3 else (0,0)
    ra,de=pos_at(g,I['yr']); px,py=w.world_to_pixel(SkyCoord(ra*u.deg,de*u.deg)); px=px+dx; py=py+dy
    x=phase(t,P0,T0+shift); ine=np.abs(x)<0.4*D; tr=np.abs(x)<0.8*D
    if ine.sum()<2: continue
    ny,nx=fl.shape[1:]; F=fl.reshape(len(t),-1); R=np.empty_like(F)
    segs=np.split(np.arange(len(t)),np.where(np.diff(t)>0.3)[0]+1)
    for seg in segs:
        if (~tr[seg]).sum()<10: R[seg]=np.nan; continue
        cad=np.median(np.diff(t[seg])); n=int(0.5/cad)|1
        for j in range(F.shape[1]):
            y=F[seg,j].copy(); m=tr[seg]; y[m]=np.interp(t[seg][m],t[seg][~m],y[~m])
            R[seg,j]=F[seg,j]-median_filter(y,size=n,mode='nearest')
    good=np.isfinite(R[:,0])
    dimg=-np.nanmean(R[ine&good],0)
    # pixel noise: scatter of out-of-transit residuals scaled
    oo=good&~tr; err=1.4826*np.median(np.abs(R[oo]-np.median(R[oo],0)),0)/np.sqrt((ine&good).sum())
    # red-noise inflation: compare with std of block means
    nb=(ine&good).sum(); 
    yy,xx=np.mgrid[:ny,:nx]; Dm=dimg.reshape(ny,nx); E=err.reshape(ny,nx)
    box=(np.abs(xx-px[0])<3.5)&(np.abs(yy-py[0])<3.5)
    def m1(p): return ((p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/(2*sg*sg))+p[3]-Dm)/E)[box]
    r1=least_squares(m1,[Dm[int(round(py[0])),int(round(px[0]))],px[0],py[0],0])
    try:
        J=r1.jac; cov=np.linalg.inv(J.T@J)
    except Exception: continue
    sky=w.pixel_to_world(r1.x[1]-dx,r1.x[2]-dy); tg=SkyCoord(ra[0]*u.deg,de[0]*u.deg)
    dra=(sky.ra.deg-ra[0])*np.cos(np.radians(de[0]))*3600; dde=(sky.dec.deg-de[0])*3600
    # linear two-source fit: target + neighbour 1 (14.4") + neighbour 2 (38") + const
    cols=[np.exp(-((xx-px[i])**2+(yy-py[i])**2)/(2*sg*sg))[box] for i in (0,1,2)]+[np.ones(box.sum())]
    M=np.array(cols).T/E[box][:,None]; amp=np.linalg.lstsq(M,(Dm/E)[box],rcond=None)[0]; c2=np.linalg.inv(M.T@M)
    flux=2*np.pi*sg*sg
    rows.append(dict(s=s,n_in=int(nb),amp=r1.x[0]*flux,amp_err=np.sqrt(cov[0,0])*flux,dx_pix=r1.x[1]-px[0],dy_pix=r1.x[2]-py[0],ex=np.sqrt(cov[1,1]),ey=np.sqrt(cov[2,2]),dra=dra,dde=dde,
        a_t=amp[0]*flux,e_t=np.sqrt(c2[0,0])*flux,a_n1=amp[1]*flux,e_n1=np.sqrt(c2[1,1])*flux,a_n2=amp[2]*flux,e_n2=np.sqrt(c2[2,2])*flux,
        n1dx=px[1]-px[0],n1dy=py[1]-py[0]))
    # stack 9x9 around target (nearest pixel) for figure
    ix,iy=int(round(px[0])),int(round(py[0]))
    if 4<=ix<nx-4 and 4<=iy<ny-4: stack+=Dm[iy-4:iy+5,ix-4:ix+5]; wsum+=1
import pandas as pd
df=pd.DataFrame(rows); tag='' if shift==0 else f'_shift{shift:g}'
df.to_csv(f'diffimg{tag}.csv',index=False); np.save(f'diffstack{tag}.npy',stack/max(wsum,1))
pd.set_option('display.width',250)
if shift==0: print(df.round(2).to_string(index=False))
def wm(v,e): w=1/e**2; return np.sum(v*w)/w.sum(),1/np.sqrt(w.sum())
print('shift',shift,'sectors',len(df))
for a,e in [('a_t','e_t'),('a_n1','e_n1'),('a_n2','e_n2')]:
    m,er=wm(df[a].values,df[e].values); print(a,'%.2f +- %.2f e/s (%.1f sigma, formal); scatter-based SEM %.2f'%(m,er,m/er,df[a].std()/np.sqrt(len(df))))
pe=np.hypot(df.ex,df.ey)*21; ok=(pe<25)&(df.amp/df.amp_err>2)
print('centroid sectors used',ok.sum())
for k in ['dra','dde']:
    v=df[k][ok]; print(k,'median %.2f  mean %.2f +- %.2f arcsec (SEM), robust SEM %.2f'%(np.median(v),v.mean(),v.std()/np.sqrt(len(v)),1.4826*np.median(np.abs(v-np.median(v)))/np.sqrt(len(v))*1.25))

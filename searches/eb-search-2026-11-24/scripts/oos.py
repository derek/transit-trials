import numpy as np, requests, zipfile, io, os
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import curve_fit
from scipy.ndimage import median_filter
T=dict(E=(65538814,108.318048,-29.532090,1.88083,2202.2454,1,0.15),
         F=(53820968,103.678071,-28.948485,4.99200,2202.2617,1,0.2),
         G=(96795845,105.054416,-31.383520,2.86655,2202.4930,1,0.15),
         A=(64143368,106.425322,-27.285894,6.62011,2203.9765,0,0.2))
g=lambda x,a,mu,s,c,b: c+b*(x-mu)-a*np.exp(-0.5*((x-mu)/s)**2)
def lc(key,sec):
      tic,ra,dec,P,t0,ap,win=T[key]; fn=f'cut/{tic}_oos_s{sec}.fits'
      if not os.path.exists(fn):
          z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&y=11&x=11&sector={sec}",timeout=600)
          zf=zipfile.ZipFile(io.BytesIO(z.content)); open(fn,'wb').write(zf.read(zf.namelist()[0]))
      h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
      t=d['TIME']; fl=d['FLUX']; q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
      px,py=w.world_to_pixel(SkyCoord(ra*u.deg,dec*u.deg)); ix,iy=int(round(float(px))),int(round(float(py)))
      bkg=np.median(fl.reshape(len(fl),-1),axis=1)
      a=fl[:,iy-ap:iy+ap+1,ix-ap:ix+ap+1]; f=a.sum(axis=(1,2))-bkg*a.shape[1]*a.shape[2]; f=f/np.median(f)
      return t,f
import sys
for key in T:
      tic,ra,dec,P,t0,ap,win=T[key]
      allT=[];allE=[]
      for sec in (7,33,34,61,87,88,108,109,110):
          try: t,f=lc(key,sec)
          except Exception as e: continue
          dt=np.median(np.diff(t)); n=int(1.0/dt)|1
          for k in range(int((t.min()-t0)/P)-1,int((t.max()-t0)/P)+2):
              tc=t0+k*P; w=np.abs(t-tc)<win
              if w.sum()<win*2/dt*0.6: continue
              try:
                  p,cv=curve_fit(g,t[w],f[w],p0=[0.02,tc,0.04,1,0])
                  if p[0]>0.004 and np.sqrt(cv[1,1])<0.005 and abs(p[1]-tc)<0.1 and 0.01<p[2]<0.15: allT.append(p[1]);allE.append(k)
              except: pass
      allT=np.array(allT);allE=np.array(allE); np.save(f'cut/ecl_{key}.npy',np.vstack([allE,allT]))
      pred=t0+allE*P; oc=(allT-pred)*1440
      # in-sample = sectors 33/34 (2200-2255)
      ins=(allT>2195)&(allT<2260)
      for lab,m in [('S7 (2019, backward)',allT<1520),('S61 (2023)',(allT>2950)&(allT<3000)),('S87-88 (2025)',(allT>3600)&(allT<3700)),('S108-110 (2026)',allT>4100)]:
          if m.sum(): print(f"{key} TIC{tic} {lab}: N={m.sum()} median O-C vs S33/34 ephemeris = {np.median(oc[m]):+.1f} min (spread {np.std(oc[m]):.1f}); cycles away ~{int(np.median(allE[m]))}")
      A=np.polyfit(allE,allT,1,cov=True); print(f"  {key} full-baseline P={A[0][0]:.6f}±{np.sqrt(A[1][0,0]):.6f}, T0={A[0][1]:.4f}, N_ecl={len(allT)}, rms O-C={np.std(allT-np.polyval(A[0],allE))*1440:.1f} min")

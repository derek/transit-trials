# SPOC-style S/N (MES) estimate from the CDPP in each TESS-SPOC FFI light curve header.
# MES_sector ~ depth / CDPP_T14 * sqrt(N_transits), CDPP_T14 = CDPP2_0 * sqrt(2 h / T14) (white-noise scaling).
import numpy as np, glob, json
from astropy.io import fits
P,T0,T14=11.718181,1329.5262,1.40
rows=[]
for f in sorted(glob.glob('/tmp/claude-0/spoc/*.fits')):
    h0=fits.getheader(f,0); h=fits.getheader(f,1); d=fits.getdata(f,1)
    t=d['TIME']; q=d['QUALITY']; fl=d['PDCSAP_FLUX']; ok=np.isfinite(t)&np.isfinite(fl)&(q==0); t,fl=t[ok],fl[ok]
    fl=fl/np.nanmedian(fl); ph=(((t-T0)/P+0.5)%1-0.5)*P*24
    ep=np.unique(np.round((t[np.abs(ph)<T14/2*0.7]-T0)/P)); ntr=len(ep)
    ine=np.abs(ph)<0.35*T14; oot=(np.abs(ph)>T14)&(np.abs(ph)<6*T14)
    dep=np.median(fl[oot])-np.mean(fl[ine]) if ine.sum()>2 else np.nan
    if h.get('CDPP2_0') is None: print('no CDPP',f[-25:]); continue
    cd2=h['CDPP2_0']*1e-6; cdT=cd2*np.sqrt(2/T14)
    rows.append(dict(sector=h0['SECTOR'],ntr=ntr,cdpp2h_ppm=h['CDPP2_0'],depth_pdc=dep,crowdsap=h['CROWDSAP'],
        mes_expected=0.0244*np.sqrt(ntr)/cdT, mes_measured=(dep*np.sqrt(ntr)/cdT if ntr else 0)))
for r in rows: print('S%02d ntr=%d CDPP2h=%5.0f ppm depthPDC=%.4f CROWD=%.2f MESexp=%.1f MESmeas=%.1f'%tuple(r[k] for k in ['sector','ntr','cdpp2h_ppm','depth_pdc','crowdsap','mes_expected','mes_measured']))
m=np.array([r['mes_expected'] for r in rows]); mm=np.array([r['mes_measured'] for r in rows])
print('sectors',len(rows),' with MES_exp>7.1:',(m>7.1).sum(),' median MES_exp %.1f max %.1f'%(np.median(m),m.max()))
print('sectors with MES_meas>7.1:',(mm>7.1).sum(),' median %.1f'%np.nanmedian(mm))
print('all-sector combined MES (quadrature) exp %.1f'%np.sqrt((m**2).sum()))
json.dump(rows,open('../data/cdpp_mes.json','w'),indent=1,default=float)

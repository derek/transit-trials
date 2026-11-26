# Cross-match: other TOIs, CTOIs and SPOC TCEs within 10 arcmin at period ratios n/m <= 10 (0.3% match),
# and VSX variables within 5 arcmin. A known eclipsing binary nearby at a matching period would be a
# contamination suspect. Quotes each list's fetched_utc.
import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc, numpy as np, pandas as pd, json
from astropy.coordinates import SkyCoord; import astropy.units as u
RA,DE,P=105.0760384,-59.3222490,2.6812207710
c0=SkyCoord(RA*u.deg,DE*u.deg)
def ratio_match(p):
    for n in range(1,11):
        for m in range(1,11):
            if abs(p/(P*n/m)-1)<0.003: return f'{n}/{m}'
    return None
out={}
toi=lc.toi_table(); out['toi_fetched_utc']=toi.attrs.get('fetched_utc')
ra_=pd.to_numeric(toi['RA'],errors='coerce'); c=SkyCoord(toi['RA'].astype(str).values,toi['Dec'].astype(str).values,unit=(u.hourangle,u.deg)) if ra_.isna().all() else SkyCoord(ra_.values*u.deg,pd.to_numeric(toi['Dec'],errors='coerce').values*u.deg)
toi=toi.assign(sep=c0.separation(c).arcsec); near=toi[toi.sep<600]
out['tois_within_10arcmin']=[dict(TOI=float(r.TOI),TIC=int(r['TIC ID']),sep=float(r.sep),P=float(r['Period (days)']),disp=str(r['TFOPWG Disposition']),ratio=ratio_match(float(r['Period (days)']))) for _,r in near.iterrows()]
ct=lc.ctoi_table(); out['ctoi_fetched_utc']=ct.attrs.get('fetched_utc')
rc=[k for k in ct.columns if k.lower().startswith('ra')][0]; dc=[k for k in ct.columns if k.lower().startswith('dec')][0]; pc=[k for k in ct.columns if 'period' in k.lower() and 'err' not in k.lower()][0]
cc=SkyCoord(pd.to_numeric(ct[rc],errors='coerce').values*u.deg,pd.to_numeric(ct[dc],errors='coerce').values*u.deg)
ct=ct.assign(sep=c0.separation(cc).arcsec); n2=ct[ct.sep<600]
out['ctois_within_10arcmin']=[dict(row={k:str(v) for k,v in r.items() if k in (rc,dc,pc,'TIC ID','CTOI')},sep=float(r.sep),ratio=ratio_match(float(r[pc])) if pd.notna(pd.to_numeric(r[pc],errors='coerce')) else None) for _,r in n2.iterrows()]
tce=lc.tce_tables(); out['tce_fetched_utc']=tce.attrs.get('fetched_utc') or 'not recorded in table attrs (monthly cache)'
# TCE table has no coordinates: use TIC ids of all Gaia/TIC stars within 10' via TIC cone? use tic ids from TOI-side neighbours + cone
try:
    from astroquery.mast import Catalogs
    tics=Catalogs.query_region(f'{RA} {DE}',radius=600/3600,catalog='TIC')['ID'].astype(int)
    m=tce[tce.ticid.isin(tics)]
    out['tces_within_10arcmin']=[dict(tic=int(r.ticid),P=float(r.tce_period),ratio=ratio_match(float(r.tce_period)),depth=float(r.tce_depth),sectors=str(r.sectors)) for _,r in m.iterrows()]
    out['n_tic_in_cone']=int(len(tics))
except Exception as ex: out['tces_within_10arcmin']='UNMEASURED: '+repr(ex)[:200]
try:
    v=lc.vsx_cone(ra=RA,dec=DE,radius_arcsec=300) if 'radius_arcsec' in lc.vsx_cone.__code__.co_varnames else lc.vsx_cone(RA,DE)
    v=pd.DataFrame(v); out['vsx_within_5arcmin']=v.astype(str).to_dict('records'); out['vsx_n']=len(v)
except Exception as ex: out['vsx_within_5arcmin']='UNMEASURED: '+repr(ex)[:200]
print(json.dumps(out,indent=1,default=str)); json.dump(out,open('xmatch.json','w'),indent=1,default=str)

import sys, pandas as pd, numpy as np, time
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/dayone')
import bulk_dr4 as b
from concurrent.futures import ThreadPoolExecutor
t=pd.read_csv('tic_info.csv'); s=pd.read_csv('sample.csv')
t=t.rename(columns={'ID':'tic'}); t['pmRA']=t.pmRA.fillna(0); t['pmDEC']=t.pmDEC.fillna(0)
def one(r):
    dt=17.5; dec=float(r.dec)+r.pmDEC*dt/3.6e6; ra=float(r.ra)+float(r.pmRA)*dt/3.6e6/np.cos(np.radians(r.dec))
    for rad in (2.0/3600,6.0/3600):
        try:
            q=b.answer(f"SELECT a.source_id, p.phot_g_mean_mag FROM gaiadr4.all_source_astrometry AS a LEFT JOIN gaiadr4.all_source_photometry AS p ON p.source_id = a.source_id WHERE 1=CONTAINS(POINT('ICRS', a.ra, a.dec), CIRCLE('ICRS', {float(ra)!r}, {float(dec)!r}, {float(rad)!r}))")
        except Exception as e:
            return dict(tic=int(r.tic),err=repr(e)[:100])
        if len(q): break
    if not len(q): return dict(tic=int(r.tic),err='none')
    q['dm']=(q.phot_g_mean_mag-r.GAIAmag).abs(); q=q.sort_values('dm')
    return dict(tic=int(r.tic),gid=int(q.iloc[0].source_id),G=q.iloc[0].phot_g_mean_mag,dm=q.iloc[0].dm,n=len(q))
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else len(t)
    t0=time.time()
    with ThreadPoolExecutor(16) as ex: res=list(ex.map(one,[r for r in t.head(n).itertuples()]))
    d=pd.DataFrame(res); d.to_csv('dr4_ids.csv',index=False); print(time.time()-t0, d.err.value_counts().to_dict() if 'err' in d else '', len(d)); print(d.head())

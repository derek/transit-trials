"""Tilt of Gaia DR4 binary orbits at TOI hosts vs the edge-on a transit needs.
LEAD RULE (written before any result was looked at): a host is a tilt-mismatch LEAD when it has a TESS planet candidate
(disposition PC/CP/KP), an astrometric DR4 orbit (solution type Orbital, OrbitalAlternative, OrbitalPoorlyConstrained,
AstroSpectroSB1/SB2) with inclination_error <= 10 deg, and |inclination-90| > 3*inclination_error AND >= 30 deg.
Chance rate: the same rule on 40,000 unrelated DR4 orbits (data/dr4_field_control.csv), and the 50% expected if orbit planes were random."""
import json, math, numpy as np, pandas as pd
ASTRO = ['Orbital','OrbitalAlternative','OrbitalPoorlyConstrained','AstroSpectroSB1','AstroSpectroSB2']
toi = pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-08.csv').rename(columns={'TIC ID':'tic','TESS Disposition':'disp','Planet Radius (R_Earth)':'rp','Period (days)':'P'})
h = pd.read_csv('data/toi_hosts.csv').fillna({'pmra':0,'pmdec':0})
h['ra_g']=h.ra_d+h.pmra*17.5/3.6e6/h.dec_d.apply(lambda d:max(math.cos(math.radians(d)),1e-3)); h['dec_g']=h.dec_d+h.pmdec*17.5/3.6e6
o = pd.read_csv('data/dr4_orbits_near_toi_hosts.csv')
# nearest host for each orbit row (3 arcsec)
from scipy.spatial import cKDTree
def xyz(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
t=cKDTree(xyz(h.ra_g.values,h.dec_g.values)); d,i=t.query(xyz(o.ra.values,o.dec.values))
o['sep']=np.degrees(2*np.arcsin(np.minimum(d/2,1)))*3600; o['tic']=h.tic.values[i]
o=o[o.sep<=3.0].copy()
n={'toi_rows':len(toi),'toi_hosts':int(h.tic.nunique()),'hosts_with_any_dr4_orbit':int(o.tic.nunique())}
n['hosts_with_any_dr4_orbit_by_type']=o.groupby('solution_type').tic.nunique().to_dict()
a=o[o.solution_type.isin(ASTRO)&o.inclination.notna()].copy()
n['hosts_with_astrometric_tilt']=int(a.tic.nunique())
a['tilt']=(a.inclination-90).abs()
a['ok']=a.inclination_error<=10
n['hosts_with_tilt_error_le_10deg']=int(a[a.ok].tic.nunique())
cand=a.merge(toi[['tic','TOI','disp','rp','P']],on='tic')
cp=cand[cand.disp.isin(['PC','CP','KP'])&cand.ok].copy()
n['pairs_planet_candidate_and_good_tilt (hosts)']=int(cp.tic.nunique())
cp['mismatch']=(cp.tilt>3*cp.inclination_error)&(cp.tilt>=30)
best=cp.sort_values('inclination_error').drop_duplicates('tic')   # one orbit per host: the tightest tilt
n['hosts_mismatch']=int(best.mismatch.sum()); n['hosts_judged']=len(best)
# control
c=pd.read_csv('data/dr4_field_control.csv'); c=c[c.solution_type.isin(ASTRO)&(c.inclination_error<=10)].copy()
c['tilt']=(c.inclination-90).abs(); c['mismatch']=(c.tilt>3*c.inclination_error)&(c.tilt>=30)
n['control_orbits']=len(c); n['control_mismatch_rate']=float(c.mismatch.mean())
from math import sqrt
def wil(k,N,z=1.96):
    if N==0: return (float('nan'),)*2
    p=k/N; d=1+z*z/N; m=(p+z*z/2/N)/d; w=z*sqrt(p*(1-p)/N+z*z/4/N/N)/d; return (m-w,m+w)
n['mismatch_rate']=n['hosts_mismatch']/max(n['hosts_judged'],1); n['mismatch_95']=wil(n['hosts_mismatch'],n['hosts_judged'])
n['control_95']=wil(int(c.mismatch.sum()),len(c))
# same, restricting control to the tilt-error distribution at hosts (matched error): bin by error
best['ebin']=pd.cut(best.inclination_error,[0,1,2,5,10]); c['ebin']=pd.cut(c.inclination_error,[0,1,2,5,10])
n['by_error_bin']={str(k):[int(best[best.ebin==k].mismatch.sum()),int((best.ebin==k).sum()),round(float(c[c.ebin==k].mismatch.mean()),3)] for k in best.ebin.cat.categories}
best['TOI']=best.TOI
best.sort_values('tilt',ascending=False)[['tic','TOI','disp','rp','P','solution_type','period','inclination','inclination_error','tilt','mismatch','sep','parallax']].to_csv('data/tilt_pairs.csv',index=False)
best[best.mismatch].sort_values('tilt',ascending=False).to_csv('data/tilt_mismatch_leads.csv',index=False)
json.dump(n,open('data/counts.json','w'),indent=1,default=str); print(json.dumps(n,indent=1,default=str))

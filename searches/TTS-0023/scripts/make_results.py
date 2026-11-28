"""Collect the headline numbers of this pass into data/results.json, straight from the raw outputs."""
import json, os, numpy as np, pandas as pd
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
out={'run':'adversarial-pass-2026-11-26','aperture':{},'ztf':{},'notes':{}}
for f in sorted(os.listdir(D)):
    if not f.startswith('apcal_'): continue
    o=json.load(open(os.path.join(D,f))); tic=o['tic']; s_=o['summary']; r=o['real']['target']; p=s_['planted_conc_raw']
    out['aperture'][str(tic)]=dict(sectors_used=o['sectors'],blank_sectors=o['blank_sectors'],null_phases=len(o['null']),
        missing_light_e_s={k:round(v[0],3) for k,v in r.items() if v},
        null_phase_std_e_s={k:round(v,3) for k,v in s_['null_ap_std'].items()},
        snr_by_null_scatter={k:round(r[k][0]/s_['null_ap_std'][k],1) for k in r if r[k]},
        concentration=dict(real=round(s_['real_conc'],3),planted_on_target=[round(x,3) for x in p['off0'][:2]],planted_1px=[round(x,3) for x in p['off1'][:2]],planted_2px=[round(x,3) for x in p['off2'][:2]]),
        neighbour_circles={n:dict(real=round(s_['real_nbr'][n][0],3),null_std=round(s_['null_nbr_std'][n],3),expected_if_dip_on_target=round(s_['nbr_if_on_target'][n][0],3),expected_if_dip_on_this_star=round(0.73*o['total_dip_e_s'],2)) for n in s_['real_nbr']})
n=json.load(open(os.path.join(D,'skymap_null_phases_235057120.json')))
zones=['core','east','west','north','south']
real=dict(zip(zones,n['0.0'][0])); nul=np.array([n[k][0] for k in n if k!='0.0'])
out['aperture']['235057120']['zones_e_s']=dict(real={k:round(v,3) for k,v in real.items()},null_phase_std=dict(zip(zones,nul.std(0).round(3).tolist())),null_phase_mean=dict(zip(zones,nul.mean(0).round(3).tolist())),
    note='zones: core = within 32"; others = 31-75" in that direction and within 32" across; sectors > 6 robust sigma from the median dropped')
s7=json.load(open(os.path.join(D,'seasons_384482338.json'))); out['aperture']['384482338']['seasons_r1px']=s7
def ztf(tic,P,T0,ph2):
    r={}
    for b in 'gr':
        d=pd.read_csv(os.path.join(D,f'ztf_{tic}_{b}.csv')); oid=d.oid.value_counts().index[0]; g=d[d.oid==oid]
        ph=((g.hjd-T0)/P+0.25)%1-0.25; oot=g[(np.abs(ph)>0.04)&(np.abs(ph-ph2)>0.04)]
        for name,c in (('primary',0.0),('secondary',ph2)):
            m=np.abs(ph-c)<0.008
            r[f'{b}_{name}']=dict(n=int(m.sum()),mean_dmag=None if not m.sum() else round(float(g.mag[m].mean()-oot.mag.mean()),4),
                                  err=None if not m.sum() else round(float(oot.mag.std()/np.sqrt(m.sum())),4),median_dmag=None if not m.sum() else round(float(np.median(g.mag[m])-np.median(oot.mag)),4))
        r[f'{b}_source']=dict(oid=int(oid),ra=float(g.ra.median()),dec=float(g.dec.median()),median_mag=float(g.mag.median()),n=int(len(g)))
    return r
out['ztf']['64143368']=ztf(64143368,6.620050,2459203.9760,0.5248)
out['ztf']['53820968']=ztf(53820968,4.992027,2459202.2610,0.5)
b=json.load(open(os.path.join(D,'basics.json')))
gt=b['402710280']['gaia']['phot_g_mean_mag']; gn=16.153082
fr=10**(-0.4*(gn-gt)); out['notes']['402710280_close_neighbour']=dict(G_target=gt,G_neighbour=gn,flux_ratio=fr,depth_ppm_author=2092,required_eclipse_fraction=2092e-6/fr,
    source='Gaia DR3 5828441289812582656 (data/catalogue_check.log); depth from Vora 2026')
d=pd.read_csv(os.path.join(D,'nsc_38699429.csv'))
from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u
t=Time(d.mjd.values,format='mjd',scale='utc',location=EarthLocation.of_site('ctio')); bjd=(t.tdb+t.light_travel_time(SkyCoord(66.1883*u.deg,-62.0085*u.deg))).jd
x=np.abs((((bjd-2458329.5278)/11.718161+0.5)%1-0.5)*11.718161*24)
out['notes']['38699429_decam']=dict(n_exposures=int(len(d)),nights=int(len(set(np.floor(d.mjd-0.5)))),closest_to_midtransit_h=round(float(x.min()),1),within_3h=int((x<3).sum()))
json.dump(out,open(os.path.join(D,'results.json'),'w'),indent=1,default=float)
print(json.dumps(out['notes'],indent=1)); print(json.dumps(out['ztf'],indent=0)[:900]); print(json.dumps(out['aperture'],indent=0)[:3000])

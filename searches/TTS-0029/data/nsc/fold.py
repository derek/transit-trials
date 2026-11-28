import pandas as pd,numpy as np,json,sys
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u
csv,toi,tra,tdec,nid=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
m=pd.read_csv(csv).dropna(subset=['ra','dec','mjd','mag_auto'])
gc=lc.gaia_cone(ra=tra,dec=tdec,radius_arcsec=40)
nb=gc[gc.source_id.astype('int64').astype(str)==nid].iloc[0]; print('nbr G',nb.phot_g_mean_mag,'sep',nb.sep_arcsec)
tg=json.load(open('/root/work/rv/targets.json'))[toi]; P,T0,D=tg['P'],tg['T0'],tg['dur_h']
c=SkyCoord(m.ra.values*u.deg,m.dec.values*u.deg); out={}
for name,ra,dec in [('target',tra,tdec),('neighbour',nb.ra,nb.dec)]:
    s=c.separation(SkyCoord(ra*u.deg,dec*u.deg)).arcsec; x=m[s<1.0].copy()
    if not len(x): print(name,'none'); continue
    t=Time(x.mjd.values,format='mjd',scale='utc',location=EarthLocation.of_site('ctio'))
    bjd=(t.tdb+t.light_travel_time(SkyCoord(ra*u.deg,dec*u.deg))).jd-2457000
    ph=(((bjd-T0)/P+0.5)%1-0.5)*P*24; x['hours_from_mid']=ph; x['in_dip']=np.abs(ph)<0.4*D
    res=dict(n=len(x),years=[round(Time(x.mjd.min(),format='mjd').decimalyear,1),round(Time(x.mjd.max(),format='mjd').decimalyear,1)],closest_hours=float(np.min(np.abs(ph))),bands={})
    for f,gq in x.groupby('filter'):
        o=gq[~gq.in_dip & (gq['flags']==0)] if (gq['flags']==0).sum()>3 else gq[~gq.in_dip]
        res['bands'][f]=dict(n=len(gq),median=float(o.mag_auto.median()),robust_sd=float(1.4826*np.median(np.abs(o.mag_auto-o.mag_auto.median()))),
            in_dip=[dict(mag=float(a),err=float(b),flags=int(fl),hours=float(h),delta_mag=float(a-o.mag_auto.median())) for a,b,fl,h in gq[gq.in_dip][['mag_auto','magerr_auto','flags','hours_from_mid']].values])
    out[name]=res; print(name,json.dumps(res))
    x.to_csv(csv.replace('.csv',f'_{name}.csv'),index=False)
json.dump(out,open(csv.replace('_meas.csv','_nsc_fold.json'),'w'),indent=1)

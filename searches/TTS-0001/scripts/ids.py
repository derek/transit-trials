import pandas as pd, numpy as np, requests, io
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord; import astropy.units as u
S=[('A',5610556224480072448,106.425322,-27.285894),('B',5609107102512577664,104.116463,-28.288725),('C',5608397333396088320,101.990560,-30.394497),
   ('D',5608293463908126080,103.857625,-30.085022),('E',5606306062283395072,108.318048,-29.532090),('F',5608963852462065664,103.678071,-28.948485),
   ('G',5607178176858978304,105.054416,-31.383520),('H',5603980560826971008,104.308681,-32.715056)]
vsx=pd.read_csv('vsx.csv'); vc=SkyCoord(vsx.ra.values*u.deg,vsx.dec.values*u.deg)
toi=pd.read_csv('toi.csv'); tt=set(int(x) for x in open('/tmp/claude-0/dl/ttt/tic2.txt'))
ebs=set(int(x) for x in open('tessebs_tic.txt'))|set(int(x) for x in open('/tmp/claude-0/dl/ttt/tic3.txt'))|set(int(x) for x in open('/tmp/claude-0/dl/ttt/tic4.txt'))|set(int(x) for x in open('jus_tic.txt'))
GT="https://gea.esac.esa.int/tap-server/tap/sync"
def gq(q): return pd.read_csv(io.StringIO(requests.post(GT,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=120).text))
rows=[]
for k,gid,ra,dec in S:
    c=SkyCoord(ra*u.deg,dec*u.deg)
    t=Catalogs.query_region(c,radius=5*u.arcsec,catalog='TIC').to_pandas()
    t=t.sort_values('dstArcSec'); r=t.iloc[0]
    sep=vc.separation(c).arcsec; j=np.argmin(sep)
    gv=gq(f"SELECT source_id,best_class_name FROM gaiadr3.vari_classifier_result WHERE source_id={gid}")
    ns=gq(f"SELECT nss_solution_type,period,eccentricity FROM gaiadr3.nss_two_body_orbit WHERE source_id={gid}")
    gs=gq(f"SELECT phot_g_mean_mag,bp_rp,parallax,ruwe,non_single_star,radial_velocity,rv_amplitude_robust,teff_gspphot FROM gaiadr3.gaia_source WHERE source_id={gid}").iloc[0]
    rows.append(dict(key=k,TIC=int(r.ID),Tmag=r.Tmag,gaia=gid,G=gs.phot_g_mean_mag,bp_rp=gs.bp_rp,plx=gs.parallax,ruwe=gs.ruwe,nss_flag=gs.non_single_star,rv_amp=gs.rv_amplitude_robust,
        teff=r.Teff,dist_pc=r.d,vsx_nearest=f"{vsx.name[j]} {sep[j]:.0f}\"",gaia_vari=','.join(gv.best_class_name) or '-',nss=';'.join(f"{a} P={b}" for a,b in zip(ns.nss_solution_type,ns.period)) or '-',
        in_TOI=int(r.ID) in set(toi['TIC ID']),in_EBcats=int(r.ID) in ebs,in_TTT_ML_unvetted=int(r.ID) in tt))
o=pd.DataFrame(rows); pd.set_option('display.width',300); print(o.to_string()); o.to_csv('final_ids.csv',index=False)

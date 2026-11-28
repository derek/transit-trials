import requests, io, pandas as pd, numpy as np, json
STARS={53820968:(103.678071,-28.948485),64143368:(106.425322,-27.285894),300560295:(112.915987,-68.133213),
       167208380:(97.308988,-67.419825),55369219:(77.508485,-61.599716),167304040:(98.007507,-67.843945)}
G='https://gaia.ari.uni-heidelberg.de/tap/sync'
def tap(url,q):
    r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=300); r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))
allnb=[]; tg=[]
for tic,(ra,de) in STARS.items():
    q=f"SELECT DISTANCE(POINT('ICRS',{ra},{de}),POINT('ICRS',ra,dec))*3600 AS sep, source_id,ra,dec,pmra,pmdec,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,non_single_star,phot_variable_flag,radial_velocity,radial_velocity_error,rv_amplitude_robust,teff_gspphot,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,astrometric_excess_noise_sig FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{150/3600}))"
    g=tap(G,q).sort_values('sep'); g['tic']=tic; allnb.append(g); tg.append(g.iloc[0])
nb=pd.concat(allnb); nb.to_csv('out/gaia_neighbours.csv',index=False)
T=pd.DataFrame(tg); T.to_csv('out/gaia_targets.csv',index=False)
pd.set_option('display.width',250)
print(T[['tic','sep','source_id','phot_g_mean_mag','bp_rp','parallax','parallax_error','ruwe','non_single_star','phot_variable_flag','rv_amplitude_robust',"teff_gspphot",'ipd_frac_multi_peak']].to_string(index=False))
ids=','.join(str(x) for x in T.source_id)
for tab in ['nss_acceleration_astro','nss_two_body_orbit','nss_non_linear_spectro','vari_eclipsing_binary','vari_classifier_result']:
    try:
        x=tap(G,f"SELECT * FROM gaiadr3.{tab} WHERE source_id IN ({ids})"); print('\n##',tab,len(x)); 
        if len(x): print(x.iloc[:, :14].to_string(index=False))
        x.to_csv(f'out/gaia_{tab}.csv',index=False)
    except Exception as ex: print(tab,'ERR',repr(ex)[:200])

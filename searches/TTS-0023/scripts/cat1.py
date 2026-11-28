import sys, json, numpy as np, pandas as pd; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
B=json.load(open('basics.json'))
res={}
for t,b in B.items():
    t=int(t); print('=====',t)
    try:
        c=lc.gaia_cone(t,radius_arcsec=60)
    except Exception as e:
        print('cone ERR',e); continue
    c=c.copy()
    c['proxy']=np.sqrt(c.phot_g_n_obs)*c.phot_g_mean_flux_error/c.phot_g_mean_flux
    cols=['source_id','sep_arcsec','phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','phot_g_n_obs','proxy','ruwe','parallax','pmra','pmdec','phot_variable_flag','non_single_star','ipd_frac_multi_peak']
    g0=float(b['gaia']['phot_g_mean_mag'])
    sel=c[(c.phot_g_mean_mag<g0+7.5)|(c.sep_arcsec<12)]
    print(sel[cols].head(25).to_string(float_format=lambda x:'%.4g'%x))
    ids=','.join(str(int(i)) for i in c.source_id)
    for tab in ['vari_summary','vari_eclipsing_binary','vari_classifier_result','nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro','vari_short_timescale','vari_rotation_modulation']:
        try:
            df=lc._tap_csv(lc.GAIA_TAP,"SELECT * FROM gaiadr3.%s WHERE source_id IN (%s)"%(tab,ids))
            if len(df): 
                print('  ',tab,len(df)); print(df.dropna(axis=1,how='all').iloc[:, :14].to_string()[:1500])
        except Exception as e: print('  ',tab,'ERR',repr(e)[:100])
    try:
        v=lc.vsx_cone(t,radius_arcsec=180)
        print('  VSX within 180":',len(v)); 
        if len(v): print(v.iloc[:, :12].to_string()[:1500])
    except Exception as e: print('  VSX ERR',repr(e)[:200])

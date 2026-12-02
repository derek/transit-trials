import sys, pandas as pd
sys.path.insert(0,'dayone')
import bulk_dr4 as B
e=pd.read_csv('edge_on_short2.csv'); ids=sorted(set(e.source_id))
print(len(ids))
idl=','.join(map(str,ids))
out={}
for tab,cols in [('all_source_photometry','source_id, phot_g_mean_mag, bp_rp'),('all_source_astrometry','source_id, ruwe, ipd_frac_multi_peak, ra, dec'),
                 ('ap_xp','source_id, mass_flame, mass_flame_lower, mass_flame_upper, radius_flame, evolstage_flame, teff_gspphot, logg_gspphot'),
                 ('all_source_rvs','source_id, radial_velocity_single AS radial_velocity, rv_amplitude_robust, rv_nb_transits, rv_chisq_pvalue'),
                 ('nss_masses','*')]:
    try:
        df=B.answer(f'SELECT {cols} FROM gaiadr4.{tab} WHERE source_id IN ({idl})'); print(tab,len(df)); df.to_csv(f'side2_{tab}.csv',index=False)
    except Exception as ex: print(tab,'FAILED',repr(ex)[:300])

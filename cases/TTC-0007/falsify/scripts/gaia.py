import requests,io,pandas as pd,sys
q="""SELECT DISTANCE(POINT(66.1882793443072,-62.0085242002372),POINT(ra,dec))*3600 AS sep, * FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(66.1882793443072,-62.0085242002372,0.0556)) ORDER BY sep"""
for url in ["https://gea.esac.esa.int/tap-server/tap/sync","https://gaia.ari.uni-heidelberg.de/tap/sync","https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"]:
    try:
        r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=120)
        print(url,r.status_code,r.text[:100].replace('\n',' '))
        if r.status_code==200 and r.text.startswith('sep'):
            open('gaia_field.csv','w').write(r.text); break
    except Exception as e: print(url,repr(e)[:150])
g=pd.read_csv('gaia_field.csv')
pd.set_option('display.width',250)
print(g[['sep','source_id','ra','dec','parallax','pmra','pmdec','phot_g_mean_mag','bp_rp','ruwe']].head(30).round(3).to_string())
t=g.iloc[0]
for k in ['parallax','parallax_error','pmra','pmdec','ruwe','astrometric_excess_noise','astrometric_excess_noise_sig','ipd_gof_harmonic_amplitude','ipd_frac_multi_peak','ipd_frac_odd_win','duplicated_source','phot_bp_rp_excess_factor','phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','bp_rp','non_single_star','phot_variable_flag','radial_velocity','astrometric_params_solved','visibility_periods_used','phot_g_n_obs','phot_g_mean_flux_over_error','phot_rp_mean_flux_over_error','rv_nb_transits','has_epoch_photometry','in_galaxy_candidates','l','b']: print(k,t[k])

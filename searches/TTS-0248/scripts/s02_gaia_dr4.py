"""TTS-0248 step 2: Gaia DR4 rows for TIC 106734003 (Gaia DR4 5392615977420910336) from ESA's TAP (the Heidelberg copy
answered too, as the second source). Saves each answer to data/gaia_*.csv. A table that does not answer is written as
'UNMEASURED', never as an empty pass."""
import requests, io, sys, pandas as pd
SID = 5392615977420910336
URLS = [('ESA', 'https://gea.esac.esa.int/tap-server/tap/sync'), ('Heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap/sync')]
def tap(q):
    for name, u in URLS:
        try:
            r = requests.post(u, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120)
            if r.status_code == 200 and not r.text.lstrip().startswith('<'):
                return name, pd.read_csv(io.StringIO(r.text))
        except Exception as e:
            print(name, 'failed', e, file=sys.stderr)
    return None, None
Q = {
 'source': f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,astrometric_excess_noise,astrometric_n_good_obs_al,astrometric_params,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,visibility_periods_used,radial_velocity,radial_velocity_error,rv_nb_transits FROM gaiadr4.gaia_source WHERE source_id={SID}",
 'nss_two_body': f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={SID}",
 'nss_accel': f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id={SID}",
 'vari_transit': f"SELECT * FROM gaiadr4.vari_planetary_transit WHERE source_id={SID}",
 'neighbours': "SELECT source_id,ra,dec,phot_g_mean_mag,parallax,ruwe, DISTANCE(POINT(ra,dec),POINT(160.6025,-40.57582))*3600 AS sep_arcsec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(160.6025,-40.57582,0.0111)) ORDER BY sep_arcsec",
}
for k, q in Q.items():
    src, df = tap(q)
    if df is None: print(k, 'UNMEASURED (no TAP copy answered)'); open(f'data/gaia_{k}.csv', 'w').write('UNMEASURED\n'); continue
    df.to_csv(f'data/gaia_{k}.csv', index=False); print(k, src, len(df), 'rows')

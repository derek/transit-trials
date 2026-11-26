"""Gaia DR3 host properties (via lccache) and Gaia DR3 eclipsing-binary catalogue sources within 120" (ARI Heidelberg TAP)."""
import sys, json, time, io, urllib.request, urllib.parse, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
from concurrent.futures import ThreadPoolExecutor
TAP = 'https://gaia.ari.uni-heidelberg.de/tap/sync'
KEEP = ['source_id','ra','dec','phot_g_mean_mag','bp_rp','parallax','ruwe','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude',
        'astrometric_excess_noise_sig','non_single_star','phot_variable_flag','radial_velocity_error','rv_nb_transits','rv_method_used',
        'rv_chisq_pvalue','rv_renormalised_gof','rv_amplitude_robust','grvs_mag','duplicated_source','_match']
def tap(q, tries=4):
    for k in range(tries):
        try:
            data = urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}).encode()
            return pd.read_csv(io.StringIO(urllib.request.urlopen(TAP, data, timeout=120).read().decode()))
        except Exception as e:
            err = e; time.sleep(2 * (k + 1))
    raise err
def one(tic):
    o = dict(tic=int(tic))
    try:
        g = lc.gaia_for_tic(tic)
        o.update({k: g.get(k) for k in KEEP})
    except Exception as e:
        o['gaia_err'] = repr(e)[:150]; return o
    try:
        q = (f"SELECT e.source_id, e.frequency, e.global_ranking, e.model_type, g.phot_g_mean_mag, "
             f"DISTANCE(POINT('ICRS',g.ra,g.dec), POINT('ICRS',{g['ra']},{g['dec']}))*3600 AS sep "
             f"FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON e.source_id=g.source_id "
             f"WHERE CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',{g['ra']},{g['dec']},{120/3600}))=1")
        eb = tap(q)
        o['eb'] = eb.to_dict('records')
    except Exception as e:
        o['eb_err'] = repr(e)[:150]
    return o
if __name__ == '__main__':
    k = pd.read_csv(sys.argv[1]); tics = list(dict.fromkeys(k.tic))
    with open(sys.argv[2], 'w') as fo, ThreadPoolExecutor(8) as ex:
        for i, o in enumerate(ex.map(one, tics)):
            fo.write(json.dumps(o, default=lambda x: None if x != x else (x.item() if hasattr(x, 'item') else str(x))) + '\n')
            if i % 200 == 0: print(i, flush=True)

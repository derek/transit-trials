"""Gaia DR3 orbit details and variability tables for the 14 TTS-0071 leads, plus the Czavalinga et al. 2023
match (J/A+A/670/A75, Gaia DR3 orbits x eclipsing binaries), matched by Gaia DR3 id (PROCESS_GUIDE step 8).
All through lccache (cached). Writes data/leads.csv, data/gaia_orbits.csv, data/gaia_vari.json, data/czavalinga.json."""
import os, sys, json, io
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pandas as pd, numpy as np
import lccache as lc
D = os.path.join(HERE, '..', 'data')
S = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0071/data/stars.csv'))
L = S[S.cls.str.startswith('uncatalogued')].copy()
smp = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0071/data/sample.csv')).set_index('tic')
L['source_id'] = [int(smp.loc[t, 'source_id']) for t in L.tic]
for t, sid in zip(L.tic, L.source_id):           # DR3 id from the TIC through gaia_for_tic (never the TIC's DR2 column)
    g = lc.gaia_for_tic(int(t)); assert int(g['source_id']) == sid, (t, g['source_id'], sid)
L[['tic', 'source_id', 'gaia_P', 'G', 'ruwe', 'M2dark', 'P', 'depth', 'dur_h', 'ntr', 'oe_sig', 'note']].to_csv(os.path.join(D, 'leads.csv'), index=False)
ids = ','.join(str(s) for s in L.source_id)
cols = ('source_id, nss_solution_type, period, period_error, t_periastron, t_periastron_error, eccentricity, eccentricity_error, '
        'arg_periastron, arg_periastron_error, semi_amplitude_primary, semi_amplitude_primary_error, a_thiele_innes, b_thiele_innes, '
        'f_thiele_innes, g_thiele_innes, c_thiele_innes, h_thiele_innes, c_thiele_innes_error, h_thiele_innes_error, a_thiele_innes_error, b_thiele_innes_error, f_thiele_innes_error, g_thiele_innes_error, '
        'inclination, inclination_error, center_of_mass_velocity, significance, goodness_of_fit, mass_ratio, flags')
def make():
    return lc._tap_csv(lc.GAIA_TAP, f'SELECT {cols} FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})').to_csv(index=False).encode()
p = lc.cached_file('tts0072/nss_two_body_orbit_full_v2.csv', make)
O = pd.read_csv(p)
gs = lc.gaia_dr3([str(s) for s in L.source_id])
O['parallax'] = [float(pd.DataFrame(gs)['parallax'][pd.DataFrame(gs)['source_id'].astype('int64') == s].iloc[0]) if not isinstance(gs, dict) else np.nan for s in O.source_id] if not isinstance(gs, dict) else [float(gs[str(s)]['parallax']) for s in O.source_id]
O.to_csv(os.path.join(D, 'gaia_orbits.csv'), index=False)
vari = {}
for tab in ('vari_classifier_result', 'vari_eclipsing_binary'):
    r = lc.gaia_table([str(s) for s in L.source_id], tab)
    vari[tab] = {k: v for k, v in r.items()}
json.dump(vari, open(os.path.join(D, 'gaia_vari.json'), 'w'), indent=1, default=str)
# Czavalinga et al. 2023: all tables of J/A+A/670/A75 by Gaia DR3 id (Harvard VizieR copy)
cz = {'catalogue': 'J/A+A/670/A75', 'fetched_utc': lc._now(), 'tables': {}}
for tab in ('table1', 'table2', 'table3', 'table4', 'tablea1', 'tablea2'):
    try:
        b = lc._http(lc.LAMOST_URL, params={'-source': f'J/A+A/670/A75/{tab}', '-out.all': '', '-out.max': '99999'})
    except Exception as e:
        cz['tables'][tab] = f'error: {e}'[:200]; continue
    txt = (b or b'').decode('utf-8', 'replace')
    if 'Gaia' not in txt and 'DR3' not in txt:
        cz['tables'][tab] = 'no such table' if len(txt) < 3000 else 'no Gaia column'; continue
    hits = {str(s): [l for l in txt.splitlines() if str(s) in l] for s in L.source_id}
    cz['tables'][tab] = dict(n_lines=len(txt.splitlines()), hits={k: v for k, v in hits.items() if v})
json.dump(cz, open(os.path.join(D, 'czavalinga.json'), 'w'), indent=1)
print(O[['source_id', 'nss_solution_type', 'period', 'eccentricity', 'arg_periastron', 'semi_amplitude_primary', 'inclination', 'parallax']].to_string())
print(json.dumps({k: v if isinstance(v, str) else v['n_lines'] for k, v in cz['tables'].items()}))
print('czavalinga hits:', {k: list(v['hits']) for k, v in cz['tables'].items() if isinstance(v, dict) and v['hits']})
print(json.dumps(vari)[:1500])

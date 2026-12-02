"""Gaia B1 novelty check: every Transit Trials case vs Gaia DR4's own lists (batched queries)."""
import sys, json, glob, time, yaml, io, subprocess
import pandas as pd
import lccache as lc
REPO, OUT = sys.argv[1], sys.argv[2]
ARI = 'https://gaia.ari.uni-heidelberg.de/tap/sync'
ESA = 'https://gea.esac.esa.int/tap-server/tap/sync'
log = open(OUT + '/queries.log', 'a')
def tap(q, what):
    for base in (ARI, ESA, ARI):
        for _ in range(2):
            t0 = time.time()
            r = subprocess.run(['curl', '-s', '--max-time', '240', base, '--data-urlencode', 'REQUEST=doQuery',
                                '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv',
                                '--data-urlencode', 'MAXREC=100000', '--data-urlencode', 'QUERY=' + q],
                               capture_output=True)
            b = r.stdout
            ok = b[:200].lstrip().startswith(b'source_id') or (b and b'<' not in b[:50] and b',' in b.split(b'\n')[0])
            stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
            log.write(f'{stamp} {what} {base} {"ok" if ok else "FAIL"} {time.time()-t0:.0f}s {len(b)}B\n'); log.flush()
            if ok:
                return pd.read_csv(io.BytesIO(b), dtype={'source_id': str, 'dr3_source_id': str}), base, stamp
            time.sleep(5)
    raise RuntimeError(f'{what}: no data from ARI or ESA (unmeasured)')
cases = []
for f in sorted(glob.glob(REPO + '/cases/TTC-*/case.yaml')):
    d = yaml.safe_load(open(f))
    tic = d['id'].split()[1]
    g = lc.gaia_for_tic(int(tic))
    cases.append(dict(number=d['number'], code_name=d.get('code_name'), id=d['id'], kind=d.get('kind'),
                      verdict=d.get('verdict'), dr3_source_id=str(int(g['source_id'])), dr3_match=g.get('_match'),
                      G=g.get('phot_g_mean_mag')))
C = pd.DataFrame(cases)
ids3 = ','.join(str(i) for i in C.dr3_source_id)
nb = pd.read_csv(OUT + '/dr3_neighbourhood.csv', dtype=str) if __import__('os').path.exists(OUT + '/dr3_neighbourhood.csv') else None
if nb is None: nb, base, st = tap(f'SELECT source_id, dr3_source_id, angular_distance, magnitude_difference, probable_match '
                   f'FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({ids3})', 'dr3_neighbourhood')
nb.to_csv(OUT + '/dr3_neighbourhood.csv', index=False)
pm = nb[nb.probable_match.astype(str).str.lower().isin(['true', '1', 't'])]
def pick(i):
    m = pm[pm.dr3_source_id == i]
    if len(m) == 1: return m.source_id.iloc[0], 'dr3_neighbourhood'
    if len(m) > 1: return m.sort_values('angular_distance').source_id.iloc[0], 'ambiguous'
    return None, 'none'
C['dr4_source_id'] = [pick(i)[0] for i in C.dr3_source_id]
C['dr4_match'] = [pick(i)[1] for i in C.dr3_source_id]
# No probable_match row in dr3_neighbourhood for two stars: cone search of gaiadr4.gaia_source at J2017.5
# (5", DR3 position moved by DR3 proper motion), run by hand at 14:05Z on ARI; one source within 0.003", G agrees.
POS = {'4769649280577737728': ('4769649280577737728', 'gaia_source 0.0023" (G 11.82 vs DR3 11.81)'),
       '5828441289812582400': ('5828441289812582400', 'gaia_source 0.0002" (G 9.80 vs DR3 9.78); next source 3.18" G 16.2')}
C['dr4_note'] = ''
for k in C.index[C.dr4_match == 'none']:
    if C.dr3_source_id[k] in POS:
        C.loc[k, 'dr4_source_id'], C.loc[k, 'dr4_note'] = POS[C.dr3_source_id[k]]; C.loc[k, 'dr4_match'] = 'position'
C.to_csv(OUT + '/dr4_ids.csv', index=False)
print(C[['number', 'code_name', 'dr3_source_id', 'dr4_source_id', 'dr4_match']].to_string(), flush=True)
ids4 = ','.join(str(i) for i in C.dr4_source_id.dropna())
# Also query by the DR3 numbers themselves, so an id mix-up can't hide a listing (reported separately).
allids = ','.join(sorted(set(ids4.split(',')) | set(ids3.split(','))))
meta = dict(started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), tables={})
for tab, cols in [('vari_planetary_transit', '*'),
                  ('vari_eclipsing_binary', 'source_id, global_ranking, frequency, frequency_error, model_type, derived_primary_ecl_depth, derived_secondary_ecl_depth, derived_secondary_ecl_phase, sample_classification, classification_score, g_num_obs'),
                  ('nss_two_body_orbit', '*')]:
    try:
        t, base, st = tap(f'SELECT {cols} FROM gaiadr4.{tab} WHERE source_id IN ({allids})', tab)
        t.to_csv(OUT + f'/{tab}.csv', index=False)
        meta['tables'][tab] = dict(rows=len(t), mirror=base, fetched_utc=st)
    except RuntimeError as e:
        meta['tables'][tab] = dict(rows=None, error=str(e))
    print(tab, meta['tables'][tab], flush=True)
json.dump(meta, open(OUT + '/meta.json', 'w'), indent=1)
open(OUT + '/done', 'w').write('ok')

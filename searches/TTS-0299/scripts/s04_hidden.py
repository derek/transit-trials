"""Hidden-partner drop (PLAN.md): RUWE > 1.4, a Gaia non-single-star solution, or RV scatter rv_renormalised_gof > 4.
TTS-0299 (from TTS-0286 s04): Usage: s04_hidden.py dr4  -> ../data/dr4_hidden_partners.json (ids to drop) and a per-reason count."""
import sys, json, time
import numpy as np, pandas as pd, requests
REL = sys.argv[1]
URL = 'https://gea.esac.esa.int/tap-server/tap'
pairs = pd.read_parquet(f'/tmp/fp3/{REL}_pairs.parquet')
pairs = pairs[pairs.bin.between(1, 3)]            # only the three bins the fit uses
ids = sorted(set(pairs.id1) | set(pairs.id2))
print(REL, 'stars in pairs', len(ids), flush=True)
if REL == 'dr3':
    tabs = ['nss_two_body_orbit', 'nss_acceleration_astro', 'nss_non_linear_spectro']
else:
    tabs = ['nss_two_body_orbit', 'nss_acceleration_astro', 'nss_multiple_orbits', 'nss_non_linear_spectro', 'nss_vim_fl']
def q(sql):
    for att in range(5):
        try:
            r = requests.post(URL + '/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql), timeout=170)
            if r.status_code == 200 and r.text.startswith('source_id') or r.text.startswith('"source_id"'):
                return pd.read_csv(pd.io.common.StringIO(r.text))
            print('retry', r.status_code, r.text[:200].replace('\n', ' '), flush=True)
        except Exception as e:
            print('retry exc', e, flush=True)
        time.sleep(10)
    raise RuntimeError('query failed: ' + sql[:100])
out = {'ruwe': set(), 'rvgof': set()}
for t in tabs: out[t] = set()
CH = 800
for k in range(0, len(ids), CH):
    inl = ','.join(str(i) for i in ids[k:k + CH])
    g = q(f'SELECT source_id, ruwe, rv_renormalised_gof FROM gaia{REL}.gaia_source WHERE source_id IN ({inl})')
    out['ruwe'] |= set(g.source_id[g.ruwe > 1.4]); out['rvgof'] |= set(g.source_id[g.rv_renormalised_gof > 4])
    for t in tabs:
        try:
            n = q(f'SELECT source_id FROM gaia{REL}.{t} WHERE source_id IN ({inl})')
            out[t] |= set(n.source_id)
        except Exception as e:
            print('table failed', t, e, flush=True); out[t + '_FAILED'] = set()
    print(k, {a: len(b) for a, b in out.items()}, flush=True)
drop = set().union(*out.values())
json.dump({'drop_ids': sorted(int(x) for x in drop), 'per_reason': {a: len(b) for a, b in out.items()}, 'n_stars': len(ids)},
          open(f'../data/{REL}_hidden_partners.json', 'w'))
print('drop', len(drop), 'of', len(ids))

"""Fetch DR4 proper motions and parallaxes of the stars in the TTS-0286 DR4 pair list (age check, PLAN.md).
Source: ESA Gaia archive TAP (gea.esac.esa.int), table gaiadr4.gaia_source, in chunks of source ids. Output ../data/dr4_pair_star_pm.csv"""
import time, io, sys
import pandas as pd, requests
URL = 'https://gea.esac.esa.int/tap-server/tap/sync'
pairs = pd.read_csv('../../TTS-0286/data/dr4_pairs.csv')
ids = sorted(set(pairs.id1) | set(pairs.id2))
print('stars', len(ids), flush=True)
out = []
CH = 800
for k in range(0, len(ids), CH):
    inl = ','.join(str(i) for i in ids[k:k + CH])
    q = f'SELECT source_id, pmra, pmdec, parallax FROM gaiadr4.gaia_source WHERE source_id IN ({inl})'
    for att in range(8):
        try:
            r = requests.post(URL, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=170)
            if r.status_code == 200 and r.text.startswith('source_id'):
                out.append(pd.read_csv(io.StringIO(r.text))); break
            print('retry', r.status_code, r.text[:80].replace('\n', ' '), flush=True)
        except Exception as e:
            print('retry exc', e, flush=True)
        time.sleep(15)
    else:
        sys.exit('chunk failed')
    if (k // CH) % 5 == 0:
        print(k, flush=True)
d = pd.concat(out).drop_duplicates('source_id')
d.to_csv('../data/dr4_pair_star_pm.csv', index=False, float_format='%.6f')
print('rows', len(d), 'of', len(ids))

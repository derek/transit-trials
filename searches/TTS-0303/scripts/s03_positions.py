"""Fetch DR4 position, proper motion, G for all fast pair stars (the slow star list already has them). Usage: s03_positions.py <repo root>"""
import sys, io, time
import pandas as pd, requests
ROOT = sys.argv[1]; URL = 'https://gea.esac.esa.int/tap-server/tap'
fast = pd.read_csv(f'{ROOT}/searches/TTS-0286/data/dr4_pairs.csv')
ids = sorted(set(fast.id1) | set(fast.id2)); out = []
for k in range(0, len(ids), 800):
    sql = f'SELECT source_id, ra, dec, pmra, pmdec, parallax, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({",".join(map(str, ids[k:k+800]))})'
    for att in range(6):
        try:
            r = requests.post(URL + '/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql), timeout=170)
            if r.status_code == 200 and r.text.startswith('source_id'): out.append(pd.read_csv(io.StringIO(r.text))); break
            print('retry', r.status_code, r.text[:150].replace('\n', ' '), flush=True)
        except Exception as e: print('retry exc', e, flush=True)
        time.sleep(15)
    else: raise RuntimeError('failed')
    if k % 16000 == 0: print(k, len(ids), flush=True)
pd.concat(out).to_csv('../data/fast_positions.csv', index=False); print('done', sum(len(o) for o in out))

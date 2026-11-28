"""Pick 200 quiet DR3 noise-template stars (same pool rule as discovery-gaia-dr4/scripts/inject.py:
first 20 non-candidates per epoch-photometry file, error inflation < 1.6), then get their
positions from Gaia DR3 (Heidelberg TAP). Writes data/templates.csv."""
import sys, glob, io, numpy as np, pandas as pd, requests
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import gaiats as G
rows = []
for fn in sorted(glob.glob('/tmp/dr3lc/*.npz')):
    d = np.load(fn, allow_pickle=True)
    for i in np.where(~d['is_cand'])[0][:20]:
        t, f, e = G.from_dr3_npz_row(d, i)
        if len(t) < 20: continue
        tt, y, s, inf = G.prepare(t, f, e)
        if inf < 1.6: rows.append(dict(source_id=int(d['source_id'][i]), file=fn.split('/')[-1], row=int(i), n_dr3=len(tt)))
P = pd.DataFrame(rows); print(len(P), 'pool stars')
S = P.sample(200, random_state=5).reset_index(drop=True)
ids = ','.join(str(x) for x in S.source_id)
q = f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE source_id IN ({ids})"
r = requests.post('https://gaia.ari.uni-heidelberg.de/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120)
r.raise_for_status()
pos = pd.read_csv(io.StringIO(r.text))
S = S.merge(pos, on='source_id', how='left'); print(S.ra.notna().sum(), 'with positions')
S.to_csv(sys.argv[1] if len(sys.argv) > 1 else 'data/templates.csv', index=False)

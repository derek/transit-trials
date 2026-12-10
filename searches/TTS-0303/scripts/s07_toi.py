"""PLAN.md step 6(b): pair stars within 3 arcsec of a TOI or community TOI (ExoFOP list moved from epoch 2000 to 2016.0 with its own proper motion).
Usage: s07_toi.py <repo root> <slow star list parquet> -> ../data/toi_matches.csv, ../data/toi.json"""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
from scipy.spatial import cKDTree
ROOT, SLOW = sys.argv[1], sys.argv[2]
toi = lc.toi_table(); ctoi = lc.ctoi_table(); meta = {'toi_fetched_utc': str(toi.attrs.get('fetched_utc')), 'ctoi_fetched_utc': str(ctoi.attrs.get('fetched_utc'))}
def prep(t, idc, nm):
    def deg(col, hours):
        v = pd.to_numeric(t[col], errors='coerce')
        if v.notna().mean() > 0.5: return v
        def f(x):
            try:
                a = [float(u) for u in str(x).split(':')]; sg = -1 if str(x).strip().startswith('-') else 1
                return sg * (abs(a[0]) + a[1] / 60 + a[2] / 3600) * (15 if hours else 1)
            except Exception: return np.nan
        return t[col].map(f)
    d = pd.DataFrame({'tic': t['TIC ID'], 'name': t[nm].astype(str), 'ra': deg('RA', True), 'dec': deg('Dec', False),
                      'pmra': pd.to_numeric(t['PM RA (mas/yr)'], errors='coerce').fillna(0), 'pmdec': pd.to_numeric(t['PM Dec (mas/yr)'], errors='coerce').fillna(0),
                      'disp': t['TFOPWG Disposition'] if 'TFOPWG Disposition' in t else ''})
    d['ra'] = d.ra + d.pmra * 16 / 3.6e6 / np.cos(np.radians(d.dec)); d['dec'] = d.dec + d.pmdec * 16 / 3.6e6
    return d.dropna(subset=['ra', 'dec'])
T = pd.concat([prep(toi, 'TIC ID', 'TOI').assign(kind='TOI'), prep(ctoi, 'TIC ID', 'CTOI').assign(kind='CTOI')], ignore_index=True)
def xyz(ra, dec): r, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
res = []
orb = {s: set(pd.read_csv(f'../data/orbits_{s}.csv').source_id.astype('int64')) for s in ('fast', 'slow')}
for name, f in (('fast', 'TTS-0286'), ('slow', 'TTS-0299')):
    p = pd.read_csv(f'{ROOT}/searches/{f}/data/dr4_pairs.csv')
    st = pd.read_csv('../data/fast_positions.csv') if name == 'fast' else pd.read_parquet(SLOW, columns=['source_id', 'ra', 'dec'])
    st = st[st.source_id.isin(set(p.id1) | set(p.id2))].reset_index(drop=True)
    tree = cKDTree(xyz(st.ra.values, st.dec.values)); dd, ii = tree.query(xyz(T.ra.values, T.dec.values), distance_upper_bound=np.radians(3 / 3600))
    ok = np.isfinite(dd)
    for t, i, d in zip(T[ok].itertuples(), ii[ok], dd[ok]):
        sid = int(st.source_id.iat[i]); k = int(np.flatnonzero(((p.id1 == sid) | (p.id2 == sid)).values)[0]); i1, i2 = int(p.id1.iat[k]), int(p.id2.iat[k]); part = i2 if i1 == sid else i1   # ints, never via a mixed-dtype row (float64 loses id digits)
        res.append({'sample': name, 'kind': t.kind, 'name': t.name, 'tic': t.tic, 'disposition': t.disp, 'gaia_dr4': sid, 'sep_arcsec': round(float(np.degrees(d) * 3600), 2),
                    'pair_sep_au': float(p.sep_au.iat[k]), 'pair_theta': float(p.theta.iat[k]), 'partner': part, 'star_has_orbit': sid in orb[name],
                    'partner_has_orbit': part in orb[name]})
R = pd.DataFrame(res); R.to_csv('../data/toi_matches.csv', index=False)
meta['n_toi_ctoi_entries'] = int(len(T)); meta['matches'] = int(len(R)); meta['by_sample_kind'] = R.groupby(['sample', 'kind']).size().to_dict().__repr__()
meta['with_orbit_on_pair_star_or_partner'] = int((R.star_has_orbit | R.partner_has_orbit).sum())
json.dump(meta, open('../data/toi.json', 'w'), indent=1); print(meta)
print(R[(R.star_has_orbit | R.partner_has_orbit)].to_string())

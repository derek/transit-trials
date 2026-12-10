"""Step 4 checks (frozen in ../PLAN.md): A distance split of the widest-bin share, B moving-group-like share of the slow pairs."""
import json, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import beta
sys.path.insert(0, '../../TTS-0299/scripts')
import finder as F
K = 4.74047


def cp(k, n):
    if n == 0: return [None, None]
    lo = beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return [float(lo), float(hi)]


def load(folder):
    P = pd.read_csv(f'{folder}/data/dr4_pairs.csv')
    hid = set(json.load(open(f'{folder}/data/dr4_hidden_partners.json'))['drop_ids'])
    P = P[~(P.id1.isin(hid) | P.id2.isin(hid))].reset_index(drop=True)
    return P[(P.sep_au >= 3000) & (P.sep_au < 1e5)].reset_index(drop=True)


out = {'A': {}, 'B': {}}
# ---- check A
for nm, folder in (('fast', '../../TTS-0286'), ('slow', '../../TTS-0299')):
    P = load(folder); P['d'] = 1000 / P.plx; med = float(P.d.median())
    res = {'median_distance_pc': med, 'n': len(P)}
    for half, m in (('near', P.d <= med), ('far', P.d > med)):
        s = P[m]; wide = int(((s.sep_au >= 54772.256) & (s.sep_au < 1e5)).sum()); mid = int(((s.sep_au >= 1e4) & (s.sep_au < 3e4)).sum())
        # share of widest-bin pairs among (widest + 1e4-3e4) pairs, exact binomial range; W = wide/mid
        sh = wide / (wide + mid); lo, hi = cp(wide, wide + mid)
        res[half] = {'n': len(s), 'widest': wide, 'mid_1e4_3e4': mid, 'W': wide / mid, 'share': sh, 'share95': [lo, hi],
                     'W95': [lo / (1 - lo), hi / (1 - hi)]}
    out['A'][nm] = res
    print(nm, res)
# ---- check B
S = pd.read_parquet('/tmp/fp3/slow_all.parquet'); S = F.prep(S)
xyz = lambda d: np.c_[(1000 / d.parallax) * np.cos(np.radians(d.dec)) * np.cos(np.radians(d.ra)), (1000 / d.parallax) * np.cos(np.radians(d.dec)) * np.sin(np.radians(d.ra)), (1000 / d.parallax) * np.sin(np.radians(d.dec))]
tree = cKDTree(xyz(S)); ix = pd.Series(np.arange(len(S)), index=S.source_id.values)
P = load('../../TTS-0299')


def group_like(ids):
    st = S.iloc[ix.loc[ids].values]
    nb = tree.query_ball_point(xyz(st), 10.0)
    res = []
    for k, lst in enumerate(nb):
        lst = np.array(lst)
        r = st.iloc[k]
        o = S.iloc[lst]; o = o[o.source_id != r.source_id]
        dv = np.hypot(o.pmra.values - r.pmra, o.pmdec.values - r.pmdec) * K / r.parallax
        res.append(int((dv <= 2.0).sum()) >= 5)
    return np.array(res)


P['gl'] = group_like(P.id1.values)
base = P[(P.sep_au < 1e4)]; wide = P[(P.sep_au >= 3e4)]; mid = P[(P.sep_au >= 1e4) & (P.sep_au < 3e4)]
r = lambda s: {'n': len(s), 'group_like': int(s.gl.sum()), 'share': float(s.gl.mean()), 'share95': cp(int(s.gl.sum()), len(s))}
out['B'] = {'baseline_3e3_1e4': r(base), 'mid_1e4_3e4': r(mid), 'widest_3e4_1e5': r(wide)}
print(json.dumps(out['B'], indent=1))
# chance reference: first stars of shifted-sky false pairs (offset +1 deg, 0)
fp = F.find_pairs(S, F.shift_sky(S, 1.0, 0.0)); fp = fp[(fp.sep_au >= 3e4) & (fp.sep_au < 1e5)]
gl = group_like(fp.id1.values); out['B']['false_pairs_first_star_widest'] = {'n': len(fp), 'group_like': int(gl.sum()), 'share': float(gl.mean()), 'share95': cp(int(gl.sum()), len(fp))}
print(out['B']['false_pairs_first_star_widest'])
P[['id1', 'id2', 'sep_au', 'gl']].to_csv('../data/slow_pairs_group_like.csv', index=False)
json.dump(out, open('../data/checks.json', 'w'), indent=1)

"""Steps 2, 3, 4, 5 of PLAN.md. Usage: s02_analyse.py <repo root>  -> ../data/results.json, ../data/leads.csv, ../data/both_orbits.csv"""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import beta
ROOT = sys.argv[1]
def wil(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0, c - h), c + h)
fast = pd.read_csv(f'{ROOT}/searches/TTS-0286/data/dr4_pairs.csv'); slow = pd.read_csv(f'{ROOT}/searches/TTS-0299/data/dr4_pairs.csv')
orb = {t: pd.read_csv(f'../data/orbits_{t}.csv') for t in ('fast', 'slow', 'control')}
for o in orb.values():
    for c in o.columns:
        if c not in ('solution_type', 'subtype', 'flags'): o[c] = pd.to_numeric(o[c], errors='coerce')
ctl = pd.read_csv('../data/controls.csv'); res = {}
def best(o):   # one row per star: highest significance
    return o.sort_values('significance', ascending=False).drop_duplicates('source_id').set_index('source_id')
B = {t: best(o) for t, o in orb.items()}
EDGES = [0, 3000, 10000, 30000, 1e9]; NAMES = ['<3k', '3k-10k', '10k-30k', '>=30k']
for name, pairs in (('fast', fast), ('slow', slow)):
    s1 = pairs.id1.isin(B[name].index); s2 = pairs.id2.isin(B[name].index)
    r = {'pairs': len(pairs), 'one_orbit': int((s1 ^ s2).sum()), 'both_orbits': int((s1 & s2).sum()), 'any_orbit': int((s1 | s2).sum())}
    r['types'] = B[name].solution_type.value_counts().to_dict()
    # separation trend, angular sep > 4 arcsec, per star
    rows = []
    sub = pairs[pairs.theta > 4]
    for a, b, nm in zip(EDGES[:-1], EDGES[1:], NAMES):
        p = sub[(sub.sep_au >= a) & (sub.sep_au < b)]
        stars = np.r_[p.id1.values, p.id2.values]; k = int(np.isin(stars, B[name].index).sum())
        rows.append({'group': nm, 'pairs': len(p), 'stars': len(stars), 'with_orbit': k, 'share_95': [round(x, 4) for x in wil(k, len(stars))]})
    r['trend_theta_gt_4'] = rows
    res[name] = r
# control (slow only), same magnitude and parallax; only pair stars in the match list
pst = ctl.pair_star.values; cst = ctl.control.values
kp = int(np.isin(pst, B['slow'].index).sum()); kc = int(np.isin(cst, B['control'].index).sum()); n = len(ctl)
res['control'] = {'n': n, 'pair_stars_with_orbit': kp, 'control_with_orbit': kc, 'pair_95': [round(x, 4) for x in wil(kp, n)], 'control_95': [round(x, 4) for x in wil(kc, n)]}
# same, split by the pair star's angular separation > 4 arcsec and by separation group
pp = pd.concat([slow[['id1', 'sep_au', 'theta']].rename(columns={'id1': 'star'}), slow[['id2', 'sep_au', 'theta']].rename(columns={'id2': 'star'})])
m = ctl.merge(pp, left_on='pair_star', right_on='star', how='left').drop_duplicates(['pair_star', 'control'])
cs = []
for a, b, nm in zip(EDGES[:-1], EDGES[1:], NAMES):
    g = m[(m.sep_au >= a) & (m.sep_au < b) & (m.theta > 4)]
    kp = int(g.pair_star.isin(B['slow'].index).sum()); kc = int(g.control.isin(B['control'].index).sum())
    cs.append({'group': nm, 'n': len(g), 'pair': kp, 'control': kc, 'pair_95': [round(x, 4) for x in wil(kp, len(g))], 'control_95': [round(x, 4) for x in wil(kc, len(g))]})
res['control_by_group_theta_gt_4'] = cs
# both-star orbits and leads
for name, pairs in (('fast', fast), ('slow', slow)):
    bo = pairs[pairs.id1.isin(B[name].index) & pairs.id2.isin(B[name].index)]
    out = bo.copy()
    for k in (1, 2):
        o = B[name].loc[bo[f'id{k}'].values]
        out[f'p{k}'] = o.period.values; out[f'e{k}'] = o.eccentricity.values; out[f'sig{k}'] = o.significance.values; out[f'type{k}'] = o.solution_type.values
    out.to_csv(f'../data/both_orbits_{name}.csv', index=False)
L = []
for name, pairs in (('fast', fast), ('slow', slow)):
    ids = pd.concat([pairs[['id1', 'sep_au', 'theta']].rename(columns={'id1': 'source_id'}), pairs[['id2', 'sep_au', 'theta']].rename(columns={'id2': 'source_id'})])
    o = B[name].reset_index().merge(ids, on='source_id')
    o['sample'] = name
    o['lead'] = np.select([(o.mass_function > 0.5), (o.period > 1000) & (o.eccentricity > 0.8)], ['b_mass_function_gt_0.5', 'c_long_eccentric'], '')
    L.append(o[o.lead != ''])
L = pd.concat(L); L.to_csv('../data/leads.csv', index=False)
res['leads'] = {'b': int((L.lead.str.startswith('b')).sum()), 'c': int((L.lead.str.startswith('c')).sum()),
                'b_weak_sig_lt20_or_gof_gt5': int(((L.lead.str.startswith('b')) & ((L.significance < 20) | (L.gof > 5))).sum())}
json.dump(res, open('../data/results.json', 'w'), indent=1, default=str); print(json.dumps(res, indent=1, default=str))

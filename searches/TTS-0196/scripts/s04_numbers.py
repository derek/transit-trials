"""Summarise s02 (search) and s03 (fold) into data/numbers.json and a table. Peaks within 2% of Gaia's period times
1/3,1/2,2/3,1,3/2,2,3; fake found = a peak within 2% of 3.3 d among the fake run's peaks (top peak reported too)."""
import json, numpy as np, pandas as pd
s = pd.read_csv('data/sample.csv'); f = pd.read_csv('data/fold.csv')
R = [json.loads(l) for l in open('data/search.jsonl')]
RAT = (1/3, 1/2, 2/3, 1, 1.5, 2, 3); out = []
def pk(r):
    return [(float(p['P']) if isinstance(p, dict) else float(p[0]), float(p.get('sde', p.get('SDE', np.nan))) if isinstance(p, dict) else float(p[1])) for p in r['peaks']]
for x in s.itertuples():
    rows = {r['mode']: r for r in R if r['tic'] == x.tic}
    d = dict(gaia=x.gaia_candidate_id, tic=int(x.tic), G=x.phot_g_mean_mag, gaiaP=x.transit_period, gaiaDur_d=x.transit_duration)
    if 'real' not in rows: d.update(status='UNMEASURED: ' + str(rows.get('error', {}).get('error', 'no light curve'))); out.append(d); continue
    d.update(status='measured', source=rows['real']['source'], span_d=round(rows['real']['span'], 1), n_good=rows['real']['n_good'])
    for m in ('real', 'inverted'):
        P = pk(rows[m]); d[f'top_{m}'] = (round(P[0][0], 4), round(P[0][1], 1)) if P else None
        near = [(p, sde) for p, sde in P for k in RAT if abs(p / (x.transit_period * k) - 1) < 0.02]
        d[f'near_gaia_{m}'] = [(round(p, 4), round(sde, 1)) for p, sde in near]
    Pf = pk(rows['fake']); d['fake_found'] = any(abs(p / 3.3 - 1) < 0.02 for p, _ in Pf)
    g = f[f.tic == x.tic]
    for m, inv in (('real', False), ('inverted', True)):
        gg = g[g.inverted == inv]
        d[f'fold_at_gaia_{m}'] = round(float(gg[gg.ratio == 1].snr.iloc[0]), 2)
        b = gg.loc[gg.snr.idxmax()]; d[f'fold_best_{m}'] = (round(float(b.snr), 2), float(b.ratio), round(float(b.depth_ppm)))
        d[f'limit_ppm_gaiaP_{m}'] = round(float(gg[gg.ratio == 1].depth_ppm.iloc[0]))
    out.append(d)
json.dump(out, open('data/numbers.json', 'w'), indent=1, default=str)
for d in out: print(d)

"""Leave-one-season-out check of the Gaia timing fit (s02 gaia_fit, same code): drop each group of eclipses
taken within 60 days (one TESS season of consecutive sectors) in turn and refit c. A real orbit signal keeps
the same sign and roughly the same size whichever season is left out. Writes data/leave_one_out.json."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import s02_timing as T
D = os.path.join(HERE, '..', 'data')
out = {}
for tic in pd.read_csv(os.path.join(D, 'leads.csv')).tic:
    p = os.path.join(D, 'timing', f'{tic}.json')
    r = json.load(open(p))
    if r.get('gaia_timing') not in ('follows_gaia_orbit', 'consistent_few_sectors', 'undecided'): continue
    z = np.load(os.path.join(D, 'timing', f'{tic}.npz'))
    ecl = [dict(k=z[f'{n}_k'], T=z[f'{n}_T'], sT=z[f'{n}_sT']) for n in ('main', 'second') if f'{n}_T' in z.files]
    pr = T.gaia_pred(int(r['source_id']))[0]
    allT = np.sort(np.concatenate([e['T'] for e in ecl]))
    edges = np.concatenate([[allT[0] - 1], allT[1:][np.diff(allT) > 60] - 1, [allT[-1] + 1]])
    rows = []
    for a, b in zip(edges[:-1], edges[1:]):
        sub = [{k: v[~((e['T'] >= a) & (e['T'] < b))] for k, v in e.items()} for e in ecl]
        sub = [s for s in sub if len(s['T']) >= 3]
        try:
            g, _ = T.gaia_fit(sub, pr, r['P_true'])
            rows.append(dict(left_out=f'{a + 1:.0f}-{b - 1:.0f}', c=g['c'], c_err=g['c_err'], n=g['n']))
        except Exception as ex:
            rows.append(dict(left_out=f'{a + 1:.0f}-{b - 1:.0f}', error=str(ex)[:80]))
    cs = [x["c"] for x in rows if "c" in x]
    if not cs:
        out[int(tic)] = dict(rows=rows); print(tic, rows[:2]); continue
    out[int(tic)] = dict(c_all=r['gaia'][0]['c'], seasons=len(rows), c_min=float(min(cs)), c_max=float(max(cs)),
                         same_sign=bool(all(np.sign(c) == np.sign(r['gaia'][0]['c']) for c in cs)), rows=rows)
    print(tic, round(r['gaia'][0]['c'], 2), [round(c, 2) for c in cs])
json.dump(out, open(os.path.join(D, 'leave_one_out.json'), 'w'), indent=1)

"""Is the star in the TESS eclipsing-binary catalogue (Prsa+2022, VizieR J/ApJS/258/16, sectors 1-26, 2-min targets only)? Same period (1x, 2x, 1/2) = already listed.
Source: VizieR Harvard copy (vizier.cfa.harvard.edu); Strasbourg copy as the second."""
import requests, pandas as pd
d = pd.read_csv('data/vet20_step1.csv'); out = []
for tic, toi, P in zip(d.tic, d.TOI, d.toi_P):
    res = None
    for u in ('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'):
        try:
            r = requests.get(u, params={'-source': 'J/ApJS/258/16/tess-ebs', 'TIC': str(int(tic)), '-out.max': 5, '-out': 'TIC,Per'}, timeout=40)
            if r.status_code != 200: continue
            rows = [l.split('\t') for l in r.text.splitlines() if l and not l.startswith('#')][3:]
            res = [float(x[1]) for x in rows if len(x) > 1 and x[1].strip()]; src = u.split('/')[2]; break
        except Exception: pass
    if res is None: out.append(dict(TOI=toi, tic=tic, prsa='UNMEASURED', prsa_P=None, same_period=None)); continue
    same = any(abs(p / P - k) < 0.01 for p in res for k in (1, 2, 0.5))
    out.append(dict(TOI=toi, tic=tic, prsa='listed' if res else 'not listed', prsa_P=res, same_period=same if res else None, source=src))
o = pd.DataFrame(out); o.to_csv('data/prsa_check.csv', index=False); print(o.to_string())

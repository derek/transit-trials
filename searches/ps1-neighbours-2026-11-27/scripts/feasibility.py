"""Does Pan-STARRS find neighbours, bright enough to make the dip, that Gaia DR3 misses?

Feasibility check before building step 6 of docs/DATA_SOURCES.md. Sample: settled TOIs from the vetting-tests answer
key (searches/vetting-tests-2026-11-26) north of dec -28, fixed seed, 150 planets and 150 false positives. For each:
Pan-STARRS DR2 sources (lccache.ps1_cone) within 42 arcsec (2 TESS pixels) seen 3+ times with a good quality flag,
matched to Gaia DR3 (lccache.gaia_cone, positions moved back to 2012 with Gaia proper motions) within 2 arcsec.
An unmatched source counts if its z magnitude (a rough stand-in for the TESS band) is within -2.5 log10(depth) of
the target's TESS magnitude.

    python3 searches/ps1-neighbours-2026-11-27/scripts/feasibility.py
"""
import gzip, importlib.util, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/mnt/project-files/discovery-vetting-tests/data'
spec = importlib.util.spec_from_file_location('lc_snapshot', os.path.join(ROOT, 'tools', 'lccache.py'))
lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
R, MATCH, N_EACH, SEED = 42.0, 2.0, 150, 11


def one(r, g):
    o = dict(toi=r.TOI, tic=int(r.tic), label=int(r.label), split=r.split, depth_ppm=r.depth_ppm_toi, Tmag=r.Tmag)
    try:
        ps = lc.ps1_cone(ra=g['ra'], dec=g['dec'], radius_arcsec=R)
        ga = lc.gaia_cone(ra=g['ra'], dec=g['dec'], radius_arcsec=R + 5)
    except Exception as e:
        o['error'] = f'{type(e).__name__}: {e}'[:120]; return o
    q = ps['qualityFlag'].fillna(0).astype(int)
    ps = ps[(ps.nDetections >= 3) & ((q & 4) > 0) & ((q & 128) == 0)]
    dt = 2012.0 - 2016.0
    gra = ga.ra + np.nan_to_num(ga.pmra) / 3.6e6 * dt / np.cos(np.radians(ga.dec))
    gde = ga.dec + np.nan_to_num(ga.pmdec) / 3.6e6 * dt
    lim = -2.5 * math.log10(max(r.depth_ppm_toi, 1) * 1e-6) if r.depth_ppm_toi == r.depth_ppm_toi else np.nan
    un = []
    for p in ps.itertuples():
        d = np.hypot((gra - p.raMean) * np.cos(np.radians(p.decMean)), gde - p.decMean) * 3600
        if len(d) and d.min() <= MATCH:
            continue
        z = p.zMeanPSFMag if p.zMeanPSFMag == p.zMeanPSFMag else p.iMeanPSFMag
        un.append(dict(sep=round(p.sep, 2), z=z, dmag=None if z != z else round(z - r.Tmag, 2)))
    o.update(n_ps1=len(ps), n_gaia=len(ga), n_unmatched=len(un), dmag_limit=lim,
             n_bright_unmatched=sum(1 for u in un if u['dmag'] is not None and u['dmag'] <= lim),
             unmatched=un[:10])
    return o


def main():
    ak = pd.read_csv(os.path.join(DATA, 'answer_key.csv'))
    g = {r['tic']: r for r in (json.loads(l) for l in gzip.open(os.path.join(DATA, 'gaia.jsonl.gz')))}
    ak = ak[[(g.get(int(t)) or {}).get('dec') is not None and g[int(t)]['dec'] > -28 for t in ak.tic]]
    pick = pd.concat([ak[ak.label == k].sample(N_EACH, random_state=SEED) for k in (1, 0)])
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(lambda r: one(r, g[int(r.tic)]), pick.itertuples()))
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    with open(os.path.join(HERE, 'data', 'feasibility.jsonl'), 'w') as fh:
        for o in out:
            fh.write(json.dumps(o, default=float) + '\n')
    d = pd.DataFrame(out)
    print('errors', d.get('error', pd.Series(dtype=str)).notna().sum())
    d = d[d.get('error', pd.Series([None] * len(d))).isna()] if 'error' in d else d
    for k, name in ((1, 'planets'), (0, 'false positives')):
        s = d[d.label == k]
        print(f"{name}: {len(s)} stars; with any unmatched PS1 source {int((s.n_unmatched > 0).sum())}; "
              f"with an unmatched source bright enough for the dip {int((s.n_bright_unmatched > 0).sum())}")
        for lo, hi in ((0, 6), (6, R)):
            n = sum(1 for o in s.to_dict('records') if any(u['dmag'] is not None and u['dmag'] <= o['dmag_limit']
                                                          and lo < u['sep'] <= hi for u in o['unmatched']))
            print(f"  ... of which with such a source {lo}-{hi:g} arcsec away: {n}")


if __name__ == '__main__':
    main()
    os._exit(0)

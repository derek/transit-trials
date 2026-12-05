"""Known-EB cross-match for the stars that dip: T10K + SuperWASP (helpers.known_eb_lists) and, by 8 arcsec cone, the
Prsa+2022 TESS EB catalogue, VSX and Gaia DR3 (VizieR Harvard copy first, Strasbourg second)."""
import sys, json; sys.path.insert(0, 'scripts')
import pandas as pd, helpers as H
s = pd.read_csv('data/sample.csv')
for gid in ('01046','00870','00907','01161','00937','01114','00961','01189','01024','01163'):
    r = s[s.gaia_candidate_id == 'Gaia-TROI-' + gid].iloc[0]
    print('==', r.gaia_candidate_id, int(r.tic))
    try: print(H.known_eb_lists(int(r.tic), r.ra, r.dec, 0, 0))
    except Exception as e: print('ERR', e)
    for src in ('J/ApJS/258/16/tess-ebs', 'B/vsx/vsx'):
        try:
            rows, m = H.query(src, {'-c': f'{r.ra:.6f} {r.dec:+.6f}', '-c.rs': 8}); print(src, m, len(rows), [ {k: v for k, v in x.items() if k in ('TIC','Per','Name','Type','Period','Sep','VarType')} for x in rows[:2]])
        except Exception as e: print(src, 'ERR', str(e)[:150])

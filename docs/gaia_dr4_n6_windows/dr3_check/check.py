"""Check GOST against real Gaia snapshots: do its predicted look times match Gaia DR3's epoch photometry?

Eight stars from the DR3 transit-candidate list with public DR3 epoch photometry (times copied from
/mnt/project-files/discovery-gaia-dr4/data/dr3lc/ into dr3_epoch_times.json; DR3 g_transit_time is the
barycentric JD in TCB minus 2455197.5). GOST was asked for 2014-07-25 to 2017-06-01 (gost_2014-07_2017-06.csv).
Result (result.txt): 94% of GOST's predicted looks are in DR3, 2% of DR3's snapshots have no prediction,
and matched times agree to about 20 seconds.

Usage: python3 check.py   (from this folder)
"""
import json
import numpy as np
import pandas as pd

found = {int(k): np.array(v, float) for k, v in json.load(open('dr3_epoch_times.json')).items()}
g = pd.read_csv('gost_2014-07_2017-06.csv', skipinitialspace=True)
g.columns = [c.strip() for c in g.columns]
bc = [c for c in g.columns if 'Barycentre' in c][0]
END = 2455197.5 + 2704.4   # DR3 ends 2017-05-28 08:46 UTC
allo, tot_pred, tot_hit, dr3_unmatched, ndr3 = [], 0, 0, 0, 0
for s, tt in found.items():
    tt = tt[np.isfinite(tt)] + 2455197.5
    gp = g[g.Target == f'V{s}'][bc].to_numpy(float)
    gp = gp[gp < END]
    off = np.array([(gp[np.argmin(abs(gp - x))] - x) * 86400 for x in tt])
    hit = sum(np.min(abs(tt - x)) * 86400 < 300 for x in gp)
    tot_pred += len(gp); tot_hit += hit; ndr3 += len(tt); dr3_unmatched += int((abs(off) > 300).sum())
    allo += list(off[abs(off) < 300])
    print(f'Gaia DR3 {s}: DR3 snapshots {len(tt)}, GOST predicted {len(gp)}, predicted found in DR3 {hit}, '
          f'DR3 with no prediction within 5 min {(abs(off) > 300).sum()}, median offset {np.median(off[abs(off) < 300]):.1f} s')
allo = np.array(allo)
print(f'ALL: {tot_hit}/{tot_pred} predicted looks are in DR3 ({tot_hit / tot_pred:.3f}); {dr3_unmatched}/{ndr3} DR3 snapshots '
      f'have no prediction within 5 min; matched offsets median {np.median(allo):.1f} s, 95% within {np.percentile(abs(allo), 95):.1f} s')

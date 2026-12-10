"""Q-0120 / H-0197 control: count ALL upside-down peaks above the frozen cut at auto, 1x and 3x window; the share that
vanish at Gaia's period vs elsewhere. Rule written before running (see README): a peak 'vanishes' at setting S if no peak
above the cut within 1% of its period exists at S. HELD UP (Gaia-specific) if the Gaia-period vanish share exceeds the
other-period share by more than their combined 95% (Wilson) ranges; else it is a general weakening. Measure only."""
import json, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
import gates
from transit import data, periodic
from transit.outcome import jsonable
CUT = dict(gates.load('periodic_gates', 11)['gates'][0]['cut_by']['cuts'])
M = pd.concat([pd.read_csv(f'searches/{s}/data/matches.csv') for s in ('TTS-0169','TTS-0170','TTS-0172','TTS-0173','TTS-0174','TTS-0175')])
S = M.drop_duplicates('tic')[['tic','gaia_P']]
def job(row):
    tic, GP = int(row[0]), float(row[1]); out = dict(tic=tic, gaia_P=GP, settings={})
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        win0 = max(0.5, 5 * periodic.ref_duration(st) * 1.6)
        for name, win in (('auto', None), ('win1x', win0), ('win3x', 3 * win0)):
            prepped = periodic.prep(L, invert=True, star=st, win=win)
            r = periodic.search(L, st, invert=True, pmin=4.5, pmax=35.0, mask_above=CUT, prepped=prepped)
            out['settings'][name] = [dict(P=p['P'], sde=p['sde'], mode=p['mode']) for p in r['peaks'] if p['sde'] > CUT.get(p['mode'], 1e9)]
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {e}'[:300]
    print(tic, out.get('error', 'ok'), flush=True)
    return out
if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    rows = list(S.itertuples(index=False, name=None))[lo:hi]
    with open(f'searches/TTS-0305/data/ctl_{lo}.jsonl', 'w') as fh, Pool(4) as p:
        for r in p.imap_unordered(job, rows):
            fh.write(json.dumps(jsonable(r)) + '\n'); fh.flush()

"""H-0197: does the upside-down match beside the real dip survive a wider flattening window?
Rule written before running (README of TTS-0266 and hunts/hunches/H-0197.md):
 - settings: auto (DIPLO default, as the old slices), win1x (the same window given explicitly: control, because giving a
   window switches off the automatic notch cleaning), win2x, win3x (PRIMARY).
 - a match = a peak with period within 1% of Gaia's period or of half of it, SDE above the frozen periodic_gates_v11
   search cut of its mode (semi 12.0, coherent 14.86).  (The old slices used a closer window; 1% is looser, so it
   makes 'the upside-down match disappears' harder, never easier.)
 - HELD UP if, at win3x, the upside-down match is gone in >=4 of 6 stars while the real match stays in all of them
   that kept it at win1x."""
import json, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
import gates
from transit import data, periodic
from transit.outcome import jsonable
CUT = dict(gates.load('periodic_gates', 11)['gates'][0]['cut_by']['cuts'])
M = pd.concat([pd.read_csv(f'searches/{s}/data/matches.csv') for s in ('TTS-0169', 'TTS-0170', 'TTS-0172')])
TICS = [38571908, 97489285, 307361219, 198182313, 407661994, 229674420]
def job(tic):
    g = M[M.tic == tic].iloc[0]; GP = float(g.gaia_P)
    out = []
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        win0 = max(0.5, 5 * periodic.ref_duration(st) * 1.6)
        for name, win in (('auto', None), ('win1x', win0), ('win2x', 2 * win0), ('win3x', 3 * win0)):
            for inv in (False, True):
                prepped = periodic.prep(L, invert=inv, star=st, win=win)
                r = periodic.search(L, st, invert=inv, pmin=4.5, pmax=35.0, mask_above=CUT, prepped=prepped)
                hits = []
                for p in r['peaks']:
                    for lab, tgt in (('P', GP), ('P/2', GP / 2)):
                        if abs(p['P'] / tgt - 1) < 0.01 and p['sde'] > CUT.get(p['mode'], 1e9):
                            hits.append(dict(which=lab, P=p['P'], sde=p['sde'], t0=p['t0'], mode=p['mode'], dur=p['dur']))
                out.append(dict(tic=tic, setting=name, win=win, win_default=win0, invert=inv, gaia_P=GP,
                                matched=bool(hits), best=max(hits, key=lambda h: h['sde']) if hits else None,
                                n_peaks=len(r['peaks']), top_sde=max([p['sde'] for p in r['peaks']] or [None]), cleaning=r.get('cleaning')))
                print(tic, name, inv, bool(hits), flush=True)
    except Exception as e:
        out.append(dict(tic=tic, error=f'{type(e).__name__}: {e}'[:300]))
    return out
if __name__ == '__main__':
    with open('searches/TTS-0266/data/widewin.jsonl', 'w') as fh, Pool(4) as p:
        for rs in p.imap_unordered(job, TICS):
            for r in rs: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush()
    open('searches/TTS-0266/data/widewin.done', 'w').write('ok')

"""Heartbeat search: the toolkit's box search (tools/transit/periodic) run on the light curve turned
upside down, so once-per-orbit BRIGHTENINGS look like dips. The null is the same search on the light
curve the right way up (dips: eclipses, transits, noise). Star-spot/pulsation removal is off
(derotate=False) because it could fold away a heartbeat. Fixed star size 2 Rsun / 2 Msun (A/F star)
sets the trial durations (~0.07-0.33 d at P = 10 d). Periods 1-40 d.
usage: python3 hb_search.py sample.csv out.jsonl bright|dip k/n"""
import sys, json, os, time, traceback
sys.path.insert(0, '/home/user/transit-trial/tools')
from transit import data, periodic
import pandas as pd
STAR = dict(rad=2.0, mass=2.0, teff=float('nan'))
tics = pd.read_csv(sys.argv[1]).TIC.astype(int).tolist()
out, mode = sys.argv[2], sys.argv[3]
k, n = map(int, sys.argv[4].split('/')); tics = tics[k::n]
done = {json.loads(l)['tic'] for l in open(out)} if os.path.exists(out) else set()
with open(out, 'a') as fh:
    for tic in tics:
        if tic in done: continue
        t0 = time.time()
        try:
            L = data.load(tic)
            pp = periodic.prep(L, invert=(mode == 'bright'), star=STAR, derotate=False)
            r = periodic.search(L, STAR, invert=(mode == 'bright'), pmin=1.0, pmax=40.0, prepped=pp)
            r['sectors'] = sorted(set(int(s) for s in L.get('sector', [])))[:200] if 'sector' in L else None
        except data.Unavailable as e:
            r = dict(error=f'unavailable: {e}')
        except Exception as e:
            r = dict(error=f'{type(e).__name__}: {e}', tb=traceback.format_exc()[-600:])
        r.update(tic=tic, mode=mode, sec=round(time.time() - t0, 1))
        fh.write(json.dumps(r, default=float) + '\n'); fh.flush()

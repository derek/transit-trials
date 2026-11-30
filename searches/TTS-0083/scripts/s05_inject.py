"""TTS-0083 step 5: planted second eclipsing pairs. Box-shaped dips (depth 0.3%, 1% or 3% of the total light,
2-5 h long, period 0.5-30 d, random phase, both an equal 'secondary' at half phase skipped) are put into the
REAL light curve of a random sample star before its own eclipses are removed; then exactly the search of step 2.
Found = a peak within 1% of the planted period (or half / twice it) that is not a ratio of the pair's period
and above the frozen G0_stat floor. Seeded."""
import sys, json, os
import numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools')
from transit import data, periodic
from transit.outcome import jsonable
import s02_search as S
from s04_triage import harmonic, FLOOR
from multiprocessing import Pool

def one(args):
    i, tic, depth, P2, dur_h, ph = args
    r = S.T[S.T.tess_id == tic].iloc[0]
    try:
        L = data.load(int(tic)); st = data.star(int(tic), gaia=False)
        t0 = L['t'][0] + ph * P2
        inbox = np.abs(((L['t'] - t0) / P2 + 0.5) % 1 - 0.5) * P2 < dur_h / 48
        L = dict(L); L['f'] = L['f'] * np.where(inbox, 1 - depth, 1.0)
        L2, _ = S.residual(L, r)
        res = periodic.search(L2, st, pmin=0.3, pmax=S.PMAX2, npeaks=6)
        hits = [p for p in res['peaks'] if not harmonic(p['P'], r.period) and p['sde'] > FLOOR[p['mode']]
                and any(abs(p['P'] / (P2 * k) - 1) < 0.01 for k in (0.5, 1, 2))]
        return dict(i=i, tic=int(tic), depth=depth, P2=P2, dur_h=dur_h, found=bool(hits),
                    best_sde=max([p['sde'] for p in hits], default=None), harmonic_of_P1=harmonic(P2, r.period))
    except Exception as e:
        return dict(i=i, tic=int(tic), depth=depth, P2=P2, error=f'{type(e).__name__}: {e}')

if __name__ == '__main__':
    rng = np.random.default_rng(83)
    ok = [json.loads(l)['tic'] for l in open(os.environ.get('INJ_SRC','search_real.jsonl')) if 'error' not in l]
    jobs = []
    for i in range(int(sys.argv[1])):
        jobs.append((i, int(rng.choice(ok)), [0.003, 0.01, 0.03][i % 3], float(np.exp(rng.uniform(np.log(0.5), np.log(30)))),
                     float(rng.uniform(2, 5)), float(rng.uniform())))
    with Pool(int(os.environ.get("NPROC","4"))) as p, open('inject.jsonl', 'w') as fh:
        for o in p.imap_unordered(one, jobs):
            fh.write(json.dumps(jsonable(o)) + '\n'); fh.flush()
    print('INJDONE')

"""Single-dip gates (calibration/single_transit_gates_v4.yaml, frozen) on every event with SES > 7, real (dips) and
upside-down (bumps), identically. Pass 1: every gate except the asteroid look-up (A1) and the SES cutoff. Pass 2:
SkyBoT (A1) only for events that pass every other gate, in BOTH runs. Copied from searches/TTS-0042/scripts/s03_single_gates.py.
   python3 searches/TTS-0277/scripts/s03_gates.py   -> data/run/gated.jsonl"""
import sys, os, json, glob
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from multiprocessing import Pool
from transit import data, single, sgates, known, asteroid
from transit.outcome import jsonable
CAL = sgates.load(4)
SES_MIN = 7.0
R = {}
for f in sorted(glob.glob(os.path.join(HERE, 'data', 'run', 'search_*.jsonl'))):
    for l in open(f):
        r = json.loads(l); R[r['tic']] = r
R = [r for r in R.values() if 'dip' in r]
cams = {r['tic']: {int(s): c for s, c in r['cams'].items()} for r in R}
TABLE = single.camera_events({r['tic']: [tuple(e) for k in ('dip', 'inv') for e in r[k]] for r in R}, cams)


def one(r):
    tic = r['tic']; out = []
    evs = [(1, e) for e in r['dip'] if e[3] > SES_MIN] + [(-1, e) for e in r['inv'] if e[3] > SES_MIN]
    if not evs:
        return out
    try:
        L = data.load(tic); st = data.star(tic, gaia=False); kn = known.for_star(tic)
    except Exception as e:
        return [dict(tic=tic, error=f'{type(e).__name__}: {e}')]
    for sign, e in evs:
        m = single.metrics(L, e[0], e[1], sign)
        cm = single.common_mode_p(TABLE, tic, e[0], e[4], cams[tic].get(e[4]))
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ch = sgates.evaluate(m, e, st, cm, knd, None, CAL)
        other = [c for c in ch if c.test not in ('A1', 'SES')]
        ok_other = all(c.outcome == 'pass' for c in other)
        ast = None
        if ok_other:
            ast = asteroid.near(st['ra'], st['dec'], m.get('tc', e[0])) if m.get('ok') else None
            ch = sgates.evaluate(m, e, st, cm, knd, ast, CAL)
        first = next((c for c in ch if c.test != 'SES' and c.outcome != 'pass'), None)
        out.append(dict(tic=tic, sign=sign, event=e, metrics=m, rp_re=sgates.derived(m, e, st)['rp_re'],
                        checks=[c.as_dict() for c in ch], pass_all_but_ses=first is None,
                        first_fail=(first.test if first else None), first_fail_outcome=(first.outcome if first else None)))
    return out


if __name__ == '__main__':
    with Pool(4) as p, open(os.path.join(HERE, 'data', 'run', 'gated.jsonl'), 'w') as fh:
        for rows in p.imap_unordered(one, R):
            for x in rows:
                fh.write(json.dumps(jsonable(x)) + '\n')
    print('gated', len(R), flush=True)

"""Single-dip gates (frozen single_transit_gates_v5, shipped with DIPLO, unchanged) on every event with SES > 7, real (dips)
and upside-down (bumps), identically. Pass 1: every gate except the asteroid look-up (A1), the empty-sky check (S1) and the
SES cutoff. Pass 2: A1 and S1 only for events that pass every other gate, in BOTH runs. Adapted from TTS-0084 s03_gates.py.
   python s04_gates.py   -> run/gated.jsonl   (run in the work folder)"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from transit import data, single, sgates, known, asteroid, skyctl
from transit.outcome import jsonable
from s03_search import load_any
CAL = sgates.load(5)
SES_MIN = 7.0
LATE = ('A1', 'S1', 'SES')
R = {}
for f in sorted(glob.glob('run/search_*.jsonl')):
    for l in open(f):
        try: r = json.loads(l)
        except Exception: continue
        if 'dip' in r or r['tic'] not in R: R[r['tic']] = r
R = [r for r in R.values() if 'dip' in r]
cams = {r['tic']: {int(s): c for s, c in r['cams'].items()} for r in R}
TABLE = single.camera_events({r['tic']: [tuple(e) for k in ('dip', 'inv') for e in r[k]] for r in R}, cams)


def one(r):
    tic = r['tic']; out = []
    evs = [(1, e) for e in r['dip'] if e[3] > SES_MIN] + [(-1, e) for e in r['inv'] if e[3] > SES_MIN]
    if not evs:
        return out
    try:
        L, _ = load_any(tic); st = data.star(tic, gaia=False); kn = known.for_star(tic)
    except Exception as e:
        return [dict(tic=tic, error=f'{type(e).__name__}: {e}')]
    for sign, e in evs:
        m = single.metrics(L, e[0], e[1], sign)
        cm = single.common_mode_p(TABLE, tic, e[0], e[4], cams[tic].get(e[4]))
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ch = sgates.evaluate(m, e, st, cm, knd, None, CAL)
        ok_other = all(c.outcome == 'pass' for c in ch if c.test not in LATE)
        if ok_other:
            ast = asteroid.near(st['ra'], st['dec'], m.get('tc', e[0])) if m.get('ok') else None
            try:
                z, info = skyctl.sky_check(L, tic, m.get('tc', e[0]), e[1], CAL['control'])
            except Exception as ex:
                z, info = None, dict(reason=f'{type(ex).__name__}: {ex}'[:200])
            m = dict(m, sky_z=z, sky_info=info)
            ch = sgates.evaluate(m, e, st, cm, knd, ast, CAL)
        first = next((c for c in ch if c.test != 'SES' and c.outcome != 'pass'), None) if ok_other else \
            next((c for c in ch if c.test not in LATE and c.outcome != 'pass'), None)
        out.append(dict(tic=tic, sign=sign, event=e, metrics=m, rp_re=sgates.derived(m, e, st)['rp_re'],
                        checks=[c.as_dict() for c in ch], pass_all_but_ses=first is None,
                        first_fail=(first.test if first else None), first_fail_outcome=(first.outcome if first else None)))
    return out


if __name__ == '__main__':
    with Pool(4) as p, open('run/gated.jsonl', 'w') as fh:
        for rows in p.imap_unordered(one, R):
            for x in rows:
                fh.write(json.dumps(jsonable(x)) + '\n')
            fh.flush()
    print('gated', len(R), flush=True)

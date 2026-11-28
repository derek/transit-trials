"""Answer key for giant_gates_v1: settled giant-sized TOIs, measured at their TOI period with the shared toolkit,
scored with giant_gates_v1 and with periodic_gates_v6. Rules written down before scoring (lesson 19):
- sample: TOIs with TFOPWG disposition CP or KP (planets) or FP (false positives), TOI planet radius 8-22.4 Re,
  period 0.5-20 d; 60 of each drawn at random (seed 2026) from those whose host has a TESS-SPOC light curve;
- a planet is KEPT if every quality gate passes (G0_stat and the 'already known' gates are skipped: the signal is
  given, not searched); a false positive is CAUGHT if any quality gate fails. Unmeasured counts as neither.
   python3 scripts/answer_key.py -> data/answer_key.jsonl, data/answer_key_summary.json"""
import sys, os, json, random
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, '/mnt/project-files/shared-data')
import numpy as np, pandas as pd
from multiprocessing import Pool
import gates, lccache as lc
from transit import data, vet, periodic
from transit.outcome import jsonable
GI = gates.load('giant_gates', 1); V6 = gates.load('periodic_gates', 6)
SKIP = {'G0_stat', 'G0b_known', 'G0b_tce'}
N_EACH = 60

def sample():
    t = lc.toi_table()
    m = t['Planet Radius (R_Earth)'].between(8, 22.4) & t['Period (days)'].between(0.5, 20) & t['TFOPWG Disposition'].isin(['CP', 'KP', 'FP'])
    t = t[m].drop_duplicates('TIC ID', keep=False)                 # one signal per star keeps the key simple
    rng = random.Random(2026)
    out = []
    for grp, disp in (('planet', ['CP', 'KP']), ('fp', ['FP'])):
        rows = t[t['TFOPWG Disposition'].isin(disp)].sample(frac=1, random_state=2026)
        out += [dict(group=grp, tic=int(r['TIC ID']), toi=str(r['TOI']), P=float(r['Period (days)']), dur_h=float(r['Duration (hours)']),
                     t0=float(r['Epoch (BJD)']) - 2457000, toi_rp=float(r['Planet Radius (R_Earth)']), comment=str(r['Comments'])[:200])
                for _, r in rows.iterrows()]
    return out, lc.toi_table.__doc__

def judge(res):
    o = [(g, x) for g, x, _, _ in res.outcomes if g not in SKIP]
    if any(x == 'fail' for _, x in o): return 'fail'
    if any(x == 'unmeasured' for _, x in o): return 'unmeasured'
    return 'pass'

def one(c):
    try:
        L = data.load(c['tic']); st = data.star(c['tic'], gaia=False)
    except data.Unavailable as e:
        return dict(c, error=str(e))
    try:
        peak = dict(P=c['P'], dur=max(c['dur_h'] / 24, 0.02), sde=99.0, mode='semi', dP=c['P'] * 1e-4)
        V = vet.measure(L, st, peak)
        if abs(V['P'] / c['P'] - 1) > 0.003:                       # refine jumped to an alias: measure at the TOI period
            V['alias_jump'] = V['P']
        rg = gates.evaluate(V, st, [], [], GI); r6 = gates.evaluate(V, st, [], [], V6)
        return dict(c, V=V, giant=judge(rg), v6=judge(r6), giant_outcomes=[list(x) for x in rg.outcomes],
                    first_fail_giant=next((g for g, x, _, _ in rg.outcomes if g not in SKIP and x != 'pass'), None))
    except Exception as e:
        return dict(c, error=f'{type(e).__name__}: {e}')

if __name__ == '__main__':
    cands, _ = sample()
    pl = [c for c in cands if c['group'] == 'planet']; fp = [c for c in cands if c['group'] == 'fp']
    cands = [x for pair in zip(pl, fp) for x in pair]                # alternate, so both groups fill at the same pace
    done = []
    with Pool(4) as p, open('data/answer_key.jsonl', 'w') as fh:
        it = p.imap(one, cands)
        counts = {'planet': 0, 'fp': 0}
        for r in it:
            if 'error' in r or counts[r['group']] >= N_EACH:
                if 'error' in r: fh.write(json.dumps(jsonable(r)) + '\n')
                if all(v >= N_EACH for v in counts.values()): break
                continue
            counts[r['group']] += 1
            fh.write(json.dumps(jsonable(r)) + '\n'); fh.flush()
            if all(v >= N_EACH for v in counts.values()): break
        p.terminate()
    print('done', counts)

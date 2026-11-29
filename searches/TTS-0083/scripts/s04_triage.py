"""TTS-0083 step 4: vet every search peak that is (a) not a whole-number ratio n/m (n, m <= 10) of the pair's own
period and (b) above the frozen periodic_gates_v6 G0_stat floor, with the toolkit's vet.measure on the same residual
light curve the search used. Gates: the frozen v6 signal-quality gates that apply to a second eclipsing pair
(G1_depth, G1_snr, G1_single, G1b_consistency, G1_seasons, G1_rot, G1_echo). Not used, decided before the run:
odd/even, secondary eclipse, out-of-eclipse flatness and size, because a second pair of stars is expected to fail
them. Real and upside-down rows go through exactly the same code (pipeline.mark_duplicates / candidate_rows)."""
import sys, json, os, yaml, copy
import numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools')
from transit import data, periodic, vet, pipeline
from transit.outcome import jsonable
import gates
import s02_search as S
from multiprocessing import Pool

CAL = yaml.safe_load(open('/home/user/transit-trials/calibration/periodic_gates_v6.yaml'))
KEEP = {'G0_stat', 'G1_depth', 'G1_snr', 'G1_single', 'G1b_consistency', 'G1_seasons', 'G1_rot', 'G1_echo'}
CAL2 = copy.deepcopy(CAL); CAL2['gates'] = [g for g in CAL['gates'] if g['id'] in KEEP]
FLOOR = dict(CAL['gates'][0]['cut_by']['cuts'])

def harmonic(P2, P1, nmax=10, tol=0.003):
    return any(abs(P2 / P1 - n / m) < tol * n / m for n in range(1, nmax + 1) for m in range(1, nmax + 1))

def one(rec):
    tic, inv = rec['tic'], rec['invert']
    pk = [p for p in rec.get('peaks', []) if not harmonic(p['P'], rec['P1']) and p['sde'] > FLOOR[p['mode']]]
    if not pk:
        return dict(tic=tic, invert=inv, rows=[])
    r = S.T[S.T.tess_id == tic].iloc[0]
    L = data.load(tic); st = data.star(tic)
    L2, _ = S.residual(L, r)
    prepped = periodic.prep(L2, invert=inv, star=st)
    out = []
    for p in pk:
        V = vet.measure(L2, st, p, prepped=prepped, invert=inv)
        res = gates.evaluate(V, st, [], [], CAL2)
        out.append(dict(tic=tic, invert=inv, peak=p, vet=V, verdict=res.verdict, outcomes=[list(o) for o in res.outcomes],
                        harmonic_after_refine=harmonic(V['P'], rec['P1'])))
    out = pipeline.mark_duplicates(out, prepped[0])
    return dict(tic=tic, invert=inv, rows=out)

if __name__ == '__main__':
    recs = [json.loads(l) for f in ('search_real.jsonl', 'search_null.jsonl') for l in open(f)]
    recs = [r for r in recs if 'error' not in r]
    # run in parts while the search finishes (TTS-0083): skip records already vetted, append to a part file
    out = os.environ.get('TRIAGE_OUT', 'triage.jsonl')
    done = set()
    for f in [x for x in os.listdir('.') if x.startswith('triage') and x.endswith('.jsonl')]:
        for l in open(f):
            o = json.loads(l); done.add((o['tic'], o['invert']))
    recs = [r for r in recs if (r['tic'], r['invert']) not in done]
    with Pool(int(os.environ.get('NPROC', '4'))) as p, open(out, 'a') as fh:
        for i, o in enumerate(p.imap_unordered(one, recs)):
            fh.write(json.dumps(jsonable(o)) + '\n'); fh.flush()
    print('TRIAGEDONE')

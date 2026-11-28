"""Which of the deep scorecard's 60 planted planets (tools/scorecard.py deep(), seed 7) did the old spin
measurement reject? Rebuilds the same fakes and runs G1_rot / G1_echo with the spin measured both ways."""
import csv, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates, scorecard
from transit import data, inject, vet
cal = gates.load('periodic_gates', 6); G = {g['id']: g for g in cal['gates']}
null = [int(r['tic']) for r in csv.DictReader(open(scorecard.NULL500))][:100]
rng = np.random.default_rng(7)
truth = [(null[i % len(null)], float(np.exp(rng.uniform(np.log(1.0), np.log(30.0)))), float(rng.uniform(2.0, 6.0))) for i in range(60)]
out = []
for tic, P, rp in truth:
    st = data.star(tic); L = data.load(tic)
    depth = (rp * 6371e3 / (st['rad'] * 6.957e8)) ** 2
    t0 = float(L['t'][0] + rng.uniform(0, P))
    Li = inject.periodic(L, P, t0, 2.0, depth)
    rec = dict(tic=tic, P=P)
    for k, m in (('old', None), ('new', (P, t0, 2.0 / 24))):
        r_, pw = vet.rotation(Li, mask=m)
        o = dict((g, x) for g, x, _, _ in gates.evaluate(dict(P=P, rotP=r_, rotPow=pw), {}, [], [], dict(cal, gates=[G['G1_rot'], G['G1_echo']])).outcomes)
        rec[k] = dict(rotP=r_, rotPow=pw, **o)
    out.append(rec)
json.dump(out, open(os.path.join(HERE, '..', 'data', 'scorecard_inject_spin.json'), 'w'), indent=1)
f = lambda k, g: sum(r[k][g] == 'fail' for r in out)
print(f"60 fakes: old spin G1_rot fail {f('old','G1_rot')}, G1_echo fail {f('old','G1_echo')}; new spin G1_rot fail {f('new','G1_rot')}, G1_echo fail {f('new','G1_echo')}")

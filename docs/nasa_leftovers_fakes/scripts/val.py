import sys, os, json
import numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools')
import gates
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable
import snr_fakes
K, N, NPER, SEED = map(int, sys.argv[1:5])
CAL = gates.load('periodic_gates', 8); CUT = dict(semi=12.0, coherent=14.86)
tics = [int(x) for x in open(os.environ['TICS']).read().split()][K::N]
rng = np.random.default_rng(SEED * 100 + K)
out = open(f"{os.environ['OUT']}_{K}.jsonl", 'a')
for i in range(NPER):
    tic = int(rng.choice(tics))
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        pre = periodic.prep(L, star=st)
        kw, info = snr_fakes.draw(L, st, rng, prepped=pre)
        L2 = inject.transit(L, **kw)
        r = periodic.search(L2, st); P = kw['P']
        hit = None
        for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
            if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2)):
                hit = p; break
        row = dict(tic=tic, P=P, **info, exp_snr=snr_fakes.expected_snr(L, st, kw, prepped=pre), matched=hit is not None)
        row['found'] = bool(hit and hit['sde'] > CUT[hit['mode']])
        if hit is not None:
            V = _vet.measure(L2, st, hit, prepped=periodic.prep(L2, star=st))
            res = gates.evaluate(V, st, [], [], CAL)
            fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
            row.update(fails=fails, sde=hit['sde'], mode=hit['mode'], gates_pass=not fails)
    except ValueError as e:
        row = dict(tic=tic, skipped=str(e))
    except Exception as e:
        row = dict(tic=tic, error=f'{type(e).__name__}: {e}')
    out.write(json.dumps(jsonable(row)) + '\n'); out.flush()

"""TTS-0282: planted fakes (1-4 Earth radii, 0.5-50 d) in this sample's own QLP curves, through the unchanged search + cheap gates
(periodic_gates_v11). python3 s3_inject.py DATA K N NPER SEED -> DATA/inject_K.jsonl"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trials/tools'))
import hunt_kit as hk, gates
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable
D = sys.argv[1]; K, N, NPER, SEED = map(int, sys.argv[2:6])
CAL = gates.load('periodic_gates', 11)
S = pd.read_csv(f'{D}/to_hunt.csv'); ok = {json.loads(l)['tic'] for l in open(f'{D}/search.jsonl') if 'peaks' in l}
S = S[S.tic.isin(ok)]
tics = S.tic.astype(int).tolist()[K::N]
mag = dict(zip(S.tic.astype(int), S.Tmag))
rng = np.random.default_rng(SEED * 100 + K)
out = open(f'{D}/inject_{K}.jsonl', 'a')
for i in range(NPER):
    tic = int(rng.choice(tics))
    try:
        L, src = hk.load(tic); st = data.star(tic, gaia=False)
        rs = st.get('rad'); ms = st.get('mass')
        rs = rs if rs and np.isfinite(rs) else 1.0; ms = ms if ms and np.isfinite(ms) else 1.0
        kw, info = inject.physical_draw(rng, rs, ms, pmin=0.5, pmax=50.0, rp_re=(8.0, 15.0))
        t0 = float(L['t'][0] + rng.uniform(0, kw['P']))
        L2 = inject.transit(L, t0=t0, **kw)
        r = periodic.search(L2, st)
        P = kw['P']; hit = None
        for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
            if any(abs(p['P'] / (P * m) - 1) < 0.01 for m in (0.5, 1, 2)):
                hit = p; break
        row = dict(tic=tic, tmag=mag[tic], t0=t0, rs=rs, ms=ms, **kw, **info, matched=hit is not None)
        if hit is not None:
            prepped = periodic.prep(L2, star=st)
            V = _vet.measure(L2, st, hit, prepped=prepped)
            res = gates.evaluate(V, st, [], [], CAL)
            fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
            row.update(sde=hit['sde'], mode=hit['mode'], fails=fails, gates_pass=not fails)
    except Exception as e:
        row = dict(tic=tic, tmag=mag.get(tic), error=f'{type(e).__name__}: {e}'[:200])
    out.write(json.dumps(jsonable(row), default=str) + '\n'); out.flush()

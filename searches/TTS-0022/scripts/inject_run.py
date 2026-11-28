"""Fake-transit injections on this slice's own light curves: what fraction of planted planets does the
unchanged search + cheap gates (periodic_gates_v5) recover, on QLP light curves?
  python3 inject_run.py K N NPER SEED   -> run/inject_K.jsonl
Each injection: a random star of the slice (process K of N takes every N-th star), planet radius
log-uniform 1-4 Earth radii, period log-uniform 0.5-30 d, random phase, duration for a central transit
of a circular orbit (star mass and radius from the TIC). Depth = (Rp/Rs)^2. Recovered = a peak above
the cutoff (semi 12.0 / coherent 14.86) within 1% of the planted period (or 1/2, 2x); passes = that
peak also passes every cheap gate except G0 (already known).
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trial/tools')
import gates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qlp; qlp.install()
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable

K, N, NPER, SEED = map(int, sys.argv[1:5])
CUT = {'semi': 12.0, 'coherent': 14.86}
CAL = gates.load('periodic_gates', 5)
tics = pd.read_csv('sample.csv').ID.astype(int).tolist()[K::N]
rng = np.random.default_rng(SEED * 100 + K)
os.makedirs('run', exist_ok=True)
out = open(f'run/inject_{K}.jsonl', 'a')
for i in range(NPER):
    tic = int(rng.choice(tics))
    rp = float(10 ** rng.uniform(0, np.log10(4)))
    P = float(10 ** rng.uniform(np.log10(0.5), np.log10(30)))
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        rs = st.get('rad') or 1.0; ms = st.get('mass') or 1.0
        if not np.isfinite(rs): rs = 1.0
        if not np.isfinite(ms): ms = 1.0
        a_rs = 215.03 * (ms * (P / 365.25) ** 2) ** (1 / 3) / rs
        dur_h = P * 24 / np.pi * np.arcsin(min(1.0, 1 / a_rs))
        depth = (rp * 0.009158 / rs) ** 2
        t0 = float(rng.uniform(L['t'][0], L['t'][0] + P))
        L2 = inject.periodic(L, P, t0, dur_h, depth)
        r = periodic.search(L2, st)
        hit = None
        for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
            if p['sde'] <= CUT[p['mode']]: continue
            if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2)):
                hit = p; break
        row = dict(tic=tic, P=P, rp=rp, depth=depth, dur_h=dur_h, t0=t0, recovered=hit is not None)
        if hit is not None:
            prepped = periodic.prep(L2, star=st)
            V = _vet.measure(L2, st, hit, prepped=prepped)
            res = gates.evaluate(V, st, [], [], CAL)
            fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
            row.update(oot_chi2=V.get('oot_chi2'), oot_chi2_red=V.get('oot_chi2_red'), fails=fails, sde=hit['sde'], mode=hit['mode'], gates_pass=not fails, first_fail=fails[0] if fails else None)
    except Exception as e:
        row = dict(tic=tic, P=P, rp=rp, error=f'{type(e).__name__}: {e}')
    out.write(json.dumps(jsonable(row)) + '\n'); out.flush()
    print(K, i, row.get('recovered'), flush=True)

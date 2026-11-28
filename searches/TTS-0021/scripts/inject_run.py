"""Fake ultra-short-period planets planted in this slice's own light curves: what fraction does the unchanged
search (0.2-1.0 d) + cheap gates (periodic_gates_v4) recover?
  CUT_SEMI=<this sample's cutoff> python3 inject_run.py K N NPER SEED   -> run/inject_K.jsonl
Radius log-uniform 0.7-3 Earth radii, period log-uniform 0.2-1.0 d, random phase, central-transit duration of a
circular orbit (TIC mass, radius), depth (Rp/Rs)^2. Skipped if the planted orbit is inside the star
(a/Rs < 1.5). Recovered = a peak above the cutoff within 1% of the planted period (or 1/2, 2x); passes = that peak
also passes every cheap gate except G0 (search statistic, already known)."""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trial/tools')
import gates
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable
K, N, NPER, SEED = map(int, sys.argv[1:5])
CUT = {'semi': float(os.environ['CUT_SEMI']), 'coherent': 14.86}
CAL = gates.load('periodic_gates', 4)
tics = pd.read_csv('searched_ok.csv').ID.astype(int).tolist()[K::N]
rng = np.random.default_rng(SEED * 100 + K)
os.makedirs('run', exist_ok=True)
out = open(f'run/inject_{K}.jsonl', 'a')
i = 0
while i < NPER:
    tic = int(rng.choice(tics))
    rp = float(10 ** rng.uniform(np.log10(0.7), np.log10(3)))
    P = float(10 ** rng.uniform(np.log10(0.2), 0.0))
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        rs = st.get('rad') or 0.5; ms = st.get('mass') or rs
        rs = rs if np.isfinite(rs) else 0.5; ms = ms if np.isfinite(ms) else rs
        a_rs = 215.03 * (ms * (P / 365.25) ** 2) ** (1 / 3) / rs
        if a_rs < 1.5: continue
        dur_h = P * 24 / np.pi * np.arcsin(min(1.0, 1 / a_rs))
        depth = (rp * 0.009158 / rs) ** 2
        t0 = float(rng.uniform(L['t'][0], L['t'][0] + P))
        L2 = inject.periodic(L, P, t0, dur_h, depth)
        r = periodic.search(L2, st, pmin=0.2, pmax=1.0)
        hit = None
        for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
            if p['sde'] <= CUT[p['mode']]: continue
            if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2)):
                hit = p; break
        row = dict(tic=tic, P=P, rp=rp, rs=rs, depth=depth, dur_h=dur_h, t0=t0, recovered=hit is not None)
        if hit is not None:
            V = _vet.measure(L2, st, hit, prepped=periodic.prep(L2, star=st))
            res = gates.evaluate(V, st, [], [], CAL)
            fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
            row.update(fails=fails, sde=hit['sde'], gates_pass=not fails, first_fail=fails[0] if fails else None)
    except Exception as e:
        row = dict(tic=tic, P=P, rp=rp, error=f'{type(e).__name__}: {e}')
    out.write(json.dumps(jsonable(row)) + '\n'); out.flush(); i += 1
    print(K, i, row.get('recovered'), flush=True)

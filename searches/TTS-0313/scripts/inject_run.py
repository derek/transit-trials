"""Realistic fake planets on this sample's own light curves: what fraction does the unchanged search + cheap
gates (periodic_gates_v12) recover?   python3 inject_run.py K N NPER SEED  -> run/inject_K.jsonl
TTS-0116, reused by TTS-0118, TTS-0121, TTS-0128 (seed 128) and TTS-0130 (seed 130), TTS-0141 (seed 141, periodic_gates_v12), TTS-0144 (seed 144), TTS-0147 (seed 147) (red dwarfs near the north ecliptic pole, re-search of planet run 1): inject.physical_draw (limb-darkened,
impact parameter 0-0.9, circular orbit, star radius and mass from the TIC), period log-uniform 1-30 d, planet size
log-uniform 1-4 Earth radii (Earth to sub-Neptune size, the planets red dwarfs host most). The strongest peak within 1% of
the planted period (or 1/2, 2x) is kept whatever its score; "found" (above the sample cutoff) is decided in
analysis; passed = that peak also passes every cheap gate except G0 (already known)."""
import sys, os, json
import numpy as np, pandas as pd
import gates
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable
K, N, NPER, SEED = map(int, sys.argv[1:5])
CAL = gates.load('periodic_gates', 12)
tics = pd.read_csv('sample.csv').ID.astype(int).tolist()[K::N]
rng = np.random.default_rng(SEED * 100 + K)
os.makedirs('run', exist_ok=True)
out = open(f'run/inject_{K}.jsonl', 'a')
for i in range(NPER):
    tic = int(rng.choice(tics))
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        rs = st.get('rad') or 0.4; ms = st.get('mass') or 0.4
        if not np.isfinite(rs): rs = 0.4
        if not np.isfinite(ms): ms = 0.4
        kw, info = inject.physical_draw(rng, rs, ms, pmin=1.0, pmax=30.0, rp_re=(1.0, 4.0), bmax=0.9)
        P = kw['P']; t0 = float(rng.uniform(L['t'][0], L['t'][0] + P))
        L2 = inject.transit(L, t0=t0, **kw)
        r = periodic.search(L2, st)
        hit = None
        for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
            if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2)):
                hit = p; break
        row = dict(tic=tic, P=P, rp=info['rp_re'], depth=info['depth'], dur_h=info['dur_h'], b=kw['b'], t0=t0, matched=hit is not None)
        if hit is not None:
            prepped = periodic.prep(L2, star=st)
            V = _vet.measure(L2, st, hit, prepped=prepped)
            res = gates.evaluate(V, st, [], [], CAL)
            fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
            row.update(fails=fails, sde=hit['sde'], mode=hit['mode'], gates_pass=not fails, first_fail=fails[0] if fails else None)
    except Exception as e:
        row = dict(tic=tic, error=f'{type(e).__name__}: {e}')
    out.write(json.dumps(jsonable(row)) + '\n'); out.flush()
    print(K, i, row.get('matched'), flush=True)

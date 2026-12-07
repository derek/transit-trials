""" TTS-0226: copied from TTS-0223/scripts/inject_run.py unchanged except light curves through tools/hunt_kit.py (TESScut stars).
Realistic fake planets on this sample's own light curves: what fraction does the unchanged search + cheap
gates (periodic_gates_v10) recover?   python3 inject_run.py K N NPER SEED  -> run/inject_K.jsonl
TTS-0149 (NASA leftovers batch 3; copied from TTS-0137, adapted from TTS-0134; seed 2139): inject.physical_draw
(limb-darkened, impact parameter 0-0.9, circular orbit, star radius and mass from the TIC), period log-uniform 0.5-30 d,
planet size log-uniform 1-4 Earth radii; searched over the full default range (0.5-400 d), as the real search. The strongest peak within 1% of
the planted period (or 1/2, 2x) is kept whatever its score; "found" (above the sample cutoff) is decided in
analysis; passed = that peak also passes every cheap gate except G0 (already known)."""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
import numpy as np, pandas as pd
import gates
from transit import data, periodic, inject, vet as _vet
from transit.outcome import jsonable
K, N, NPER, SEED = map(int, sys.argv[1:5])
PMIN, PMAX = 0.5, 30.0   # planted periods only
CAL = gates.load('periodic_gates', 10)
tics = pd.read_csv('sample.csv').tic.astype(int).tolist()[K::N]
rng = np.random.default_rng(SEED * 100 + K)
os.makedirs('run', exist_ok=True)
out = open(f'run/inject_{K}.jsonl', 'a')
for i in range(NPER):
    tic = int(rng.choice(tics))
    try:
        with hk.loader_for_pipeline('data/tesscut_lc'): L = data.load(tic)
        st = data.star(tic, gaia=False)
        rs = st.get('rad') or 1.0; ms = st.get('mass') or 1.0
        if not np.isfinite(rs): rs = 1.0
        if not np.isfinite(ms): ms = 1.0
        kw, info = inject.physical_draw(rng, rs, ms, pmin=PMIN, pmax=PMAX, rp_re=(1.0, 4.0), bmax=0.9)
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

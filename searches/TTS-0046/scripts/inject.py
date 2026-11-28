"""Plant fake heartbeat flashes (Kumar et al. 1995 tidal-distortion shape on an eccentric orbit) into real
light curves of sample stars and run the same search + gates. usage: python3 inject.py sample.csv out.jsonl k/n
Each fake: P 2-30 d (log-uniform), e 0.3-0.7, inclination 30-80 deg, argument of periastron 0-360 deg,
peak-to-peak amplitude 200-3000 ppm (log-uniform). Seed 23; 2 fakes per star on 12 stars."""
import sys, json, os, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trial/tools')
from transit import data, periodic, pipeline, vet as _vet
import gates
CAL = gates.load('periodic_gates', 6)
STAR = dict(rad=2.0, mass=2.0, teff=float('nan'))
NA = ('G3_size', 'G4_dur', 'G0b_known', 'G0b_tce')

def kepler_E(M, e):
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def heartbeat(t, P, t_peri, e, inc, w, amp):
    M = 2 * np.pi * (((t - t_peri) / P) % 1.0)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    s = (1 - 3 * np.sin(inc) ** 2 * np.sin(nu + w) ** 2) / r ** 3
    s = s - np.median(s)
    return amp * s / (s.max() - s.min())

tics = pd.read_csv(sys.argv[1]).TIC.astype(int).tolist()
rng = np.random.default_rng(23)
pick = rng.choice(tics, 12, replace=False)
fakes = [dict(tic=int(t), P=float(np.exp(rng.uniform(np.log(2), np.log(30)))), e=float(rng.uniform(0.3, 0.7)),
              inc=float(np.radians(rng.uniform(30, 80))), w=float(rng.uniform(0, 2 * np.pi)),
              amp=float(np.exp(rng.uniform(np.log(200e-6), np.log(3000e-6)))), phase=float(rng.uniform()))
         for t in pick for _ in range(2)]
k, n = map(int, sys.argv[3].split('/'))
out = sys.argv[2]
with open(out, 'a') as fh:
    for i, F in enumerate(fakes):
        if i % n != k: continue
        try:
            L = data.load(F['tic'])
            t = L['t']; tp = np.nanmin(t) + F['phase'] * F['P']
            L['f'] = L['f'] * (1 + heartbeat(t, F['P'], tp, F['e'], F['inc'], F['w'], F['amp']))
            pp = periodic.prep(L, invert=True, star=STAR, derotate=False)
            r = periodic.search(L, STAR, invert=True, pmin=1.0, pmax=40.0, prepped=pp)
            hit = [p for p in r['peaks'] if any(abs(p['P'] * m / F['P'] - 1) < 0.002 for m in (1, 2, 0.5))]
            res = dict(found=False)
            if hit:
                p = max(hit, key=lambda p: p['sde'])
                st = data.star(F['tic'], gaia=False)
                pv = periodic.prep(L, invert=True, star=st)
                V = _vet.measure(L, st, p, prepped=pv, invert=True)
                o = gates.evaluate(V, st, [], [], CAL)
                ok = all(x[1] == 'pass' for x in o.outcomes if not x[0].startswith('G0') and x[0] not in NA)
                ff = next((x[0] for x in o.outcomes if x[1] != 'pass' and not x[0].startswith('G0') and x[0] not in NA), None)
                res = dict(found=True, sde=p['sde'], mode=p['mode'], Pfound=p['P'], gates_ok=ok, first_fail=ff,
                           outcomes=[list(x) for x in o.outcomes])
        except Exception as ex:
            res = dict(error=f'{type(ex).__name__}: {ex}'[:200])
        fh.write(json.dumps({**F, **res}, default=float) + '\n'); fh.flush()

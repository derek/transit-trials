"""TTS-0220: is the 16.037 d signal really a 32.07 d one? Per-dip depths from the same cleaned light curve DIPLO
vets (periodic.prep), box depth inside +-dur/2 against the local level within 3 dur, for odd and even cycle numbers.
Also the same on 3 decoy phases (signal shifted by 0.25, 0.5, 0.75 of a cycle) as a control.
  python3 scripts/oddeven2p.py -> data/oddeven2p.json"""
import json, numpy as np
from transit import data, periodic
from transit.outcome import jsonable
TIC = 230396132
V = json.load(open('data/retriage.json'))['new'][0]['vet']
L = data.load(TIC); st = data.star(TIC)
t, f, sd, _ = periodic.prep(L, star=st)
P, dur = V['P'], V['dur_h'] / 24
def events(t0):
    n = np.round((t - t0) / P); ph = t - t0 - n * P
    rows = []
    for k in np.unique(n):
        m = n == k; inn = m & (np.abs(ph) < dur / 2); out = m & (np.abs(ph) > dur) & (np.abs(ph) < 3 * dur)
        if inn.sum() >= 3 and out.sum() >= 6:
            d = np.median(f[out]) - np.mean(f[inn]); e = np.std(f[out]) / np.sqrt(inn.sum())
            rows.append(dict(n=int(k), t=float(t0 + k * P), depth_ppm=d * 1e6, err_ppm=e * 1e6, npts=int(inn.sum())))
    return rows
def summ(rows):
    out = {}
    for par in (0, 1):
        r = [x for x in rows if x['n'] % 2 == par]
        if not r: continue
        w = np.array([1 / x['err_ppm'] ** 2 for x in r]); d = np.array([x['depth_ppm'] for x in r])
        out['even' if par == 0 else 'odd'] = dict(n=len(r), mean_ppm=float((w * d).sum() / w.sum()), err_ppm=float(w.sum() ** -0.5),
                                                  median_ppm=float(np.median(d)), n_above_2sigma=int(sum(x['depth_ppm'] > 2 * x['err_ppm'] for x in r)))
    if 'even' in out and 'odd' in out:
        out['diff_sigma'] = (out['even']['mean_ppm'] - out['odd']['mean_ppm']) / np.hypot(out['even']['err_ppm'], out['odd']['err_ppm'])
    return out
res = dict(tic=TIC, P=P, t0=V['t0'], dur_h=V['dur_h'], signal=summ(events(V['t0'])), events=events(V['t0']),
           decoys={str(s): summ(events(V['t0'] + s * P)) for s in (0.25, 0.5, 0.75)})
json.dump(jsonable(res), open('data/oddeven2p.json', 'w'), indent=1)
print(json.dumps(jsonable(dict(signal=res['signal'], decoys=res['decoys'])), indent=1))
for e in res['events']: print(e)

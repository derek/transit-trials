"""Up/down asymmetry check for every triaged signal (real brightening run, dip null, and fakes).
A heartbeat is lopsided: its flash is stronger than any dip at the same period. Pulsation, starspots and
ellipsoidal (egg-shaped) stars are close to symmetric, so their brightening and dip folds are about equal.
  own SNR  = mean box signal at the signal's own phase, in its own sign (flash for the real run)
  opp SNR  = strongest box of the OPPOSITE sign at any phase, same period and duration
  ratio    = own / max(opp, 1)
Same light-curve prep as the search (periodic.prep, derotate=False, fixed 2 Rsun / 2 Msun star).
usage: python3 asym.py tri_files out.jsonl k/n   |   python3 asym.py --inject inject.jsonl out.jsonl
"""
import sys, json, os, numpy as np
sys.path.insert(0, '/home/user/transit-trial/tools')
from transit import data, periodic
STAR = dict(rad=2.0, mass=2.0, teff=float('nan'))


def kepler_E(M, e):
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def heartbeat(t, P, t_peri, e, inc, w, amp):      # same as inject.py
    M = 2 * np.pi * (((t - t_peri) / P) % 1.0)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    s = (1 - 3 * np.sin(inc) ** 2 * np.sin(nu + w) ** 2) / r ** 3
    s = s - np.median(s)
    return amp * s / (s.max() - s.min())


def box_snr(t, y, sd, P, t0, dur):
    """y is in 'dip' sign (signal = positive depth = below 1). Returns (own SNR at t0, best SNR over all phases)."""
    ph = ((t - t0) / P) % 1.0
    w = dur / P
    own = np.abs(((ph + 0.5) % 1.0) - 0.5) < w / 2
    d = lambda m: (1 - np.mean(y[m])) / (sd / np.sqrt(m.sum())) if m.sum() > 3 else np.nan
    centres = np.arange(0, 1, max(w / 3, 1e-3))
    best = np.nanmax([d(np.abs(((ph - c + 0.5) % 1.0) - 0.5) < w / 2) for c in centres])
    return d(own), best


def measure(L, P, t0, dur, own_is_flash):
    t1, y1, sd1, _ = periodic.prep(L, invert=own_is_flash, star=STAR, derotate=False)       # own sign
    t2, y2, sd2, _ = periodic.prep(L, invert=not own_is_flash, star=STAR, derotate=False)   # opposite sign
    own, _ = box_snr(t1, y1, sd1, P, t0, dur)
    _, opp = box_snr(t2, y2, sd2, P, t0, dur)
    return dict(own_snr=float(own), opp_snr=float(opp), asym=float(own / max(opp, 1.0)))


if __name__ == '__main__':
    if sys.argv[1] == '--inject':
        with open(sys.argv[3], 'a') as fh:
            for l in open(sys.argv[2]):
                F = json.loads(l)
                if not F.get('found'):
                    continue
                L = data.load(F['tic']); t = L['t']; tp = np.nanmin(t) + F['phase'] * F['P']
                L['f'] = L['f'] * (1 + heartbeat(t, F['P'], tp, F['e'], F['inc'], F['w'], F['amp']))
                # find t0 of the found flash with the search's own box
                pp = periodic.prep(L, invert=True, star=STAR, derotate=False)
                r = periodic.search(L, STAR, invert=True, pmin=F['Pfound'] * 0.999, pmax=F['Pfound'] * 1.001, prepped=pp)
                p = max(r['peaks'], key=lambda p: p['sde'])
                fh.write(json.dumps({**F, **measure(L, p['P'], p['t0'], p['dur'], True)}, default=float) + '\n'); fh.flush()
        sys.exit()
    files, out = sys.argv[1].split(','), sys.argv[2]
    k, n = map(int, sys.argv[3].split('/'))
    stars = sorted([json.loads(l) for f in files for l in open(f)], key=lambda s: s['tic'])[k::n]
    with open(out, 'a') as fh:
        for s in stars:
            rows = [r for r in s['rows'] if 'outcomes' in r]
            if not rows:
                continue
            try:
                L = data.load(s['tic'])
            except Exception as e:
                fh.write(json.dumps(dict(tic=s['tic'], mode=s['mode'], error=str(e)[:200])) + '\n'); continue
            for r in rows:
                v = r['vet']
                m = measure(L, v['P'], v['t0'], v['dur_h'] / 24, s['mode'] == 'bright')
                fh.write(json.dumps(dict(tic=s['tic'], mode=s['mode'], P=v['P'], sde=r['peak']['sde'], **m), default=float) + '\n')
            fh.flush()

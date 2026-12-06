"""For every star with a fold signal at Gaia's period or a simple fraction/multiple (ratio from data/numbers.json),
refine the period, then: primary depth at P, odd/even depths at P, depth at phase 0.5 of P (secondary), and the same at 2P
(an eclipsing pair with Gaia's period half the true one shows unequal A/B at 2P). Box width = best of 5 widths. Real and
upside-down (the upside-down numbers say how much this measurement finds in noise)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
CASES = [  # (tic, Gaia-TROI id, Gaia period, ratio at which the dip sits)
 (138906428,'01046',2.45387,1),(26971442,'00870',3.27955,1),(244352837,'00907',4.20539,1),
 (193271278,'01161',6.52316,1/3),(344947332,'00937',10.45151,1/2),(167671107,'01114',3.70069,1)]
def stats(t, f, c, P, hw, ph=0.0):
    d = np.abs(((t - c) / P - ph + 0.5) % 1 - 0.5) * P < hw
    n = int(d.sum())
    if n < 10: return None
    return dict(n=n, dep=(1 - np.median(f[d])) * 1e6, err=np.std(f[~d]) / np.sqrt(n) * 1e6)
out = []
for tic, gid, gP, k in CASES:
    L, src = S.load(tic); st = data.star(tic, gaia=False)
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st)
        P0 = gP * k; best = None
        for P in np.linspace(P0 * 0.985, P0 * 1.015, 301):
            for hw in (0.02, 0.04, 0.07, 0.1, 0.15):
                for c in np.linspace(t.min(), t.min() + P, 120, endpoint=False):
                    s = stats(t, f, c, P, hw)
                    if s and (best is None or s['dep'] / s['err'] > best[0]): best = (s['dep'] / s['err'], P, c, hw, s)
        snr, P, c, hw, s = best
        r = dict(tic=tic, gaia=gid, inverted=inv, gaiaP=gP, ratio=k, P=P, hw_d=hw, snr=snr, dep=s['dep'], n=s['n'], span=float(t.max() - t.min()))
        n = np.round((t - c) / P).astype(int); d = np.abs((t - c) - n * P) < hw
        for par, nm in ((0, 'even'), (1, 'odd')):
            m = d & (n % 2 == par)
            r[nm] = (float((1 - np.median(f[m])) * 1e6), float(np.std(f[~d]) / np.sqrt(max(m.sum(), 1)) * 1e6), int(m.sum())) if m.sum() >= 5 else None
        sec = stats(t, f, c, P, hw, 0.5); r['sec_at_P'] = (sec['dep'], sec['err'], sec['n']) if sec else None
        out.append(r); print(json.dumps({k_: (round(v, 4) if isinstance(v, float) else v) for k_, v in r.items()}), flush=True)
json.dump(out, open('data/eb_checks.json', 'w'), indent=1)

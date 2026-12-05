"""Gaia-TROI-00937 (TIC 344947332): SPOC covers only one 26-day stretch. Add MIT QLP curves (other sectors) and look at
each event near Gaia's 10.45151 d: depth per event, odd/even, secondary, real vs upside down."""
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
from transit import periodic, data
import lccache, s02_search as S
tic = 344947332; gP = 10.45151
res = {}
for src in ('spoc', 'qlp'):
    try:
        if src == 'spoc': L, _ = S.load(tic)
        else:
            d = lccache.lightcurve(tic, 'qlp') if hasattr(lccache, 'lightcurve') else data.lc.lightcurve(tic, 'qlp')
            L = data.from_bundle(S.to_spoc(d))
        st = data.star(tic, gaia=False)
    except Exception as e: print(src, 'ERR', type(e).__name__, str(e)[:100]); continue
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st); print(src, 'inv' if inv else 'real', len(t), 'span', round(t.max()-t.min(),1), 'sectors', sorted(set(np.floor(t/27).astype(int))) if False else '')
        best = None
        for P in np.linspace(gP*0.995, gP*1.005, 201):
            for hw in (0.05, 0.1):
                for c in np.linspace(t.min(), t.min()+P, 150, endpoint=False):
                    d = np.abs(((t-c)/P+0.5)%1-0.5)*P < hw; n = d.sum()
                    if n < 10: continue
                    dep = 1-np.median(f[d]); s = dep/(np.std(f[~d])/np.sqrt(n))
                    if best is None or s > best[0]: best = (s, P, c, hw, dep, n)
        s, P, c, hw, dep, n = best
        k = np.round((t-c)/P).astype(int); d = np.abs((t-c)-k*P) < hw
        ev = {int(j): (int((d&(k==j)).sum()), round(float((1-np.median(f[d&(k==j)]))*1e6))) for j in sorted(set(k[d])) if (d&(k==j)).sum() >= 5}
        sec = np.abs(((t-c)/P-0.5+0.5)%1-0.5)*P < hw
        print(src, 'inv' if inv else 'real', 'best P %.4f snr %.1f depth %.0f ppm n %d hw %.2f' % (P, s, dep*1e6, n, hw), 'events', len(ev), ev)
        print('   secondary (phase 0.5) depth ppm', round((1-np.median(f[sec]))*1e6) if sec.sum()>=10 else None, 'n', int(sec.sum()))
        res[f'{src}_{"inv" if inv else "real"}'] = dict(P=P, snr=s, dep=dep*1e6, n=int(n), events=ev)
json.dump(res, open('data/s08_00937.json', 'w'), indent=1)

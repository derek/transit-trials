"""Step 1: the eclipsing pair alone (third star massless), fitted to the eclipse windows of sectors 29-33 and
61-64, where the timing offset changes by less than 2 minutes within each group. Gives the starting shape
(radii, tilt, light ratio) for everything after.  Output: $T3_WORK/inner.json"""
from common import *
z = np.load(WORK+'/windows.npz'); P, T0 = float(z['P']), float(z['T0']); k = round((2680-T0)/P)
p = dict(m1=1.25, m2=1.15, m3=1e-6, P1=P, Tc1=T0+k*P, h1=0.0, k1=0.1, i1=84., P2=623., Tp2=2600., h2=0., k2=0.1, i2=90., O2=0.,
         R1=1.6, R2=1.6, fr=1.0, l3=0.1)
sel = np.isin(m.sec[m.w], [29, 30, 31, 32, 33])
m.t, m.f, m.e, m.w = [a[sel] for a in FULL]
nl = lambda q: prior(q, light=False)
t0 = time.time()
for it in range(3):
    p, r = fit(p, ['Tc1', 'h1', 'k1', 'i1', 'R1', 'R2', 'fr', 'l3', 'm1', 'm2'], prior=nl, max_nfev=200)
    print(it, round(2*r.cost, 1), sel.sum(), {k: round(v, 5) for k, v in p.items() if k in ('Tc1', 'h1', 'k1', 'i1', 'R1', 'R2', 'fr', 'l3', 'm1', 'm2')}, round(time.time()-t0), flush=True)
json.dump(p, open(WORK+'/inner.json', 'w'), indent=1)

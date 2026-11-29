"""Step 2: global search for the outer orbit with a cheap stand-in for the full model. Each eclipse window is
timed by sliding the step-1 pair model (inner.json) across it; the N-body model's predicted mid-eclipse times
(photodyn conj) are then fitted to those times from many random outer orbits.
Usage: search.py <first seed> <number of seeds>.  Output: $T3_WORK/search_<seed>.json, $T3_WORK/window_times.csv"""
from common import *
from multiprocessing import Pool
import pandas as pd
p0 = json.load(open(WORK+'/inner.json')); q0 = [p0[n] for n in N]
def time_windows():
    fn = WORK+'/window_times.csv'
    if os.path.exists(fn): return pd.read_csv(fn)
    # one model eclipse shape per eclipse kind on a fine grid (the pair alone does not change shape), then slide it
    tc0 = m.conj(q0)[0]; tpl = {}
    for ty in (0, 1):
        j = int(np.where(m.typ == ty)[0][len(m.cen)//4]); g = np.linspace(-0.2, 0.2, 4001)
        tpl[ty] = (g, m.flux(q0, t=tc0[j]+g, w=np.full(len(g), j)))
    rows = []
    for j in range(len(m.cen)):
        w = m.w == j; t, f, e = m.t[w], m.f[w], m.e[w]; g, fl = tpl[int(m.typ[j])]
        sh = np.arange(-15, 15.01, 0.25)/1440
        c = np.array([np.sum(((f-np.interp(t-tc0[j]-s, g, fl))/e)**2) for s in sh]); i = int(np.argmin(c))
        if 2 <= i < len(sh)-2:
            a, b, cc = np.polyfit(sh[i-2:i+3], c[i-2:i+3], 2); s0 = -b/(2*a); err = np.sqrt(2/a) if a > 0 else np.nan
        else: s0, err = np.nan, np.nan
        rows.append(dict(j=j, typ=int(m.typ[j]), sec=int(m.sec[j]), cen=m.cen[j], shift=s0, err=err, chi2min=c[i], n=len(t)))
    d = pd.DataFrame(rows); d.to_csv(fn, index=False); return d
W = time_windows()
# conj() returns the model's observed-frame mid-eclipse time for every window; measured time = model(q0) time + shift
T_q0 = m.conj(q0)[0]; tmeas = T_q0+W['shift'].values; emeas = W['err'].values*np.sqrt(np.maximum(W.chi2min/(W.n-2), 1))
ok = np.isfinite(tmeas) & np.isfinite(emeas)
FREE = ['m3', 'P1', 'Tc1', 'P2', 'Tp2', 'h2', 'k2', 'i2', 'O2']
def res(x):
    p = dict(p0); p.update(zip(FREE, x))
    try: to = m.conj([p[n] for n in N])[0]
    except Exception: return np.full(ok.sum(), 1e3)
    r = (to[ok]-tmeas[ok])/emeas[ok]; r[~np.isfinite(r)] = 1e3; return r
SCx = np.array([SC[f] for f in FREE]); LOx = np.array([LO[f] for f in FREE]); HIx = np.array([HI[f] for f in FREE])
def one(seed):
    rng = np.random.default_rng(seed); p = random_outer(p0, rng); x0 = np.array([p[f] for f in FREE]); t0 = time.time()
    try:
        u = x0/SCx
        for it in range(3):
            r = least_squares(lambda u: res(u*SCx), u, bounds=(LOx/SCx, HIx/SCx), diff_step=1e-3, max_nfev=400, ftol=1e-10, xtol=1e-11); u = r.x
        x = r.x*SCx; return dict(seed=seed, chi2=float(2*r.cost), x=dict(zip(FREE, x.tolist())), start=dict(zip(FREE, x0.tolist())), nfev=int(r.nfev), sec=time.time()-t0)
    except Exception as ex: return dict(seed=seed, chi2=1e99, err=repr(ex))
if __name__ == '__main__':
    s0, ns = int(sys.argv[1]), int(sys.argv[2]); out = []
    print('timed windows', ok.sum(), 'median error (min)', np.median(emeas[ok])*1440, flush=True)
    with Pool(4) as pool:
        for r in pool.imap_unordered(one, range(s0, s0+ns)):
            out.append(r); x = r.get('x', {})
            print(r['seed'], round(r['chi2'], 1), {k: round(v, 3) for k, v in x.items() if k in ('m3', 'P2', 'i2', 'O2', 'h2', 'k2')}, round(r.get('sec', 0)), flush=True)
    json.dump(out, open(WORK+f'/search_{s0}.json', 'w'), indent=1)

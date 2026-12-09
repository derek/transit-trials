"""Errors and controls for the direct timing-orbit fit. argv: npz label.
 - bootstrap: resample passes with replacement, redo the whole (i, Omega) grid + linear k (150 copies);
 - shuffle null: single-star residuals shuffled among passes (scan geometry kept), add back, redo the fit (200 copies);
 - decoy orbits: same shape and size but a random timing phase T_peri (200 copies), as TTS-0168 did;
 - each copy reports delta chi2 = single-star chi2 - best timing-model chi2 and the fitted k."""
import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
here = os.getcwd(); os.chdir('/home/user/transit-trials/searches/TTS-0168/scripts'); sys.path.insert(0, '.')
import s01_fit as T
os.chdir(here)
D0 = dict(np.load(sys.argv[1])); label = sys.argv[2]
INC = np.radians(np.linspace(20, 90, 29)); OM = np.radians(np.linspace(0, 360, 36, endpoint=False))
def fit(d, tp=None):
    tb = d['t'] + 2455197.5 - 2457000.0; tr = float(np.mean(d['t'])); tt = d['t'] - tr
    s, c = np.sin(d['psi']), np.cos(d['psi']); w = 1/d['sig']
    base = np.vstack([s, c, s*tt, c*tt, d['f_al']]).T
    def solve(M):
        Mw = M*w[:, None]; yw = d['w']*w; b, *_ = np.linalg.lstsq(Mw, yw, rcond=None); r = yw - Mw@b; return float(r@r), b
    chi0, b0 = solve(base)
    u, rr = T.orbit_unit(tb, T.P_D, T.E, T.W, T.TP if tp is None else tp)
    best = None
    for inc in INC:
        try: m3, a = T.masses(inc, 1.9, T.A_MIN*T.C_AU_MIN)
        except ValueError: continue
        for Om in OM:
            N = a*rr*(np.cos(Om)*np.cos(u) - np.sin(Om)*np.sin(u)*np.cos(inc)); E = a*rr*(np.sin(Om)*np.cos(u) + np.cos(Om)*np.sin(u)*np.cos(inc))
            chi, b = solve(np.hstack([base, ((s*E + c*N)*T.PLX)[:, None]]))
            if best is None or chi < best[0]: best = (chi, abs(float(b[5])), float(np.degrees(inc)), m3)
    return chi0, best
n = len(D0['t'])
def boot(seed):
    idx = np.sort(np.random.default_rng(seed).integers(0, n, n)); d = {k: v[idx] for k, v in D0.items()}
    c0, b = fit(d); return [c0-b[0], b[1], b[2], b[3]]
def null(seed):
    r = np.random.default_rng(seed)
    s, c = np.sin(D0['psi']), np.cos(D0['psi']); tt = D0['t']-np.mean(D0['t']); w = 1/D0['sig']
    M = np.vstack([s, c, s*tt, c*tt, D0['f_al']]).T; b, *_ = np.linalg.lstsq(M*w[:, None], D0['w']*w, rcond=None)
    res = D0['w'] - M@b; p = r.permutation(n); d = dict(D0); d['w'] = M@b + res[p]
    c0, bb = fit(d); return [c0-bb[0], bb[1]]
def decoy(seed):
    tp = T.TP + np.random.default_rng(seed).uniform(0, T.P_D)
    c0, b = fit(D0, tp); return [c0-b[0], b[1]]
if __name__ == '__main__':
    c0, b = fit(D0); real = [c0-b[0], b[1], b[2], b[3]]
    with Pool(4) as p:
        B = np.array(p.map(boot, range(100, 250))); N = np.array(p.map(null, range(300, 500))); Dc = np.array(p.map(decoy, range(600, 800)))
    pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 50, 97.5)]
    wil = lambda k, n_: (lambda z, ph: ((ph + z*z/(2*n_) - z*np.sqrt(ph*(1-ph)/n_ + z*z/(4*n_*n_)))/(1+z*z/n_), (ph + z*z/(2*n_) + z*np.sqrt(ph*(1-ph)/n_ + z*z/(4*n_*n_)))/(1+z*z/n_)))(1.96, k/n_)
    ge = lambda X: int((X[:, 0] >= real[0]).sum())
    out = dict(label=label, n_pass=n, real_dchi2=real[0], real_abs_k=real[1], real_inc=real[2], real_m3=real[3], coarse_grid='29 tilts x 36 nodes',
               boot_n=len(B), boot_abs_k=pct(B[:, 1]), boot_dchi2=pct(B[:, 0]), boot_inc=pct(B[:, 2]),
               null_n=len(N), null_dchi2_max=float(N[:, 0].max()), null_dchi2_median=float(np.median(N[:, 0])), null_ge_real=ge(N),
               decoy_n=len(Dc), decoy_dchi2_median=float(np.median(Dc[:, 0])), decoy_dchi2_max=float(Dc[:, 0].max()), decoy_ge_real=ge(Dc),
               decoy_ge_real_wilson95=[float(x) for x in wil(ge(Dc), len(Dc))], decoy_abs_k=pct(Dc[:, 1]))
    out['decoy_absk_ge_real']=int((Dc[:,1]>=real[1]).sum()); out['decoy_both_ge_real']=int(((Dc[:,0]>=real[0])&(Dc[:,1]>=real[1])).sum())
    np.savez('../data/copies_%s.npz' % label, boot=B, null=N, decoy=Dc)
    json.dump(out, open('../data/controls_%s.json' % label, 'w'), indent=1); print(json.dumps(out, indent=1))

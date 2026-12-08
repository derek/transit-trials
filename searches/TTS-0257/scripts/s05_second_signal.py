"""TTS-0257 s05: is there a second orbit in the per-pass positions? Star A (after its 15.7 d orbit) and star B (after its outer orbit,
2196 d fit with the 3 worst passes dropped, and the jitter-weighted 1266 d fit). Scan circular second orbits 5-1500 d;
shuffled-residual controls; injection of a 16.5 d orbit of the size Gaia's mass limit implies for B.
Usage: python3 s05_second_signal.py"""
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mo
from multiprocessing import Pool
rng0 = 20261208
def load(name, mode):
    d = dict(np.load(f'data/passes_{name}.npz'))
    if mode == 'drop3':
        P0 = 1725.86; tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P0, tr); r = d['w'] - mo.design(d, [(P0, e, tp)], tr) @ b
        d = {k: v[np.abs(r) < 2.0] for k, v in d.items()}
    if mode == 'jitter': d['sig'] = np.sqrt(d['sig'] ** 2 + 0.8 ** 2)
    return d
CASES = {'A': ('A', 'ccd', 15.7047), 'B_drop3': ('B', 'drop3', 2195.85), 'B_jitter': ('B', 'jitter', 1266.26)}
GRID = np.exp(np.linspace(np.log(5), np.log(1500), 400))
def first_orbit(d, P):
    tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P, tr); return tr, (P, e, tp), chi
def scan(d, tr, orb1, chi1):
    return [chi1 - mo.lin(d, [orb1, (P, 0.0, 0.0)], tr)[0] for P in GRID]
def job(args):
    key, seed = args; name, mode, P = CASES[key]; d = load(name, mode); tr, orb1, chi1 = first_orbit(d, P)
    rng = np.random.default_rng(seed); M = mo.design(d, [orb1], tr); chi, b = mo.lin(d, [orb1], tr); m = M @ b; r = (d['w'] - m) / d['sig']
    c = dict(d); c['w'] = m + rng.permutation(r) * d['sig']        # shuffled residuals, same geometry
    return max(scan(c, tr, orb1, mo.lin(c, [orb1], tr)[0]))
if __name__ == '__main__':
    out = {}
    with Pool(4) as p:
        for key, (name, mode, P) in CASES.items():
            d = load(name, mode); tr, orb1, chi1 = first_orbit(d, P); dc = scan(d, tr, orb1, chi1); i = int(np.argmax(dc))
            sh = p.map(job, [(key, rng0 + s) for s in range(60)])
            out[key] = dict(n=len(d['t']), first_orbit=dict(P=P, e=orb1[1], chi2=chi1), best_second_P=float(GRID[i]), best_second_dchi2=float(dc[i]),
                            shuffle_max=float(max(sh)), shuffle_p95=float(np.percentile(sh, 95)), beats_every_shuffle=bool(dc[i] > max(sh)),
                            dchi2_at_16p52=float(dc[int(np.argmin(abs(GRID - 16.52)))]))
            print(key, json.dumps(out[key]))
        # injection: 16.52 d orbit, e=0.5, random orientation, amplitude a0 (mas); success = dchi2 at the right period beats shuffle p95 for that star
        for key in ('B_drop3', 'A'):
            name, mode, P = CASES[key]; d = load(name, mode); tr, orb1, chi1 = first_orbit(d, P); rng = np.random.default_rng(5)
            M = mo.design(d, [orb1], tr); chi, b = mo.lin(d, [orb1], tr); base = M @ b; res = d['w'] - base
            thr = out[key]['shuffle_p95']; rows = []
            for a0 in (0.02, 0.044, 0.1, 0.2, 0.4):
                hit = 0; n = 40
                for k in range(n):
                    e = 0.5; om, Om, inc = rng.uniform(0, 2*np.pi), rng.uniform(0, 2*np.pi), np.arccos(rng.uniform(-1, 1)); tp = rng.uniform(0, 16.52)
                    A = a0*(np.cos(om)*np.cos(Om)-np.sin(om)*np.sin(Om)*np.cos(inc)); B = a0*(np.cos(om)*np.sin(Om)+np.sin(om)*np.cos(Om)*np.cos(inc))
                    F = -a0*(np.sin(om)*np.cos(Om)+np.cos(om)*np.sin(Om)*np.cos(inc)); Gc = -a0*(np.sin(om)*np.sin(Om)-np.cos(om)*np.cos(Om)*np.cos(inc))
                    inj = mo.design(d, [(16.52, e, tp)], tr)[:, 5:] @ np.array([A, B, F, Gc]); c = dict(d); c['w'] = d['w'] + inj
                    chi_a = mo.lin(c, [orb1], tr)[0]
                    best = max(chi_a - mo.lin(c, [orb1, (P2, 0.0, 0.0)], tr)[0] for P2 in np.linspace(16.3, 16.75, 15))
                    hit += best > thr
                rows.append(dict(a0_mas=a0, found=hit, of=n))
            out[key]['injection_16p52d'] = rows; print(key, 'injection', rows)
    json.dump(out, open('data/second_signal.json', 'w'), indent=1)

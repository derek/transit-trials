"""Known answer: plant a timing-orbit signal (tilt 60, node 120, k = +0.10 and 0.00) into Trinity's own scan geometry with
noise from shuffled single-star residuals, then refit with the s03 recipe. Does the fit give back the planted |k| and tilt?"""
import sys, json, numpy as np
sys.argv = ['x', '../data/trinity_pass.npz', 'inj']
import s03_controls as S
T, D0, n = S.T, S.D0, S.n
tb = D0['t'] + 2455197.5 - 2457000.0; s, c = np.sin(D0['psi']), np.cos(D0['psi']); tt = D0['t'] - D0['t'].mean(); w = 1/D0['sig']
M = np.vstack([s, c, s*tt, c*tt, D0['f_al']]).T; b, *_ = np.linalg.lstsq(M*w[:, None], D0['w']*w, rcond=None); res = D0['w'] - M@b
inc, Om = np.radians(60.0), np.radians(120.0)
m3, a = T.masses(inc, 1.9, T.A_MIN*T.C_AU_MIN); u, rr = T.orbit_unit(tb, T.P_D, T.E, T.W, T.TP)
N = a*rr*(np.cos(Om)*np.cos(u) - np.sin(Om)*np.sin(u)*np.cos(inc)); E = a*rr*(np.sin(Om)*np.cos(u) + np.cos(Om)*np.sin(u)*np.cos(inc)); col = (s*E + c*N)*T.PLX
out = {}
for k in (0.10, 0.0):
    r = []
    for seed in range(40):
        d = dict(D0); d['w'] = M@b*0 + k*col + res[np.random.default_rng(seed).permutation(n)]
        c0, bb = S.fit(d); r.append([c0-bb[0], bb[1], bb[2]])
    r = np.array(r); out['k=%.2f' % k] = dict(n=len(r), found_abs_k=[float(np.percentile(r[:, 1], q)) for q in (2.5, 50, 97.5)], found_tilt=[float(np.percentile(r[:, 2], q)) for q in (2.5, 50, 97.5)], dchi2_median=float(np.median(r[:, 0])))
json.dump(out, open('../data/injection.json', 'w'), indent=1); print(json.dumps(out, indent=1))

"""Error bars at the main fit from a central-difference Jacobian (all 18 parameters; l3 at its lower bound 0 is
held fixed and quoted as an upper limit by fit_l3.py), scaled by the reduced chi2.
Output: ../data/best_fit_errors.json (overwrites best.py's Jacobian errors)."""
from common import *
p = json.load(open(BEST)); base = np.array([p[n] for n in N]); free = [n for n in N if n != 'l3']
STEP = dict(m1=2e-3, m2=2e-3, m3=2e-3, P1=2e-8, Tc1=2e-6, h1=2e-4, k1=2e-4, i1=2e-3, P2=0.02, Tp2=0.05, h2=1e-3, k2=1e-3, i2=0.05, O2=0.05, R1=1e-3, R2=1e-3, fr=1e-3)
def R(q): return np.concatenate([m.resid(q), pr(q)])
r0 = R(base); J = []
for n in free:
    i = N.index(n); a = base.copy(); b = base.copy(); a[i] += STEP[n]; b[i] -= STEP[n]
    J.append((R(a)-R(b))/(2*STEP[n]))
J = np.array(J).T; nd = len(m.t); c2 = float(np.sum(m.resid(base)**2)); chi2r = c2/(nd-len(free))
cov = np.linalg.inv(J.T@J)*chi2r; err = np.sqrt(np.diag(cov))
corr = cov/np.outer(err, err)
e2, w2 = e_w(p, '2'); e1, w1 = e_w(p, '1')
# derived: e2, w2, mutual inclination, pair mass, by linear propagation
def derived(q):
    d = dict(zip(N, q)); return [d['h2']**2+d['k2']**2, mutual(d), d['m1']+d['m2'], d['m3']/(d['m1']+d['m2']+d['m3'])]
D0 = np.array(derived(base)); G = []
for n in free:
    i = N.index(n); a = base.copy(); a[i] += STEP[n]; G.append((np.array(derived(a))-D0)/STEP[n])
G = np.array(G).T; dcov = G@cov@G.T; derr = np.sqrt(np.diag(dcov))
out = dict(made_by='cases/TTC-0002/orbit-model/scripts/errors.py', chi2=c2, n_points=nd, reduced_chi2=chi2r, chi2_prior=float(np.sum(pr(base)**2)),
           values={n: p[n] for n in N}, errors_scaled={n: float(e) for n, e in zip(free, err)}, l3_note='at lower bound 0; see fit_l3 results',
           derived=dict(zip(['e2', 'mutual_inclination_deg', 'pair_mass', 'm3_over_total'], [dict(value=float(v), err=float(e)) for v, e in zip(D0, derr)])),
           w2_deg=w2, e1=e1, w1_deg=w1, limb_darkening=U,
           largest_correlations=sorted([(free[i], free[j], float(corr[i, j])) for i in range(len(free)) for j in range(i) if abs(corr[i, j]) > 0.9], key=lambda x: -abs(x[2])),
           note='1-sigma, Jacobian at the best fit scaled by sqrt(reduced chi2). Assumes white noise; the spread between fits and sensitivity tests is reported separately and is usually larger.')
json.dump(out, open(os.path.join(DATA, 'best_fit_errors.json'), 'w'), indent=1)
print('reduced chi2', round(chi2r, 3)); print({n: (round(p[n], 5), float('%.2g' % e)) for n, e in zip(free, err)}); print(out['derived']); print(out['largest_correlations'][:8])

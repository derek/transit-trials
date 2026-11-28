"""Step 4: the main fit. Refines the best step-3 / third-light fits until chi2 stops improving, then error bars
from the Jacobian (scaled so the reduced chi2 is 1).  Usage: best.py <start json> ...  Output: ../data/best_fit.json,
../data/best_fit_errors.json"""
from common import *
from multiprocessing import Pool
def one(fn):
    st = json.load(open(fn)); p = dict(st.get('p', st)); t0 = time.time()
    p, r = refine(p); return dict(start=fn, chi2=chi2(p), chi2_prior=float(np.sum(pr([p[n] for n in N])**2)), p=p, r=r, sec=time.time()-t0)
if __name__ == '__main__':
    with Pool(4) as pool: outs = pool.map(one, sys.argv[1:])
    for o in outs: print(o['start'].split('/')[-1], round(o['chi2'], 1), round(o['chi2_prior'], 2), round(mutual(o['p']), 2), {k: round(o['p'][k], 4) for k in ('m1', 'm2', 'm3', 'P2', 'i1', 'i2', 'l3')}, round(o['sec']))
    b = min(outs, key=lambda o: o['chi2']+o['chi2_prior']); p = b['p']
    J = b['r'].jac/np.array([SC[n] for n in N])[None, :]
    ndat = len(m.t); chi2r = b['chi2']/(ndat-len(N))
    cov = np.linalg.pinv(J.T@J)*chi2r; err = np.sqrt(np.diag(cov))
    e2, w2 = e_w(p, '2'); e1, w1 = e_w(p, '1')
    json.dump(p, open(os.path.join(DATA, 'best_fit.json'), 'w'), indent=1)
    json.dump(dict(made_by='cases/TTC-0002/orbit-model/scripts/best.py', start=b['start'], chi2=b['chi2'], n_points=ndat, reduced_chi2=chi2r, chi2_prior=b['chi2_prior'],
                   errors_scaled={n: float(e) for n, e in zip(N, err)}, e2=e2, w2_deg=w2, e1=e1, w1_deg=w1, mutual_deg=mutual(p), limb_darkening=U,
                   note='1-sigma errors from the Jacobian at the best fit, scaled by sqrt(reduced chi2); the spread between fits and sensitivity tests is reported separately'),
              open(os.path.join(DATA, 'best_fit_errors.json'), 'w'), indent=1)
    print('best', b['start'], 'reduced chi2', round(chi2r, 3)); print({n: (round(p[n], 5), round(float(e), 5)) for n, e in zip(N, err)})

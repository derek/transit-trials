"""Predict-the-future test, started from scratch (AGENTS.md: never start a hold-out fit from a fit that saw the
held-out data). Train = eclipse windows before BTJD 3500 (sectors 1-69, 2018-2023); test = 2025-26.
Nothing here reads fit_best.json or any number fitted to the test data.
Stage A: a two-star fit (no third star) to the training data from generic starting values.
Stage B: full three-star fits to the training data from random outer orbits (seed given), 3 rounds each.
The run with the lowest TRAINING chi2 is the forecast; its test-set score is reported, with every other run."""
from tests_common import *
from multiprocessing import Pool
late = m.cen[m.w] > 3500
TRAIN = [a[~late] for a in FULL]
def set_train(): m.t, m.f, m.e, m.w = TRAIN
def set_full(): m.t, m.f, m.e, m.w = FULL
def stage_a():
    set_train()
    pri_t = m.cen[(m.typ == 0) & (m.cen < 3500)]; k = np.round((pri_t-pri_t[0])/10.294); c = np.polyfit(k, pri_t, 1)
    kref = round((2684.45-c[1])/c[0])
    p = dict(m1=0.8, m2=0.6, m3=1e-6, P1=float(c[0]), Tc1=float(c[1]+kref*c[0]), h1=0.2, k1=0.7, i1=87.0, P2=2000., Tp2=2700., h2=0., k2=0.1,
             i2=90., O2=0., R1=0.75, R2=0.55, fr=0.3, l3=0.7)
    free = ['P1', 'Tc1', 'h1', 'k1', 'i1', 'R1', 'R2', 'fr', 'l3', 'm1', 'm2']
    for it in range(3): p, r = F.fit(p, free, prior=pr, max_nfev=200)
    return p
def one(arg):
    seed, pa = arg; rng = np.random.default_rng(seed); set_train(); t0 = time.time()
    p = random_outer(pa, rng, 1200, 4000); start = {k: p[k] for k in ['m3', 'P2', 'Tp2', 'i2', 'O2', 'h2', 'k2']}
    try:
        for it in range(3): p, r = F.fit(p, list(N), prior=pr, max_nfev=150)
        ctr = chi2(p); set_full(); cte = chi2(p, late)
    except Exception as ex:
        return dict(seed=seed, err=repr(ex), chi2_train=1e99)
    return dict(seed=seed, chi2_train=ctr, chi2_test=cte, p=p, start=start, sec=time.time()-t0)
def score(q):
    set_full(); rows = []
    for j in np.unique(m.w[late]):
        w = m.w == j; t = m.t[w]; d = 1-m.f[w]; e = m.e[w]; b = None
        for sh in np.arange(-30, 30.01, 0.25)/1440:
            mod = 1-m.flux(q, t=t-sh, w=m.w[w]); a = np.sum(mod*d)/np.sum(mod*mod); c = np.sum(((d-a*mod)/e)**2)
            if b is None or c < b[0]: b = (c, sh*1440, a)
        rows.append((int(j), int(m.typ[j]), float(m.cen[j]), b[1], b[2]))
    return np.array(rows)
if __name__ == '__main__':
    s0, ns = int(sys.argv[1]), int(sys.argv[2]); out = dict(n_train=int((~late).sum()), n_test=int(late.sum()))
    pa = stage_a(); out['stage_a_two_star'] = dict(params=pa, chi2_train=chi2(pa)); set_full(); out['stage_a_two_star']['chi2_test'] = chi2(pa, late)
    print('stage A', out['stage_a_two_star']['chi2_train'], out['stage_a_two_star']['chi2_test'], flush=True)
    runs = []
    with Pool(4) as pool:
        for r in pool.imap_unordered(one, [(s, pa) for s in range(s0, s0+ns)]):
            runs.append(r); p = r.get('p', {})
            print(r['seed'], round(r['chi2_train'], 1), round(r.get('chi2_test', 0), 1), {k: round(p[k], 3) for k in ['m1', 'm2', 'm3', 'P2', 'i2', 'O2', 'l3'] if k in p}, round(r.get('sec', 0)), flush=True)
            json.dump(runs, open(WORK+'/holdout_scratch_runs.json', 'w'))
    runs.sort(key=lambda r: r['chi2_train']); b = runs[0]; q = [b['p'][n] for n in N]; rows = score(q)
    f = lambda v: dict(mean=float(v.mean()), rms=float(np.sqrt(np.mean(v**2))), max_abs=float(np.abs(v).max()), n=int(len(v)))
    out['forecast'] = dict(seed=b['seed'], start=b['start'], params=b['p'], chi2_train=b['chi2_train'], chi2_test=b['chi2_test'],
        mutual_deg=mutual(b['p']), pri_time_err_min=f(rows[rows[:, 1] == 0, 3]), sec_time_err_min=f(rows[rows[:, 1] == 1, 3]),
        pri_depth_ratio=float(np.median(rows[rows[:, 1] == 0, 4])), sec_depth_ratio=float(np.median(rows[rows[:, 1] == 1, 4])))
    out['all_runs'] = [dict(seed=r['seed'], chi2_train=r['chi2_train'], chi2_test=r.get('chi2_test'), P2=r.get('p', {}).get('P2'), m3=r.get('p', {}).get('m3'), i2=r.get('p', {}).get('i2')) for r in runs]
    json.dump(out, open(WORK+'/holdout_scratch.json', 'w'), indent=1); print(json.dumps(out['forecast'], indent=1))

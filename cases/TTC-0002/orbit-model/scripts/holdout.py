"""Predict-the-future test, from scratch (AGENTS.md: a hold-out fit never starts from a fit that saw the held-out
data). Train = eclipse windows before BTJD 3600 (sectors 3-69, Dec 2018 - Aug 2023). Test = sectors 87-98
(2025-2026). Nothing here reads best_fit.json or any number fitted to the test windows.
Route: the step-1 pair model (inner.json: sectors 29-33 only, all training) -> step-2 timing search on training
windows only from random outer orbits (seeds given) -> full fit on training windows from the 4 best distinct
search answers -> the one with the lowest TRAINING chi2 is the forecast. Also: a two-star fit (no third star).
Scores: test-window chi2, and model-minus-measured eclipse times in the test windows.
Usage: holdout.py <first seed> <n seeds>.  Output: ../data/holdout.json"""
from common import *
from multiprocessing import Pool
import timing_search as S
CUT = 3600.0
train_w = m.cen < CUT; S.ok &= train_w           # timing search sees training eclipses only
late = m.cen[m.w] >= CUT
TRAIN = [a[~late] for a in FULL]
def set_train(): m.t, m.f, m.e, m.w = TRAIN
def set_full(): m.t, m.f, m.e, m.w = FULL
p0 = json.load(open(WORK+'/inner.json'))
def full_fit(x):
    set_train(); p = dict(p0); p.update(x['x']); t0 = time.time()
    p, r = refine(p, rounds=6, max_nfev=120)
    c = chi2(p); set_full(); return dict(seed=x['seed'], search_chi2=x['chi2'], chi2_train=c, chi2_test=chi2(p, late), p=p, mutual=mutual(p), sec=time.time()-t0)
def timing_score(p):
    to = m.conj([p[n] for n in N])[0]; d = (to-S.tmeas)*1440; te = (~train_w) & np.isfinite(d)
    return dict(n=int(te.sum()), mean_min=float(np.mean(d[te])), rms_min=float(np.sqrt(np.mean(d[te]**2))), max_abs_min=float(np.abs(d[te]).max()),
                median_meas_err_min=float(np.median(S.emeas[te])*1440),
                per_sector={str(s): float(np.mean(d[te & (m.sec == s)])) for s in np.unique(m.sec[te])})
if __name__ == '__main__':
    s0, ns = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
    with Pool(4) as pool: srch = [x for x in pool.map(S.one, range(s0, s0+ns)) if 'x' in x]
    srch.sort(key=lambda x: x['chi2']); keep = []
    for x in srch:
        if all(abs(x['x']['m3']-y['x']['m3']) > 0.05 or abs(x['x']['i2']-y['x']['i2']) > 3 for y in keep): keep.append(x)
        if len(keep) == 4: break
    print('search done', round(time.time()-t0), [round(x['chi2']) for x in keep], flush=True)
    with Pool(4) as pool: fits = pool.map(full_fit, keep)
    for f in fits: print(f['seed'], round(f['chi2_train'], 1), round(f['chi2_test'], 1), round(f['mutual'], 1), {k: round(f['p'][k], 3) for k in ('m3', 'P2', 'i2', 'l3')}, flush=True)
    b = min(fits, key=lambda f: f['chi2_train'])
    # two-star comparison: third star switched off, pair refitted to the training windows
    set_train(); q = dict(p0); q['m3'] = 1e-6
    q, r = refine(q, free=['P1', 'Tc1', 'h1', 'k1', 'i1', 'R1', 'R2', 'fr', 'l3', 'm1', 'm2'], rounds=4)
    two = dict(chi2_train=chi2(q)); set_full(); two['chi2_test'] = chi2(q, late); two['timing'] = timing_score(q)
    out = dict(made_by='cases/TTC-0002/orbit-model/scripts/holdout.py', cut_btjd=CUT, n_train_points=int((~late).sum()), n_test_points=int(late.sum()),
               n_train_windows=int(train_w.sum()), n_test_windows=int((~train_w).sum()), seeds=[s0, s0+ns-1],
               forecast=dict(seed=b['seed'], chi2_train=b['chi2_train'], chi2_test=b['chi2_test'], test_chi2_per_point=b['chi2_test']/int(late.sum()),
                             params=b['p'], mutual_deg=b['mutual'], timing=timing_score(b['p'])),
               all_fits=[{k: f[k] for k in ('seed', 'search_chi2', 'chi2_train', 'chi2_test', 'mutual')} | {k: f['p'][k] for k in ('m3', 'P2', 'i2')} for f in fits],
               two_star=two, sec=time.time()-t0)
    json.dump(out, open(os.path.join(DATA, 'holdout.json'), 'w'), indent=1)
    print(json.dumps({k: out['forecast'][k] for k in ('chi2_train', 'chi2_test', 'test_chi2_per_point', 'mutual_deg', 'timing')}, indent=1)); print('two-star', two['chi2_test'], two['timing']['rms_min'])

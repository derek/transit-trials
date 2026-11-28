"""Sensitivity tests that show what moved (AGENTS.md: start away from the best fit; a result identical to the
start is unmeasured). Each mode starts from the best fit pushed well off (seeded), then refits.
modes: control (same priors as the main fit), noprior (no mass-size-brightness priors), loose (priors twice as wide)."""
from tests_common import *
mode, seed = sys.argv[1], int(sys.argv[2])
best = json.load(open(BEST)); p = {k: best[k] for k in N}
rng = np.random.default_rng(seed)
push = dict(m1=0.08, m2=0.06, m3=0.10, R1=0.07, R2=0.05, fr=0.05, l3=0.03, P2=40, Tp2=40, h2=0.05, k2=0.05, i2=4, O2=5, h1=0.005, k1=0.005, i1=0.15)
for k, s in push.items(): p[k] += s*rng.choice([-1, 1])*rng.uniform(0.7, 1.3)
# bounds widened so they do not act as hidden priors (fitlc.py has m >= 0.5, fr >= 0.2, R >= 0.4)
F.LO.update(m1=0.3, m2=0.3, fr=0.05, R1=0.3, R2=0.3)
for k in N: p[k] = float(min(max(p[k], F.LO[k]+1e-6), F.HI[k]-1e-6))
start = dict(p); c0 = chi2(p)
prior = dict(control=pr, noprior=None, loose=lambda q: PR.prior(q, N, sR=0.16, sF=0.56, sL=0.64))[mode]
t0 = time.time()
for it in range(4): p, r = F.fit(p, list(N), prior=prior, max_nfev=200)
c2 = chi2(p)
out = dict(mode=mode, seed=seed, chi2_start=c0, chi2=c2, chi2_best_fit=chi2(best), mutual=mutual(p), mutual_start=mutual(start), e2=p['h2']**2+p['k2']**2,
           start=start, end=p, moved_from_start={k: p[k]-start[k] for k in N}, diff_from_best_fit={k: p[k]-best[k] for k in N}, sec=time.time()-t0)
json.dump(out, open(WORK+f'/sens_moved_{mode}_{seed}.json', 'w'), indent=1)
print(mode, seed, 'chi2 start', round(c0), 'end', round(c2, 1), {k: round(out['diff_from_best_fit'][k], 4) for k in ['m1', 'm2', 'm3', 'R1', 'R2', 'l3', 'P2', 'i2']}, 'mutual', round(out['mutual'], 2), round(out['sec']), flush=True)

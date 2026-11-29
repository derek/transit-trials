"""Sensitivity tests that show what moved (AGENTS.md: start away from the best fit; a result identical to the start
is unmeasured). Each mode refits all parameters from the best fit pushed well off (seeded).
Modes (the windows file and limb darkening are set by the caller through T3_WIN / T3_LD; see ../README.md):
  control   same set-up as the main fit
  ld        limb darkening (0.35, 0.22) instead of (0.25, 0.30)    [T3_LD=0.35,0.22]
  base1     straight-line baseline under each eclipse              [T3_WIN=windows_o1.npz]
  base3     cubic baseline                                         [T3_WIN=windows_o3.npz]
  prewhiten the star's out-of-eclipse signals removed first       [T3_WIN=windows_o2_pw.npz]
  light     main-sequence brightness prior on the third star switched on
  l3_016    third light held at 0.16 (what an ordinary 1.05-Sun star would give)
  sb2loose  Gaia double-lined-orbit prior three times wider
Usage: sens_moved.py <mode> <seed>.  Output: $T3_WORK/sens_<mode>_<seed>.json"""
from common import *
mode, seed = sys.argv[1], int(sys.argv[2])
best = json.load(open(BEST)); p = {k: best[k] for k in N}
rng = np.random.default_rng(seed)
push = dict(m1=0.08, m2=0.08, m3=0.08, R1=0.05, R2=0.05, fr=0.04, l3=0.03, P2=3, Tp2=10, h2=0.03, k2=0.03, i2=2, O2=2, h1=0.005, k1=0.003, i1=0.1)
for k, s in push.items(): p[k] += s*rng.choice([-1, 1])*rng.uniform(0.7, 1.3)
for k in N: p[k] = float(min(max(p[k], LO[k]+1e-6), HI[k]-1e-6))
free = list(N); pri = pr
if mode == 'light': pri = lambda q: prior(q, light=True)
if mode == 'sb2loose': pri = lambda q: prior(q, sb2=3.0, light=False)
if mode == 'l3_016': p['l3'] = 0.16; free.remove('l3')
start = dict(p); c0 = chi2(p); t0 = time.time()
p, r = refine(p, free=free, prior=pri, rounds=8, max_nfev=150)
c2 = chi2(p)
moved = {k: p[k]-start[k] for k in N}
out = dict(mode=mode, seed=seed, windows=os.environ.get('T3_WIN', 'windows.npz'), limb_darkening=U, chi2_start=c0, chi2=c2, n_points=len(m.t),
           chi2_prior=float(np.sum(pri([p[n] for n in N])**2)), mutual=mutual(p), e2=e_w(p, '2')[0],
           start=start, end=p, moved_from_start=moved, diff_from_best_fit={k: p[k]-best[k] for k in N},
           measured=bool(abs(moved['m3']) > 1e-4 and abs(moved['P2']) > 1e-3), sec=time.time()-t0)
json.dump(out, open(WORK+f'/sens_{mode}_{seed}.json', 'w'), indent=1)
print(mode, seed, 'chi2 start', round(c0), 'end', round(c2, 1), 'measured', out['measured'], {k: round(out['diff_from_best_fit'][k], 4) for k in ('m1', 'm2', 'm3', 'P2', 'i2', 'l3')}, 'e2', round(out['e2'], 3), 'mutual', round(out['mutual'], 2), round(out['sec']), flush=True)

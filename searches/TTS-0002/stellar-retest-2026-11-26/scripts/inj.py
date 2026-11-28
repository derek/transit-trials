"""Make-it-fail tests for the ETV pipeline, run per star on its OWN light curve:
 null  : fake eclipses (the star's own eclipse template) injected at phases away from the real eclipses, on a strictly
         linear ephemeris -> any timing wobble measured is produced by that star's spots, systematics and noise.
 inject: same, plus a known LTTE wobble (the best fit to the real data, scaled 1, 0.5, 0.25) -> must be recovered.
 white : synthetic light curve = template eclipses on a linear ephemeris + Gaussian noise at the quoted errors -> must be flat."""
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, 'scripts'); from etv2 import *; from config import CFG
tic = int(sys.argv[1]); c = CFG[tic]; P = c['P']
R = pickle.load(open(f'out/real_{tic}.pkl', 'rb'))
t, f, e, s, CR = load(tic)
d0 = R['dfs'][0]; eph = R['ephs'][0]; tpl = R['tpls'][0]; half = c['ecl'][0][1]
t0 = eph[0]; P = eph[1]
maxoc = np.abs(d0.oc).max()
real_phases = [off for off, _ in c['ecl']]
need = (3 * half + maxoc + 0.05) / P
cands = [p for p in np.arange(0.0, 1.0, 0.01) if all(min(abs(p - q) % 1, 1 - abs(p - q) % 1) > need for q in real_phases)]
nnull = 12
offs = [cands[int(i)] for i in np.linspace(0, len(cands) - 1, nnull)] if len(cands) >= nnull else cands
print('free phases', len(cands), 'using', np.round(offs, 2), flush=True)
st_real, _ = stats([d0])
rows = []
def run(lab, off, ff, delay=None, scale=None, tplx=None):
    tc0 = t0 + off * P
    try:
        df, cc, tp = measure_rc(t, ff, e, s, P, tc0, half)
        st, B = stats([df])
    except Exception as ex:
        rows.append(dict(test=lab, off=off, scale=scale, status='failed: ' + repr(ex)[:80])); print(lab, off, 'FAILED', ex, flush=True); return
    r = dict(test=lab, off=off, scale=scale, status='ok', n_ecl=int(df.good.sum()), nsec=st['nsec'], A=st['A'], P2=st['P2'], dchi2=st['dchi2'],
             chi2r_lin=st['chi2_lin'] / max(st['n'] - 2, 1), ptp=st['ptp_min'], rms=st['rms_min'], med_err=st['med_err_min'])
    rows.append(r); print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
# real, primary only, for like-with-like comparison
rows.append(dict(test='REAL primary', off=0, scale=None, status='ok', n_ecl=int(d0.good.sum()), nsec=st_real['nsec'], A=st_real['A'], P2=st_real['P2'],
                 dchi2=st_real['dchi2'], chi2r_lin=st_real['chi2_lin'] / max(st_real['n'] - 2, 1), ptp=st_real['ptp_min'], rms=st_real['rms_min'], med_err=st_real['med_err_min']))
print(rows[-1], flush=True)
# 1) nulls
for off in offs:
    run('null', off, inject(t, f, tpl, P, t0 + off * P, half))
# 2) injections of the real best-fit wobble (fit parameters from the real primary-only data)
S = st_real
for scale in (1.0, 0.5, 0.25):
    for off in offs[::4]:
        fn = (lambda T, sc=scale: sc * ltte(T, S['P2'], S['Tp'], S['A'], S['e'], S['w']))
        run('inject', off, inject(t, f, tpl, P, t0 + off * P, half, delay_fn=fn), scale=scale)
# 2b) generic injection: circular LTTE, P2 = 1000 d, A = 3 x null max ptp/2 (tests sensitivity independent of the fit)
# 3) white noise
rng = np.random.default_rng(1)
for seed in range(3):
    ff = 1 + rng.normal(0, 1, len(t)) * e
    run('white_noise', 0.0, inject(t, ff, tpl, P, t0, half))
df = pd.DataFrame(rows); df.insert(0, 'tic', tic)
df.to_csv(f'out/inj_{tic}.csv', index=False)
print(df.round(2).to_string(index=False))

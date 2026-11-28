"""Posterior summary of the sampling run (mcmc.py) and the forecasts drawn from it.
Discards the first half of the chain, checks mixing (split R-hat, autocorrelation), then runs gaia.py and the
eclipse-time forecast over 300 random samples.  Output: ../data/posterior_summary.json, ../data/predictions.json,
../data/posterior_samples_thinned.csv"""
from common import *
import emcee, pandas as pd, gaia as GA
ch = np.load(WORK+'/chain.npy'); lp = np.load(WORK+'/chain_lnp.npy')          # walkers x saved steps (every 10th) x params
nw, ns, npar = ch.shape; half = ch[:, ns//2:, :]
flat = half.reshape(-1, npar)
def rhat(x):     # split R-hat over walkers
    a, b = x[:, :x.shape[1]//2], x[:, x.shape[1]//2:]; c = np.concatenate([a, b], 0)
    W = c.var(1, ddof=1).mean(); B = c.shape[1]*c.mean(1).var(ddof=1); return float(np.sqrt(((c.shape[1]-1)/c.shape[1]*W+B/c.shape[1])/W))
try: tau = emcee.autocorr.integrated_time(half.transpose(1, 0, 2), quiet=True)*10
except Exception: tau = np.full(npar, np.nan)
pct = lambda v: [float(x) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]
S = {n: pct(flat[:, i]) for i, n in enumerate(N)}
der = dict(e2=flat[:, N.index('h2')]**2+flat[:, N.index('k2')]**2, pair_mass=flat[:, 0]+flat[:, 1],
           mutual=np.array([mutual(dict(zip(N, x))) for x in flat[::max(1, len(flat)//4000)]]), m3_over_total=flat[:, 2]/(flat[:, 0]+flat[:, 1]+flat[:, 2]))
S.update({k: pct(v) for k, v in der.items()})
rng = np.random.default_rng(3); pick = flat[rng.choice(len(flat), min(300, len(flat)), replace=False)]
pd.DataFrame(pick, columns=N).to_csv(os.path.join(DATA, 'posterior_samples_thinned.csv'), index=False, float_format='%.8g')
G = [GA.predict(dict(zip(N, x))) for x in pick]
# eclipse-time forecast: primary-eclipse offsets from the 2018-2026 straight-line timetable on chosen dates
tt = json.load(open(os.path.join(DATA, 'timing_split.json')))['ephemeris']
dates = {'2027-01-01': 4466.5, '2027-07-01': 4647.5, '2028-01-01': 4831.5}
cen0 = m.cen.copy(); FC = {d: [] for d in dates}
for x in pick:
    kk = np.round((np.array(list(dates.values()))-tt['T0_cycle0'])/tt['P']); m.cen = tt['T0_cycle0']+kk*tt['P']
    to = m.conj(list(x))[0]
    for d, v in zip(dates, (to-m.cen)*1440): FC[d].append(v)
m.cen = cen0
pred = dict(made_by='cases/TTC-0002/orbit-model/scripts/summary.py', n_samples=len(pick),
            gaia_dr4=dict(apparent_period_d=pct([g['dr4']['apparent_period_d'] for g in G]), e2=pct([g['dr4']['e2'] for g in G]), i2=pct([g['dr4']['i2'] for g in G]),
                          rv_semi_amplitude_kms=pct([g['dr4']['rv_semi_amplitude_kms'] for g in G]),
                          loop_semimajor_mas={b: pct([g[f'dr4_beta{b}']['loop_semimajor_mas'] for g in G]) for b in ('0.00', '0.15', '0.30')}),
            gaia_dr3_backcast={b: dict(acc=pct([g[f'dr3_beta{b}']['acc'] for g in G]), jerk=pct([g[f'dr3_beta{b}']['jerk'] for g in G])) for b in ('0.00', '0.15', '0.30')},
            gaia_dr3_observed=GA.OBS,
            primary_eclipse_offset_min={d: pct(v) for d, v in FC.items()}, timetable=tt,
            note='percentiles 2.5/16/50/84/97.5. Offsets are minutes late (+) or early (-) against the straight-line timetable P, T0 in timing_split.json')
json.dump(pred, open(os.path.join(DATA, 'predictions.json'), 'w'), indent=1)
out = dict(made_by='cases/TTC-0002/orbit-model/scripts/summary.py', walkers=nw, steps=ns*10, kept_steps=half.shape[1]*10,
           autocorr_steps={n: float(t) for n, t in zip(N, tau)}, kept_over_max_autocorr=float(half.shape[1]*10/np.nanmax(tau)),
           split_rhat={n: rhat(half[:, :, i]) for i, n in enumerate(N)}, percentiles_2p5_16_50_84_97p5=S)
json.dump(out, open(os.path.join(DATA, 'posterior_summary.json'), 'w'), indent=1)
print('steps', ns*10, 'max tau', np.nanmax(tau), 'max rhat', max(out['split_rhat'].values()))
for k in ('m1', 'm2', 'm3', 'P2', 'i2', 'l3', 'e2', 'mutual', 'pair_mass'): print(k, np.round(S[k], 4))
print(json.dumps(pred['gaia_dr4'], indent=0)); print(pred['primary_eclipse_offset_min'])

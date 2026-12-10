import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
r = json.load(open('../data/results.json'))['all']; ex = json.load(open('../data/exploratory_broken_slope.json'))
E = np.array([3000, 5477.2256, 10000, 17320.508, 30000, 54772.256, 100000.0]); mid = np.sqrt(E[:-1] * E[1:])
N = np.array(r['counts']); lo = np.array([c[0] for c in r['counts95']]); hi = np.array([c[1] for c in r['counts95']])
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.errorbar(mid, N, yerr=[N - lo, hi - N], fmt='ko', label='DR4 clean pairs (95% range)')
ax.plot(mid, r['null']['mu'], 'b-s', label=f"stars + tide, one slope (alpha {r['null']['alpha']}): deviance {r['null']['deviance']:.0f}")
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('projected separation (AU)'); ax.set_ylabel('pairs per bin (not corrected)')
ax.legend(fontsize=8); ax.set_title('TTS-0291: DR4 wide pairs of fast stars vs model'); fig.tight_layout(); fig.savefig('../data/fit.png', dpi=130)
L = r['limits']; Ms = [10, 30, 100, 300, 1000, 3000, 10000]
fig, ax = plt.subplots(figsize=(7, 4.2))
for sc, c in [('fiducial', 'k'), ('T6', 'C0'), ('T12', 'C1'), ('mtot0.8', 'C2'), ('mtot1.6', 'C3'), ('rhodm0.5', 'C4')]:
    y = [L[f'{sc}|tilt+0.00|M{M}']['f95'] for M in Ms]
    ax.plot(Ms, [v if v is not None else np.nan for v in y], 'o-', color=c, label=sc)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('dark-object mass (Msun)'); ax.set_ylabel('largest dark-matter share the fit allows (95%)')
ax.set_title('NOT a limit: the single-slope null model does not fit (see README)'); ax.legend(fontsize=7); fig.tight_layout(); fig.savefig('../data/upper_f_vs_mass.png', dpi=130)
b = lambda k: [L[f'{k}|tilt+0.00|M{M}']['f95'] for M in (300, 1000, 3000, 10000)]
print({k: b(k) for k in ['fiducial', 'T6', 'T12', 'rhostar0.005', 'rhostar0.05', 'mtot0.8', 'mtot1.6', 'rhodm0.5']})
print('null boot95', r['null']['bootstrap_deviance_95pct'], r['null']['p_bootstrap'])
print('best fit f', [(M, L[f'fiducial|tilt+0.00|M{M}']['f_best']) for M in Ms])

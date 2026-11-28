import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import vtm, score as S
OUT = '/mnt/project-files/discovery-vetting-tests/'
BL, OR, INK, INK2 = '#257de0', '#f47230', '#222222', '#6b6b6b'
plt.rcParams.update({'font.size': 8, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'lines.linewidth': 2})
T = pd.read_csv(OUT + 'results/test_table_holdout.csv')
T = T[T.test != 'E_size8']
adopted = {'N2a_gaia_eb_neighbour', 'N3a_gaia_rv_katz', 'N3b_gaia_rv_scatter'}
nice = {'E_spoc_centroid': 'SPOC centroid', 'E_single': 'single event', 'E_oot': 'out-of-transit chi2', 'E_vshape': 'V-shape',
        'E_centroid': 'FFI centroid', 'N2a_gaia_eb_neighbour': 'Gaia EB neighbour', 'N3a_gaia_rv_katz': 'Gaia RV (Katz cut)',
        'N3b_gaia_rv_scatter': 'Gaia RV scatter', 'N1_crowding_slope': 'crowding slope', 'N4a_ruwe_1p4': 'RUWE>1.4', 'N5_ellipsoidal_mass': 'ellipsoidal mass',
        }
off = {'N3a_gaia_rv_katz': (5, 7), 'N3b_gaia_rv_scatter': (0, -13), 'N4a_ruwe_1p4': (5, -2), 'E_vshape': (4, 2), 'N1_crowding_slope': (5, -6),
       'N2a_gaia_eb_neighbour': (5, -3), 'N5_ellipsoidal_mass': (5, -3)}
ha = {}
fig, ax = plt.subplots(figsize=(3.5, 3.0))
ax.axvspan(0, 3, color='#eeeeee', zorder=0); ax.text(0.2, 56, 'adoption zone\n(planet loss <= 3%)', color=INK2, fontsize=6.5, va='top')
for _, r in T.iterrows():
    new = r.test.startswith('N')
    ax.scatter(r['planet_loss_%'], r['fp_catch_%'], s=40 if r.test in adopted else 22, marker='D' if new else 'o',
               facecolor=OR if new else BL, edgecolor='white', linewidth=1, zorder=3)
    if r.test in ('N3a_gaia_rv_katz', 'N3b_gaia_rv_scatter'):
        ty = 42 if r.test == 'N3a_gaia_rv_katz' else 36
        ax.annotate(nice[r.test], (r['planet_loss_%'], r['fp_catch_%']), xytext=(6.5, ty), textcoords='data', fontsize=6, color=INK,
                    arrowprops=dict(arrowstyle='-', color=INK2, lw=0.6, shrinkA=1, shrinkB=4))
    elif r.test in nice:
        ax.annotate(nice[r.test], (r['planet_loss_%'], r['fp_catch_%']), xytext=off.get(r.test, (4, 2)), textcoords='offset points', fontsize=6, color=INK, ha=ha.get(r.test, 'left'))
ax.scatter([], [], marker='o', c=BL, label='established test'); ax.scatter([], [], marker='D', c=OR, label='candidate new test')
ax.legend(frameon=False, fontsize=6.5, loc='lower right')
ax.set_xlabel('planets wrongly failed (%)'); ax.set_ylabel('false positives caught (%)'); ax.set_xlim(-1, 27); ax.set_ylim(-2, 58)
ax.set_title('Held-out half: cost vs catch of each test', fontsize=8, color=INK)
fig.tight_layout(); fig.savefig(OUT + 'paper/figures/fig1_tradeoff.pdf'); fig.savefig(OUT + 'paper/figures/fig1_tradeoff.png', dpi=200)
# fig 2: N2a null + period dependence
N = json.load(open(OUT + 'results/n2a_null_holdout.json')); Nd = json.load(open(OUT + 'results/n2a_null_dev.json'))
H = pd.concat([pd.read_csv('/tmp/vt/data/merged_dev.csv'), pd.read_csv('/tmp/vt/data/merged_holdout.csv')]).drop_duplicates('TOI')
fig, (a, b) = plt.subplots(1, 2, figsize=(7, 2.6))
cnt = np.array(N['null_counts'] + Nd['null_counts']).reshape(2, -1).sum(0) if False else np.array(N['null_counts']) + np.array(Nd['null_counts'])
a.hist(cnt, bins=np.arange(-0.5, max(cnt) + 1.5), color=BL, edgecolor='white', linewidth=1)
real = N['real'] + Nd['real']
a.axvline(real, color=OR); a.text(real - 1, a.get_ylim()[1] * 0.85, f'real periods: {real} matches', ha='right', color=INK, fontsize=7)
a.set_xlim(-1, real + 8); a.set_xscale('symlog', linthresh=10); a.set_xticks([0, 2, 5, 10, 30, 100], ['0', '2', '5', '10', '30', '100']); a.set_xlabel('matches with a Gaia EB neighbour'); a.set_ylabel('shuffles (of 100)')
a.set_title('(a) shuffled periods vs real periods, all 2,412 TOIs', fontsize=8, color=INK)
fpm = H.subtype.isin(['off_target', 'on_target_or_eb', 'fp_unspecified']); plm = H.label == 1
bins = [0, 1, 2, 4, 10, 1000]; lab = ['<1', '1-2', '2-4', '4-10', '>10']
cb = pd.cut(H.P, bins)
fr = H[fpm].groupby(cb[fpm]).apply(lambda g: 100 * (g.N2a_gaia_eb_neighbour == 'fail').mean())
pr = H[plm].groupby(cb[plm]).apply(lambda g: 100 * (g.N2a_gaia_eb_neighbour == 'fail').mean())
x = np.arange(len(lab)); w = 0.38
a2 = b.bar(x - w/2 - 0.01, fr.values, w, color=OR, label='false positives'); b.bar(x + w/2 + 0.01, pr.values, w, color=BL, label='planets')
for xi, v in zip(x, fr.values): b.text(xi - w/2, v + 0.6, f'{v:.0f}%', ha='center', fontsize=6.5, color=INK)
b.set_xticks(x, lab); b.set_xlabel('orbital period (days)'); b.set_ylabel('failed by Gaia EB neighbour test (%)')
b.legend(frameon=False, fontsize=6.5); b.text(4, 18, f'planets: {int((H[plm].N2a_gaia_eb_neighbour=="fail").sum())} of {int(plm.sum())} failed\n(no blue bars)', ha='right', fontsize=6.5, color=INK2); b.set_title('(b) where the test works (dev + held-out)', fontsize=8, color=INK)
fig.tight_layout(); fig.savefig(OUT + 'paper/figures/fig2_gaia_eb.pdf'); fig.savefig(OUT + 'paper/figures/fig2_gaia_eb.png', dpi=200)
# fig 3: per-sector depth vs crowding, one off-target FP and one planet (dev half)
key = pd.read_csv('/tmp/vt/data/answer_key.csv').set_index('TOI')
M = {json.loads(l)['TOI']: json.loads(l) for l in open('/tmp/vt/data/measure_v1.jsonl')}
fig, axs = plt.subplots(1, 2, figsize=(7, 2.5))
for axx, toi, ttl in [(axs[0], 273.01, 'TOI-273.01: retired as a neighbour\'s eclipse'), (axs[1], None, 'a confirmed planet')]:
    if toi is None:
        d = H[(H.label == 1) & (H.split == 'dev') & (H.n1_n >= 6) & (H.n1_dx > 0.1)].sort_values('snr', ascending=False)
        toi = d.TOI.iloc[0]; ttl = f'TOI-{toi}: confirmed planet, yet depth tracks crowding'
    ps = np.array([p for p in M[toi]['per_sector'] if p[2] > 0], float)
    xx = (1 - ps[:, 3]) / ps[:, 3]
    axx.errorbar(xx, ps[:, 1] * 1e6, ps[:, 2] * 1e6, fmt='o', ms=4, color=BL, ecolor=INK2, elinewidth=1)
    st = S.per_sector_stats([list(p) for p in M[toi]['per_sector']])
    xs = np.linspace(xx.min(), xx.max(), 10); axx.plot(xs, (st['n1_icpt'] + st['n1_slope'] * xs) * 1e6, color=OR)
    axx.set_title(f'{ttl}\nslope significance z = {st["n1_z"]:.1f}', fontsize=7.5, color=INK)
    axx.set_xlabel('(1 - CROWDSAP) / CROWDSAP'); axx.set_ylabel('dip depth in sector (ppm)')
fig.tight_layout(); fig.savefig(OUT + 'paper/figures/fig3_crowding.pdf'); fig.savefig(OUT + 'paper/figures/fig3_crowding.png', dpi=200)
print('ok', real, cnt.mean(), cnt.max())

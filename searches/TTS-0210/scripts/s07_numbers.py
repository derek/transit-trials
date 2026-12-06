"""Headline numbers (data/numbers.json) and the case figures, recomputed from the raw outputs of s02-s06."""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

loc = json.load(open('data/locate.json'))
g = json.load(open('data/gates_neighbours_removed.json'))
v = g['runs']['giant_gates_v2_real'][0]
OASIS = '1814742056157850112'
per = {}
for s, r in loc.items():
    ff = r['fixed_fits']
    o = ff[OASIS]
    others = sorted((x['chi2'] - o['chi2'], sid, x['G'], x['sep_from_oasis_arcsec']) for sid, x in ff.items() if sid != OASIS)
    per[s] = dict(dip_to_oasis_arcsec=round(r['dip_to_oasis_arcsec'], 1), oasis_share_of_box=round(r['oasis_share_of_box'], 3),
                  depth_on_oasis_pct=round(o['depth_on_star_pct'], 2), next_best_star=dict(G=others[0][2], sep_arcsec=round(others[0][3], 1),
                  dchi2=round(others[0][0], 1)), bright_neighbours_dchi2={f"G{x[2]:.2f}": round(x[0], 1) for x in others if x[2] < 13.5})
dep = [p['depth_on_oasis_pct'] for p in per.values()]
R_star, RE_per_RSUN = 1.663, 109.08
gaia_depth_ppm = 15.823 * 1e6 * (1 - 10 ** (-0.4e-3))
num = dict(period_d=v['vet']['P'], t0_btjd=v['vet']['t0'], duration_h=v['vet']['dur_h'],
           diplo_depth_pct=round(v['vet']['depth'] * 100, 3), diplo_depth_err_pct=round(v['vet']['depth_e'] * 100, 3),
           diplo_rp_re=round([o for o in g['runs']['periodic_gates_v10_real'][0]['outcomes'] if o[0] == 'G3_size'][0][2], 1),
           odd_pct=round(v['vet']['odd'] * 100, 3), even_pct=round(v['vet']['even'] * 100, 3), oe_sigma=round(v['vet']['oe_sig_scatter'], 2),
           half_cycle_pct=round(v['vet']['sec05'] * 100, 3), half_cycle_err_pct=round(v['vet']['sec05_e'] * 100, 3),
           sde=round(v['vet']['sde'], 1), n_dips=v['vet']['ntr'],
           pixel_depth_on_oasis_pct=dict(min=min(dep), max=max(dep), mean=round(float(np.mean(dep)), 2)),
           gaia_depth_ppm=round(gaia_depth_ppm), gaia_depth_source='Gaia DR4 vari_planetary_transit transit_depth 15.823 mmag (ops/astrobot/dr4_scout)',
           star_radius_rsun=R_star,
           rp_re_range=[round(np.sqrt(d / 100) * R_star * RE_per_RSUN, 1) for d in (min(dep + [v['vet']['depth'] * 100]), gaia_depth_ppm / 1e4)],
           per_sector=per, gates=dict(giant_gates_v2=v['verdict'], share_used=g['share_used']))
json.dump(num, open('data/numbers.json', 'w'), indent=1)
print(json.dumps({k: num[k] for k in num if k != 'per_sector'}, indent=1))
for s, p in per.items():
    print(s, p)

# figure: folded light curve with neighbours' light removed
z = np.load('data/oasis_neighbours_removed.npz')
t, f, sec = z['time'], z['flux'], z['sector']
ok = np.isfinite(f) & (z['quality'] == 0)
y = np.empty_like(f)
P, T0 = num['period_d'], num['t0_btjd']
indip = np.abs((t - T0 + 0.5 * P) % P - 0.5 * P) < 0.1
for s in np.unique(sec):
    m = ok & (sec == s)
    tt = t[m]; ff = f[m]; out = ~indip[m]
    tr = np.array([np.median(ff[out & (np.abs(tt - x) < 0.375)]) for x in tt])
    y[m] = ff / tr
ph = ((t - T0 + 0.5 * P) % P - 0.5 * P) * 24
m = ok & np.isfinite(y) & (np.abs(ph) < 8)
bins = np.arange(-8, 8.01, 0.25)
idx = np.digitize(ph[m], bins)
bx = 0.5 * (bins[1:] + bins[:-1])
by = np.array([np.median(y[m][idx == i]) if (idx == i).sum() > 5 else np.nan for i in range(1, len(bins))])
be = np.array([1.2533 * np.std(y[m][idx == i]) / np.sqrt((idx == i).sum()) if (idx == i).sum() > 5 else np.nan for i in range(1, len(bins))])
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(ph[m], (y[m] - 1) * 100, '.', ms=1, color='0.75', rasterized=True)
ax.errorbar(bx, (by - 1) * 100, be * 100, fmt='o', ms=4, color='#1d2bd8', label='TESS, 15-minute bins (neighbours\' light removed)')
ax.axhline(-num['diplo_depth_pct'], color='#1d2bd8', ls=':', lw=1)
ax.axhline(-gaia_depth_ppm / 1e4, color='#c05a00', ls='--', lw=1, label='Gaia DR4 depth for Oasis alone (1.46%)')
ax.axhline(-0.16, color='0.4', ls='-.', lw=1, label='depth before the neighbours were removed (0.16%)')
ax.set_ylim(-2.6, 1.4); ax.set_xlim(-8, 8)
ax.set_xlabel('hours from the middle of the dip'); ax.set_ylabel('change in brightness (%)')
ax.set_title('Oasis (TIC 331695337): all 53 dips in TESS sectors 15, 41, 55 and 82, folded on 1.7864 days', fontsize=10)
ax.legend(fontsize=8, loc='lower left'); plt.tight_layout(); plt.savefig('data/fold_neighbours_removed.png', dpi=130)

"""Figure and blend-lead list. Usage: s08_figs.py -> ../data/orbit_share.png, ../data/toi_blend_leads.csv"""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
r = json.load(open('../data/results.json')); k = json.load(open('../data/kappa.json')); s = json.load(open('../data/kappa_shuffle.json'))
fig, ax = plt.subplots(1, 2, figsize=(10, 4), dpi=140)
for nm, c in (('fast', '#c0392b'), ('slow', '#1f6fb2')):
    g = r[nm]['trend_theta_gt_4']; x = np.arange(len(g)); y = [t['share_95'][0] * 100 for t in g]
    lo = [(t['share_95'][0] - t['share_95'][1]) * 100 for t in g]; hi = [(t['share_95'][2] - t['share_95'][0]) * 100 for t in g]
    ax[0].errorbar(x + (0.06 if nm == 'slow' else -0.06), y, yerr=[lo, hi], fmt='o-', color=c, label=nm + ' pairs')
cg = r['control_by_group_theta_gt_4']; ax[0].errorbar(np.arange(4) + 0.18, [t['control_95'][0] * 100 for t in cg], yerr=[[(t['control_95'][0] - t['control_95'][1]) * 100 for t in cg], [(t['control_95'][2] - t['control_95'][0]) * 100 for t in cg]], fmt='s--', color='#888', label='slow, matched unpaired stars')
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(['<3k', '3k-10k', '10k-30k', '30k+']); ax[0].set_xlabel('pair separation (AU), angular separation above 4 arcsec'); ax[0].set_ylabel('stars with a Gaia two-body orbit (%)'); ax[0].legend(fontsize=7); ax[0].set_title('Share of pair stars with an inner orbit', fontsize=9)
for nm, c in (('fast', '#c0392b'), ('slow', '#1f6fb2')):
    x = np.arange(5); kk = k[nm]; y = [t['kappa'] for t in kk]
    ax[1].errorbar(x + (0.06 if nm == 'slow' else -0.06), y, yerr=[[t['kappa'] - t['kappa_95'][0] for t in kk], [t['kappa_95'][1] - t['kappa'] for t in kk]], fmt='o-', color=c, label=nm)
    ax[1].plot(x, [t['kappa_shuffled_mean'] for t in s[nm]], ':', color=c, alpha=.6, label=nm + ' brightness-matched shuffle')
ax[1].axhline(1, color='k', lw=.6); ax[1].set_xticks(range(5)); ax[1].set_xticklabels(['<3k', '3-5k', '5-10k', '10-30k', '30k+']); ax[1].set_xlabel('pair separation (AU)'); ax[1].set_ylabel('kappa: both stars with an orbit / independent guess'); ax[1].legend(fontsize=7); ax[1].set_title('Do both stars of a pair tend to have an inner orbit?', fontsize=9)
plt.tight_layout(); plt.savefig('../data/orbit_share.png')
t = pd.read_csv('../data/toi_matches.csv'); b = t[t.partner_has_orbit & (t.pair_theta <= 42)].sort_values('pair_theta'); b.to_csv('../data/toi_blend_leads.csv', index=False); print(len(b)); print(b[['kind', 'name', 'tic', 'disposition', 'pair_theta', 'star_has_orbit']].to_string())

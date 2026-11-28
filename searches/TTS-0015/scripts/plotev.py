"""Plot one event: PDCSAP + SAP + background + centroid around t0 (+-2 d). plotev.py tic sector t0 kind out.png"""
import sys; sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '/home/user/work/exo')
import lccache as lc, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tic, s, t0, kind, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
L = lc.lightcurve(tic, 'tess-spoc'); m = (L['sector'] == s) & (np.abs(L['time'] - t0 - 0.5) < 2.5)
q = L['quality'][m]; t = L['time'][m]; g = q == 0
fig, ax = plt.subplots(4, 1, figsize=(8, 9), sharex=True)
for a, col, lab in zip(ax, ['pdcsap_flux', 'sap_flux', 'sap_bkg', 'mom_centr1'], ['PDCSAP', 'SAP', 'background', 'centroid col']):
    y = L[col][m].astype(float)
    if lab in ('PDCSAP', 'SAP'):
        y = y / np.nanmedian(y[g]); y = (2 - y) if kind == 'inverted' and lab == 'PDCSAP' else y
    a.plot(t[g], y[g], '.', ms=2); a.plot(t[~g], y[~g], 'x', ms=3, c='r'); a.set_ylabel(lab); a.axvline(t0, c='g', lw=0.5)
ax[0].set_title(f'TIC {tic} sector {s} t0={t0:.2f} ({kind}{"; flux flipped" if kind=="inverted" else ""})')
plt.tight_layout(); plt.savefig(out, dpi=80)

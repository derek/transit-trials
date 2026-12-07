"""Picture of each sector's out-of-dip image and difference image (light lost in the dips, in units of its noise),
with Gaia stars marked. Oasis = red ring; the two brighter neighbours = orange rings."""
import glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fs = sorted(glob.glob('data/diff_s*.npz'))
fig, ax = plt.subplots(2, len(fs), figsize=(3.2 * len(fs), 6.6))
for k, f in enumerate(fs):
    z = np.load(f)
    s = int(f[-8:-4])
    for row, (img, title) in enumerate([(np.log10(np.clip(z['med'], 1, None)), f'S{s} out of dip (log)'),
                                        (z['diff'] / z['err'], f'S{s} light lost / noise')]):
        a = ax[row, k]
        im = a.imshow(img, origin='lower', cmap='viridis' if row == 0 else 'RdBu_r',
                      vmin=None if row == 0 else -5, vmax=None if row == 0 else 5)
        m = z['g'] < 15.5
        a.scatter(z['xs'][m], z['ys'][m], s=8, c='w', marker='+', lw=0.7)
        o = np.argmin(z['g'] - 100 * (np.abs(z['g'] - 14.32) < 0.02))
        a.scatter(z['xs'][o], z['ys'][o], s=120, facecolors='none', edgecolors='red', lw=1.5)
        for gg in (12.71, 12.97):
            j = np.argmin(np.abs(z['g'] - gg))
            a.scatter(z['xs'][j], z['ys'][j], s=120, facecolors='none', edgecolors='orange', lw=1.5)
        a.set_xlim(-0.5, 14.5); a.set_ylim(-0.5, 14.5); a.set_title(title, fontsize=9); a.set_xticks([]); a.set_yticks([])
        plt.colorbar(im, ax=a, fraction=0.046)
plt.tight_layout(); plt.savefig('data/diff_images.png', dpi=110)

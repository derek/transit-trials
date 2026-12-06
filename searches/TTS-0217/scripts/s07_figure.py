"""Picture of s03's pixel maps: significance of the eclipse shape and of the wave shape in each pixel, sectors 61 and
88, with the target (x) and the known eclipsing pair TIC 110106902 (+) marked."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
X = json.load(open('data/pixels.json'))
fig, ax = plt.subplots(2, 2, figsize=(9, 8.5))
for i, sec in enumerate(('61', '88')):
    for j, lab in enumerate(('eclipse', 'wave')):
        A, E, B = np.load(f'data/{lab}_map_s{sec}.npy'); a = ax[j, i]
        im = a.imshow(A / E, origin='lower', cmap='RdBu_r', vmin=-30, vmax=30); plt.colorbar(im, ax=a, label='sigma')
        tx, ty = X[sec]['target_px']; a.plot(tx, ty, 'kx', ms=12, mew=2, label='TIC 110107016 (target)')
        nb = [n for n in X[sec]['wave']['nearest_neighbours_to_centroid'] if n['source'] == '5614868921409417984'][0]
        a.plot(nb['x'], nb['y'], 'k+', ms=14, mew=2, label='TIC 110106902 (known eclipsing pair)')
        a.set_title(f'Sector {sec}: where the {"7.06-d eclipses come" if lab == "eclipse" else "1.69-d wave comes"} from', fontsize=9)
        if i == 0 and j == 0: a.legend(fontsize=7, loc='lower right')
fig.tight_layout(); fig.savefig('data/pixel_maps.png', dpi=90)

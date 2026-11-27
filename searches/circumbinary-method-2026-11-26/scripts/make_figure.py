"""Figure for REPORT.md: the known planet TOI-1338 b folded on the ordinary clock and on the corrected
clock. Reads the stored search result of the real pass (data/real_vetted.jsonl[.gz]); nothing is refitted.

    python3 make_figure.py        # writes ../figures/toi1338_clock.png
"""
import os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
from transit import data, circumbinary as cb
import summarize as S

TIC = 260128333
r = [r for r in S.rows('real') if r['tic'] == TIC][0]
pk = max((p for p in r['peaks'] if S.quality(p)), key=lambda p: p['snr'])
b = r['binary']; B = cb.Binary(b['P'], b['T0'], b['ecc'], b['omega'])
t, f, sd, _ = cb.prep(data.load(TIC, r['src']), B)
P = pk['P']
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for a, clock, title in ((ax[0], t, 'Ordinary clock: the dips land up to a day apart'),
                        (ax[1], cb.warp(t, pk['A'], B), "Clock corrected for the star's swing: the dips line up")):
    ph = ((clock - pk['t0u'] + 0.5 * P) % P) - 0.5 * P
    m = np.abs(ph) < 2.5
    a.plot(ph[m], (f[m] - 1) * 100, '.', ms=2.5, color='0.55')
    edges = np.arange(-2.5, 2.5001, 0.125); mid = 0.5 * (edges[1:] + edges[:-1])
    idx = np.digitize(ph[m], edges) - 1
    med = [np.median(f[m][idx == i]) if np.sum(idx == i) > 3 else np.nan for i in range(len(mid))]
    a.plot(mid, (np.array(med) - 1) * 100, '-', color='C3', lw=1.8)
    a.set_title(title, fontsize=9.5); a.set_xlabel('days from the expected crossing'); a.set_ylim(-0.45, 0.25)
ax[0].set_ylabel('brightness change (%)')
fig.suptitle('TOI-1338 (TIC 260128333): %d passages of the known planet, period %.2f d' % (pk['ntr'], P), fontsize=10.5)
fig.tight_layout()
out = os.path.join(HERE, '..', 'figures', 'toi1338_clock.png')
fig.savefig(out, dpi=130); print(out, os.path.getsize(out))

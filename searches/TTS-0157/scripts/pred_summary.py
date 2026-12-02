import json, numpy as np, sys
from astropy.time import Time
d = json.load(open(sys.argv[1])); S = d['solutions']
print('n', len(S))
cov = np.array([s['n_c_transits_in_data'] for s in S]); dep = np.array([s['depth_ppm'] for s in S]); m = np.array([s['m_earth'] for s in S]); P = np.array([s['Pc'] for s in S])
print('companion would cross in data (coplanar): %d of %d' % ((cov > 0).sum(), len(S)), ' depth range', dep.min(), dep.max())
print('ttv amp min range', min(s['ttv_amp_min'] for s in S), max(s['ttv_amp_min'] for s in S))
for lo, hi in [(0, 13), (13, 17), (17, 20), (38, 41), (44, 47), (53, 61), (62, 76), (80, 400)]:
    k = (P >= lo) & (P < hi)
    if k.sum(): print(f'P {lo}-{hi}: n {k.sum()} mass {m[k].min():.1f}-{m[k].max():.0f} Me; covered {np.mean(cov[k] > 0):.2f}; depth {dep[k].min():.0f}-{dep[k].max():.0f}')
L = min(len(s['b_times']) for s in S); B = np.array([s['b_times'][:L] for s in S])   # epochs 56..109
lin = 1703.472778806406 + 29.87136090597421 * np.arange(56, 56 + L)
for sec, st in [(120, 4561.), (126, 4724.), (127, 4751.)]:
    for j, t in enumerate(lin):
        if st - 3 < t < st + 30:
            col = B[:, j]; lo, med, hi = np.percentile(col, [2.5, 50, 97.5])
            iso = lambda x: Time(x + 2457000, format='jd').iso[:16]
            print(f'S{sec} (approx. start {iso(st)[:10]}): epoch {56 + j}: straight-line {iso(t)} ; fits {iso(lo)} .. {iso(hi)} UTC (median {iso(med)}), spread {24*(hi-lo):.1f} h')
for j in range(0, 6):
    col = B[:, j]; lo, hi = np.percentile(col, [2.5, 97.5])
    print('next epoch', 56 + j, Time(lo + 2457000, format='jd').iso[:16], '..', Time(hi + 2457000, format='jd').iso[:16], '%.1f h' % (24 * (hi - lo)))

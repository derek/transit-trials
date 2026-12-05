"""Starting P, T0 for the single-dip cases (TTC-0036 Outsize, 0037 Sidecar, 0039 Limbo, 0041 Tremor): BLS on the TESS light curve
near the period on the case page. Writes data/inputs_planets.yaml for docs/gaia_dr4_n6_windows/ephem.py."""
import sys, re, numpy as np, pandas as pd, yaml
sys.path.insert(0, 'docs/gaia_dr4_n6_windows'); sys.path.insert(0, '/mnt/project-files/shared-data')
import ephem
from astropy.timeseries import BoxLeastSquares
ids = pd.read_csv('searches/TTS-0148/data/dr4_ids.csv', dtype=str).set_index('number')
CASE = {'TTC-0036': (13.5627, 8.7, 0.0139), 'TTC-0037': (12.92671, 3.5, 0.0037), 'TTC-0039': (29.75378, 8.0, 0.0056), 'TTC-0041': (19.47231, 7.3, 0.0044)}
cases = []
for c, (P0, L, dep) in CASE.items():
    tic = int(re.search(r'\d+', ids.loc[c, 'id']).group()); d = ephem.load(tic)
    t, f = d['t'], d['f'].copy()
    for s in np.unique(d['sector']): m = d['sector'] == s; f[m] /= np.median(f[m])
    ok = np.abs(f - 1) < 0.3; t, f = t[ok], f[ok]
    pg = np.linspace(P0 * 0.998, P0 * 1.002, 4001)
    r = BoxLeastSquares(t, f).power(pg, [L / 24], objective='snr'); i = int(np.argmax(r.power))
    print(c, tic, 'P', pg[i], 'T0', r.transit_time[i], 'depth', r.depth[i], 'snr', r.depth_snr[i], flush=True)
    cases.append(dict(case=c, tic=tic, signals=[dict(name='transit', P=float(pg[i]), T0=float(r.transit_time[i]), t14_h=L, depth=float(abs(r.depth[i])), start_source='BLS on TESS light curve')]))
yaml.safe_dump({'made': '2026-12-05', 'cases': cases}, open('searches/TTS-0178/data/inputs_planets.yaml', 'w'), sort_keys=False)

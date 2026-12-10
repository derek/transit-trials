"""Recompute the headline numbers of TTS-0317 (Veil, TIC 165281735) from the raw files in data/.

    python3 searches/TTS-0317/scripts/headline_numbers.py   ->  searches/TTS-0317/numbers.json

Inputs (all in data/): catalina_csdr2.csv (Catalina CSDR2), combined_dimming.csv (Gaia DR4 epoch G + ZTF g/r as
magnitudes below normal), dl_EPOCH_PHOTOMETRY.csv (Gaia DR4 G/BP/RP per pass), clock_shape.json (period fit, written
by scripts/clock_shape.py). Nights are built the same way as clock_shape.py: points grouped by whole MJD, median per
night per survey; "dimmed" means 0.3 magnitudes or more below normal.
"""
import csv, json, math, os
import numpy as np
from scipy.stats import fisher_exact

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(HERE, 'data')


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 3), round(c + h, 3)]


pts = []
for r in csv.DictReader(open(os.path.join(D, 'combined_dimming.csv'))):
    pts.append((float(r['mjd']), float(r['dmag_below_baseline']), 'Gaia' if r['band'] == 'GaiaG' else 'ZTF'))
cat = list(csv.DictReader(open(os.path.join(D, 'catalina_csdr2.csv'))))
med = float(np.median([float(x['Mag']) for x in cat]))
pts += [(float(x['MJD']), float(x['Mag']) - med, 'Catalina') for x in cat]

nights = []
for s in ('Catalina', 'Gaia', 'ZTF'):
    a = np.array([(t, d) for t, d, ss in pts if ss == s])
    n = np.round(a[:, 0])
    for u in np.unique(n):
        nights.append((a[n == u, 0].mean(), float(np.median(a[n == u, 1])), s))
nights.sort()
t = np.array([x[0] for x in nights]); dm = np.array([x[1] for x in nights]); sv = np.array([x[2] for x in nights])
dim = dm >= 0.3

out = {'source_files': ['data/catalina_csdr2.csv', 'data/combined_dimming.csv', 'data/dl_EPOCH_PHOTOMETRY.csv',
                        'data/clock_shape.json'],
       'dimmed_means': '0.3 magnitudes or more below normal on that night (median of the night)',
       'surveys': {}}
for s in ('Catalina', 'Gaia', 'ZTF'):
    m = sv == s
    out['surveys'][s] = {
        'nights': int(m.sum()), 'dimmed_nights': int(dim[m].sum()),
        'first_year': int(1858 + (t[m].min() + 321) // 365.25), 'last_year': int(1858 + (t[m].max() + 321) // 365.25),
        'deepest_night_mag': round(float(dm[m].max()), 2),
        'deepest_light_lost_pct': round(100 * (1 - 10 ** (-0.4 * float(dm[m].max()))), 1)}
out['catalina_baseline_mag'] = round(med, 3)
out['nights_total'] = int(len(t)); out['dimmed_total'] = int(dim.sum())
out['span_years'] = round(float((t.max() - t.min()) / 365.25), 1)

cs = json.load(open(os.path.join(D, 'clock_shape.json')))
P, C = cs['P_best'], cs['centre_mjd']
off = ((t - C) / P + 0.5) % 1 - 0.5
inside = np.abs(off) <= 22.0 / 109.15          # +-22 days, the window width kept from the uploaded chart
ki, ni, ko, no = int(dim[inside].sum()), int(inside.sum()), int(dim[~inside].sum()), int((~inside).sum())
out['window'] = {
    'period_days': P, 'period_95': cs['P_boot_95'], 'centre_mjd': C, 'half_width_days': 22,
    'inside': {'nights': ni, 'dimmed': ki, 'frac': round(ki / ni, 3), 'frac95': wilson(ki, ni)},
    'outside': {'nights': no, 'dimmed': ko, 'frac': round(ko / no, 3), 'frac95': wilson(ko, no)},
    'fisher_p_one_sided': float('%.2g' % fisher_exact([[ki, ni - ki], [ko, no - ko]], alternative='greater')[1]),
    'caveat': 'the period was fitted on these same nights, so this split shows the size of the effect, not an independent test'}
cyc = np.round((t - C) / P).astype(int)
cin = {k for k in np.unique(cyc[inside])}
cin_dim = {k for k in np.unique(cyc[inside & dim])}
out['window']['cycles_sampled_inside'] = len(cin); out['window']['cycles_dimmed_inside'] = len(cin_dim)
out['window']['epoch_centre_shift_days'] = {k: v['centre_shift_days'] for k, v in cs['epochs'].items()}
out['window']['next_windows'] = cs['windows']

# colour of the dimming from Gaia's own passes: light lost in BP against RP on dimmed passes
g = list(csv.DictReader(open(os.path.join(D, 'dl_EPOCH_PHOTOMETRY.csv'))))
def col(r, k):
    try:
        return float(r[k])
    except (ValueError, TypeError):
        return float('nan')
G = np.array([col(r, 'g_mag') for r in g]); B = np.array([col(r, 'bp_mag') for r in g]); Rr = np.array([col(r, 'rp_mag') for r in g])
ok = np.isfinite(G) & np.isfinite(B) & np.isfinite(Rr)
G, B, Rr = G[ok], B[ok], Rr[ok]
g0, b0, r0 = np.median(G), np.median(B), np.median(Rr)
deep = (G - g0) >= 0.3
ratio = float(np.median((B[deep] - b0) / (Rr[deep] - r0)))
beta = math.log(ratio) / math.log(777.0 / 511.0)  # dimming ~ wavelength^-beta; BP and RP mean wavelengths ~511 and ~777 nm
out['colour'] = {'gaia_passes_dimmed': int(deep.sum()), 'A_BP_over_A_RP_median': round(ratio, 2), 'beta': round(beta, 2),
                 'beta_note': 'interstellar dust gives about 1.4; 0 is perfectly grey'}

json.dump(out, open(os.path.join(HERE, 'numbers.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))

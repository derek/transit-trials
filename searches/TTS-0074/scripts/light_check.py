"""Third-star light check for the three strongest TTS-0074 triples (29 Nov 2026).

Question: is the system as bright (and as coloured) as two stars, or does it need a third star of
at least the minimum mass the eclipse timing gives?

Method. Main-sequence stars from the Pecaut & Mamajek dwarf table (EEM_dwarf_UBVIJHK_colors_Teff.txt,
version 2022.04.16, downloaded 29 Nov 2026 from https://www.pas.rochester.edu/~emamajek/). The
eclipsing pair is two stars of masses m1 >= m2, plus a third star of mass m3 (0 = no third star, or
1 to 2.5 times the minimum mass the timing gives for that pair). Each pair star must give at least
its own eclipse depth of the light (RP band, close to TESS's), and the ratio of the two eclipse depths
sets the ratio of the two stars' surface brightness (allowed error 0.1 dex).
Light is added in Gaia G, BP, RP and 2MASS Ks; dust dimming A_V is free within a range set by the
distance. Compared with: absolute G, BP-RP and G-Ks from Gaia DR3 (parallax, photometry) and
2MASS Ks (TIC). Allowed scatter: 0.20 mag in absolute G (age and metal content move stars this
much), 0.04 in BP-RP, 0.08 in G-Ks. The third star's minimum mass is recomputed for each pair
mass 2m from the timing fit's mass function.

Output: data/light_check.json.  Usage: python3 light_check.py /path/to/EEM_dwarf...txt /path/to/gaia3.csv
"""
import json, sys, hashlib
import numpy as np, pandas as pd
from scipy.optimize import brentq

EEM, GAIA = sys.argv[1], sys.argv[2]
HERE = __file__.rsplit('/scripts/', 1)[0]
cols = None; rows = []
for line in open(EEM, encoding='latin-1'):
    if line.startswith('#SpT') and cols is None:
        cols = line[1:].split()
        continue
    if cols and line.strip() and not line.startswith('#'):
        p = line.split()
        if len(p) < len(cols) or not p[0][-1] == 'V':
            continue
        rows.append(p[:len(cols)])
    if cols and line.startswith('#SpT') and rows:
        break
T = pd.DataFrame(rows, columns=cols)
for c in ('Msun', 'M_G', 'Bp-Rp', 'G-Rp', 'M_Ks'):
    T[c] = pd.to_numeric(T[c], errors='coerce')
T = T.dropna(subset=['Msun', 'M_G', 'Bp-Rp', 'G-Rp', 'M_Ks']).sort_values('Msun')
T = T.drop_duplicates('Msun')
lm = np.log10(T.Msun.values)
def mags(m):
    """absolute G, BP, RP, Ks of a main-sequence star of mass m (Suns), table range only."""
    x = np.log10(m)
    G = np.interp(x, lm, T.M_G.values); rp = G - np.interp(x, lm, T['G-Rp'].values)
    bp = rp + np.interp(x, lm, T['Bp-Rp'].values); K = np.interp(x, lm, T.M_Ks.values)
    return np.array([G, bp, rp, K])
MMIN, MMAX = T.Msun.min(), T.Msun.max()
EXT = np.array([0.789, 1.002, 0.589, 0.078])      # A_band / A_V (Wang & Chen 2019)

g = pd.read_csv(GAIA, dtype={'source_id': str}).set_index('source_id')
fits = {int(t): json.load(open(f'{HERE}/data/fits/{t}.json')) for t in (470124714, 418292424, 427240420)}
STARS = [  # tic, Gaia DR3 id (text), 2MASS Ks and error (TIC v8.2), largest A_V allowed for the distance
    (470124714, '2299096272724205184', 7.951, 0.024, 0.15),
    (418292424, '554378989702522368', 7.556, 0.020, 0.50),
    (427240420, '2217223819424989440', 9.164, 0.022, 0.05),
]
SIG = np.array([0.20, 0.04, 0.08])
out = dict(table=dict(file='EEM_dwarf_UBVIJHK_colors_Teff.txt', url='https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt',
                      sha256=hashlib.sha256(open(EEM, 'rb').read()).hexdigest(), fetched='2026-11-29'),
           scatter=dict(M_G=0.20, BP_RP=0.04, G_Ks=0.08), stars={})
DEPTHS = {}   # deeper and shallower eclipse depth (fraction of all light), from data/etv_summary.csv
_e = pd.read_csv(f'{HERE}/data/etv_summary.csv').set_index('tic')
for t in fits: DEPTHS[t] = (float(_e.loc[t, 'pc_d0']), float(_e.loc[t, 'sec_depth']))
x = np.log10(T.Msun.values); RAD = pd.to_numeric(T.R_Rsun, errors='coerce').values
def table_grid(m):
    """absolute G, BP, RP, Ks (rows) and radius for main-sequence masses m (array)."""
    lmv = np.log10(m)
    G = np.interp(lmv, x, T.M_G.values); rp = G - np.interp(lmv, x, T['G-Rp'].values)
    bp = rp + np.interp(lmv, x, T['Bp-Rp'].values); K = np.interp(lmv, x, T.M_Ks.values)
    ok = np.isfinite(RAD); R = 10 ** np.interp(lmv, x[ok], np.log10(RAD[ok]))
    return np.vstack([G, bp, rp, K]), R
M1 = np.exp(np.linspace(np.log(0.12), np.log(3.5), 70))
Q = np.linspace(0.15, 1.0, 35)
SIG_SB = 0.10    # allowed error in log10 of the surface-brightness ratio (dex): limb darkening, grazing, oval orbit
for tic, sid, K, Ke, avmax in STARS:
    r = g.loc[sid]; d = 1000 / r.parallax; mu = 5 * np.log10(d / 10)
    obs_m = np.array([r.phot_g_mean_mag, r.phot_bp_mean_mag, r.phot_rp_mean_mag, K]) - mu
    obs = np.array([obs_m[0], obs_m[1] - obs_m[2], obs_m[0] - obs_m[3]])
    fm = fits[tic]['fm']; d1, d2 = DEPTHS[tic]
    m1 = np.repeat(M1, len(Q)); m2 = m1 * np.tile(Q, len(M1)); keep = m2 >= 0.1; m1, m2 = m1[keep], m2[keep]
    mins = np.array([brentq(lambda m: m ** 3 / (a + m) ** 2 - fm, 1e-6, 100) for a in m1 + m2])
    A1, R1 = table_grid(m1); A2, R2 = table_grid(m2)
    F1, F2 = 10 ** (-0.4 * A1), 10 ** (-0.4 * A2)
    sb = np.log10((F2[2] / R2 ** 2) / (F1[2] / R1 ** 2)); sb_obs = np.log10(d2 / d1)
    rows = []
    for k3, frac in enumerate([0.0] + list(np.linspace(1.0, 2.5, 31))):
        m3 = mins * frac if frac else np.zeros_like(mins)
        F3 = np.zeros_like(F1) if not frac else 10 ** (-0.4 * table_grid(np.clip(m3, 0.1, 3.5))[0])
        if frac: F3[:, m3 < 0.1] = 0.0    # below the table: too faint to matter
        Ft = F1 + F2 + F3
        for av in np.linspace(0, avmax, 6):
            Mt = -2.5 * np.log10(Ft) + EXT[:, None] * av
            mod = np.vstack([Mt[0], Mt[1] - Mt[2], Mt[0] - Mt[3]])
            c = np.sum(((mod - obs[:, None]) / SIG[:, None]) ** 2, axis=0) + ((sb - sb_obs) / SIG_SB) ** 2
            bad = (F1[2] / Ft[2] < d1) | (F2[2] / Ft[2] < d2) | (m3 > 3.5)   # each star must give at least its eclipse depth of the light
            c = np.where(bad, np.inf, c)
            for i in np.flatnonzero(np.isfinite(c)):
                rows.append((c[i], m1[i], m2[i], m3[i], av, mins[i], F3[2, i] / Ft[2, i], *mod[:, i]))
    R = pd.DataFrame(rows, columns=['chi2', 'm1', 'm2', 'm3', 'A_V', 'm3min', 'third_share_RP', 'M_G', 'BP_RP', 'G_Ks'])
    two, three = R[R.m3 == 0], R[R.m3 > 0]
    b2, b3 = two.loc[two.chi2.idxmin()], three.loc[three.chi2.idxmin()]
    ok3 = three[three.chi2 < b3.chi2 + 4]
    rng = lambda c: [round(float(ok3[c].min()), 3), round(float(ok3[c].max()), 3)]
    out['stars'][str(tic)] = dict(
        gaia_dr3=sid, dist_pc=round(float(d), 2), eclipse_depths=[d1, d2],
        observed=dict(M_G=round(obs[0], 3), BP_RP=round(obs[1], 3), G_Ks=round(obs[2], 3)),
        two_stars=b2.round(4).to_dict(), three_stars=b3.round(4).to_dict(),
        three_star_ranges=dict(m1=rng('m1'), m2=rng('m2'), m3=rng('m3'), third_share_RP=rng('third_share_RP'), A_V=rng('A_V')),
        delta_chi2_two_minus_three=round(float(b2.chi2 - b3.chi2), 2))
    print(tic, 'obs', obs.round(3), 'depths', round(d1, 3), round(d2, 3))
    print('  two  ', b2.round(3).to_dict())
    print('  three', b3.round(3).to_dict())
    print('  ranges', out['stars'][str(tic)]['three_star_ranges'])
json.dump(out, open(f'{HERE}/data/light_check.json', 'w'), indent=1, default=float)

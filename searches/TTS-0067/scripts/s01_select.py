"""Sample for TTS-0067 (self-lensing search, slice 1). Run from a scratch folder; steps as run on 2026-11-28:
1. Gaia DR3 astrometric orbits (project copy /mnt/project-files/discovery-gaia-dr4/data/dr3_nss_astro_orbits.csv,
   100,000 rows from nss_two_body_orbit): period 10-1000 d, parallax > 5 sigma, inclination 80-100 deg from the
   Thiele-Innes constants -> edgeon.csv (13,545).
2. s01b_gaia_source.py: G, BP-RP, RUWE, ra/dec from gaiadr3.gaia_source (Heidelberg TAP) -> gs.csv.
3. Main-sequence cut (4.5 BP-RP - 1.5 < M_G < 4.5 BP-RP + 2.5, 1 < M_G < 13), star mass M1 from M_G (table below),
   AMRF = (a1 / P^(2/3)) / M1^(1/3) (Shahaf et al. 2019). Keep AMRF above the largest value a luminous companion
   (one star, or a close pair of equal stars, light ~ mass^3.5) can give: 0.4525 for every M1 with this light law.
   Approximate: real G-band light is not exactly mass^3.5. Also orbit significance > 10 -> class3.csv (1,128).
4. TIC id: nearest TESS-SPOC full-frame target (sectors 1-86 target lists at MAST hlsps/tess-spoc/target_lists)
   within 4 arcsec -> sample.csv (205 stars, median separation 0.4").
M2dark = companion mass if it gives no light: M2 / (M1 + M2)^(2/3) = a1 / P^(2/3)."""
import pandas as pd, numpy as np, glob, sys
from scipy.spatial import cKDTree
d = pd.read_csv('/mnt/project-files/discovery-gaia-dr4/data/dr3_nss_astro_orbits.csv')
A, B, F, G = d.a_thiele_innes, d.b_thiele_innes, d.f_thiele_innes, d.g_thiele_innes
u = (A*A + B*B + F*F + G*G) / 2; v = A*G - B*F
a0 = np.sqrt(u + np.sqrt((u + v) * (u - v))); cosi = v / a0**2
d['a0'] = a0; d['inc'] = np.degrees(np.arccos(np.clip(cosi, -1, 1)))
d['a1au'] = a0 / d.parallax; d['Pyr'] = d.period / 365.25; d['A'] = d.a1au / d.Pyr**(2/3)
m = d.period.between(10, 1000) & (np.abs(cosi) < np.cos(np.radians(80))) & (d.parallax > 5 * d.parallax_error)
d[m].to_csv('edgeon.csv', index=False)
if len(sys.argv) > 1 and sys.argv[1] == 'step1':
    sys.exit()
d = pd.read_csv('edgeon.csv').merge(pd.read_csv('gs.csv'), on='source_id')
d['MG'] = d.phot_g_mean_mag + 5 * np.log10(d.parallax / 100)
ms = (d.MG > 4.5*d.bp_rp - 1.5) & (d.MG < 4.5*d.bp_rp + 2.5) & (d.MG > 1) & (d.MG < 13)
d['M1'] = np.interp(d.MG, [1,2,3,4,4.7,5.5,6.3,7,8,9,10,11,12,13], [2.0,1.6,1.35,1.13,1.0,0.9,0.8,0.72,0.6,0.5,0.42,0.3,0.22,0.16])
d['AMRF'] = d.A / d.M1**(1/3)
lum = lambda m: m**3.5
def limit(M1):
    q = np.linspace(0.01, 1.5, 600); M2 = q * M1
    one = q/(1+q)**(2/3) - lum(M2)/(lum(M1)+lum(M2)) * (1+q)**(1/3)
    pair = q/(1+q)**(2/3) - 2*lum(M2/2)/(lum(M1)+2*lum(M2/2)) * (1+q)**(1/3)
    return max(one.max(), pair.max())
d['lim'] = [limit(x) for x in d.M1]
m2 = np.linspace(0.01, 30, 30000)
d['M2dark'] = [m2[np.argmin(abs(m2/(r.M1+m2)**(2/3) - r.A))] for r in d.itertuples()]
s = d[ms & (d.AMRF > d.lim) & (d.significance > 10)].copy(); s.to_csv('class3.csv', index=False)
tl = pd.concat([pd.read_csv(f, comment='#', header=None, names=['tic','ra','dec']).assign(sec=int(f[-8:-4]))
                for f in sorted(glob.glob('tl/s*.csv'))])
g = tl.groupby('tic').agg(ra=('ra','first'), dec=('dec','first'), nsec=('sec','nunique')).reset_index()
xyz = lambda ra, dec: np.c_[np.cos(np.radians(dec))*np.cos(np.radians(ra)), np.cos(np.radians(dec))*np.sin(np.radians(ra)), np.sin(np.radians(dec))]
dd, ii = cKDTree(xyz(g.ra.values, g.dec.values)).query(xyz(s.ra.values, s.dec.values)); sep = dd * 206265
s['tic'] = np.where(sep < 4, g.tic.values[ii], -1); s['sep'] = sep; s['nsec'] = np.where(sep < 4, g.nsec.values[ii], 0)
s[s.tic > 0].sort_values('phot_g_mean_mag').to_csv('sample_all.csv', index=False)

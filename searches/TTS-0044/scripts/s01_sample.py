"""Step 1: known hot subdwarfs (Culpan+2022, VizieR J/A+A/662/A40/knownhsd, 6,616 spectroscopically
classified) that TESS observed at 2-min cadence (TESS 2-min target lists S1-S100).
Match both J2000 (_RA.icrs) and Gaia-epoch (RA_ICRS) positions within 3"; keep the closer (WD-run lesson)."""
import pandas as pd, numpy as np, glob, re
from astropy.coordinates import SkyCoord; import astropy.units as u
h = pd.read_csv('dl/knownhsd.tsv', sep='\t', comment='#', low_memory=False)
h = h[pd.to_numeric(h['GaiaEDR3'], errors='coerce').notna()].copy()
for c in h.columns:
    if c not in ('Name', 'SpClass', 'SpClassS'): h[c] = pd.to_numeric(h[c], errors='coerce')
for c in ('Name', 'SpClass', 'SpClassS'): h[c] = h[c].astype(str).str.strip()
print('known hot subdwarfs', len(h))
rows = []
for f in sorted(glob.glob('dl/tl/2m_*.txt')):
    s = int(re.match(r'.*/2m_(\d+)\.txt', f).group(1))
    t = pd.read_csv(f, comment='#', sep=r'\s+', header=None, names=['tic', 'cam', 'ccd', 'tmag', 'ra', 'dec'])
    t['sector'] = s; rows.append(t)
tl = pd.concat(rows); print('target-list rows', len(tl))
u_t = tl.drop_duplicates('tic')
c2 = SkyCoord(u_t.ra.values * u.deg, u_t.dec.values * u.deg)
i1, s1, _ = SkyCoord(h['_RA.icrs'].values * u.deg, h['_DE.icrs'].values * u.deg).match_to_catalog_sky(c2)
i2, s2, _ = SkyCoord(h['RA_ICRS'].values * u.deg, h['DE_ICRS'].values * u.deg).match_to_catalog_sky(c2)
use2 = s2.arcsec < s1.arcsec
idx = np.where(use2, i2, i1); sep = np.where(use2, s2.arcsec, s1.arcsec)
h['tic'] = np.where(sep < 3, u_t.tic.values[idx], -1); h['sep_tl'] = sep
m = h[h.tic > 0].copy()
g = tl.groupby('tic').agg(n2m=('sector', 'nunique'), sectors=('sector', lambda x: ','.join(map(str, sorted(set(x))))), tmag=('tmag', 'min'))
m = m.merge(g, left_on='tic', right_index=True)
m['tmag_ok'] = (m.tmag - m.GGAIA).abs() < 1.0    # TIC row must be the same star (hot stars: Tmag ~ G + 0..0.6)
print('with 2-min data', len(m), ' Tmag mismatch', (~m.tmag_ok).sum(), ' dup tic', m.tic.duplicated().sum())
print(m[m.tmag_ok].SpClass.value_counts().head(10)); print('G quantiles', m.GGAIA.quantile([.1, .5, .9]).round(2).to_dict())
print('sectors per star', m.n2m.describe().round(1).to_dict())
m.to_csv('sdb_sample.csv', index=False)

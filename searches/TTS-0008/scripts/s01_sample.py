"""Step 1: white dwarfs (Gentile Fusillo+2021, Pwd>0.75, G<18.5) that TESS observed at 2-min or 20-s cadence.
Match: GF21 J2000 position (PM applied by VizieR) vs TESS target-list RA/Dec (TIC, J2000) within 3 arcsec."""
import pandas as pd, numpy as np, glob, re
from astropy.coordinates import SkyCoord; import astropy.units as u
wd = pd.read_csv('dl/gf21.tsv', sep='\t', comment='#', skiprows=[0], low_memory=False)
# skip unit/dash rows
wd = wd[pd.to_numeric(wd['GaiaEDR3'], errors='coerce').notna()].copy()
for c in wd.columns:
    if c not in ('WDJname',): wd[c] = pd.to_numeric(wd[c], errors='coerce')
print('WDs', len(wd))
rows = []
for f in sorted(glob.glob('dl/tl/*.txt')):
    cad, s = re.match(r'.*/(2m|20s)_(\d+)\.txt', f).groups()
    t = pd.read_csv(f, comment='#', sep=r'\s+', header=None, names=['tic','cam','ccd','tmag','ra','dec'])
    t['cad'] = cad; t['sector'] = int(s); rows.append(t)
tl = pd.concat(rows); print('target-list rows', len(tl))
u_t = tl.drop_duplicates('tic')
c1 = SkyCoord(wd['_RA.icrs'].values*u.deg, wd['_DE.icrs'].values*u.deg)
c2 = SkyCoord(u_t.ra.values*u.deg, u_t.dec.values*u.deg)
idx, sep, _ = c1.match_to_catalog_sky(c2)
# TIC positions are mostly epoch 2000, but some come straight from Gaia (epoch 2015.5): try both
c3 = SkyCoord(wd['RA_ICRS'].values*u.deg, wd['DE_ICRS'].values*u.deg)
idx2, sep2, _ = c3.match_to_catalog_sky(c2)
use2 = sep2.arcsec < sep.arcsec
idx = np.where(use2, idx2, idx); sepa = np.where(use2, sep2.arcsec, sep.arcsec)
wd['tic'] = np.where(sepa < 3, u_t.tic.values[idx], -1); wd['sep_tl'] = sepa; wd['match_epoch'] = np.where(use2, 2016, 2000)
m = wd[wd.tic > 0].copy()
g = tl.groupby('tic').agg(n2m=('cad', lambda x: (x=='2m').sum()), n20s=('cad', lambda x: (x=='20s').sum()),
                          sectors=('sector', lambda x: ','.join(map(str, sorted(set(x))))), tmag=('tmag','min'))
m = m.merge(g, left_on='tic', right_index=True)
print('WDs with 2-min/20-s data', len(m), ' with 20-s', (m.n20s>0).sum(), ' duplicates tic', m.tic.duplicated().sum())
# TIC row must be the same star: Tmag within 1 mag of G (WDs: Tmag ~ G - 0..0.5)
m['tmag_ok'] = (m.tmag - m.Gmag).abs() < 1.0
print('Tmag mismatch (dropped later):', (~m.tmag_ok).sum(), ' 2016-epoch matches:', (m.match_epoch==2016).sum())
m.to_csv('wd_sample.csv', index=False)

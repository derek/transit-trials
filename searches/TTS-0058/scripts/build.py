"""Tier-1 target list for Gaia DR4 Search 1, one sky patch: FGK dwarfs G 13.5-16.5 within ~1 kpc,
matched to TESS-SPOC full-frame target lists (which sectors have a NASA light curve)."""
import sys, glob, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
name, ra0, dec0, rad = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
g = pd.read_csv(f'gaia_{name}.csv')
n_gaia = len(g)
g['abs_g'] = g.phot_g_mean_mag + 5*np.log10(g.parallax/100.)
ms = 2.9*g.bp_rp + 2.3            # rough main-sequence absolute G for 0.45 < BP-RP < 1.8
g['dabs'] = g.abs_g - ms
dw = g[(g.dabs >= -1.0) & (g.dabs <= 1.5)].copy()
# propagate Gaia (epoch 2016) to 2000 for matching against TIC positions (epoch 2000)
dt = -16.0
pmra = dw.pmra.fillna(0); pmdec = dw.pmdec.fillna(0)
ra2000 = dw.ra + pmra*dt/3.6e6/np.cos(np.radians(dw.dec)); dec2000 = dw.dec + pmdec*dt/3.6e6
gc = SkyCoord(ra2000.values*u.deg, dec2000.values*u.deg)
cen = SkyCoord(ra0*u.deg, dec0*u.deg)
sectors = {}; tic = np.zeros(len(dw), dtype=np.int64); seps = np.full(len(dw), np.nan)
files = sorted(glob.glob('tl/s0*.csv'))
for f in files:
    s = int(f[-8:-4])
    t = pd.read_csv(f, comment='#', names=['tic','ra','dec'])
    tc = SkyCoord(t.ra.values*u.deg, t.dec.values*u.deg)
    m = tc.separation(cen).deg < rad + 0.05
    if not m.any(): continue
    t = t[m]; tc = tc[m]
    idx, sep, _ = gc.match_to_catalog_sky(tc)
    tidx, tsep, _ = tc.match_to_catalog_sky(gc)   # mutual nearest
    ok = (sep.arcsec < 2.0) & (tidx[idx] == np.arange(len(gc)))
    for i in np.where(ok)[0]:
        sectors.setdefault(i, []).append(s); tic[i] = t.tic.values[idx[i]]; seps[i] = sep.arcsec[i]
dw['tic'] = np.where(tic > 0, tic, -1)
dw['match_sep_arcsec'] = np.round(seps, 3)
dw['spoc_ffi_sectors'] = [';'.join(map(str, sorted(sectors.get(i, [])))) for i in range(len(dw))]
dw['n_spoc_ffi_sectors'] = [len(sectors.get(i, [])) for i in range(len(dw))]
dw['patch'] = name
cols = ['source_id','tic','ra','dec','parallax','parallax_over_error','phot_g_mean_mag','bp_rp','abs_g','dabs','ruwe',
        'phot_variable_flag','non_single_star','has_epoch_photometry','n_spoc_ffi_sectors','spoc_ffi_sectors','match_sep_arcsec','patch']
dw = dw[cols].sort_values('phot_g_mean_mag')
dw.to_csv(f'tier1_{name}.csv.gz', index=False, float_format='%.6g')
print(name, 'gaia', n_gaia, 'dwarfs', len(dw), 'with SPOC FFI LC', (dw.n_spoc_ffi_sectors>0).sum(),
      'target lists read', len(files))
for lo,hi in [(13.5,14),(14,14.5),(14.5,15),(15,15.5),(15.5,16),(16,16.5)]:
    s = dw[(dw.phot_g_mean_mag>=lo)&(dw.phot_g_mean_mag<hi)]
    print(f'  G {lo}-{hi}: {len(s)} dwarfs, {int((s.n_spoc_ffi_sectors>0).sum())} with SPOC FFI LC, median sectors {s.n_spoc_ffi_sectors[s.n_spoc_ffi_sectors>0].median()}')

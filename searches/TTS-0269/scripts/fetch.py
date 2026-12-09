"""Cross-match ExoFOP TOI hosts with Gaia DR4 nss_two_body_orbit (inclination). TAP upload, 3 arcsec cone."""
import io, sys, requests, pandas as pd
toi = pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-08.csv')
toi = toi.rename(columns={'TIC ID':'tic','RA':'ra','Dec':'dec','PM RA (mas/yr)':'pmra','PM Dec (mas/yr)':'pmdec'})
print('TOI rows', len(toi), 'stars', toi.tic.nunique(), toi['TESS Disposition'].value_counts().to_dict())
from astropy.coordinates import SkyCoord
import astropy.units as u
c = SkyCoord(toi.ra.values, toi.dec.values, unit=(u.hourangle, u.deg)) if isinstance(toi.ra.iloc[0], str) else SkyCoord(toi.ra.values*u.deg, toi.dec.values*u.deg)
toi['ra_d'] = c.ra.deg; toi['dec_d'] = c.dec.deg
st = toi.drop_duplicates('tic')[['tic','ra_d','dec_d','pmra','pmdec']]
st.to_csv('data/toi_hosts.csv', index=False)
print(len(st))

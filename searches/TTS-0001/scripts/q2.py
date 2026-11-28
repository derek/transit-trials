from astroquery.mast import Observations
import astropy.units as u
from astropy.coordinates import SkyCoord
import numpy as np
c=SkyCoord(ra=105.0,dec=-30.0,unit='deg')
obs=Observations.query_criteria(coordinates=c,radius=3.0*u.deg,provenance_name="TESS-SPOC",dataproduct_type="timeseries",sequence_number=[33,34])
print(len(obs))
prods=Observations.get_product_list(obs)
m=np.array([str(f).endswith('_lc.fits') for f in prods['productFilename']])
p=prods[m]
print(len(p))
with open('uris.txt','w') as f:
    for uri in p['dataURI']: f.write(uri+'\n')

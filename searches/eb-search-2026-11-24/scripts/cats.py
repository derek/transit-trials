from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
c=SkyCoord(105,-30,unit='deg')
V=Vizier(columns=['**','_RAJ2000','_DEJ2000'],row_limit=-1); V.VIZIER_SERVER='vizier.cfa.harvard.edu'
for name,cat in [('vsx','B/vsx/vsx'),('tessEB','J/ApJS/258/16'),('gaiaclass','I/358/vclassre'),('gaiavari','I/358/vclassre'),('gaiaEB','I/358/veb'),('asassn','II/366/catalog')]:
    try:
        r=V.query_region(c,radius=3.3*u.deg,catalog=cat)
        for i,t in enumerate(r):
            t.write(f'cat_{name}_{i}.csv',overwrite=True,format='csv'); print(name,i,len(t),t.colnames[:8])
    except Exception as e: print(name,'ERR',e)

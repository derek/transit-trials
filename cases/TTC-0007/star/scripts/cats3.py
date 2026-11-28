import warnings; warnings.filterwarnings('ignore')
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
import json, numpy as np
V=Vizier(columns=['**','_r'],row_limit=2000); V.VIZIER_SERVER='vizier.cfa.harvard.edu'
tgt=SkyCoord(66.18978863,-62.00845505,unit='deg')
abdor=SkyCoord(82.18651,-65.44967,unit='deg')
o={}
for name,cid,rad in [('eRASS1','J/A+A/682/A34',60),('GUVcat','II/335',20),('2RXS','J/A+A/588/A103',60)]:
    r=V.query_region(abdor,radius=rad*u.arcsec,catalog=cid); print('AB Dor control',name,{t:len(r[t]) for t in r.keys()})
    o[name+'_ABDor']={t:len(r[t]) for t in r.keys()}
for name,cid,rad in [('eRASS1','J/A+A/682/A34',900),('GUVcat','II/335',600),('Andrae','J/ApJS/267/8',300),('Zhang','J/MNRAS/524/1855',300)]:
    r=V.query_region(tgt,radius=rad*u.arcsec,catalog=cid)
    for t in r.keys():
        tab=r[t]; print('field',name,t,len(tab),'nearest',np.round(np.sort(np.asarray(tab['_r'],float))[:3],1), tab.colnames[:12])
        o[name+'_field_'+t]=len(tab)
        if name=='GUVcat':
            print('  NUV mags', np.round(np.sort(np.asarray(tab['NUVmag'],float))[-5:],2) if 'NUVmag' in tab.colnames else '')
json.dump(o,open('catalogue_controls.json','w'),indent=1)

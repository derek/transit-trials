import warnings; warnings.filterwarnings('ignore')
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord
import json, datetime
V=Vizier(columns=['**','_r'],row_limit=200); V.VIZIER_SERVER='vizier.cfa.harvard.edu'
tgt=SkyCoord(66.18978863,-62.00845505,unit='deg')
prox=SkyCoord(217.42894,-62.67949,unit='deg')
cats={'eRASS1 main':('J/A+A/682/A34',60),'2RXS':('J/A+A/588/A103',60),'4XMM-DR13':('IX/69',30),'4XMM-DR14':('IX/71',30),'CSC 2.1':('IX/70',30),
 'GALEX GUVcat AIS':('II/335',10),'GALEX BCS DR5':('II/312',10),'Andrae+2023 XP':('J/ApJS/267/8',3),'Zhang+2023 XP':('J/MNRAS/524/1855',3),
 'El-Badry+2021 wide binaries':('J/MNRAS/506/2269',5),'GCNS':('J/A+A/649/A6',5)}
out={'fetched_utc':datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'server':'vizier.cfa.harvard.edu','results':{}}
for name,(cid,r) in cats.items():
    rec={}
    for lab,c,rad in [('target',tgt,r),('control_proxima',prox,max(r,30))]:
        if lab=='control_proxima' and name in ('Andrae+2023 XP','Zhang+2023 XP','El-Badry+2021 wide binaries','GCNS'):
            continue
        try:
            res=V.query_region(c,radius=rad*u.arcsec,catalog=cid)
            rec[lab]={t:len(res[t]) for t in res.keys()}
            if lab=='target':
                for t in res.keys():
                    tab=res[t]; rec.setdefault('rows',{})[t]=[{k:(str(row[k])) for k in tab.colnames[:40]} for row in tab[:5]]
        except Exception as e:
            rec[lab]='ERROR '+repr(e)[:150]
    out['results'][name]=dict(catalog=cid,radius_arcsec=r,**rec)
    print(name,cid,{k:v for k,v in rec.items() if k!='rows'})
json.dump(out,open('catalogues.json','w'),indent=1)

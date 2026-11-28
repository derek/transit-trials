import sys, os, requests
from astroquery.mast import Observations
tic=int(sys.argv[1])
obs=Observations.query_criteria(target_name=str(tic), obs_collection='TESS', dataproduct_type='timeseries', provenance_name='SPOC')
prods=Observations.get_product_list(obs)
m=[p for p in prods if str(p['productFilename']).endswith('_lc.fits') and 'fast' not in str(p['productFilename'])]
print(tic,len(obs),len(m))
for p in m:
    fn=p['productFilename']; sec=int(fn.split('-s')[1][:4])
    out=f'lc/{tic}_s{sec:03d}.fits'
    if os.path.exists(out): continue
    r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':p['dataURI']},timeout=120)
    if r.ok and r.content[:6]==b'SIMPLE': open(out,'wb').write(r.content)
    else: print('fail',fn,r.status_code)

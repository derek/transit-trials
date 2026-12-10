"""Download small SPHEREx DR1 cutouts around Veil (IRSA IBE cutout service) for every image in spherex_images.csv."""
import csv, re, os, requests
from concurrent.futures import ThreadPoolExecutor
RA,DEC=156.44496768,27.05452388
rows=list(csv.DictReader(open('spherex_images.csv')))
def one(r):
    out='spx/'+r['obs_id']+'_'+r['energy_bandpassname'][-2:]+'.fits'
    if os.path.exists(out) and os.path.getsize(out)>100000: return 'have'
    try:
        x=requests.get(r['access_url'],timeout=120).text
        m=re.search(r'<TD>(https://irsa\.ipac\.caltech\.edu/ibe/data/spherex/dr1/level2/[^<]*\.fits)</TD>',x)
        if not m: return 'nolink'
        f=requests.get(m.group(1),params={'center':f'{RA},{DEC}','size':'0.035deg'},timeout=300)
        if f.status_code!=200 or len(f.content)<100000: return f'bad{f.status_code}'
        open(out,'wb').write(f.content); return 'ok'
    except Exception as e: return 'err'
with ThreadPoolExecutor(12) as ex: res=list(ex.map(one,rows))
from collections import Counter; print(Counter(res))

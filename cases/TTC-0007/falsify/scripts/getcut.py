import requests,zipfile,io,os,sys,time
from concurrent.futures import ThreadPoolExecutor
ra,de=66.1882793443072,-62.0085242002372
r=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={de}&radius=0m",timeout=120).json()
secs=[(int(x['sector']),x['camera'],x['ccd']) for x in r['results']]
print(secs,flush=True)
import json; json.dump(secs,open('sectors.json','w'))
def cut(s):
    fn=f'cut/s{s}.fits'
    if os.path.exists(fn): return
    for k in range(4):
        try:
            z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={de}&y=15&x=15&sector={s}",timeout=900)
            zf=zipfile.ZipFile(io.BytesIO(z.content)); open(fn,'wb').write(zf.read(zf.namelist()[0])); print('ok',s,flush=True); return
        except Exception as e: print('retry',s,repr(e)[:80],flush=True); time.sleep(5*(k+1))
with ThreadPoolExecutor(4) as ex: list(ex.map(cut,[s[0] for s in secs]))
print('DONE')

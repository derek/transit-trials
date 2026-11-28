import requests,zipfile,io,os,sys,time,json
from concurrent.futures import ThreadPoolExecutor
STARS={53820968:(103.678071,-28.948485),64143368:(106.425322,-27.285894),300560295:(112.915987,-68.133213),
       167208380:(97.308988,-67.419825),55369219:(77.508485,-61.599716),167304040:(98.007507,-67.843945)}
jobs=[]
for tic,(ra,de) in STARS.items():
    r=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={de}&radius=0m",timeout=120).json()
    secs=sorted(int(x['sector']) for x in r['results'])
    if tic not in (53820968,64143368):   # triples: 4 sectors spread over the baseline
        idx=[0,len(secs)//3,2*len(secs)//3,len(secs)-1]; secs=sorted(set(secs[i] for i in idx))
    print(tic,secs,flush=True)
    jobs+= [(tic,ra,de,s) for s in secs]
def cut(j):
    tic,ra,de,s=j; fn=f'cut/{tic}_s{s}.fits'
    if os.path.exists(fn): return
    for k in range(4):
        try:
            z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={de}&y=15&x=15&sector={s}",timeout=900)
            zf=zipfile.ZipFile(io.BytesIO(z.content)); open(fn,'wb').write(zf.read(zf.namelist()[0])); print('ok',tic,s,flush=True); return
        except Exception as e: print('retry',tic,s,repr(e)[:80],flush=True); time.sleep(5*(k+1))
    print('FAILED',tic,s,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(cut,jobs))
print('DONE')

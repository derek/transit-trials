"""SPOC TCE cross-match (all bulk dvr-tcestats lists at MAST): by TIC id (targets + bright neighbours)
and by period (+harmonics) for any TIC within 1 deg of each target."""
import requests,re,os,io,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
h=requests.get('https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html',timeout=120).text
urls=sorted(set(re.findall(r'href="([^"]*tcestats\.csv)"',h))); print(len(urls),'TCE files',flush=True)
def get(u):
    if not u.startswith('http'): u='https://archive.stsci.edu'+u if u.startswith('/') else 'https://archive.stsci.edu/tess/bulk_downloads/'+u
    fn='tce/'+u.split('/')[-1]
    if not os.path.exists(fn):
        try: open(fn,'wb').write(requests.get(u,timeout=300).content)
        except Exception as e: return None
    return fn
with ThreadPoolExecutor(8) as ex: fns=[f for f in ex.map(get,urls) if f]
T={53820968:(103.678071,-28.948485,4.992027),64143368:(106.425322,-27.285894,6.620050),300560295:(112.915987,-68.133213,20.58828),
   167208380:(97.308988,-67.419825,18.31877),55369219:(77.508485,-61.599716,3.959192),167304040:(98.007507,-67.843945,5.81902)}
NB={64143376:64143368,53820984:53820968}
hits=[]; ntot=0; nfile=0
for fn in fns:
    try: d=pd.read_csv(fn,comment='#',low_memory=False)
    except Exception: continue
    if 'tce_period' not in d.columns or 'ticid' not in d.columns: continue
    nfile+=1; ntot+=len(d)
    for tic,(ra,de,P) in T.items():
        idm=d.ticid.isin([tic]+[k for k,v in NB.items() if v==tic])
        pm=np.zeros(len(d),bool)
        if 'ra' in d.columns:
            near=(np.abs(d.ra-ra)*np.cos(np.radians(de))<1)&(np.abs(d.dec-de)<1)
            for mult in (1,0.5,2,1/3,3): pm|=near&(np.abs(d.tce_period/(P*mult)-1)<0.002)
        for _,r in d[idm|pm].iterrows():
            hits.append(dict(file=fn.split('/')[-1],target=tic,tce_tic=int(r.ticid),period=r.tce_period,depth=r.get('tce_depth',np.nan),
                             mes=r.get('tce_max_mult_ev',np.nan),by='id' if r.ticid in [tic]+list(NB) else 'period'))
H=pd.DataFrame(hits); H.to_csv('out/tce_hits.csv',index=False)
print('files',nfile,'TCEs scanned',ntot)
pd.set_option('display.width',200); print(H.to_string() if len(H) else 'no hits')

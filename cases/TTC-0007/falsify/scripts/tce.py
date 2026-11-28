import requests,re,os,io,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
h=requests.get('https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html',timeout=120).text
urls=sorted(set(re.findall(r'href="([^"]*dvr-tcestats\.csv)"',h))); print(len(urls),'TCE files')
def get(u):
    if not u.startswith('http'): u='https://archive.stsci.edu'+u if u.startswith('/') else 'https://archive.stsci.edu/tess/bulk_downloads/'+u
    fn='tce/'+u.split('/')[-1]
    if not os.path.exists(fn):
        try: open(fn,'wb').write(requests.get(u,timeout=300).content)
        except Exception as e: return None
    return fn
with ThreadPoolExecutor(8) as ex: fns=[f for f in ex.map(get,urls) if f]
P0=11.718181;T0=1329.5262; hits=[]; ntot=0
for fn in fns:
    try: d=pd.read_csv(fn,comment='#')
    except Exception: continue
    pc=[c for c in d.columns if c.lower() in('tce_period','orbitalperioddays','planet_period')] ; 
    if 'tce_period' not in d.columns: print(fn,list(d.columns)[:8]); continue
    ntot+=len(d)
    for mult,lab in [(1,'P'),(0.5,'P/2'),(2,'2P'),(1/3,'P/3'),(3,'3P')]:
        k=np.abs(d.tce_period/(P0*mult)-1)<0.002
        for _,r in d[k].iterrows():
            ph=((r.tce_time0bt-T0)/P0+0.5)%1-0.5
            hits.append((fn.split('/')[-1][:40],int(r.ticid),lab,r.tce_period,r.tce_time0bt,ph*P0*24,r.get('tce_depth',np.nan),r.get('tce_mes',np.nan) if 'tce_mes' in d else r.get('tce_max_mult_ev',np.nan)))
print('TCEs scanned',ntot,'files',len(fns))
H=pd.DataFrame(hits,columns='file tic harm period t0 dt_hours depth mes'.split()); H.to_csv('tce_hits.csv',index=False)
pd.set_option('display.width',200); print(H.to_string())

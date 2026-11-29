import requests,os,concurrent.futures as cf,time
def get(s):
    p=f'tl/s{s:04d}.csv'
    if os.path.exists(p) and os.path.getsize(p)>1000: return s,'have'
    for k in range(5):
        try:
            r=requests.get(f'https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s{s:04d}.csv',timeout=120)
            if r.status_code==404: return s,'404'
            r.raise_for_status(); open(p+'.tmp','wb').write(r.content); os.rename(p+'.tmp',p); return s,'ok'
        except Exception as e: err=str(e)[:80]; time.sleep(3*(k+1))
    return s,'FAIL '+err
with cf.ThreadPoolExecutor(6) as ex:
    for s,st in ex.map(get,range(1,100)): print(s,st,flush=True)

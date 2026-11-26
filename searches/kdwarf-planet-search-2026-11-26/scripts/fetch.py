import json,sys,os,io,numpy as np,requests,time
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
U=json.load(open(sys.argv[1])); out=sys.argv[2]
S=requests.Session(); a=requests.adapters.HTTPAdapter(pool_maxsize=64); S.mount('https://',a)
def get(u):
    for k in range(4):
        try:
            r=S.get(u,timeout=120)
            if r.status_code==200: return r.content
        except Exception: pass
        time.sleep(2*(k+1))
def star(tic):
    fn=f'{out}/{tic}.npz'
    if os.path.exists(fn): return
    T=[];F=[];E=[];C1=[];C2=[];SC=[];hdr={}
    for u in U[tic]:
        b=get(u)
        if b is None: continue
        try:
            with fits.open(io.BytesIO(b)) as h:
                d=h[1].data; sec=h[0].header['SECTOR']
                hdr={k:h[0].header.get(k) for k in ['TESSMAG','TEFF','RADIUS','RA_OBJ','DEC_OBJ']}
                q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
                if q.sum()<50: continue
                med=np.nanmedian(d['PDCSAP_FLUX'][q])
                T.append(d['TIME'][q]);F.append(d['PDCSAP_FLUX'][q]/med);E.append(d['PDCSAP_FLUX_ERR'][q]/med)
                C1.append(d['MOM_CENTR1'][q]);C2.append(d['MOM_CENTR2'][q]);SC.append(np.full(q.sum(),sec,np.int16))
        except Exception as e: pass
    if not T: open(fn+'.empty','w'); return
    np.savez_compressed(fn,t=np.concatenate(T),f=np.concatenate(F).astype(np.float32),e=np.concatenate(E).astype(np.float32),
        c1=np.concatenate(C1).astype(np.float32),c2=np.concatenate(C2).astype(np.float32),s=np.concatenate(SC),hdr=json.dumps(hdr))
t0=time.time()
with ThreadPoolExecutor(int(sys.argv[3])) as ex:
    for i,_ in enumerate(ex.map(star,list(U))):
        if i%100==0: print(i,round(time.time()-t0),flush=True)
print('FETCHDONE',flush=True)

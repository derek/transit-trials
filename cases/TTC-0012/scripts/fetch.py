# Download TESS-SPOC FFI light curves; keep all cadences + quality so gates can see flagged times.
import json,sys,os,io,numpy as np,requests,time
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
U=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=64))
def get(u):
    for k in range(4):
        try:
            r=S.get(u,timeout=120)
            if r.status_code==200: return r.content
            if r.status_code==404: return None
        except Exception: pass
        time.sleep(2*(k+1))
def star(tic):
    fn=f'{out}/{tic}.npz'
    if os.path.exists(fn) or os.path.exists(fn+'.empty'): return
    K={k:[] for k in 't f e q b c1 c2 s cam ccd'.split()}
    for u in U[tic]:
        b=get(u)
        if b is None: continue
        try:
            with fits.open(io.BytesIO(b)) as h:
                d=h[1].data; H=h[0].header
                t=d['TIME']; g=np.isfinite(t)
                med=np.nanmedian(d['PDCSAP_FLUX'][g&(d['QUALITY']==0)])
                n=g.sum()
                K['t'].append(t[g]); K['f'].append((d['PDCSAP_FLUX'][g]/med).astype(np.float32)); K['e'].append((d['PDCSAP_FLUX_ERR'][g]/med).astype(np.float32))
                K['q'].append(d['QUALITY'][g].astype(np.int32)); K['b'].append(d['SAP_BKG'][g].astype(np.float32))
                K['c1'].append(d['MOM_CENTR1'][g].astype(np.float32)); K['c2'].append(d['MOM_CENTR2'][g].astype(np.float32))
                K['s'].append(np.full(n,H['SECTOR'],np.int16)); K['cam'].append(np.full(n,H['CAMERA'],np.int8)); K['ccd'].append(np.full(n,H['CCD'],np.int8))
        except Exception: pass
    if not K['t']: open(fn+'.empty','w'); return
    np.savez_compressed(fn,**{k:np.concatenate(v) for k,v in K.items()})
t0=time.time()
with ThreadPoolExecutor(int(sys.argv[3])) as ex:
    for i,_ in enumerate(ex.map(star,list(U))):
        if i%500==0: print(i,round(time.time()-t0),flush=True)
print('FETCHDONE',flush=True)

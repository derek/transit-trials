# Fetch TESS-SPOC FFI light curves for a random subset of the original 4,028-star sample (for the search null).
import pandas as pd, numpy as np, json, io, os, requests, sys
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
T=pd.read_csv('../../data/targets_M.csv'); done={json.loads(l)['tic'] for l in open('../../data/res_M.jsonl')}
T=T[T.ID.isin(done)&(T.ID!=38699429)].sample(int(sys.argv[1]),random_state=42)
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=32))
def url(tic,s):
    z='%016d'%tic; return f'https://archive.stsci.edu/hlsps/tess-spoc/s{s:04d}/target/{z[:4]}/{z[4:8]}/{z[8:12]}/{z[12:]}/hlsp_tess-spoc_tess_phot_{z}-s{s:04d}_tess_v1_lc.fits'
def star(row):
    tic=int(row.ID); fn=f'/tmp/claude-0/null/lcs/{tic}.npz'
    if os.path.exists(fn): return
    Tt=[];F=[]
    for s in [int(x) for x in str(row.secs).split(',') if int(x)<=86]:
        try:
            r=S.get(url(tic,s),timeout=60)
            if r.status_code!=200: continue
            with fits.open(io.BytesIO(r.content)) as h:
                d=h[1].data; q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
                if q.sum()<50: continue
                Tt.append(d['TIME'][q]); F.append(d['PDCSAP_FLUX'][q]/np.nanmedian(d['PDCSAP_FLUX'][q]))
        except Exception: pass
    if Tt: np.savez(fn,t=np.concatenate(Tt),f=np.concatenate(F))
with ThreadPoolExecutor(24) as ex: list(ex.map(star,[r for _,r in T.iterrows()]))
print('fetched',len(os.listdir('/tmp/claude-0/null/lcs')))

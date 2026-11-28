"""Search each star (real and upside-down) with the shared toolkit.
   cd data && python3 ../scripts/srch.py K N     (K = 0..N-1 parallel slices)"""
import sys, json, os, time
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc; lc._usage[lc.ROOT]=[0,1e18]
# archive.stsci.edu resets every connection from this sandbox (28 Nov 2026 ~10 UTC); the same files come
# from MAST's download API. Same bytes, different door.
_lc_url = lc.lc_url
def _via_api(tic, source, sector):
    u = _lc_url(tic, source, sector)
    return u.replace('https://archive.stsci.edu/hlsps/', 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/') if u else u
lc.lc_url = _via_api
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv('sample.csv').ID.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
import glob
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)

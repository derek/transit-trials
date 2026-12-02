import json, glob, time, pandas as pd, lccache as lc
done = {json.loads(l)['tic'] for f in glob.glob('run/search_inv_*.jsonl') for l in open(f)}
t = [x for x in pd.read_csv('sample.csv').ID.astype(int) if x not in done]
a = time.time(); n = 0
for x in lc.lightcurves(t, 'tess-spoc', workers=12, sector_workers=4, on_error='skip'):
    n += 1
    if n % 20 == 0: print(n, round(time.time()-a), flush=True)
r = []
print(len(t), type(r), (len(r) if hasattr(r,'__len__') else ''), time.time()-a, flush=True)

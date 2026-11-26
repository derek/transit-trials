import sys, json, numpy as np, pandas as pd, warnings, traceback
warnings.filterwarnings('ignore')
from multiprocessing import Pool
import vtm
def job(r):
    try:
        o = vtm.measure(int(r['tic']), float(r['P']), float(r['t0_btjd']), float(r['dur_h'])/24, float(r['Rs']), float(r['Ms']), Perr=float(r['P_err']))
    except Exception as e:
        o = dict(tic=int(r['tic']), err=repr(e)[:200])
    o['TOI'] = r['TOI']
    return json.dumps(o, default=float)
if __name__ == '__main__':
    k = pd.read_csv(sys.argv[1])
    L = {json.loads(l)['tic']: json.loads(l) for l in open('/tmp/vt/work/fetch_log.jsonl')}
    k = k[k.tic.map(lambda x: L.get(x, {}).get('nsec', 0) > 0) & k.P.notna() & (k.P > 0) & k.dur_h.notna()]
    print(len(k), flush=True)
    with open(sys.argv[2], 'w') as fo, Pool(4) as p:
        for i, s in enumerate(p.imap_unordered(job, k.to_dict('records'), chunksize=4)):
            fo.write(s + '\n')
            if i % 200 == 0: fo.flush(); print(i, flush=True)

"""Download (through lccache) every sample star's TESS-SPOC FFI light curves; write fetch.csv."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mastpatch; from mastpatch import lc
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
tics = pd.read_csv(sys.argv[1]).tic.astype(int).tolist()
def f(t):
    for k in range(3):
        try:
            d = lc.lightcurve(t, 'tess-spoc', workers=4)
            if d is None or len(d.get('time', [])) == 0: return dict(tic=t, status='none', n=0, sectors='')
            return dict(tic=t, status='ok', n=len(set(d['sector'])), sectors=' '.join(map(str, sorted(set(int(s) for s in d['sector'])))))
        except Exception as e:
            err = repr(e)[:200]; time.sleep(5)
    return dict(tic=t, status='error', n=0, sectors='', err=err)
out = []
with ThreadPoolExecutor(int(os.environ.get('FTHR','4'))) as ex:
    for i, r in enumerate(ex.map(f, tics)):
        out.append(r)
        if i % 50 == 0:
            print(i, len(tics), time.strftime('%H:%M:%S'), flush=True); pd.DataFrame(out).to_csv(os.environ.get('FOUT','fetch.csv'), index=False)
lc.flush_packs(); lc.flush_index()
pd.DataFrame(out).to_csv(os.environ.get('FOUT','fetch.csv'), index=False); print('done', flush=True)

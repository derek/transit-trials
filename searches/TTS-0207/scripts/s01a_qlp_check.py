"""Which stars have an MIT QLP (or TESS-SPOC) light curve at MAST; the rest get TESScut photometry (last 4 sectors),
written to data/tesscut_sectors.json for s01b_tesscut.py."""
import json, pandas as pd, lccache as lc
from concurrent.futures import ThreadPoolExecutor
s = pd.read_csv('data/sample.csv')
def chk(r):
    tic = int(r.tic)
    try: d = lc.lightcurve(tic, 'qlp'); ok = d is not None and len(d.get('time', [])) > 0
    except Exception as e: ok = False
    return tic, ok, json.loads(r.sectors) if isinstance(r.sectors, str) else []
with ThreadPoolExecutor(6) as ex: res = list(ex.map(chk, s.itertuples()))
out = {}
for tic, ok, secs in res:
    print(tic, 'QLP' if ok else 'no QLP', secs)
    if not ok and secs: out[str(tic)] = secs[-4:]
json.dump(out, open('data/tesscut_sectors.json', 'w'))
print(len(out), 'stars to TESScut')

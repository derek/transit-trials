"""Which stars have a TESS-SPOC or QLP light curve (via lccache); the rest get TESScut of their last 4 sectors
(data/tesscut_sectors.json, read by s01b_tesscut.py). Added in TTS-0207 (TTS-0205 built this file by hand)."""
import json, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from transit import data
s = pd.read_csv('data/sample.csv')
def one(r):
    tic = int(r.tic)
    try: data.load(tic); return tic, 'spoc'
    except Exception: pass
    try:
        d = data.lc.lightcurve(tic, 'qlp')
        if d is not None and len(d.get('time', [])): return tic, 'qlp'
    except Exception as e: pass
    return tic, sorted(json.loads(r.sectors))[-4:]
with ThreadPoolExecutor(6) as ex: res = dict(ex.map(one, s.itertuples()))
for k, v in res.items(): print(k, v)
json.dump({str(k): v for k, v in res.items()}, open('data/tesscut_sectors.json', 'w'))

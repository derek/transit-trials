"""Common-mode check: the same single-dip search (both signs) on the ONE TESS sector holding the event, for every
red dwarf of the north-ecliptic-pole re-search samples (TTS-0116/0118/0121/0128/0130), so single.common_mode_p can
ask whether other stars on the same camera dipped at the same moment (a spacecraft or scattered-light glitch).
   python3 searches/TTS-0131/scripts/s02_common.py SECTOR K N   -> data/common_K.jsonl"""
import os, sys, json
import numpy as np, pandas as pd
from transit import data, single
from transit.outcome import jsonable
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, k, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
tics = []
for s in ('0116', '0118', '0121', '0128', '0130'):
    tics += [int(x) for x in pd.read_csv(os.path.join(HERE, '..', f'TTS-{s}', 'data', 'sample.csv'))['ID']]
tics = sorted(set(tics) - {233683153})[k::n]
with open(os.path.join(HERE, 'data', f'common_{k}.jsonl'), 'w') as fh:
    for tic in tics:
        rec = dict(tic=tic, sector=S)
        try:
            L = data.load(tic, sectors=[S])
            if not len(L['t']) or not (L['s'] == S).any():
                raise data.Unavailable(f'no sector {S}')
            rec['cam'] = int(L['cam'][L['s'] == S][0])
            rec['dip'] = single.search(L, 1, thr=5.0); rec['inv'] = single.search(L, -1, thr=5.0)
        except data.Unavailable as e:
            rec['unmeasured'] = str(e)
        except Exception as e:
            rec['error'] = f'{type(e).__name__}: {e}'
        fh.write(json.dumps(jsonable(rec)) + '\n'); fh.flush()

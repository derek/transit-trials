"""Per star: TESS-SPOC light curve (shared cache) -> single-dip search (real and upside-down, SES > 5)
and a repeating-dip search restricted to the Gaia period window P +- 3 sigma (real and upside-down).
   cd data && python3 ../scripts/s02_search.py K N [rev]   (rev: a second worker on slice K from the other end)"""
import sys, os, json, time
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import numpy as np, pandas as pd
from transit import data, single, periodic
from transit.outcome import jsonable
k, n = int(sys.argv[1]), int(sys.argv[2])
rev = len(sys.argv) > 3 and sys.argv[3] == 'rev'      # second worker on the same slice, from the other end
S = pd.read_csv('sample_all.csv').iloc[k::n]
S = S.iloc[::-1] if rev else S
os.makedirs('run', exist_ok=True)
out = f'run/search_{k}{"r" if rev else ""}.jsonl'
done = {json.loads(l)['tic'] for f in (f'run/search_{k}.jsonl', f'run/search_{k}r.jsonl') if os.path.exists(f) for l in open(f)}
with open(out, 'a') as fh:
    for r in S.itertuples():
        tic = int(r.tic)
        if tic in done:
            continue
        other = f'run/search_{k}.jsonl' if rev else f'run/search_{k}r.jsonl'
        if os.path.exists(other) and any(json.loads(l)['tic'] == tic for l in open(other)):
            break                                   # met the other worker: slice finished
        rec = dict(tic=tic, source_id=int(r.source_id), P_gaia=r.period, P_err=r.period_error)
        try:
            L = data.load(tic)
            g = data.good(L)
            rec['sectors'] = sorted(int(s) for s in np.unique(L['s'][g]))
            rec['cams'] = {int(s): int(L['cam'][L['s'] == s][0]) for s in rec['sectors']}
            rec['n_good'] = int(g.sum()); rec['span'] = float(L['t'][g][-1] - L['t'][g][0])
            rec['dip'] = single.search(L, 1, thr=5.0)
            rec['inv'] = single.search(L, -1, thr=5.0)
            try:
                st = data.star(tic, gaia=False)
            except data.Unavailable:
                st = {}
            pmin = max(0.5, r.period - 3 * r.period_error); pmax = r.period + 3 * r.period_error
            rec['pwin'] = [pmin, pmax]
            if rec['span'] / 1.5 > pmin:
                for key, inv in (('per', False), ('per_inv', True)):
                    try:
                        R = periodic.search(L, star=st, invert=inv, pmin=pmin, pmax=pmax, max_iter=1, npeaks=3)
                        rec[key] = R['peaks']; rec[key + '_pmax'] = R['pmax']
                    except Exception as e:
                        rec[key + '_error'] = f'{type(e).__name__}: {e}'
            else:
                rec['per_note'] = 'baseline too short for two transits in the Gaia window'
        except data.Unavailable as e:
            rec['unmeasured'] = str(e)
        except Exception as e:
            rec['error'] = f'{type(e).__name__}: {e}'
        fh.write(json.dumps(jsonable(rec)) + '\n'); fh.flush()
print('done', k, flush=True)

"""Re-measure stored signals that failed ONLY the flatness gate G1_oot, on cached light curves, with the current
toolkit (vet.measure, notch cleaning) and judge them with periodic_gates_v7. Real and upside-down rows are treated
identically. No search is re-run: each stored peak (P, duration, score, mode, masked earlier signals) is re-vetted.
    python3 remeasure.py rows.csv out.jsonl [workers]
"""
import os, sys, json, gzip, copy, re, time, traceback
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
TT = '/home/user/transit-trials'
sys.path.insert(0, TT + '/tools')
import yaml, numpy as np, pandas as pd
from multiprocessing import Pool
from transit import data, periodic, vet
from transit.outcome import jsonable
import gates

CAL = yaml.safe_load(open(TT + '/calibration/periodic_gates_v7.yaml'))

def load_rows(fn):
    op = gzip.open if fn.endswith('.gz') else open
    with op(fn, 'rt') as fh:
        for line in fh:
            try: yield json.loads(line)
            except Exception: pass

def cal_for(stored_outcomes):
    """v7 gates with the G0_stat cutoff this search actually used (stored in its own outcome rows)."""
    cal = copy.deepcopy(CAL)
    g0 = next(g for g in cal['gates'] if g['id'] == 'G0_stat')
    return cal, g0

def job(args):
    tic, invert, items = args
    out = []
    try:
        L = data.load(tic); st = data.star(tic)
        prepped = periodic.prep(L, invert=invert, star=st)
    except Exception as e:
        return [dict(key=k, tic=tic, invert=invert, error=f'{type(e).__name__}: {e}') for k, _, _ in items]
    for key, peak, cut in items:
        try:
            V = vet.measure(L, st, peak, prepped=prepped, invert=invert)
            cal = copy.deepcopy(CAL)
            g0 = next(g for g in cal['gates'] if g['id'] == 'G0_stat')
            if cut is not None and V.get('search_mode') in g0['cut_by']['cuts']:
                g0['cut_by']['cuts'][V['search_mode']] = max(cut, g0['cut_by']['cuts'][V['search_mode']])
            # catalogue matches passed when the search ran; survivors get a fresh cross-match in full vetting
            res = gates.evaluate(V, st, [], [], cal)
            out.append(dict(key=key, tic=tic, invert=invert, vet=V, verdict=res.verdict,
                            outcomes=[list(o) for o in res.outcomes], star=dict(rad=st.get('rad'), mass=st.get('mass'))))
        except Exception as e:
            out.append(dict(key=key, tic=tic, invert=invert, error=f'{type(e).__name__}: {e}', tb=traceback.format_exc()[-600:]))
    return out

def main():
    rows_csv, out_fn = sys.argv[1], sys.argv[2]
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    R = pd.read_csv(rows_csv)
    done = set()
    if os.path.exists(out_fn):
        for r in load_rows(out_fn): done.add(r['key'])
    want = {}
    for fn in sorted(set(R.file)):
        sel = R[R.file == fn]
        keys = {(int(t), round(float(p), 6)) for t, p in zip(sel.tic, sel.P)}
        for i, r in enumerate(load_rows(TT + '/' + fn)):
            if 'vet' not in r: continue
            k = (int(r['tic']), round(float(r['vet']['P']), 6))
            if k not in keys: continue
            key = f"{fn}#{k[0]}#{k[1]}"
            if key in done: continue
            inv = bool(r.get('invert', 'inv' in os.path.basename(fn) or 'null' in os.path.basename(fn)))
            g0 = next((o for o in r['outcomes'] if o[0] == 'G0_stat'), None)
            m = re.search(r'([\d.]+)', str(g0[3])) if g0 else None
            cut = float(m.group(1)) if m else None
            want.setdefault((k[0], inv), []).append((key, r['peak'], cut))
    jobs = [(t, inv, it) for (t, inv), it in want.items()]
    print(f'{sum(len(j[2]) for j in jobs)} signals on {len(jobs)} star/direction pairs', flush=True)
    t0 = time.time()
    with Pool(nw) as pool, open(out_fn, 'a') as fh:
        for i, res in enumerate(pool.imap_unordered(job, jobs)):
            for r in res: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush()
            if (i + 1) % 10 == 0: print(f'{i+1}/{len(jobs)} {time.time()-t0:.0f}s', flush=True)
    print('done', time.time() - t0)

if __name__ == '__main__':
    main()

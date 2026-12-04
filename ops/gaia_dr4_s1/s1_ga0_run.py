# Copy of discovery-gaia-dr4/scripts/s1_ga0_run.py (project files), made runnable in GitHub Actions (SHARD/NSHARD).
# Search 1 GA0 stage on tier 1 (CVZ) stars: DR4 bulk epoch photometry -> gaiats.search on real and flux-inverted
# light curves (same steps for both). One JSON line per star. Resumable (skips stars done).
import sys, os, json, numpy as np, pandas as pd
from multiprocessing import Pool
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R + '/lib']
import bulk_dr4 as B, gaiats as G, wobble_gates as W
D = 'Photometry/EpochPhotometry'; OUT = os.environ.get('S1_OUT', 'ga0.jsonl')
def rho_of(absg):                     # main-sequence density for the duration grid only: M from abs-G table, R = M^0.8
    if not np.isfinite(absg) or absg < W.MG_TAB[0] or absg > W.MG_TAB[-1]: return 1.4
    m = float(np.interp(absg, W.MG_TAB, W.MS_TAB)); return 1.41 * m / m ** 2.4
def do_region(args):
    reg, stars = args
    try:
        df = B.read_ranges(D, [(int(i), int(i)) for i in stars.source_id], ['source_id', 'g_obs_time', 'g_flux', 'g_flux_error', 'g_n_obs'],
                           filt_vals=set(stars.source_id))
    except Exception as e:
        return [dict(source_id=int(s), status='unmeasured', why=str(e)[:120]) for s in stars.source_id]
    res = []
    for s in stars.itertuples():
        x = df[df.source_id == s.source_id]
        rec = dict(source_id=int(s.source_id), tic=int(s.tic) if np.isfinite(s.tic) else None, n=len(x))
        try:
            t, f, e = G.from_dr4_table(x)
            if len(t) < 20: raise ValueError(f'{len(t)} points')
            rho = rho_of(s.abs_g); rec['rho'] = rho
            for k, inv in (('real', False), ('inv', True)):
                tt, y, ss, infl = G.prepare(t, f, e, invert=inv)
                b = G.search(tt, y, ss, rho)
                rec[k] = {kk: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else None) for kk, v in b.items() if kk != 'tops'}
                rec[k]['tops'] = b['tops']; rec[k]['infl'] = float(infl); rec[k]['npts'] = len(tt)
            rec['status'] = 'measured'
        except Exception as e:
            rec.update(status='unmeasured', why=f'{type(e).__name__}: {str(e)[:100]}')
        res.append(rec)
    return res
if __name__ == '__main__':
    st = pd.concat([pd.read_csv(f'{R}/stars/tier1_{z}.csv.gz') for z in ('ncvz', 'scvz')])
    done = {json.loads(l)['source_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
    st = st[~st.source_id.isin(done)]
    regs = B.files_by_region(D)
    st['reg'] = [B.region_of(int(s) >> 35, regs) for s in st.source_id]
    st = st.sort_values('source_id'); jobs = [(r, g.iloc[i:i + 200]) for r, g in st.groupby('reg') for i in range(0, len(g), 200)]
    k, n = int(os.environ.get('SHARD', '0')), int(os.environ.get('NSHARD', '1')); jobs = jobs[k::n]   # GitHub Actions matrix piece
    print(len(st), 'stars in', len(jobs), 'regions', flush=True)
    with Pool(int(os.environ.get('NPROC', '8')), maxtasksperchild=20) as p, open(OUT, 'a') as fh:
        for i, res in enumerate(p.imap_unordered(do_region, jobs)):
            for r in res: fh.write(json.dumps(r) + '\n')
            fh.flush()
            if True: print('regions done', i + 1, flush=True)

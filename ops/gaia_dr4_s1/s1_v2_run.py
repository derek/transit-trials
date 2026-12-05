# Gaia DR4 Search 1, v2 (addendum 5 Dec 2026). Two modes, set with MODE:
#   ga0     real + upside-down search of every tier-1 star with the v2 cleaning (output: one JSON line per star)
#   inject  planted-planet recovery: fake transits put into the real DR4 light curves of a fixed, seeded subset of stars,
#           then searched with the v1 cleaning, the v2 cleaning (clip 10) and, for information, a clip-5 variant (output: one JSON line per star)
# Same search code as v1 (lib/gaiats.py, unchanged). Resumable. Pieces: SHARD / NSHARD.
import sys, os, json, hashlib, numpy as np, pandas as pd
from multiprocessing import Pool
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R + '/lib']
import bulk_dr4 as B, gaiats as G, wobble_gates as W, clean_v2 as C
D = 'Photometry/EpochPhotometry'; OUT = os.environ.get('S1_OUT', 's1v2.jsonl'); MODE = os.environ.get('MODE', 'ga0')
SEED = 20261205; N_INJECT = int(os.environ.get('N_INJECT', '2400')); DEPTHS = (0.003, 0.01, 0.03)
PMIN, PMAX = 0.5, 10.0
KEEP = ('P', 'T0', 'dur', 'depth', 'snr', 'n_in', 'n_ev', 'sde')


def rho_of(absg):                     # main-sequence density for the duration grid only (same as v1)
    if not np.isfinite(absg) or absg < W.MG_TAB[0] or absg > W.MG_TAB[-1]: return 1.4
    m = float(np.interp(absg, W.MG_TAB, W.MS_TAB)); return 1.41 * m / m ** 2.4


def summary(b, with_tops=True):
    d = {k: (float(b[k]) if b.get(k) is not None else None) for k in KEEP}
    if with_tops: d['tops'] = b['tops']
    return d


def star_rng(sid, depth):
    h = hashlib.sha256(f'{SEED}:{sid}:{depth}'.encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], 'little'))


def pick_inject(st):
    """N_INJECT stars chosen by a seeded hash of source_id only (never by any result)."""
    key = st.source_id.map(lambda s: hashlib.sha256(f'{SEED}:pick:{s}'.encode()).hexdigest())
    return st.assign(_k=key).sort_values('_k').head(N_INJECT).drop(columns='_k')


def one_ga0(s, x):
    rec = dict(source_id=int(s.source_id), tic=int(s.tic) if np.isfinite(s.tic) else None, n=len(x))
    t, f, e = G.from_dr4_table(x)
    rho = rho_of(s.abs_g); rec['rho'] = rho
    for k, inv in (('real', False), ('inv', True)):
        tt, y, ss, infl, ncl = C.prepare_v2(t, f, e, invert=inv)
        if len(tt) < 20: raise ValueError(f'{len(tt)} points after cleaning')
        rec[k] = summary(G.search(tt, y, ss, rho)); rec[k]['infl'] = float(infl); rec[k]['npts'] = len(tt); rec[k]['nclip'] = ncl
    return rec


def one_inject(s, x):
    rec = dict(source_id=int(s.source_id), n=len(x), runs=[])
    t, f, e = G.from_dr4_table(x)
    if len(t) < 20: raise ValueError(f'{len(t)} points')
    rho = rho_of(s.abs_g); rec['rho'] = rho
    for D_ in DEPTHS:
        rs = star_rng(int(s.source_id), D_)
        P = float(np.exp(rs.uniform(np.log(PMIN), np.log(PMAX)))); T0 = float(t.min() + rs.uniform(0, P))
        dur = float(G.t14_central(P, rho)); fi = C.inject_box(t, f, P, T0, dur, D_)
        run = dict(depth_true=D_, P_true=P, T0_true=T0, dur_true=dur)
        for name in ('v1', 'v2', 'v2c5'):
            if name == 'v1': tt, y, ss, infl = G.prepare(t, fi, e)
            elif name == 'v2': tt, y, ss, infl, _ = C.prepare_v2(t, fi, e)
            else: tt, y, ss, infl, _ = C.prepare_v2(t, fi, e, clip=5.0)   # information only: what a tighter clip would cost
            if len(tt) < 20: run[name] = None; continue
            b = G.search(tt, y, ss, rho); r = summary(b)
            r['top1'] = bool(C.harmonic_hit(b['P'], P)); r['topk'] = bool(any(C.harmonic_hit(q, P) for q, _ in b['tops']))
            r['n_in_true'] = int(G.in_transit(tt, P, T0, dur).sum()); run[name] = r
        rec['runs'].append(run)
    return rec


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
        try:
            rec = (one_ga0 if MODE == 'ga0' else one_inject)(s, x); rec['status'] = 'measured'
        except Exception as e:
            rec = dict(source_id=int(s.source_id), n=len(x), status='unmeasured', why=f'{type(e).__name__}: {str(e)[:100]}')
        res.append(rec)
    return res


if __name__ == '__main__':
    st = pd.concat([pd.read_csv(f'{R}/stars/tier1_{z}.csv.gz') for z in ('ncvz', 'scvz')])
    if MODE == 'inject': st = pick_inject(st)
    done = {json.loads(l)['source_id'] for l in open(OUT)} if os.path.exists(OUT) else set()
    st = st[~st.source_id.isin(done)]
    regs = B.files_by_region(D)
    st['reg'] = [B.region_of(int(s) >> 35, regs) for s in st.source_id]
    st = st.sort_values('source_id'); step = 200 if MODE == 'ga0' else 40
    jobs = [(r, g.iloc[i:i + step]) for r, g in st.groupby('reg') for i in range(0, len(g), step)]
    k, n = int(os.environ.get('SHARD', '0')), int(os.environ.get('NSHARD', '1')); jobs = jobs[k::n]
    print(MODE, len(st), 'stars in', len(jobs), 'jobs', flush=True)
    with Pool(int(os.environ.get('NPROC', '4')), maxtasksperchild=20) as p, open(OUT, 'a') as fh:
        for i, res in enumerate(p.imap_unordered(do_region, jobs)):
            for r in res: fh.write(json.dumps(r) + '\n')
            fh.flush(); print('jobs done', i + 1, flush=True)

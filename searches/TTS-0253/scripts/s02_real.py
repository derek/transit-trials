"""For each fetched star: plain Keplerian fit from scratch, error rescale, drift (precession-like) test, and a null
distribution from 100 simulated pure-Keplerian copies (residuals shuffled among epochs)."""
import sys, os, json, glob, csv, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pair_lib as L
from multiprocessing import Pool
DATA = '/home/user/transit-trials/searches/TTS-0253/data'
NSIM = int(os.environ.get('NSIM', 100))
meta = {int(r['source_id']): r for r in csv.DictReader(open(f'{DATA}/sample.csv'))}
def one(path):
    sid = int(os.path.basename(path).split('.')[0]); out = dict(source_id=sid, name=meta[sid]['gaia_black_hole_name'], conf=meta[sid]['confidence_level'],
                                                               dpac_P=float(meta[sid]['period']), dpac_e=float(meta[sid]['eccentricity']), dpac_a0=float(meta[sid]['semi_major_axis']))
    try:
        d = L.load(path); n = len(d['t']); out['n_pass'] = n; out['span_d'] = float(np.ptp(d['t']))
        k = L.best_kepler(d, seed=sid % 1000)
        kappa = np.sqrt(k['chi2'] / max(n - 12, 1)); out['kappa'] = float(kappa)
        d = dict(d); d['sig'] = d['sig'] * max(kappa, 1.0)           # rescale so a good fit has chi2/dof = 1 (never shrink)
        k = L.local_kepler(d, k); chi_d = L.drift_fit(d, k)
        out.update(P=k['P'], e=k['e'], chi2_kep=k['chi2'], chi2_drift=chi_d, dchi2_drift=k['chi2'] - chi_d)
        A, B, F, G_ = k['beta'][5:9]; fM, a0 = L.G.fM_from(A, B, F, G_, k['beta'][4], k['P']); out.update(a0=float(a0), fM=float(fM))
        # null: pure Keplerian + shuffled residuals
        M = L.G.design(d, k['P'], k['e'], k['tp'], k['t_ref']) @ k['beta']; res = d['w'] - M
        rng = np.random.default_rng(sid % 2**31); nulls = []
        for i in range(NSIM):
            c = dict(d); c['w'] = M + res[rng.permutation(n)]
            kk = L.local_kepler(c, k); nulls.append(kk['chi2'] - L.drift_fit(c, kk))
        nulls = np.array(nulls); out['null_dchi2'] = nulls.tolist()
        out['p_drift'] = float((1 + np.sum(nulls >= out['dchi2_drift'])) / (NSIM + 1))
        out['null_max'] = float(nulls.max())
    except Exception as e:
        out['error'] = repr(e)
    print(sid, out.get('name'), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items() if k in ('n_pass','P','dpac_P','e','dpac_e','a0','dpac_a0','kappa','dchi2_drift','null_max','p_drift','error')}, flush=True)
    return out
if __name__ == '__main__':
    paths = sorted(glob.glob(f'{DATA}/eps/*.parquet'))
    with Pool(4) as p: res = p.map(one, paths, chunksize=1)
    json.dump(res, open(f'{DATA}/real_results.json', 'w'))

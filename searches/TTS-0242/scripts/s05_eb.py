"""For every star with a fold signal at Gaia's period or a simple fraction/multiple (ratio from data/numbers.json),
refine the period, then: primary depth at P, odd/even depths at P, depth at phase 0.5 of P (secondary), and the same at 2P
(an eclipsing pair with Gaia's period half the true one shows unequal A/B at 2P). Box width = best of 5 widths. Real and
upside-down (the upside-down numbers say how much this measurement finds in noise)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
CASES = [  # (tic, Gaia-TROI id, Gaia period, ratio at which the dip sits)
 (140836701,'00866',1.41064,1),(332632659,'01214',4.35635,1),(413105542,'01241',1.82352,1),(369988687,'01104',1.20309,1),
 (238308037,'01165',2.41511,1),(301397538,'01228',4.84896,1),(395396499,'01237',2.13475,1),(279773873,'00038',1.69248,1),
 (866978,'01200',2.42901,0.5),(470993218,'00036',7.06065,1),(197752624,'00940',0.5227,1),(218886950,'01207',0.96367,1),
 (192654068,'00850',2.24729,2/3)]
def stats(t, f, c, P, hw, ph=0.0):
    d = np.abs(((t - c) / P - ph + 0.5) % 1 - 0.5) * P < hw
    n = int(d.sum())
    if n < 10: return None
    return dict(n=n, dep=(1 - np.median(f[d])) * 1e6, err=np.std(f[~d]) / np.sqrt(n) * 1e6)
_N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
def seed(tic, P):
    pk = [p for p in _N[tic]['near_gaia_real'] if abs(p[0] / P - 1) < 0.02]   # highest-SDE search peak within 2% of the expected period
    return max(pk, key=lambda p: p[1])[0] if pk else P
def run(case):
    tic, gid, gP, k = case; out = []
    L, src = S.load(tic); st = data.star(tic, gaia=False)
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st)
        P0 = seed(tic, gP * k); best = None
        for P in np.linspace(P0 * 0.9990, P0 * 1.0010, 41):
            for hw in (0.02, 0.04, 0.07, 0.1, 0.15):
                for c in np.linspace(t.min(), t.min() + P, 60, endpoint=False):
                    s = stats(t, f, c, P, hw)
                    if s and (best is None or s['dep'] / s['err'] > best[0]): best = (s['dep'] / s['err'], P, c, hw, s)
        snr, P, c, hw, s = best
        r = dict(tic=tic, gaia=gid, inverted=inv, gaiaP=gP, ratio=k, P=P, hw_d=hw, snr=snr, dep=s['dep'], n=s['n'], span=float(t.max() - t.min()))
        n = np.round((t - c) / P).astype(int); d = np.abs((t - c) - n * P) < hw
        for par, nm in ((0, 'even'), (1, 'odd')):
            m = d & (n % 2 == par)
            r[nm] = (float((1 - np.median(f[m])) * 1e6), float(np.std(f[~d]) / np.sqrt(max(m.sum(), 1)) * 1e6), int(m.sum())) if m.sum() >= 5 else None
        sec = stats(t, f, c, P, hw, 0.5); r['sec_at_P'] = (sec['dep'], sec['err'], sec['n']) if sec else None
        out.append(r); print(json.dumps({k_: (round(v, 4) if isinstance(v, float) else v) for k_, v in r.items()}), flush=True)
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(run, CASES, chunksize=1)
    json.dump([r for o in res for r in o], open('data/eb_checks.json', 'w'), indent=1)

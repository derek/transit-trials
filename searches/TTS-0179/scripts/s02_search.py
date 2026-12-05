"""Single-dip search on TESScut full-frame light curves (s01_tesscut.py)
for the B9 slice-1 stars, real and upside-down (flux flipped 2 - f; same binning, detrending, clipping).
Toolkit single.search (DIPLO pinned), thr 5, up to 10 events. Also records, for each predicted conjunction window
(windows.csv, tc +- (3 sigma + duration)), how much good data falls in it. Writes search.jsonl (resumable)."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
from transit import data, single
OUT = sys.argv[1]

def load_cut(tic, source='tesscut', sectors=None):
    """TESScut aperture light curve (s01_tesscut.py output) as a toolkit bundle; QUALITY == 0 only."""
    p = f'results/lc/{int(tic)}.npz'
    if not os.path.exists(p):
        raise data.Unavailable('no TESScut light curve (star not in any TESS sector or cutout failed)')
    z = np.load(p)
    class B(dict): meta = {}
    ok = (z['quality'] == 0) & np.isfinite(z['flux']) & np.isfinite(z['time']) & (z['flux'] > 0)
    f = z['flux'][ok]
    b = B(time=z['time'][ok], sector=z['sector'][ok], pdcsap_flux=f, pdcsap_flux_err=np.full(len(f), np.nan),
          quality=np.zeros(len(f), int), sap_bkg=z['bkg'][ok], mom_centr1=z['cx'][ok], mom_centr2=z['cy'][ok])
    return data.from_bundle(b)
data.load = load_cut

def flip(L):
    L2 = dict(L); L2['f'] = 2.0 - L['f']; return L2

WIN = pd.read_csv(f'{OUT}/windows.csv')

def one(tic):
    out = dict(tic=int(tic))
    try:
        L = data.load(int(tic))
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {e}'[:200]; return out
    g = data.good(L); t = L['t'][g]
    out['span_d'] = float(np.ptp(t)) if len(t) else 0.0
    out['n_sectors'] = int(len(np.unique(L['s'][g])))
    out['real'] = single.search(L, thr=5.0, maxev=10)
    out['null'] = single.search(flip(L), thr=5.0, maxev=10)
    ws = []
    for w in WIN[WIN.tic == tic].itertuples():
        half = 3 * w.sigma_d + w.dur_h / 24
        inw = (t > w.tc_btjd - half) & (t < w.tc_btjd + half)
        core = (t > w.tc_btjd - w.dur_h / 48) & (t < w.tc_btjd + w.dur_h / 48)
        ws.append(dict(conj=w.conj, cycle=int(w.cycle), tc=w.tc_btjd, half_d=half, n_in=int(inw.sum()), n_core=int(core.sum())))
    out['windows'] = ws
    sc = []
    for s_, tb, fb, c in single.binlc(L):
        y = 1 - single.detrend(tb, fb); y = y[np.isfinite(y)]
        if len(y) > 50: sc.append(1.4826 * np.median(np.abs(y - np.median(y))))
    out['sd30'] = float(np.median(sc)) if sc else None
    return out

if __name__ == '__main__':
    S = pd.read_csv(f'{OUT}/sample_all_solutions.csv').drop_duplicates('tic')
    path = f'{OUT}/search.jsonl'
    done = {json.loads(l)['tic'] for l in open(path)} if os.path.exists(path) else set()
    todo = [int(t) for t in S.tic if int(t) not in done]
    with mp.Pool(int(os.environ.get('NP', 6))) as p, open(path, 'a') as fh:
        for i, o in enumerate(p.imap_unordered(one, todo)):
            fh.write(json.dumps(o) + '\n'); fh.flush()
            if (i + 1) % 20 == 0: print(i + 1, len(todo), flush=True)

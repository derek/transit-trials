"""Single-dip search on MIT QLP full-frame light curves (KSPSAP flux, or DET_FLUX in the later QLP files that renamed it; QUALITY == 0; TTS-0019's QLP adapter mapping)
for the B9 slice-1 stars, real and upside-down (flux flipped 2 - f; same binning, detrending, clipping).
Toolkit single.search (DIPLO pinned), thr 5, up to 10 events. Also records, for each predicted conjunction window
(windows.csv, tc +- (3 sigma + duration)), how much good data falls in it. Writes search.jsonl (resumable)."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
from transit import data, single
OUT = sys.argv[1]

def to_spoc(d):
    class B(dict): meta = {}
    # QLP renamed its corrected flux (KSPSAP_FLUX -> DET_FLUX) in later sectors; take whichever is finite per cadence
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan)
    dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = B(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt), pdcsap_flux_err=np.where(use, kse, dte),
          quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {}); return b

def load_qlp(tic, source='qlp', sectors=None):
    try:
        d = data.lc.lightcurve(int(tic), 'qlp', sectors=sectors)
    except data.lc.FetchError as e:
        raise data.Unavailable(f'archive error: {e}') from e
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')
    return data.from_bundle(to_spoc(d))
data.load = load_qlp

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

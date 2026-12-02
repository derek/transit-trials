"""Brightening search (self-lensing pulses) on the TTS-0153 sample (Gaia DR4 orbits, slice 1), with the upside-down copy.
Real run: flux flipped (2 - f) so a brightening becomes a dip, then the toolkit's single-dip search.
Null run: the same search on the unflipped flux (it looks for dips). Same binning, detrending, clipping.
Writes data/search.jsonl, one line per star (resumable)."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from transit import data, single

G, C, RSUN, AU, MSUN = 6.674e-11, 2.998e8, 6.957e8, 1.496e11, 1.989e30

def flip(L):
    L2 = dict(L); L2['f'] = 2.0 - L['f']; return L2

def expect(r, rad):
    a = ((r.M1 + r.M2dark) * (r.period / 365.25) ** 2) ** (1 / 3) * AU
    RE = np.sqrt(4 * G * r.M2dark * MSUN * a) / C
    R = rad * RSUN
    amp = 2 * (RE / R) ** 2                          # peak magnification - 1 (small-lens limit, ignores WD occultation)
    dur_h = r.period * 24 / np.pi * (R / a)          # central crossing, circular orbit
    return float(amp), float(dur_h), float(a / RSUN)

def one(r):
    out = dict(tic=int(r.tic), source_id=int(r.source_id))
    try:
        L = data.load(int(r.tic))
        st = data.star(int(r.tic), gaia=False)
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {e}'[:200]; return out
    rad = st.get('rad'); rad = rad if rad == rad and rad else 1.0
    out.update(tmag=st.get('tmag'), rad=rad, teff=st.get('teff'))
    amp, dur_h, a_rs = expect(r, rad); out.update(amp_pred=amp, dur_pred_h=dur_h, a_rsun=a_rs)
    g = data.good(L); t = L['t'][g]
    out['span_d'] = float(np.ptp(t)) if len(t) else 0.0
    out['n_sectors'] = int(len(np.unique(L['s'][g])))
    out['real'] = single.search(flip(L), thr=5.0, maxev=10)
    out['null'] = single.search(L, thr=5.0, maxev=10)
    # scatter of 30-min bins (for the detectability estimate)
    sc = []
    for s_, tb, fb, c in single.binlc(L):
        y = 1 - single.detrend(tb, fb); y = y[np.isfinite(y)]
        if len(y) > 50: sc.append(1.4826 * np.median(np.abs(y - np.median(y))))
    out['sd30'] = float(np.median(sc)) if sc else None
    return out

if __name__ == '__main__':
    S = pd.read_csv(os.path.join(HERE, '../data/sample.csv'))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else len(S)
    S = S.head(n)
    path = os.path.join(HERE, '../data/search.jsonl')
    done = set()
    if os.path.exists(path):
        done = {json.loads(l)['tic'] for l in open(path)}
    todo = [r for _, r in S.iterrows() if int(r.tic) not in done]
    with mp.Pool(4) as p, open(path, 'a') as fh:
        for i, o in enumerate(p.imap_unordered(one, todo)):
            fh.write(json.dumps(o) + '\n'); fh.flush()
            if (i + 1) % 20 == 0: print(i + 1, len(todo), flush=True)

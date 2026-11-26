"""Run the TTV search on every target planet: real transits + own-light-curve fakes.

For each planet:
  real   : coarse box timing (follows big TTVs) -> template -> fine timing -> stats
  fakes  : the planet's own fitted transit shape injected into its own light curve at other orbital
           phases (real transits of every planet masked). Same code as the real timing.
           set A (6 phases)  = noise/starspot baseline, used to set the cutoffs
           set B (4 phases)  = held-out pure-noise run, judged with the frozen cutoffs
           set C (4 phases)  = injected sinusoidal TTVs (2, 4, 8, 16 x the real timing error)
Output: data/results/<toi>.json (one file per planet; restartable).
Usage: python3 run_ttv.py [n_workers]
"""
import sys, os, json, time, traceback, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttvlib as T

D = '/mnt/project-files/discovery-tess-planets/ttv/data/'
OUT = os.path.expanduser('~/ttv/results/')   # local; summarised into data/ afterwards
os.makedirs(OUT, exist_ok=True)
PH_A = [0.20, 0.30, 0.40, 0.60, 0.70, 0.80]
PH_B = [0.25, 0.45, 0.55, 0.75]
PH_C = [0.15, 0.35, 0.65, 0.85]
INJ_K = [2, 4, 8, 16]


def series(L, P, T0, dur, om, depth0, inject=None, tpl=None):
    pred, (P1, T01), ct = T.predictions(L, P, T0, dur, om, inject)
    if not pred:
        return None, None, 'no_data'
    if tpl is None:
        tpl = T.build_template(L, P, T0, dur, om, depth0, pred=pred, inject=inject)
        if tpl is None or not (tpl['depth'] > 0):
            return None, None, 'no_template'
    tr = T.time_transits(L, P, T0, tpl, om, inject=inject, pred=pred)
    d = pd.DataFrame(tr)
    if d.empty:
        return None, tpl, 'no_transits'
    ok = d[d.status == 'ok']
    span = L['t'].max() - L['t'].min()
    s = T.stats(ok.epoch.values, ok.tc.values, ok.err.values, P, span) if len(ok) else dict(N=0, status='too_few')
    s['status_counts'] = d.status.value_counts().to_dict()
    if len(ok) >= 3:
        s['r_oc_depth'] = float(np.corrcoef(ok.tc - (s.get('T0', 0) + s.get('P', P) * ok.epoch), ok.scale)[0, 1]) if s.get('status') == 'ok' else None
    s['times'] = d[['epoch', 'tc', 'err', 'scale', 'status', 'sector', 'cad_min']].to_dict('list')
    return s, tpl, 'ok'


def fake_injector(tpl, P, T0, phase, ttv_amp=0.0, ttv_per=1.0, ttv_ph=0.0):
    def inj(t):
        n = np.round((t - T0 - phase * P) / P)
        tc = T0 + (n + phase) * P
        if ttv_amp != 0:
            tc = tc + ttv_amp * np.sin(2 * np.pi * tc / ttv_per + ttv_ph)
        ex = INJ_EXP[0]
        return 1 - tpl['depth'] * T.trap_int(t - tc, tpl['T14'], tpl['fin'], ex)
    return inj


INJ_EXP = [None]


def one(row):
    toi = row['TOI']
    fn = OUT + f'{toi:.2f}.json'
    if os.path.exists(fn):
        return toi, 'cached'
    t0 = time.time()
    res = dict(toi=toi, tic=int(row['TIC ID']), disp=row['TFOPWG Disposition'])
    try:
        L = T.load_star(int(row['TIC ID']))
    except Exception as e:  # outage
        res.update(status='unmeasured', reason=f'fetch: {e!r}')
        json.dump(res, open(fn, 'w')); return toi, 'unmeasured'
    if L is None:
        res.update(status='unmeasured', reason='no light curve')
        json.dump(res, open(fn, 'w')); return toi, 'unmeasured'
    try:
        al = ALL[(ALL['TIC ID'] == row['TIC ID']) & (ALL.TOI != toi)]
        P = row['Period (days)']; T0 = row['Epoch (BJD)'] - T.BTJD; dur = row['Duration (hours)'] / 24
        # other planets masked +-(duration + 3 h): their own TTVs can move them by hours
        others = [(o['Period (days)'], o['Epoch (BJD)'] - T.BTJD, o['Duration (hours)'] / 24 + 0.125)
                  for _, o in al.iterrows() if np.isfinite(o['Period (days)']) and o['Period (days)'] > 0
                  and np.isfinite(o['Duration (hours)'])]
        om = T.mask_windows(L['t'], others, pad=1.0)
        res['sources'] = sorted(set(L['sources'].values())); res['n_sectors'] = len(L['sources'])
        s, tpl, st = series(L, P, T0, dur, om, row['Depth (ppm)'] * 1e-6)
        res['real'] = s; res['template'] = tpl; res['status'] = st
        if st != 'ok' or s.get('status') != 'ok':
            res['status'] = 'unmeasured'; res['reason'] = st if st != 'ok' else s.get('status')
            json.dump(res, open(fn, 'w'), default=float); return toi, 'unmeasured'
        # mask the real transits (at measured times where available) for fakes
        tim = pd.DataFrame(s['times'])
        Pm, T0m = s['P'], s['T0']
        cen = [c if np.isfinite(c) else T0m + Pm * e for c, e in zip(tim.tc, tim.epoch)]
        allep = T.epochs_in_data(L['t'], Pm, T0m)
        cen_all = {int(e): T0m + Pm * e for e in allep}
        for e, c in zip(tim.epoch, cen):
            cen_all[int(e)] = c
        tm = np.zeros(len(L['t']), bool)
        for c in cen_all.values():
            i0, i1 = np.searchsorted(L['t'], [c - tpl['T14'], c + tpl['T14']])
            tm[i0:i1] = True
        omf = om | tm
        INJ_EXP[0] = L['exp']
        # fakes must stay clear of the real transit (and its masked window)
        clear = 1.5 * tpl['T14'] + max(0.5 * tpl['T14'], 30 / 1440) + 2 * dur
        res['fakes'] = []
        rng = np.random.default_rng(int(row['TIC ID']) % 2**32)
        span = L['t'].max() - L['t'].min()
        for set_, phs in [('A', PH_A), ('B', PH_B), ('C', PH_C)]:
            for i, ph in enumerate(phs):
                if min(ph, 1 - ph) * Pm < clear:
                    res['fakes'].append(dict(set=set_, phase=ph, status='skipped_overlap')); continue
                amp = per = tph = 0.0
                if set_ == 'C':
                    amp = INJ_K[i] * s['med_err_min'] / 1440
                    per = float(np.exp(rng.uniform(np.log(3 * Pm), np.log(max(span, 4 * Pm)))))
                    tph = float(rng.uniform(0, 2 * np.pi))
                inj = fake_injector(tpl, Pm, T0m, ph, amp, per, tph)
                # the fake is timed with the same pipeline; its own template is re-fitted (as for real)
                fs, ftpl, fst = series(L, Pm, T0m + ph * Pm, dur, omf, tpl['depth'], inject=inj)
                if fs is not None:   # keep compact fake times so the statistics can be recomputed
                    tt_ = fs.pop('times', None)
                    if tt_ is not None:
                        fs['times'] = {k: tt_[k] for k in ('epoch', 'tc', 'err', 'scale', 'status', 'sector')}
                res['fakes'].append(dict(set=set_, phase=ph, status=fst, inj_amp_min=amp * 1440, inj_per_d=per,
                                         inj_k=(INJ_K[i] if set_ == 'C' else 0), stats=fs))
        res['secs'] = time.time() - t0
        json.dump(res, open(fn, 'w'), default=float)
        return toi, 'ok'
    except Exception as e:
        res.update(status='error', reason=traceback.format_exc()[-800:])
        json.dump(res, open(fn, 'w'), default=float)
        return toi, 'error'


def init():
    global ALL
    ALL = pd.read_csv(D + 'all_tois_on_targets.csv')


if __name__ == '__main__':
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    tg = pd.read_csv(D + 'targets.csv')
    if len(sys.argv) > 2:
        tg = tg[tg.TOI.isin([float(x) for x in sys.argv[2].split(',')])]
    rows = [r for _, r in tg.iterrows()]
    with Pool(nw, initializer=init) as p:
        for k, (toi, st) in enumerate(p.imap_unordered(one, rows)):
            print(k, toi, st, flush=True)

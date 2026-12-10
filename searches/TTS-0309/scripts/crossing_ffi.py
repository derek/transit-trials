"""TTS-0309 (Q-0121): third-star crossing windows again, now with SPOC + QLP full-frame light curves, and with the
three-star orbits of Carousel, Metronome and Jitter. Same method and same lead rule as TTS-0268 (scripts/crossing.py there).
Lead rule (kept from TTS-0268, written before any result): a predicted crossing window is a 'dip' only if its deepest
12-hour running-mean dip beats the largest value from the UPSIDE-DOWN residuals (300 random windows of the same star) and
is at least 0.05%. Under 60% coverage = unmeasured. A star where under 3/4 of planted 0.5-day 1% dips come back is
'too noisy to tell' (unmeasured). Light curve: per sector SPOC 2-min when it exists, else QLP (10 or 30 min); everything
binned to 30 min after the fold. Outer orbit: TTS-0074 timing fit (20 stars) or the three-star model of the case page."""
import sys, json, os
import numpy as np, pandas as pd
sys.path.insert(0, 'searches/TTS-0268/scripts'); sys.path.insert(0, 'tools')
os.environ['DETREND'] = '1'
import crossing as cx
from transit import data
import hunt_kit as hk
OUT = 'searches/TTS-0309/data/res'; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(309)
CAD = 1/48.

THREE = {  # tic: (case, P1, Tc1, P2, Tp2, h2, k2, P2_err, Tp2_err, i2, mass_total_solar)
    55369219: dict(name='Metronome', P1=3.9589745, T0=2678.48094, P2=622.856, tp=2575.828, h=-0.50469, k=-0.16949, P2e=0.23, tpe=1.45, i2=79.473, M=3.595),
    167208380: dict(name='Jitter', P1=18.3142036, T0=2688.268293, P2=907.0511, tp=2965.679, h=0.42462, k=0.58590, P2e=0.5, tpe=1.5, i2=113.027, M=2.72),
    300560295: dict(name='Carousel', P1=10.2942684, T0=2684.45297, P2=2127.022, tp=2777.880, h=-0.12796, k=-0.26652, P2e=5.4, tpe=12.2, i2=108.447, M=2.41),
}

def build(tic):
    srcs = {}
    try:
        L = data.load(tic); g = (L['q'] == 0) & np.isfinite(L['f']) & np.isfinite(L['t'])
        for s in np.unique(L['s'][g]): m = g & (L['s'] == s); srcs[int(s)] = ('spoc', L['t'][m], L['f'][m])
    except Exception: pass
    try:
        d = data.lc.lightcurve(tic, 'qlp')
        if d is not None and len(d['time']):
            Q = data.from_bundle(hk._qlp_bundle(d)); g = (Q['q'] == 0) & np.isfinite(Q['f']) & np.isfinite(Q['t'])
            for s in np.unique(Q['s'][g]):
                if int(s) in srcs: continue
                m = g & (Q['s'] == s); srcs[int(s)] = ('qlp', Q['t'][m], Q['f'][m])
    except Exception: pass
    if not srcs: raise RuntimeError('no light curve')
    t = np.concatenate([v[1] for v in srcs.values()]); f = np.concatenate([v[2] for v in srcs.values()])
    sec = np.concatenate([np.full(len(v[1]), s) for s, v in srcs.items()])
    o = np.argsort(t)
    return t[o], f[o], sec[o], {s: v[0] for s, v in sorted(srcs.items())}

def binned(t, r):
    k = np.floor((t - t[0]) / CAD).astype(np.int64)
    u, inv = np.unique(k, return_inverse=True)
    ok = np.isfinite(r)
    s = np.bincount(inv, np.where(ok, r, 0)); n = np.bincount(inv, ok)
    tb = np.bincount(inv, t) / np.bincount(inv)
    return tb, np.where(n > 0, s / np.maximum(n, 1), np.nan)

def run(tic, fit, Pin, T0, W):
    t, f, sec, srcs = build(tic)
    res = cx.residuals(t, f, sec, Pin, T0)
    tb, rb = binned(t, res)
    ups = []
    for _ in range(300):
        tc = rng.choice(tb); s = cx.window_stat(tb, rb, tc, W, CAD)
        if s and s['cov'] >= 0.6: ups.append(s['up'])
    thr = max(float(np.max(ups)) if ups else np.nan, 0.0005)
    wins = []
    for name, tc in cx.conjunctions(fit, t[0], t[-1]):
        s = cx.window_stat(tb, rb, tc, W, CAD)
        if s is None or s['cov'] < 0.6:
            wins.append(dict(which=name, tc=float(tc), status='unmeasured (no or thin coverage)', cov=None if s is None else s['cov'])); continue
        wins.append(dict(which=name, tc=float(tc), cov=s['cov'], dip=s['dip'], status='DIP' if s['dip'] > thr else 'flat'))
    rec = {}
    for depth in (0.001, 0.003, 0.01):
        hit = n = 0
        for _ in range(40):
            tc = rng.choice(t); m = np.abs(t - tc) <= 0.25
            f2 = f.copy(); f2[m] *= (1 - depth)
            tb2, rb2 = binned(t, cx.residuals(t, f2, sec, Pin, T0))
            s = cx.window_stat(tb2, rb2, tc, W, CAD)
            if s is None or s['cov'] < 0.6: continue
            n += 1; hit += s['dip'] > thr
        rec[str(depth)] = [hit, n]
    return dict(tic=tic, W=W, null_up_max=thr, n_null=len(ups), sources={str(k): v for k, v in srcs.items()},
                windows=wins, fakes=rec, n_windows=len(wins), n_windows_measured=sum(w['status'] in ('flat', 'DIP') for w in wins))

if __name__ == '__main__':
    tic = int(sys.argv[1])
    try:
        if tic in THREE:
            c = THREE[tic]; e = c['h']**2 + c['k']**2; w = np.arctan2(c['k'], c['h'])
            fit = dict(P2=c['P2'], e=e, tp=c['tp'], w=w)
            W = float(min(15, 3 + 2*c['P2e'] + c['tpe']))
            r = run(tic, fit, c['P1'], c['T0'], W); r['name'] = c['name']
            # sky offset of the third star from the pair at conjunction, in solar radii (geometry check)
            a_au = (c['M'] * (c['P2']/365.25)**2) ** (1/3)
            offs = []
            for f_ in (-w, np.pi - w):
                rr = a_au * (1 - e**2) / (1 + e*np.cos(f_)); offs.append(float(rr * abs(np.cos(np.radians(c['i2']))) * 215.03))
            r['sky_offset_Rsun_at_conjunction_A_B'] = offs
        else:
            fit = json.load(open(f'searches/TTS-0074/data/fits/{tic}.json'))
            tg = pd.read_csv('searches/TTS-0074/data/targets.csv'); row = tg[tg.TIC == tic].iloc[0]
            W = float(min(15, 3 + 2*fit['P2_err']))
            r = run(tic, fit, float(row.Per), float(row.BJD0), W)
    except Exception as ex:
        import traceback; r = dict(tic=tic, error=repr(ex)[:300]); traceback.print_exc()
    json.dump(r, open(f'{OUT}/res_{tic}.json', 'w'), default=float)
    print(tic, {k: v for k, v in r.items() if k != 'windows'}, flush=True)

"""For each saved fake planet in the NASA leftovers batches: rebuild it on the same light curve, then measure
(1) the dip's expected signal-to-noise in the cleaned (searched) light curve, (2) how much of the dip survives
cleaning, (3) the search score (SDE) at the planted period in each mode, and the rank it would take,
(4) whether the planted period was kept among the search's peaks.   python diag.py BATCHDIR K N"""
import sys, os, json, gzip
import numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools')
import gates
gates.load('periodic_gates', 8)
from transit import data, periodic, inject
from transit.outcome import jsonable
SRC, K, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
CUT = dict(semi=12.0, coherent=14.86)
rows = [json.loads(l) for l in open(os.path.join(SRC, 'data/inject.jsonl'))][K::N]
tag = os.path.basename(SRC.rstrip('/'))
out = open(f'{os.environ.get("PFX","out")}_{tag}_{K}.jsonl', 'w')
cache = {}
for r in rows:
    tic = r['tic']
    try:
        if tic not in cache:
            L = data.load(tic); st = data.star(tic, gaia=False)
            cache.clear(); cache[tic] = (L, st)
        L, st = cache[tic]
        rs = st.get('rad') or 1.0; ms = st.get('mass') or 1.0
        rs = rs if np.isfinite(rs) else 1.0; ms = ms if np.isfinite(ms) else 1.0
        P = r['P']; k = r['rp'] / 109.1 / rs; a = 4.2066 * P ** (2/3) * ms ** (1/3) / rs
        L2 = inject.transit(L, P=P, t0=r['t0'], rp_rs=k, a_rs=a, b=r['b'])
        t, f, sd, info = periodic.prep(L2, star=st)
        t1, f1, sd1, _ = periodic.prep(L, star=st)
        ph = ((t - r['t0']) / P + 0.5) % 1 - 0.5
        intr = np.abs(ph * P * 24) < 0.35 * r['dur_h']
        # dip left after cleaning: injected minus clean, at the same bins (same cleaning choice assumed)
        mod = inject.transit(dict(t=t, f=np.ones_like(t)), P=P, t0=r['t0'], rp_rs=k, a_rs=a, b=r['b'])['f']
        f1i = np.interp(t, t1, f1)
        kept = float(np.sum((f1i - f)[intr]) / np.sum((1 - mod)[intr])) if intr.sum() else np.nan
        ntr = len(set(np.round((t[intr] - r['t0']) / P).astype(int))) if intr.sum() else 0
        snr = r['depth'] * np.sqrt(intr.sum()) / sd if intr.sum() else 0.0
        D0 = periodic.ref_duration(st); pmax = periodic.max_period(t)
        specs = periodic._spectra(t, f, sd, D0, 0.5, pmax)
        res = dict(tic=tic, P=P, rp=r['rp'], depth=r['depth'], dur_h=r['dur_h'], b=r['b'], matched=r.get('matched'),
                   saved_sde=r.get('sde'), sd=float(sd), n_bins=int(len(t)), span=float(t[-1]-t[0]), pmax=pmax,
                   n_in=int(intr.sum()), n_transits_seen=ntr, snr=float(snr), kept=kept, notch=info.get('notch'),
                   rad=rs, Tmag=st.get('Tmag'), modes={})
        pk = periodic._peaks(specs, D0, 6)
        for mode, Pg, pw, *_ in specs:
            z = periodic.sde(pw)
            w = np.zeros(len(Pg), bool)
            for fct in (0.5, 1, 2):
                w |= np.abs(Pg / (P * fct) - 1) < 0.01
            zp = float(z[w].max()) if w.any() else np.nan
            mine = [p for p in pk if p['mode'] == mode]
            beat = sorted([p['sde'] for p in mine], reverse=True)
            # how many distinct (non-harmonic) stronger peaks exist: rank among non-harmonic local maxima
            res['modes'][mode] = dict(sde=zp, above_cut=bool(zp > CUT[mode]), kept=any(any(abs(p['P']/(P*fc)-1) < 0.01 for fc in (0.5,1,2)) for p in mine),
                                      sixth=beat[min(5, len(beat)-1)] if beat else None, top=beat[0] if beat else None)
    except Exception as e:
        res = dict(tic=tic, P=r.get('P'), error=f'{type(e).__name__}: {e}')
    out.write(json.dumps(jsonable(res)) + '\n'); out.flush()
    print(tag, K, tic, res.get('snr'), res.get('kept'), {m: (v['sde'], v['kept']) for m, v in res.get('modes', {}).items()}, flush=True)

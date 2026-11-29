"""Step 1: every TESS light curve of the star, one file in T3_WORK.

SPOC 2-minute data where they exist; for sectors without them, SPOC full-frame (tess-spoc) data; QLP only
where neither exists. QUALITY == 0 cadences, PDCSAP flux (QLP: its own flux), each sector divided by its median.
Usage: getlc.py waltz|beacon"""
from common import *
import lccache as lc

s = star(sys.argv[1]); tic = s['tic']
have, parts, log = set(), [], []
for src, fcol, ecol in (('spoc2min', 'pdcsap_flux', 'pdcsap_flux_err'), ('tess-spoc', 'pdcsap_flux', 'pdcsap_flux_err'),
                        ('qlp', None, None)):
    try:
        d = lc.lightcurve(tic, src)
    except Exception as ex:
        log.append(dict(source=src, error=str(ex)[:200])); continue
    g = d.good()
    if not len(getattr(d, 'sectors', []) or []):
        log.append(dict(source=src, error='no sectors in this source')); continue
    cols = list(g.keys()) if hasattr(g, 'keys') else []
    fc = fcol or next(c for c in ('sap_flux', 'kspsap_flux', 'flux') if c in cols)
    ec = ecol or next((c for c in ('sap_flux_err', 'kspsap_flux_err', 'flux_err') if c in cols), None)
    t = np.asarray(g['time'], float); f = np.asarray(g[fc], float); sc = np.asarray(g['sector'], int)
    e = np.asarray(g[ec], float) if ec else np.full_like(f, np.nan)
    for sec in sorted(set(sc.tolist()) - have):
        k = (sc == sec) & np.isfinite(t) & np.isfinite(f)
        if k.sum() < 300: continue
        med = np.nanmedian(f[k]); ee = e[k] / med
        if not np.isfinite(ee).any(): ee = np.full(k.sum(), np.nanstd(np.diff(f[k] / med)) / np.sqrt(2))
        cad = float(np.nanmedian(np.diff(t[k]))) * 1440
        parts.append(np.c_[t[k], f[k] / med, ee, np.full(k.sum(), sec), np.full(k.sum(), cad)])
        have.add(sec); log.append(dict(source=src, sector=int(sec), n=int(k.sum()), cadence_min=round(cad, 2)))
A = np.concatenate(parts); A = A[np.argsort(A[:, 0])]
np.save(os.path.join(WORK, f"{s['key']}_lc.npy"), A)
dump(dict(tic=tic, sectors=log, n=len(A), t_first=A[0, 0], t_last=A[-1, 0]), os.path.join(s['data'], 'lightcurve_sources.json'))
print(s['key'], len(A), 'points', sorted(have))

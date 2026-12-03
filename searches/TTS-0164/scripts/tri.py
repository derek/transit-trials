"""TRICERATOPS on Ember's light curve cleaned WITHOUT DIPLO (Gaussian-process cleaning of NASA's PDCSAP flux).

Inputs mirror the toolkit's 27 Nov 2026 run (paper/data/triceratops_20runs_2026-11-27.json) except the light
curve: the same tool and version (triceratops 1.1.0 through DIPLO 0.5.0's vetters.triceratops, deep_tests_v5
settings: one cadence, 20 runs, parallel), the same last three sectors for the apertures, no neighbours removed
by hand. Period, mid-time and depth (k^2) come from this recheck's own GP fit (results.json). The cadence is the
native 200-second data of sectors 61-69 (the most points near transit), with its own out-of-transit scatter.
Usage: python3 tri.py [n_runs] [native200|gp_binned|diplo_binned]
"""
import json, sys, os, time
import numpy as np
from transit import vetters

# ---- Gaia field-star list: try several copies of Gaia DR3 (Derek, 3 Dec 2026: look for another source before
# calling a result unmeasured). TRICERATOPS asks Gaia for one cone of field stars. Order: the toolkit's Heidelberg
# copy, ESA's archive, then MAST's copy of Gaia DR3 (astroquery Catalogs, catalog='Gaia', version=3). The copy that
# answered is written next to the score.
import re, io as _io, requests
GAIA_SOURCE_USED = []


def _tap(url, adql, timeout):
    r = requests.post(url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql), timeout=timeout)
    if r.status_code != 200 or r.content.lstrip()[:1] == b'<':
        raise RuntimeError(f'{url}: HTTP {r.status_code}' + (' (HTML page)' if r.content.lstrip()[:1] == b'<' else ''))
    from astropy.table import Table
    return Table.read(_io.BytesIO(r.content), format='csv')


def _mast(adql):
    m = re.search(r"CIRCLE\('ICRS',\s*([-\d.eE+]+),\s*([-\d.eE+]+),\s*([-\d.eE+]+)\)", adql)
    g = re.search(r'phot_g_mean_mag\s*<\s*([-\d.eE+]+)', adql)
    if not m:
        raise RuntimeError('not a cone query: ' + adql[:120])
    ra, dec, rad = (float(x) for x in m.groups())
    from astroquery.mast import Catalogs
    t = Catalogs.query_region(f'{ra} {dec}', radius=rad, catalog='Gaia', version=3)
    if g:
        t = t[np.asarray(t['phot_g_mean_mag'], float) < float(g.group(1))]
    return t


class _Job:
    def __init__(self, tbl): self.tbl = tbl
    def get_results(self): return self.tbl


class _MultiGaia:
    _heidelberg_shim = True       # tells vetters._patch_triceratops not to install its own one-copy shim
    ROW_LIMIT = -1

    def launch_job(self, adql, verbose=False):
        errs = []
        for name, fn in [('Heidelberg ARI TAP', lambda: _tap('https://gaia.ari.uni-heidelberg.de/tap/sync', adql, 60)),
                         ('ESA Gaia archive TAP', lambda: _tap('https://gea.esac.esa.int/tap-server/tap/sync', adql, 60)),
                         ('MAST copy of Gaia DR3 (astroquery Catalogs)', lambda: _mast(adql))]:
            try:
                t = fn()
                GAIA_SOURCE_USED.append(dict(source=name, rows=len(t), failed_before=errs[:]))
                return _Job(t)
            except Exception as e:
                errs.append(f'{name}: {type(e).__name__}: {str(e)[:120]}')
        GAIA_SOURCE_USED.append(dict(source=None, failed=errs))
        raise RuntimeError('every Gaia copy failed: ' + '; '.join(errs))
    launch_job_async = launch_job


import astroquery.gaia as _aqg
_aqg.Gaia = _MultiGaia()

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')   # outputs go to ../data
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
R = json.load(open(os.path.join(OUT, 'results.json')))
fit = R['fits']['gp']
P, t0, depth = fit['P'][0], fit['t0'][0], fit['depth_k2'][0]
dur = fit['T14_h'][0] / 24
MODE = sys.argv[2] if len(sys.argv) > 2 else 'native200'
z = np.load(os.path.join(OUT, 'lc_gp_for_triceratops.npz'))
t, f, s, te = z['t'], z['f'], z['s'], z['texp']


def binned(t, f, s, width=15 / 1440.):
    """15-minute bins within each sector, the way DIPLO's prep bins before cleaning (periodic.binlc)."""
    T, F, S = [], [], []
    for S_ in np.unique(s):
        m_ = s == S_
        k = np.floor((t[m_] - t[m_][0]) / width).astype(np.int64)
        u, inv, c = np.unique(k, return_inverse=True, return_counts=True)
        T.append(np.bincount(inv, t[m_]) / c); F.append(np.bincount(inv, f[m_]) / c); S.append(np.full(len(u), S_))
    return np.concatenate(T), np.concatenate(F), np.concatenate(S)


from transit import fit as _tfit
if MODE == 'native200':          # (a) the native 200-s cadence, GP-cleaned, one point per exposure
    src = 'GP-cleaned PDCSAP, native 200-s exposures (sectors 61-69)'
elif MODE == 'gp_binned':        # (b) like-for-like with 27 Nov: GP-cleaned flux in 15-min bins, the toolkit's cadence label
    t, f, s = binned(t, f, s)
    te = np.asarray(_tfit.texp_of_sector(s), float)
    src = "GP-cleaned PDCSAP in 15-min bins; exposure label from the toolkit's sector rule (as on 27 Nov)"
elif MODE == 'diplo_binned':     # (c) the toolkit's own DIPLO-cleaned 15-min bins (what the 27 Nov run saw)
    zd = np.load(os.path.join(OUT, 'lc_diplo_near_transit.npz'))
    ts = t
    t, f = zd['t'], zd['f']
    s = s[np.clip(np.searchsorted(ts, t), 0, len(ts) - 1)]
    te = np.asarray(_tfit.texp_of_sector(s), float)
    src = "DIPLO 0.5.0-cleaned 15-min bins; exposure label from the toolkit's sector rule (as on 27 Nov)"
elif MODE == 'native600':        # (d) diagnostic: GP-cleaned 10-min exposures of sectors 27-39, unbinned
    keep = np.round(te * 86400) == 600
    t, f, s, te = t[keep], f[keep], s[keep], te[keep]
    src = 'GP-cleaned PDCSAP, native 10-min exposures (sectors 27-39), unbinned'
elif MODE == 'late_binned':      # (e) diagnostic: GP-cleaned 200-s data of sectors 61-69 in 15-min bins, labelled 900 s
    keep = np.round(te * 86400) == 200
    t, f, s = binned(t[keep], f[keep], s[keep])
    te = np.full(len(t), 900 / 86400.)
    src = 'GP-cleaned PDCSAP, sectors 61-69 averaged into 15-min bins (exposure 900 s)'
else:
    raise SystemExit('mode: native200 | gp_binned | diplo_binned | native600 | late_binned')
ph = (((t - t0) / P + 0.5) % 1 - 0.5) * P
m = (np.abs(ph) < 3 * dur) & np.isfinite(f)
tex = np.round(te * 86400).astype(int)
vals, counts = np.unique(tex[m], return_counts=True)
use = int(vals[np.argmax(counts)])           # the toolkit's rule: the cadence with the most points near transit
g = m & (tex == use)
oot = g & (np.abs(ph) > dur)
err = float(1.4826 * np.median(np.abs(f[oot] - np.median(f[oot]))))
secs = sorted(set(int(x) for x in R['lightcurve']['sectors']))[-3:]
inputs = dict(source=f'recheck GP fit (depth = k^2); light curve: {src}', mode=MODE, t0=t0,
              exposure_seconds=use, flux_err_source=f'scatter outside transit, {use} s points',
              points_by_exposure_seconds={int(v): int(c) for v, c in zip(vals, counts)})
tm = time.time()
c = vetters.triceratops(38699429, secs, ph[g], f[g], err, P, depth, validate_below=0.015, nfpp_below=0.001,
                        n_runs=N, parallel=True, exptime=use / 86400, inputs=inputs)
out = dict(what=f'TRICERATOPS on Ember, input mode {MODE}', run_utc_end=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()),
           seconds=round(time.time() - tm), outcome=c.outcome, value=c.value, reason=c.reason,
           gaia_field_star_source=GAIA_SOURCE_USED,
           extra=json.loads(json.dumps(c.extra, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))))
runs = np.array(out['extra'].get('runs', []), float)
if len(runs):
    out['FPP_mean'], out['FPP_sd'] = float(runs[:, 0].mean()), float(runs[:, 0].std(ddof=1))
    out['FPP_range'] = [float(runs[:, 0].min()), float(runs[:, 0].max())]
    out['NFPP_mean'], out['NFPP_sd'] = float(runs[:, 1].mean()), float(runs[:, 1].std(ddof=1))
    out['NFPP_range'] = [float(runs[:, 1].min()), float(runs[:, 1].max())]
json.dump(out, open(os.path.join(OUT, f'triceratops_{MODE}_{N}runs.json'), 'w'), indent=1)
print(json.dumps({k: out.get(k) for k in ('outcome', 'FPP_mean', 'FPP_range', 'NFPP_mean', 'NFPP_range', 'seconds')}))

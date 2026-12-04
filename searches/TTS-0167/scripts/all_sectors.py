"""TRICERATOPS on Ember (TIC 38699429, TTC-0007) with ALL of its TESS-SPOC data in ONE light curve.

TRICERATOPS takes one exposure length. The toolkit's rule hands it only the exposure length with the most points
near transit (2020-21 data), which hid a swing from ~1% to 10-21% depending on the slice (TTS-0164). Here every
sector (31 sectors, 2018-2023) is averaged into 30-minute bins, the longest exposure in the data, so that all
sectors share one cadence, and the calculator is told the exposure is 1800 s.
Two cleanings: gp (Gaussian process, as TTS-0164) and diplo (DIPLO 0.5.0 prep). Period, mid-time and depth are
TTS-0164's fit for the same cleaning. Usage: python3 all_sectors.py <gp|diplo> <chunk_index> [runs_per_chunk]
Chunks are saved separately (a cloud machine can stop) and merged by merge.py.
"""
import json, sys, os, time
import numpy as np
import celerite
from celerite import terms
from scipy.optimize import minimize
import lccache as lc
from transit import data as tdata, periodic, vetters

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

TIC = 38699429
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'data')
MODE, CHUNK = sys.argv[1], int(sys.argv[2]); NR = int(sys.argv[3]) if len(sys.argv) > 3 else 5
R = json.load(open(os.path.join(OUT, 'ttS0164_results.json')))['fits'][MODE]
P, t0, depth, dur = R['P'][0], R['t0'][0], R['depth_k2'][0], R['T14_h'][0] / 24
P0, T00, DUR0 = 11.718161193111637, 1329.5278406189477, 1.43 / 24

d = lc.lightcurve(TIC, 'tess-spoc')
L = tdata.from_bundle(d); g = tdata.good(L)
t, f, s = L['t'][g], L['f'][g], L['s'][g].astype(int)
sectors = sorted(int(x) for x in d.meta['sectors_ok'])
ph0 = (((t - T00) / P0 + 0.5) % 1 - 0.5) * P0
intr = np.abs(ph0) < 0.75 * DUR0


def clean_gp(t, f, s, mask):          # same as TTS-0164 recheck.py
    out = np.full(len(t), np.nan)
    for S in np.unique(s):
        m = s == S
        tt, ff = t[m & ~mask], f[m & ~mask]
        b = np.floor((tt - tt[0]) / (30 / 1440)).astype(int)
        u, inv, c = np.unique(b, return_inverse=True, return_counts=True)
        tb = np.bincount(inv, tt) / c; fb = np.bincount(inv, ff) / c
        ok = c >= max(1, int(np.median(c)) // 2); tb, fb = tb[ok], fb[ok]
        r = fb - np.median(fb); sd = 1.4826 * np.median(np.abs(r)); keep = np.abs(r) < 5 * sd
        tb, fb = tb[keep], fb[keep]; y = fb - 1.0
        k = terms.Matern32Term(log_sigma=np.log(np.std(y) + 1e-6), log_rho=np.log(1.0)) + terms.JitterTerm(log_sigma=np.log(sd + 1e-6))
        gp = celerite.GP(k); gp.compute(tb)
        bounds = list(gp.get_parameter_bounds()); names = gp.get_parameter_names()
        bounds[names.index('kernel:terms[0]:log_rho')] = (np.log(0.5), np.log(30.0))
        def nll(p):
            gp.set_parameter_vector(p); v = gp.log_likelihood(y)
            return -v if np.isfinite(v) else 1e25
        r_ = minimize(nll, gp.get_parameter_vector(), method='L-BFGS-B', bounds=bounds)
        gp.set_parameter_vector(r_.x)
        out[m] = f[m] / (1.0 + gp.predict(y, t[m], return_cov=False))
    return out


def binned(t, f, s, width=30 / 1440.):
    T, F, S = [], [], []
    for S_ in np.unique(s):
        m_ = s == S_
        k = np.floor((t[m_] - t[m_][0]) / width).astype(np.int64)
        u, inv, c = np.unique(k, return_inverse=True, return_counts=True)
        T.append(np.bincount(inv, t[m_]) / c); F.append(np.bincount(inv, f[m_]) / c); S.append(np.full(len(u), S_))
    return np.concatenate(T), np.concatenate(F), np.concatenate(S)


if MODE == 'gp':
    fc = clean_gp(t, f, s, intr); ok = np.isfinite(fc)
    tb, fb, sb = binned(t[ok], fc[ok], s[ok]); src = 'GP-cleaned PDCSAP, all sectors, 30-min bins'
else:
    st = tdata.star(TIC, gaia=False)
    td, fd, sd_, info = periodic.prep(L, star=st, mask=(P0, T00, DUR0))
    sx = s[np.clip(np.searchsorted(t, td), 0, len(t) - 1)]
    tb, fb, sb = binned(td, fd, sx); src = 'DIPLO 0.5.0-cleaned (15-min bins) re-binned to 30 min, all sectors'
ph = (((tb - t0) / P + 0.5) % 1 - 0.5) * P
m = (np.abs(ph) < 3 * dur) & np.isfinite(fb)
oot = m & (np.abs(ph) > dur)
err = float(1.4826 * np.median(np.abs(fb[oot] - np.median(fb[oot]))))
by_sector = {int(x): int((m & (sb == x)).sum()) for x in np.unique(sb[m])}
secs = sectors[-3:]                      # apertures from the last three sectors, as in TTS-0164 / 27 Nov
inputs = dict(gaia_copies='tried in order: Heidelberg, ESA, MAST (see gaia_field_star_source in the output)', source=f'TTS-0164 {MODE} fit (depth=k^2); {src}', mode=MODE, t0=t0, exposure_seconds=1800,
              flux_err_source='scatter outside transit, 30-min bins, all sectors', points_near_transit=int(m.sum()),
              points_by_sector=by_sector, sectors_used=sectors, chunk=CHUNK)
tm = time.time()
c = vetters.triceratops(TIC, secs, ph[m], fb[m], err, P, depth, validate_below=0.015, nfpp_below=0.001,
                        n_runs=NR, parallel=True, exptime=1800 / 86400, inputs=inputs)
out = dict(what=f'TRICERATOPS on Ember, all sectors, {MODE}, chunk {CHUNK}', run_utc_end=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()),
           seconds=round(time.time() - tm), outcome=c.outcome, value=c.value, reason=c.reason,
           gaia_field_star_source=GAIA_SOURCE_USED, extra=json.loads(json.dumps(c.extra, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))))
json.dump(out, open(os.path.join(OUT, f'tri_all_{MODE}_chunk{CHUNK}.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('outcome', 'value', 'reason', 'seconds')}), inputs['points_near_transit'], err)

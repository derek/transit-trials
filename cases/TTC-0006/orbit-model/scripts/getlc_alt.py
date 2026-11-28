"""Stand-in for getlc.py while archive.stsci.edu is unreachable: same 2-minute SPOC files, fetched from MAST's
download API (which serves them from its public cloud copy). Same selection as lccache .good(): QUALITY == 0."""
import os, sys, numpy as np, requests
from astroquery.mast import Observations as O
from astropy.io import fits
W = os.environ.get('T3_WORK', 'work'); os.makedirs(os.path.join(W, 'fits'), exist_ok=True)
obs = O.query_criteria(target_name='300560295', obs_collection='TESS', dataproduct_type='timeseries', provenance_name='SPOC')
obs = obs[[e == 120 for e in obs['t_exptime']]]
T, Fl, E, S = [], [], [], []
for o in sorted(obs, key=lambda r: r['sequence_number']):
    uri = o['dataURL']
    if not str(uri).endswith('s_lc.fits'): continue
    fn = os.path.join(W, 'fits', os.path.basename(uri))
    if not os.path.exists(fn):
        for k in range(4):
            try:
                r = requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params={'uri': uri}, timeout=300); r.raise_for_status()
                open(fn, 'wb').write(r.content); break
            except Exception as ex: print('retry', uri, repr(ex)[:80], flush=True)
    d = fits.getdata(fn, 1); g = d['QUALITY'] == 0
    T.append(d['TIME'][g]); Fl.append(d['PDCSAP_FLUX'][g]); E.append(d['PDCSAP_FLUX_ERR'][g]); S.append(np.full(g.sum(), int(o['sequence_number'])))
    print(o['sequence_number'], g.sum(), flush=True)
t, f, e, s = map(np.concatenate, (T, Fl, E, S)); m = np.isfinite(t) & np.isfinite(f); t, f, e, s = t[m], f[m], e[m], s[m]
for sec in np.unique(s):
    w = s == sec; md = np.median(f[w]); f[w] /= md; e[w] /= md
np.savez(os.path.join(W, 'lc2min.npz'), t=t, f=f, e=e, s=s)
print(len(t), 'cadences in', len(np.unique(s)), 'sectors:', sorted(set(int(x) for x in s)))

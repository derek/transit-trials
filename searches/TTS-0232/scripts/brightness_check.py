"""H-184001: does the 2.24" neighbour's Gaia G-band flux vary on the wobble period (2001.3 d)?
Input: DR4 epoch photometry for each source (searches/TTS-0224/scripts/s01_gaia_epochs.py SOURCE_ID SIZES_TXT OUT.parquet).
Usage: python3 brightness_check.py A.parquet B.parquet   (needs pyarrow, numpy)
Fit: flux/median - 1 = c + slope*t + a*sin(2 pi t/P) + b*cos(2 pi t/P), weights 1/error^2, 5-sigma clip about the median."""
import sys, numpy as np, pyarrow.parquet as pq
P = 2001.33
def tm(x):
    if x is None: return np.nan
    if np.isscalar(x): return x
    v = [a for a in x if a is not None]; return np.mean(v) if v else np.nan
for path in sys.argv[1:]:
    t = pq.read_table(path).to_pydict()
    tt = np.array([tm(x) for x in t['g_obs_time']], float)
    f = np.array([np.nan if x is None else x for x in t['g_flux']], float)
    e = np.array([np.nan if x is None else x for x in t['g_flux_error']], float)
    ok = np.isfinite(tt) & np.isfinite(f) & (e > 0); tt, f, e = tt[ok], f[ok], e[ok]
    med = np.median(f); mad = 1.4826*np.median(abs(f-med)); k = abs(f-med) < 5*mad
    tt, f, e = tt[k], f[k], e[k]; y = f/np.median(f)-1; w = 1/(e/np.median(f))**2
    X = np.c_[np.ones_like(tt), tt-tt.mean(), np.sin(2*np.pi*tt/P), np.cos(2*np.pi*tt/P)]
    W = np.sqrt(w)[:, None]; b = np.linalg.lstsq(X*W, y*np.sqrt(w), rcond=None)[0]
    cov = np.linalg.inv((X*W).T @ (X*W)); chi = np.sum(((y-X@b)**2)*w)
    print(path, 'n', len(y), 'span d %.0f' % np.ptp(tt), 'scatter %% %.2f' % (100*mad/med),
          'median err %% %.2f' % (100*np.median(e/f)), 'amp@P %% %.2f +- %.2f' % (100*np.hypot(b[2], b[3]), 100*np.sqrt(cov[2, 2])),
          'chi2/dof %.0f/%d' % (chi, len(y)-4))

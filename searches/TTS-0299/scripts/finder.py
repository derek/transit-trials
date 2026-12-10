"""TTS-0299 pair finder: TTS-0286's finder with the star cut turned round (nearer than 200 pc, v_tan <= 85 km/s). Pair cuts unchanged."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

K = 4.74047
BINS = [1e3, 3e3, 1e4, 3e4, 1e5, 2.06265e5]
COLS = ['source_id', 'ra', 'dec', 'parallax', 'parallax_error', 'pmra', 'pmdec',
        'pmra_error', 'pmdec_error', 'phot_g_mean_mag', 'bp_rp']


def prep(df):
    """Star list cuts of PLAN.md: d<200 pc, plx/err>5, v_tan<=85 km/s, main sequence line (same line as TTS-0286)."""
    d = df.dropna(subset=['parallax', 'parallax_error', 'pmra', 'pmdec', 'pmra_error', 'pmdec_error',
                          'phot_g_mean_mag', 'bp_rp']).copy()
    d['v'] = K * np.hypot(d.pmra, d.pmdec) / d.parallax
    mg = d.phot_g_mean_mag + 5 * np.log10(d.parallax / 100.0)
    ok = (d.parallax > 5.0) & (d.parallax / d.parallax_error > 5) & (d.v <= 85) & (mg <= 4.0 * d.bp_rp + 3.0)
    return d[ok].reset_index(drop=True)


def _unit(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]


def shift_sky(d, dra, ddec):
    """Move a copy of the star list on the sky by (dra, ddec) degrees (RA offset on the sky, not in RA)."""
    e = d.copy()
    e['dec'] = np.clip(e.dec + ddec, -89.9, 89.9)
    e['ra'] = (e.ra + dra / np.cos(np.radians(e.dec))) % 360
    return e


def _chunk_pairs(A, B, uA, uB, tree, lo, hi, same, cols):
    """One chunk of A against all of B. Works on plain arrays (dense sky areas give tens of millions of candidate pairs)."""
    (sidA, pxA, epA, mraA, mdeA, emraA, emdeA), (sidB, pxB, epB, mraB, mdeB, emraB, emdeB) = cols
    rad = 1.15 * pxA[lo:hi] / 1000.0                       # 1 pc at the star's distance, in radians (slack 15%)
    nb = tree.query_ball_point(uA[lo:hi], 2 * np.sin(rad / 2))
    ii = np.repeat(np.arange(lo, hi), [len(x) for x in nb])
    jj = np.concatenate([np.asarray(x, dtype=np.int64) for x in nb]) if len(ii) else np.array([], dtype=np.int64)
    m = (ii < jj) if same else (sidA[ii] != sidB[jj])
    ii, jj = ii[m], jj[m]
    cosang = np.clip((uA[ii] * uB[jj]).sum(1), -1, 1)
    theta = np.degrees(np.arccos(cosang)) * 3600.0
    dplx = np.abs(pxA[ii] - pxB[jj]) / np.hypot(epA[ii], epB[jj])
    m = (theta >= 3) & (dplx < 3)
    ii, jj, theta = ii[m], jj[m], theta[m]
    w1, w2 = 1 / epA[ii] ** 2, 1 / epB[jj] ** 2
    plx = (pxA[ii] * w1 + pxB[jj] * w2) / (w1 + w2)
    sep = theta * 1000.0 / plx
    da, dd = mraA[ii] - mraB[jj], mdeA[ii] - mdeB[jj]
    dmu = np.hypot(da, dd)
    va, vd = emraA[ii] ** 2 + emraB[jj] ** 2, emdeA[ii] ** 2 + emdeB[jj] ** 2
    sig = np.sqrt(da ** 2 * va + dd ** 2 * vd) / np.maximum(dmu, 1e-9)
    orb = 29.8 * np.sqrt(5.0 / sep) * plx / K
    keep = (sep >= BINS[0]) & (sep <= BINS[-1]) & (sig <= 0.12) & (dmu <= orb + sig)
    return pd.DataFrame({'id1': sidA[ii][keep], 'id2': sidB[jj][keep], 'sep_au': sep[keep], 'theta': theta[keep], 'plx': plx[keep]})


def find_pairs(A, B=None, chunk=4000):
    """Pairs between stars of A and stars of B (B=None: A with itself, unordered), in chunks of A to bound memory."""
    same = B is None
    if same:
        B = A
    uA, uB = _unit(A.ra.values, A.dec.values), _unit(B.ra.values, B.dec.values)
    tree = cKDTree(uB)
    colsof = lambda X: tuple(X[c].values for c in ('source_id', 'parallax', 'parallax_error', 'pmra', 'pmdec', 'pmra_error', 'pmdec_error'))
    cols = (colsof(A), colsof(B))
    parts = [_chunk_pairs(A, B, uA, uB, tree, lo, min(lo + chunk, len(A)), same, cols) for lo in range(0, len(A), chunk)]
    out = pd.concat(parts, ignore_index=True)
    # triples: any star in more than one pair, both pairs dropped
    cnt = pd.concat([out.id1, out.id2]).value_counts()
    bad = set(cnt[cnt > 1].index)
    out = out[~(out.id1.isin(bad) | out.id2.isin(bad))].reset_index(drop=True)
    out['bin'] = np.digitize(out.sep_au, BINS[1:-1])
    return out


def control(d, offsets=((1, 0), (-1, 0), (0, 1), (0, -1))):
    """False pairs per offset. Ordered pairs (original, moved copy) count each chance pair twice, so /2 later."""
    res = []
    for dra, dd in offsets:
        res.append(find_pairs(d, shift_sky(d, dra, dd)))
    return res

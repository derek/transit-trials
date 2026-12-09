"""TTS-0286 pair finder (frozen cuts in ../PLAN.md). Same code for DR3, DR4, control and fakes."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

K = 4.74047
BINS = [1e3, 3e3, 1e4, 3e4, 1e5, 2.06265e5]
COLS = ['source_id', 'ra', 'dec', 'parallax', 'parallax_error', 'pmra', 'pmdec',
        'pmra_error', 'pmdec_error', 'phot_g_mean_mag', 'bp_rp']


def prep(df):
    """Star list cuts of the plan: d<700 pc, plx/err>5, v_tan>85 km/s, main sequence line."""
    d = df.dropna(subset=['parallax', 'parallax_error', 'pmra', 'pmdec', 'pmra_error', 'pmdec_error',
                          'phot_g_mean_mag', 'bp_rp']).copy()
    d['v'] = K * np.hypot(d.pmra, d.pmdec) / d.parallax
    mg = d.phot_g_mean_mag + 5 * np.log10(d.parallax / 100.0)
    ok = (d.parallax > 1000 / 700) & (d.parallax / d.parallax_error > 5) & (d.v > 85) & (mg <= 4.0 * d.bp_rp + 3.0)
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


def find_pairs(A, B=None):
    """Pairs between stars of A and stars of B (B=None: A with itself, unordered). Returns DataFrame."""
    same = B is None
    if same:
        B = A
    uA, uB = _unit(A.ra.values, A.dec.values), _unit(B.ra.values, B.dec.values)
    tree = cKDTree(uB)
    rad = 1.15 * A.parallax.values / 1000.0          # 1 pc at the star's distance, in radians (slack 15%)
    nb = tree.query_ball_point(uA, 2 * np.sin(rad / 2))
    ii = np.repeat(np.arange(len(A)), [len(x) for x in nb])
    jj = np.concatenate([np.asarray(x, dtype=np.int64) for x in nb]) if len(ii) else np.array([], dtype=np.int64)
    if same:
        m = ii < jj
        ii, jj = ii[m], jj[m]
    else:
        m = A.source_id.values[ii] != B.source_id.values[jj]
        ii, jj = ii[m], jj[m]
    a, b = A.iloc[ii].reset_index(drop=True), B.iloc[jj].reset_index(drop=True)
    cosang = np.clip((uA[ii] * uB[jj]).sum(1), -1, 1)
    theta = np.degrees(np.arccos(cosang)) * 3600.0
    w1, w2 = 1 / a.parallax_error ** 2, 1 / b.parallax_error ** 2
    plx = (a.parallax * w1 + b.parallax * w2) / (w1 + w2)
    sep = theta * 1000.0 / plx
    dplx = (a.parallax - b.parallax).abs() / np.hypot(a.parallax_error, b.parallax_error)
    dmu = np.hypot(a.pmra - b.pmra, a.pmdec - b.pmdec)
    # error propagation of |Delta mu| from the two component errors (not a free choice: the standard formula)
    da, dd = (a.pmra - b.pmra).values, (a.pmdec - b.pmdec).values
    va, vd = (a.pmra_error ** 2 + b.pmra_error ** 2).values, (a.pmdec_error ** 2 + b.pmdec_error ** 2).values
    sig = pd.Series(np.sqrt(da ** 2 * va + dd ** 2 * vd) / np.maximum(dmu.values, 1e-9), index=dmu.index)
    orb = 29.8 * np.sqrt(5.0 / sep) * plx / K
    keep = (theta >= 3) & (sep >= BINS[0]) & (sep <= BINS[-1]) & (dplx < 3) & (sig <= 0.12) & (dmu <= orb + sig)
    out = pd.DataFrame({'id1': a.source_id, 'id2': b.source_id, 'sep_au': sep, 'theta': theta, 'plx': plx})[keep.values]
    out = out.reset_index(drop=True)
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

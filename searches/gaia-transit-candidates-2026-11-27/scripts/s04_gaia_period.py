"""Direct check at Gaia's own period: does TESS see a dip of the depth Gaia reports?
For each unlisted star: toolkit-prepped light curve (TESS-SPOC, else QLP), box search only within
+-0.5% of the Gaia period (covers Gaia's period uncertainty over the 2014-2017 baseline), durations
0.5-2x Gaia's. Reports best depth and S/N there, and the 3-sigma depth limit. Same on the upside-down
light curve (null). Gaia depth (mmag) -> fraction: 1 - 10**(-0.4*mmag/1000).
   python3 scripts/s04_gaia_period.py  -> data/gaia_period_check.csv"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from astropy.timeseries import BoxLeastSquares
from transit import data, periodic
from multiprocessing import Pool
import qlp

S = pd.read_csv('data/unlisted.csv')
spoc_load = data.load

def load(tic):
    try:
        return spoc_load(tic), 'tess-spoc'
    except data.Unavailable:
        pass
    try:
        return qlp.load_qlp(tic), 'qlp'
    except KeyError:                       # newer QLP files (sector 91+) carry DET_FLUX, not KSPSAP_FLUX
        qlp.FLUX = 'det_flux'
        try:
            return qlp.load_qlp(tic), 'qlp_det_flux'
        finally:
            qlp.FLUX = 'kspsap_flux'

def bls_near(t, f, sd, P, dur):
    B = t.max() - t.min()
    step = 0.1 * dur * P / B
    Ps = np.arange(P * 0.995, P * 1.005, step)
    durs = np.clip(np.array([0.5, 0.7, 1.0, 1.4, 2.0]) * dur, 0.01, 0.9 * P / 4)
    r = BoxLeastSquares(t, f, dy=np.full(len(t), sd)).power(Ps, durs, objective='snr', oversample=20)
    j = int(np.argmax(r.depth_snr))
    d, e = float(r.depth[j]), float(r.depth_err[j])
    return dict(P=float(r.period[j]), t0=float(r.transit_time[j]), dur_h=float(r.duration[j]) * 24,
                depth_ppm=d * 1e6, depth_err_ppm=e * 1e6, snr=float(r.depth_snr[j]), n_trials=len(Ps) * len(durs))

def one(row):
    tic = int(row['ID']); out = dict(tic=tic, source_id=row['source_id'], P_gaia=row['transit_period'])
    gd = 1 - 10 ** (-0.4 * row['transit_depth'] / 1000)
    out['gaia_depth_ppm'] = gd * 1e6
    # Gaia transit_duration is unreliable for some rows (0.0004 d); floor at 1 h, cap at 0.15 P
    dur = float(np.clip(row['transit_duration'], 1 / 24, 0.15 * row['transit_period']))
    out['dur_used_h'] = dur * 24
    try:
        L, src = load(tic); st = data.star(tic, gaia=False)
    except data.Unavailable as e:
        out.update(source=None, error=str(e)); return out
    out['source'] = src
    out['contratio'] = st.get('contratio') if isinstance(st, dict) else None
    for inv in (False, True):
        try:
            t, f, sd, meta = periodic.prep(L, invert=inv, star=st)
        except data.Unavailable as e:
            out['error'] = str(e); return out
        r = bls_near(t, f, sd, row['transit_period'], dur)
        pre = 'null_' if inv else ''
        for k, v in r.items():
            out[pre + k] = v
        if not inv:
            out['sd_ppm'] = sd * 1e6; out['baseline_d'] = float(t.max() - t.min()); out['n_pts'] = len(t)
            out['sectors'] = len(set(np.asarray(L['sector']).tolist())) if 'sector' in L else None
    out['limit3_ppm'] = out['depth_ppm'] + 3 * out['depth_err_ppm'] if out['depth_ppm'] > 0 else 3 * out['depth_err_ppm']
    return out

if __name__ == '__main__':
    with Pool(2) as p:
        res = p.map(one, S.to_dict('records'))
    df = pd.DataFrame(res)
    df.to_csv('data/gaia_period_check.csv', index=False)
    pd.set_option('display.width', 250)
    print(df[['tic', 'source', 'P_gaia', 'gaia_depth_ppm', 'depth_ppm', 'depth_err_ppm', 'snr', 'null_snr', 'limit3_ppm', 'sd_ppm', 'baseline_d']].round(1).to_string())

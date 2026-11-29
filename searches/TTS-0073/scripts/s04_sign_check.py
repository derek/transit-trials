"""Sign check of the Gaia timing test on known triples (calibration, run before reading any lead's sign).

The Gaia test's sign (is the eclipsing pair the star Gaia sees wobbling, or its companion?) rests on how Gaia
DR3 defines w and the Thiele-Innes C, H (scripts/orbit.py). We check it on published triple candidates with an
inner eclipsing pair and a spectroscopic Gaia orbit (Czavalinga et al. 2023, J/A+A/670/A75, table1, NSSmodel
SB1 or AstroSpectroSB1, TIC-named rows with the largest expected timing swing). In these systems the eclipsing
pair is the bright star Gaia measures, so a correct code gives c near +1; c near -1 on all of them would mean
our sign is flipped. Same timing code as the leads (s02_timing.main).

    python3 s04_sign_check.py     -> data/sign_check/summary.json
"""
import os, sys, json, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import lccache as lc
from transit import data
import s02_timing as T
import etv2

D = os.path.join(HERE, '..', 'data')
# TIC-named SB1 / AstroSpectroSB1 rows of Czavalinga+2023 table1 with the largest expected swing (smasini)
CAL = [270507305, 324354226, 197760286, 140212820]


def ephemeris(t, f, P):
    """epoch and duration of the deepest dip at the published inner period (box scan; info for the timing)."""
    best = None
    for dur_h in (1.5, 2.5, 3.5, 5.0):
        half = dur_h / 48
        for t0 in t.min() + np.linspace(0, P, 400, endpoint=False):
            d = etv2.box_depth(t, f, P, t0, half)[0]
            if best is None or d > best[0]: best = (d, t0, dur_h)
    return best


if __name__ == '__main__':
    cz = pd.read_csv(os.path.join(D, 'czavalinga_sb_rows.csv'), dtype={'GaiaDR3': str})
    ids = []
    out = {}
    for tic in CAL:
        g = lc.gaia_for_tic(tic); sid = int(g['source_id']); ids.append(sid)
    cols = open(os.path.join(HERE, 's01_gaia.py')).read().split("cols = (")[1].split(")\n")[0]
    cols = eval('(' + cols + ')')
    def make():
        return lc._tap_csv(lc.GAIA_TAP, f"SELECT {cols} FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({','.join(map(str, ids))})").to_csv(index=False).encode()
    O = pd.read_csv(lc.cached_file('tts0072/nss_two_body_orbit_signcheck.csv', make))
    gs = lc.gaia_dr3([str(s) for s in ids])
    gdf = pd.DataFrame(gs) if not isinstance(gs, dict) else pd.DataFrame(list(gs.values()))
    gdf['source_id'] = gdf['source_id'].astype('int64')
    O['parallax'] = [float(gdf.loc[gdf.source_id == s, 'parallax'].iloc[0]) for s in O.source_id]
    O.to_csv(os.path.join(D, 'gaia_orbits_signcheck.csv'), index=False)
    for tic, sid in zip(CAL, ids):
        row = cz[cz.GaiaDR3 == str(sid)]
        if not len(row):
            out[tic] = dict(unmeasured='not in Czavalinga table1 by Gaia DR3 id'); continue
        P = float(row.binPer.iloc[0])
        lcv = T.lightcurve(tic)
        if lcv is None:
            out[tic] = dict(unmeasured='no light curve'); continue
        t, f = lcv[0], lcv[1]
        dep, t0, dur_h = ephemeris(t, f, P)
        r = T.main(tic, given=dict(P=P, t0=float(t0), dur_h=float(dur_h), depth=float(dep), source_id=sid),
                   orbits='gaia_orbits_signcheck.csv')
        json.dump(r, open(os.path.join(D, 'sign_check', f'{tic}.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
        g0 = (r.get('gaia') or [{}])[0]
        out[tic] = dict(name=row.Name.iloc[0], gaia_type=g0.get('type'), P_inner=r.get('P_true'), c=g0.get('c'), c_err=g0.get('c_err'),
                        n_sectors=r.get('n_sectors_timed'), fake_c_max=r.get('fake_c_max'), injected=r.get('injected_c1_recovered_median'),
                        verdict=r.get('gaia_timing'), unmeasured=r.get('unmeasured'))
        print(tic, out[tic], flush=True)
    json.dump(out, open(os.path.join(D, 'sign_check', 'summary.json'), 'w'), indent=1, default=str)

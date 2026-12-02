"""TIC 271924412: odd/even, eclipse timing and the TTS-0073 Gaia timing test, with Gaia DR4's orbit.

Runs searches/TTS-0073/scripts/s02_timing.py main() unchanged (light curves, period check, timing, noise ceiling,
injection, verdict rule), except that the orbit prediction comes from the Gaia DR4 nss_two_body_orbit row
(gaia_dr4/nss_two_body_orbit.csv) instead of DR3 (the star has no DR3 orbit). DR4 gives Campbell elements:
a1 sin i from K1 (AstroSpectroSB1), w = arg_periastron, t_periastron relative to J2017.5 = BTJD 936.875
(same conversion as the wave-2 DR4 refits of Tandem, Pendulum and Cinder).
Starting ephemeris: Prsa et al. 2022 TESS EB catalogue (searches/TTS-0090/data/targets.csv).

    python3 scripts/s1_timing.py   -> data/timing.json, data/timing.npz
"""
import os, sys, json, shutil, importlib.util
import numpy as np, pandas as pd
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ROOT = os.path.abspath(os.path.join(C, '..', '..'))
S = os.path.join(ROOT, 'searches/TTS-0073')
sys.path.insert(0, S + '/scripts')
spec = importlib.util.spec_from_file_location('s02', S + '/scripts/s02_timing.py')
s02 = importlib.util.module_from_spec(spec); sys.argv = ['x', '0']; spec.loader.exec_module(s02)
import orbit

SID, TIC = 5645198846577841792, 271924412


def dr4_prediction():
    r = pd.read_csv(os.path.join(C, 'gaia_dr4/nss_two_body_orbit.csv')).iloc[0]
    P, e = float(r.period), float(r.eccentricity)
    a1 = r.semi_amplitude_primary * P * 86400 * np.sqrt(1 - e * e) / (2 * np.pi) / 1.495978707e8
    return dict(P=P, tp=936.875 + float(r.t_periastron), e=e, w=float(r.arg_periastron), a1sini_AU=a1,
                A_s=a1 * orbit.AU_LIGHT_S, sign_known=True, type=r.solution_type, what='DR4 ' + r.solution_type)


def gaia_position(tic):
    """lc.gaia_for_tic needs Heidelberg's dr2_neighbourhood table, which was refusing queries on DR4 release week;
    the TESScut photometry only needs the star's position, so take it from the DR4 row (J2017.5 moved back to
    J2016.0, about 6 mas)."""
    g = pd.read_csv(os.path.join(C, 'gaia_dr4/gaia_source.csv')).iloc[0]
    return dict(ra=g.ra - g.pmra * 1.5 / 3.6e6 / np.cos(np.radians(g.dec)), dec=g.dec - g.pmdec * 1.5 / 3.6e6, pmra=g.pmra, pmdec=g.pmdec)


if __name__ == '__main__':
    import lccache as lc
    lc.gaia_for_tic = gaia_position
    pr = dr4_prediction()
    s02.gaia_pred = lambda sid, orbits=None: [pr]
    s02.D = os.path.join(C, 'data')
    T = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0090/data/targets.csv'))
    row = T[T.TIC == TIC].iloc[0]
    given = dict(P=float(row.Per), t0=float(row.BJD0), dur_h=float(row['Wp-pf']) * float(row.Per) * 24, depth=float(row['Dp-pf']), source_id=SID)
    r = s02.main(TIC, given=given)
    r['dr4_prediction'] = pr; r['given'] = given
    os.makedirs(s02.D + '/sign_check', exist_ok=True)
    json.dump(r, open(os.path.join(C, 'data/timing.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print(json.dumps({k: v for k, v in r.items() if k not in ('fakes', 'injected_c1')}, indent=1, default=str)[:5000])

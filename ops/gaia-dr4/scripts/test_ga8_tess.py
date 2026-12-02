"""Self-test for GA8 (scripts/ga8_tess.py): every outcome is made to happen on purpose, on fake TESS light curves.
No network. Run with the DIPLO environment:  python3 -I scripts/test_ga8_tess.py  (or pytest)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ga8_tess as g8

STAR = dict(rad=1.0, mass=1.0, Teff=5700)


def fake_lc(P=None, depth=0.01, dur=0.12, noise=0.003, seed=1, bump=False, n_sec=3):
    rng = np.random.default_rng(seed)
    T, S = [], []
    for k in range(n_sec):
        t = 1500 + k * 27.4 + np.arange(0, 26.0, 10 / 1440)
        T.append(t); S.append(np.full(len(t), 30 + k))
    t = np.concatenate(T); s = np.concatenate(S)
    f = 1 + rng.normal(0, noise, len(t))
    if P:
        ph = ((t - 1501.3) / P + 0.5) % 1 - 0.5
        f[np.abs(ph * P) < dur / 2] += depth if bump else -depth
    n = len(t)
    return dict(t=t, f=f, e=np.full(n, noise), q=np.zeros(n, np.int64), b=np.ones(n), c1=np.zeros(n),
                c2=np.zeros(n), s=s.astype(np.int16), cam=np.zeros(n, np.int16), ccd=np.zeros(n, np.int16))


def run(L, peaks, gd=0.01, dur=0.12, cr=0.1):
    return g8.measure_lc(L, STAR, peaks, gd, dur, cr)


def test_rule_file_is_frozen_one():
    g8.check_rule_file()


def test_allowed_periods_harmonics_and_limit():
    Ps = g8.allowed_periods([2.0] + [3 + k for k in range(15)])
    assert any(abs(p - 4.0) < 1e-9 for p in Ps) and any(abs(p - 1.0) < 1e-9 for p in Ps)
    assert max(Ps) < 3 * 13                     # only the first 10 peaks are used
    assert g8.allowed_periods([np.nan, None, -1]) == []


def test_pass_real_dip_at_gaia_period():
    r = run(fake_lc(P=2.345), [2.345])
    v, why = g8.decide(r, g8.run_cutoff([r]))
    assert v == 'pass', (v, why, r.get('snr'), r.get('null_snr'))


def test_pass_when_gaia_gave_half_the_period():
    r = run(fake_lc(P=2.345), [1.1725])
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'pass'


def test_fail_flat_star_deep_gaia_dip():
    r = run(fake_lc(P=None), [2.345], gd=0.02)
    v, why = g8.decide(r, g8.run_cutoff([r]))
    assert v == 'fail', (v, why)


def test_dilution_turns_fail_into_unmeasured():
    # same flat star; the neighbours' light would dilute a 2% dip 20 times, below what TESS can rule out
    r = run(fake_lc(P=None), [2.345], gd=0.02, cr=19)
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'unmeasured'


def test_missing_contratio_never_fails():
    r = run(fake_lc(P=None), [2.345], gd=0.02, cr=np.nan)
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'unmeasured'


def test_shallow_gaia_dip_noisy_tess_is_unmeasured():
    r = run(fake_lc(P=None, noise=0.02), [2.345], gd=0.002)
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'unmeasured'


def test_dip_at_other_period_does_not_pass():
    r = run(fake_lc(P=3.1), [2.345])
    assert g8.decide(r, g8.run_cutoff([r]))[0] != 'pass'


def test_bump_is_not_a_dip_but_shows_in_null():
    r = run(fake_lc(P=2.345, bump=True), [2.345])
    assert g8.decide(r, g8.run_cutoff([r]))[0] != 'pass'
    assert r['null_snr'] > 7.1


def test_run_cutoff_from_other_stars_null_blocks_pass():
    r = run(fake_lc(P=2.345, depth=0.0025), [2.345])
    other = dict(null_snr=r['snr'] + 1, snr=r['snr'] + 5, null_events_ok=True)        # an upside-down signal elsewhere in the run is stronger
    assert g8.decide(r, g8.run_cutoff([r, other]))[0] != 'pass'


def test_empty_nan_and_missing_inputs_are_unmeasured():
    L = fake_lc(P=2.345)
    for k in ('f',):
        Ln = dict(L); Ln[k] = np.full(len(L['t']), np.nan)
        assert g8.decide(run(Ln, [2.345]), 20)[0] == 'unmeasured'
    short = {k: (v[:50] if isinstance(v, np.ndarray) else v) for k, v in L.items()}
    assert g8.decide(run(short, [2.345]), 20)[0] == 'unmeasured'
    assert g8.decide(run(L, []), 20)[0] == 'unmeasured'
    assert g8.decide(run(L, [2.345], dur=np.nan), 20)[0] == 'unmeasured'
    assert g8.decide({}, 20)[0] == 'unmeasured'
    assert g8.decide(run(L, [2.345]), np.nan)[0] == 'unmeasured'
    assert g8.decide(run(L, [2.345], gd=np.nan), 1e9)[0] == 'unmeasured'


def test_measure_never_raises_on_bad_star():
    r = g8.measure(1, [2.0], 0.01, 0.1, 0.1, star={}, L={'t': np.array([])}, source='x')
    assert g8.decide(r, 20)[0] == 'unmeasured' and r.get('why')


def test_tesscut_recipe_on_fake_cutouts(tmp_path=None):
    """Fake 15x15 cutout FITS: a star in the centre with a 3% dip; one blank sector and one broken file are skipped."""
    import tempfile
    from astropy.io import fits
    d = tmp_path or tempfile.mkdtemp()
    rng = np.random.default_rng(3)
    cuts = {}
    for s in (40, 41, 42):
        t = 2000 + (s - 40) * 27.4 + np.arange(0, 26, 200 / 86400)
        n = len(t); img = rng.normal(100, 3, (n, 15, 15))
        ph = (((t - 2000.5) / 2.0 + 0.5) % 1 - 0.5) * 2.0
        star = 5000 * (1 - 0.03 * (np.abs(ph) < 0.06))
        img[:, 6:9, 6:9] += star[:, None, None] / 9
        if s == 41:
            img[:] = np.nan
        cols = fits.ColDefs([fits.Column('TIME', 'D', array=t), fits.Column('FLUX', '225E', dim='(15,15)', array=img.astype('f4')),
                             fits.Column('QUALITY', 'J', array=np.zeros(n, 'i4'))])
        p = os.path.join(d, 's%d.fits' % s)
        fits.HDUList([fits.PrimaryHDU(), fits.BinTableHDU.from_columns(cols)]).writeto(p, overwrite=True)
        cuts[s] = p
    bad = os.path.join(d, 'bad.fits'); open(bad, 'w').write('not a fits file'); cuts[43] = bad
    L = g8.tesscut_lightcurve(1, cuts=cuts)
    assert set(np.unique(L['s'])) == {40, 42}
    r = g8.measure_lc(L, STAR, [2.0], 0.03, 0.12, 0.0)
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'pass', r



def test_each_pass_condition_goes_red_alone():
    ok = dict(snr=20.0, null_snr=5.0, depth=0.01, P=2.0, events_ok=True, gaia_depth=0.01, contratio=0.0,
              limits=[0.011])
    assert g8.decide(ok, 7.1)[0] == 'pass'
    assert g8.decide(dict(ok, snr=7.0), 7.1)[0] != 'pass'               # below the SNR floor
    assert g8.decide(ok, 25.0)[0] != 'pass'                             # below the run's upside-down cutoff
    assert g8.decide(dict(ok, null_snr=18.0), 7.1)[0] != 'pass'         # within 3 of its own upside-down SNR
    assert g8.decide(dict(ok, events_ok=False), 7.1)[0] != 'pass'       # dip only in a few crossings
    assert g8.decide(dict(ok, events_ok=None), 7.1)[0] != 'pass'        # event check missing
    assert g8.decide(dict(ok, depth=0.002), 7.1)[0] != 'pass'           # far shallower than Gaia's dip
    assert g8.decide(dict(ok, depth=0.002, contratio=np.nan), 7.1)[0] == 'pass'   # 4x dilution allowed if unknown
    assert g8.decide(dict(ok, depth=0.001, contratio=np.nan, gaia_depth=0.02), 7.1)[0] != 'pass'
    assert g8.decide(dict(ok, gaia_depth=np.nan), 7.1)[0] != 'pass'


def test_run_cutoff_ignores_nulls_failing_event_check():
    assert g8.run_cutoff([dict(null_snr=50.0, snr=60.0, null_events_ok=False),
                          dict(null_snr=9.0, snr=20.0, null_events_ok=True)]) == 9.0
    # a star worse upside down than right-way-up sets no bar; one that is not does
    assert g8.run_cutoff([dict(null_snr=338.0, snr=204.0, null_events_ok=True), dict(null_snr=9.0, snr=20.0, null_events_ok=True)]) == 9.0
    assert g8.run_cutoff([dict(null_snr=30.0, snr=31.0, null_events_ok=True), dict(null_snr=9.0, snr=20.0, null_events_ok=True)]) == 30.0
    assert g8.run_cutoff([dict(null_snr=30.0, null_events_ok=True)]) == 7.1     # real SNR missing: not counted
    assert g8.run_cutoff([]) == 7.1



def test_clean_equals_diplo_prep_except_deep_dips():
    from transit import periodic
    L = fake_lc(P=None)
    a = periodic.prep(L, star=STAR); b = g8.clean(L, star=STAR)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and a[2] == b[2]
    L = fake_lc(P=2.345, depth=0.2, noise=0.001)                 # 200-sigma dips: prep drops them, clean keeps them
    a = periodic.prep(L, star=STAR); b = g8.clean(L, star=STAR)
    assert b[1].min() < 0.9 and a[1].min() > 0.9


def test_deep_dip_on_quiet_star_passes():
    r = run(fake_lc(P=2.345, depth=0.02, noise=0.0004), [2.345], gd=0.02)
    assert g8.decide(r, g8.run_cutoff([r]))[0] == 'pass', r


if __name__ == '__main__':
    import inspect
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith('test_') and inspect.isfunction(fn):
            fn(); n += 1; print('ok', name)
    print('%d GA8 self-tests passed' % n)

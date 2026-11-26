"""Go-red, go-green and fail-closed checks for the two companion gates added in the TOI-7871.01
(TIC 279475441) re-vet: the ellipsoidal-variation gate and the Gaia RV-scatter gate."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                'cases', 'TIC279475441', 'scripts'))
import companion_gates as cg

AR, MS, P = 3.86, 1.45, 2.6812207710   # a/R* from the density-prior fit (fit_qlp_rhoprior.json)


def test_ellipsoidal_goes_red_on_injected_wiggle():
    # the real injection: 200 ppm added to the TESS-SPOC light curve came back as 203.9 +- 7.4 ppm
    assert cg.ellipsoidal_gate(203.9, 7.4, AR, MS)['outcome'] == 'fail'


def test_ellipsoidal_goes_red_on_star_mass_companion():
    per_mjup = 1.21 * (cg.MJUP_MSUN / MS) * AR ** -3 * 1e6
    A = 80 * per_mjup                                   # an 80 Jupiter-mass (0.08 Msun) star
    assert cg.ellipsoidal_gate(A, 7.4, AR, MS)['outcome'] == 'fail'


def test_ellipsoidal_goes_green_on_real_measurement():
    r = cg.ellipsoidal_gate(3.9, 7.4, AR, MS)
    assert r['outcome'] == 'pass' and r['mass_upper_mjup'] < 13


def test_ellipsoidal_insensitive_data_is_not_a_pass():
    assert cg.ellipsoidal_gate(0.0, 500.0, AR, MS)['outcome'] == 'unmeasured'


def test_ellipsoidal_fail_closed():
    for bad in [(float('nan'), 7.4, AR, MS), (None, 7.4, AR, MS), (3.9, 0.0, AR, MS), (3.9, 7.4, None, MS), (3.9, 7.4, AR, float('nan'))]:
        assert cg.ellipsoidal_gate(*bad)['outcome'] == 'unmeasured'


def test_rv_gate_excludes_stars_on_target():
    r = cg.rv_gate(2.01983, 15, MS, P)
    assert r['outcome'] == 'pass' and r['value'] < 0.11 / cg.MJUP_MSUN + 5   # about 0.11 Msun


def test_rv_gate_goes_red_when_scatter_is_large():
    # a star with 20 km/s epoch scatter cannot exclude stellar companions -> not a pass
    big_err = 20 * math.sqrt(math.pi / 30)
    assert cg.rv_gate(big_err, 15, MS, P)['outcome'] == 'unmeasured'


def test_rv_gate_fail_closed():
    for bad in [(None, 15, MS, P), (float('nan'), 15, MS, P), (2.0, 1, MS, P), (2.0, 15, None, P)]:
        assert cg.rv_gate(*bad)['outcome'] == 'unmeasured'

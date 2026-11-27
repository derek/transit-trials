"""Circumbinary search (tools/transit/circumbinary.py) on synthetic eclipsing binaries.

- the 2026-11-26 miss: a planet around both stars, whose dips come up to a day early or late, must be
  found on the corrected clock, and must NOT be found by the same search on the ordinary clock (if this
  second half ever fails, the test light curve has stopped testing the fix);
- the fake planet is drawn by `inject` from two Kepler orbits, not by the search's own clock shortcut;
- the binary's eclipses are cut out, also when the catalogue period is slightly wrong;
- leftovers of the binary's own eclipses (dips at a fixed binary phase) are stopped by C_phase;
- every gate goes red on a peak broken in exactly its way; missing numbers never pass; switching any
  gate off lets its broken case through (canaries);
- the upside-down null of the same light curve finds nothing; too little data is Unavailable.
"""
import copy, math
import numpy as np
import pytest
from transit import circumbinary as cb, data
from transit.outcome import first_failure, all_pass

CAL = cb.load_gates(1)
PB, T0B = 10.3, 1502.0
PP, Q = 57.3, 0.5          # 5.56 binary periods (not a whole multiple: those hide the swing)
A_TRUE = Q / (1 + Q) * cb.full_swing(PB, PP)          # ~0.99 d


def binary_lc(seed=1, days=420, cad=10 / 1440., sd=6e-4, Pb=PB, sec_phase=0.5, sec_depth=0.03):
    rng = np.random.default_rng(seed)
    t = np.arange(0, days, cad) + 1500
    t = t[(t % 27.0) > 1.0]
    n = len(t)
    f = 1 + rng.normal(0, sd, n)
    ph = ((t - T0B) / Pb + 0.5) % 1 - 0.5
    f *= 1 - 0.12 * np.clip(1 - np.abs(ph * Pb) / 0.12, 0, 1)                       # primary eclipse, 0.24 d wide
    ph2 = ((t - T0B) / Pb - sec_phase + 0.5) % 1 - 0.5
    f *= 1 - sec_depth * np.clip(1 - np.abs(ph2 * Pb) / 0.12, 0, 1)                 # secondary
    f *= 1 + 0.002 * np.cos(4 * np.pi * (t - T0B) / Pb)                              # egg-shaped stars
    s = (1 + (t - 1500) // 27).astype(np.int16)
    return dict(t=t, f=f, e=np.full(n, sd), q=np.zeros(n, np.int64), b=np.ones(n), c1=np.zeros(n),
                c2=np.zeros(n), s=s, cam=np.ones(n, np.int16), ccd=np.ones(n, np.int16))


B = cb.Binary(PB, T0B)


@pytest.fixture(scope='module')
def planted():
    L, times = cb.inject(binary_lc(), B, PP, 0.0025, 7.0, 1521.3, q=Q)
    return L, np.array(times)


@pytest.fixture(scope='module')
def result(planted):
    return cb.search(planted[0], B)


def test_star_track_is_zero_at_eclipse_and_repeats():
    assert abs(cb.star_track(T0B, B)) < 1e-12
    assert np.allclose(cb.star_track(1510.0, B), cb.star_track(1510.0 + 7 * PB, B))
    ecc = cb.Binary(PB, T0B, 0.3, 1.0)
    assert abs(float(cb.star_track(T0B, ecc))) < 1e-9
    assert abs(float(cb.star_track(T0B + PB, ecc))) < 1e-9


def test_fake_planet_dips_are_irregular_until_the_clock_is_corrected(planted):
    _, tt = planted
    assert len(tt) >= 6

    def scatter(x):
        n = np.round((x - x[0]) / PP)
        return np.std(x - np.polyval(np.polyfit(n, x, 1), n))
    assert scatter(tt) > 0.3                                    # hours-to-a-day early or late on the ordinary clock
    assert scatter(cb.warp(tt, A_TRUE, B)) < 0.03               # evenly spaced on the corrected clock


def test_eccentric_planet_and_binary_still_line_up():
    Be = cb.Binary(PB, T0B, 0.2, 2.0)
    _, tt = cb.inject(binary_lc(days=600), Be, PP, 0.0025, 7.0, 1521.3, q=Q, ecc_p=0.08, omega_p=1.0)
    tt = np.array(tt)
    best = min(np.std((u := cb.warp(tt, A, Be)) - np.polyval(np.polyfit(np.round((u - u[0]) / PP), u, 1),
                                                           np.round((u - u[0]) / PP)))
               for A in np.arange(0.5, 1.5, 0.02))
    assert best < 0.08                                           # under 2 hours: within a dip's length


def test_transit_times_solve_the_corrected_clock():
    tt, stretch = cb.transit_times(B, PP, A_TRUE, 1521.3, 1500, 1900)
    u = cb.warp(tt, A_TRUE, B)
    assert np.allclose((u - 1521.3) / PP, np.round((u - 1521.3) / PP), atol=1e-4)
    assert stretch.min() < 0.9 and stretch.max() > 1.1          # some crossings short, some long


def test_eclipses_are_cut_out(planted):
    t, f, sd, info = cb.prep(planted[0], B)
    ph = np.abs(((t - T0B) / PB + 0.5) % 1 - 0.5) * PB
    assert ph.min() > 0.1 and 0.03 < info['eclipse_frac'] < 0.15
    assert sd < 6e-4                                             # 30-min bins of 6e-4 points: the egg-shape wave is gone


def test_wrong_catalogue_period_is_refitted():
    L = binary_lc(days=700)
    Bm, info = cb.binary_from_lightcurve(L, PB * 1.003)
    assert abs(Bm.P / PB - 1) < 2e-4
    assert abs(((Bm.T0 - T0B) / PB + 0.5) % 1 - 0.5) * PB < 0.03


def test_eccentricity_from_secondary_eclipse_phase():
    Bm, info = cb.binary_from_lightcurve(binary_lc(days=700, sec_phase=0.40), PB)
    assert abs(info['secondary_phase'] - 0.40) < 0.01
    assert 0.12 < Bm.ecc < 0.19 and Bm.omega == math.pi         # e cos(omega) = -(pi/2) x 0.1 to first order
    x = np.linspace(T0B + 0.2, T0B + PB - 0.2, 5000); s = cb.star_track(x, Bm)
    z = x[:-1][np.sign(s[:-1]) != np.sign(s[1:])]
    assert abs((z[0] - T0B) / PB - 0.40) < 0.01                 # the model star is behind/in front at both eclipses


def test_planet_is_found_on_the_corrected_clock(planted, result):
    top = result['peaks'][0]
    assert abs(top['P'] / PP - 1) < 0.01, top
    assert abs(top['A'] - A_TRUE) < 0.25, top
    V = cb.vet(result['prepped'], B, top)
    assert V['ntr'] >= 6 and 0.0015 < V['depth'] < 0.0032
    tt = planted[1]
    assert all(np.min(np.abs(tt - e['tc'])) < 0.12 for e in V['events'])       # the predicted times ARE the planted dips
    checks = cb.gate(V, CAL, known=dict(host=False, tce_periods=[]))
    assert all_pass(checks), first_failure(checks)


def test_ordinary_clock_does_not_find_it(planted, result):
    r0 = cb.search(planted[0], B, swing=False, prepped=result['prepped'])
    V1 = cb.vet(result['prepped'], B, result['peaks'][0])
    snr0 = []
    for p in r0['peaks']:
        V = cb.vet(result['prepped'], B, p)
        if all_pass(cb.gate(V, CAL, known=dict(host=False, tce_periods=[]), disabled=('C_stat',))):
            snr0.append(V['snr'])
    assert max(snr0, default=0.0) < 0.6 * V1['snr'], (snr0, V1['snr'])


def test_null_finds_nothing(planted):
    r = cb.search(planted[0], B, invert=True)
    for p in r['peaks']:
        V = cb.vet(r['prepped'], B, p)
        assert not all_pass(cb.gate(V, CAL, known=dict(host=False, tce_periods=[]))), V


def test_eclipse_leftovers_fail_the_phase_gate():
    L = binary_lc(seed=5)
    k = np.round((L['t'] - T0B - 0.31 * PB) / (5 * PB))            # a dip at binary phase 0.31, every 5th cycle
    L['f'] = L['f'] * (1 - 0.003 * (np.abs(L['t'] - T0B - 0.31 * PB - k * 5 * PB) < 0.15))
    r = cb.search(L, B)
    top = r['peaks'][0]
    assert abs(top['P'] / (5 * PB) - 1) < 0.01, top
    V = cb.vet(r['prepped'], B, top)
    assert V['phase_spread'] < 0.05
    f = first_failure(cb.gate(V, CAL, known=dict(host=False, tce_periods=[])))
    assert f is not None and f.test == 'C_phase', f


def test_one_glitch_filling_several_crossings_is_one_passage():
    """Around a fast binary the corrected clock folds back, so one passage of the planet holds several
    crossings hours apart. One flare-like event must not count as three dips (the first upside-down
    run of the 282 binaries did exactly that: its strongest "signal" was a single event)."""
    Bf = cb.Binary(1.44, 1501.0)
    rng = np.random.default_rng(3)
    t = np.arange(1500, 2100, 30 / 1440.)
    f = 1 + rng.normal(0, 3e-4, len(t))
    f[np.abs(t - 1650.0) < 0.6] -= 0.006                              # one 1.2-day event
    A = 0.35                                                          # big enough for the clock to fold back
    assert A * 2 * np.pi / Bf.P > 1
    pk = dict(P=150.0, A=A, t0u=float(cb.warp(1650.0, A, Bf)), dur=0.25, sde=0, power=0)
    V = cb.vet((t, f, 3e-4, {}), Bf, pk)
    assert V['ncross'] >= 2 and len({e['passage'] for e in V['events'] if e['depth'] > 0.003}) == 1
    assert V['max_ev_frac'] > 0.9
    fail = first_failure(cb.gate(V, CAL, known=dict(host=False, tce_periods=[])))
    assert fail is not None and fail.test in ('C_ntr', 'C_seen', 'C_single')


def test_mixed_cadence_sectors_and_deep_dips_survive_prep():
    L = binary_lc(seed=6)
    late = L['t'] > 1700                                           # second half at 30-min cadence
    keep = ~late | (np.arange(len(L['t'])) % 3 == 0)
    L = {k: v[keep] for k, v in L.items()}
    L['f'] = L['f'] * (1 - 0.017 * (np.abs(L['t'] - 1750.2) < 0.15))   # a Kepler-16-b-like 1.7% dip
    t, f, sd, _ = cb.prep(L, B)
    assert (t > 1700).sum() > 0.3 * (t < 1700).sum()
    assert f[np.abs(t - 1750.2) < 0.1].mean() < 0.99


def test_too_little_data_is_unavailable():
    L = binary_lc(days=30)
    with pytest.raises(data.Unavailable):
        cb.search(L, B)                                            # no room for a planet beyond 4 binary periods
    L['q'][:] = 1
    with pytest.raises(data.Unavailable):
        cb.prep(L, B)


# ---------------------------------------------------------------- gates: go-red, fail-closed, canaries

GOOD = dict(ntr=8, n_seen=7, depth=0.002, max_ev_excess=0.03, depth_med_over_mean=0.95, frac_missing=0.0, phase_spread=0.7,
            snr=1e6, P=57.3, A=0.4)
KNOWN = dict(host=False, tce_periods=[5.6741])
BREAK = {
    'K0': ({}, dict(host=True, tce_periods=[])),
    'K1': (dict(P=22.698, A=0.0), KNOWN),          # 4 x a 5.6741-d TCE, found with no clock correction
    'C_ntr': (dict(ntr=2), KNOWN),
    'C_seen': (dict(n_seen=2), KNOWN),
    'C_depth': (dict(depth=0.08), KNOWN),
    'C_single': (dict(max_ev_excess=0.5), KNOWN),
    'C_consistency': (dict(depth_med_over_mean=0.3), KNOWN),
    'C_missing': (dict(frac_missing=0.5), KNOWN),
    'C_phase': (dict(phase_spread=0.02), KNOWN),
    'C_stat': (dict(snr=1.0), KNOWN),
}


def run(gid, disabled=()):
    mod, kn = BREAK[gid]
    V = copy.deepcopy(GOOD); V.update(mod)
    return cb.gate(V, CAL, known=kn, disabled=disabled)


def test_every_gate_is_tested():
    assert {g['id'] for g in CAL['gates']} == set(BREAK)


def test_clean_peak_passes():
    assert all_pass(cb.gate(GOOD, CAL, known=KNOWN))


@pytest.mark.parametrize('gid', sorted(BREAK))
def test_gate_goes_red(gid):
    f = first_failure(run(gid))
    assert f is not None and f.test == gid and f.outcome == 'fail', (gid, f)


@pytest.mark.parametrize('gid', sorted(BREAK))
def test_canary_gate_switched_off_lets_it_through(gid):
    if gid == 'C_ntr':            # two layers: with C_ntr off, the null cutoff has no class for 2 crossings
        f = first_failure(run(gid, disabled=(gid,)))
        assert f.test == 'C_stat' and f.outcome == 'unmeasured'
        assert all_pass(run(gid, disabled=('C_ntr', 'C_stat')))
        return
    assert all_pass(run(gid, disabled=(gid,)))


@pytest.mark.parametrize('field', sorted(k for k in GOOD))
@pytest.mark.parametrize('bad', [None, math.nan, 'n/a', math.inf])
def test_missing_numbers_never_pass(field, bad):
    V = copy.deepcopy(GOOD); V[field] = bad
    checks = cb.gate(V, CAL, known=KNOWN)
    assert not all_pass(checks)
    assert first_failure(checks).outcome == 'unmeasured'


def test_unavailable_catalogue_is_unmeasured():
    f = first_failure(cb.gate(GOOD, CAL, known=dict(host=None, tce_periods=[])))
    assert f.test == 'K0' and f.outcome == 'unmeasured'
    f = first_failure(cb.gate(GOOD, CAL, known=dict(host=False, tce_periods=None)))
    assert f.test == 'K1' and f.outcome == 'unmeasured'
    f = first_failure(cb.gate(GOOD, CAL, known=None))
    assert f.test == 'K0' and f.outcome == 'unmeasured'


def test_tce_multiple_gate_only_bites_on_the_ordinary_clock():
    """A peak that needed the clock correction (A != 0) is not a strictly periodic TCE, even at a multiple;
    a non-multiple on the ordinary clock is not that TCE either; multiples beyond 10 are not matched."""
    for mod in (dict(P=22.698, A=0.5), dict(P=24.2, A=0.0), dict(P=5.6741 * 11, A=0.0)):
        V = copy.deepcopy(GOOD); V.update(mod)
        assert all_pass(cb.gate(V, CAL, known=KNOWN)), mod


def test_tce_half_multiples_are_caught():
    """An eclipsing binary listed as a TCE dips twice per period, so its signal also turns up at half
    multiples (the real run: TIC 278956474 at 5.5, 6.5, 8.5 and 9.5 x its 5.674-d TCE)."""
    V = copy.deepcopy(GOOD); V.update(P=5.6741 * 5.5, A=0.0)
    f = first_failure(cb.gate(V, CAL, known=KNOWN))
    assert f.test == 'K1' and f.outcome == 'fail'

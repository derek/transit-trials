"""Periodic search (tools/transit/periodic.py) on synthetic light curves.

- the run-2 bug: a 35-day planet on a star seen 2 sectors per season (3 seasons) must be found
  (srch3 blanked the long-period end and its per-season score saw <= 2 transits per season);
- a 4-day planet is found, and the masked second search finds a second planet;
- the upside-down null of a light curve with a planet finds nothing at that period;
- pure noise gives no strong peak; too little data is Unavailable (-> unmeasured).
"""
import numpy as np
import pytest
from transit import periodic, vet, inject, data

STAR = dict(rad=0.4, mass=0.4, teff=3400)


def fake_lc(seed=1, seasons=((0, 54), (365, 419), (730, 784)), cad=10 / 1440., sd=1e-3):
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.arange(a, b, cad) for a, b in seasons]) + 1500
    t = t[(t % 27.0) > 1.0]                       # mid-sector gaps
    n = len(t)
    s = (1 + (t - 1500) // 27).astype(np.int16)
    return dict(t=t, f=1 + rng.normal(0, sd, n), e=np.full(n, sd), q=np.zeros(n, np.int64), b=np.ones(n),
                c1=np.zeros(n), c2=np.zeros(n), s=s, cam=np.ones(n, np.int16), ccd=np.ones(n, np.int16))


def found(res, P, tol=0.003, ratios=(1,)):
    return [p for p in res['peaks'] if any(abs(p['P'] / (P * r) - 1) < tol for r in ratios)]


def test_long_period_on_short_seasons_is_found():
    L = inject.periodic(fake_lc(), 35.3, 1510.2, 2.5, 0.006)
    r = periodic.search(L, STAR)
    top = max((p for p in r['peaks'] if p['mode'] == 'coherent'), key=lambda p: p['sde'])
    assert top['sde'] > 15                          # strong in the all-data (coherent) score
    V = vet.measure(L, STAR, top)                   # few transits -> the peak can be an n/m alias;
    assert abs(V['P'] / 35.3 - 1) < 0.002, V['P']  # vetting folds it back to the true period


def test_short_period_and_second_planet():
    L = inject.periodic(inject.periodic(fake_lc(2), 4.13, 1500.7, 1.4, 0.004), 9.71, 1503.3, 1.8, 0.002)
    r = periodic.search(L, STAR, mask_above={'semi': 15, 'coherent': 15})
    assert found(r, 4.13) and found(r, 9.71, ratios=(1, 2, 0.5)), [(round(p['P'], 3), round(p['sde'], 1)) for p in r['peaks']]


def test_vet_refines_and_measures():
    L = inject.periodic(fake_lc(3), 6.2, 1501.1, 1.8, 0.003)
    r = periodic.search(L, STAR)
    p = found(r, 6.2, ratios=(1, 2, 3))[0]
    V = vet.measure(L, STAR, p)
    assert abs(V['P'] / 6.2 - 1) < 0.002, V['P']             # aliases at 2x/3x are folded back to 6.2 d
    assert V['ntr'] >= 10 and 0.0022 < V['depth'] < 0.0034 and V['depth_med_over_mean'] > 0.5


def test_null_does_not_see_the_planet():
    L = inject.periodic(fake_lc(4), 5.5, 1500.5, 1.6, 0.004)
    r = periodic.search(L, STAR, invert=True)
    assert not [p for p in found(r, 5.5, ratios=(1, 2, 0.5)) if p['sde'] > 10]


def test_noise_only_has_no_strong_peak():
    r = periodic.search(fake_lc(5), STAR)
    assert max(p['sde'] for p in r['peaks']) < 15


def test_too_little_data_is_unavailable():
    L = fake_lc(); g = np.zeros(len(L['t']), bool); g[:50] = True
    with pytest.raises(data.Unavailable):
        periodic.search(data.subset(L, g), STAR)


def test_sde_has_no_blind_end():
    rng = np.random.default_rng(0)
    pw = rng.normal(10, 1, 20000); pw[-5] += 20      # a peak near the long-period end
    assert periodic.sde(pw)[-5] > 10


def test_duplicate_signal_gets_one_deep_test():
    from transit import pipeline
    a = dict(P=11.71815, t0=1329.527, dur_h=1.4)
    assert pipeline.duplicate_of(dict(P=11.71819, t0=1329.530, dur_h=1.4), [a]) == a['P']      # same signal twice
    assert pipeline.duplicate_of(dict(P=23.43630, t0=1329.527, dur_h=1.4), [a]) == a['P']      # 2x alias, same transits
    assert pipeline.duplicate_of(dict(P=11.71815, t0=1335.0, dur_h=1.4), [a]) is None          # same period, other times
    assert pipeline.duplicate_of(dict(P=7.3, t0=1329.527, dur_h=1.4), [a]) is None             # different period


def test_copy_of_a_stronger_planet_is_a_duplicate():
    """A long period that catches 3 of a strong planet's transits is a copy, not a new 3-transit signal
    (periodic_gates_v5 no longer rejects 3-transit signals by arithmetic). A real planet at that period is not."""
    from transit import pipeline
    L = fake_lc(9)
    t = L['t']
    K = dict(P=14.5, t0=1500.4 + 0.37 * 14.5, dur_h=3.0, snr=60)
    copy = dict(P=14.5 * 3 + 0.001, t0=K['t0'], dur_h=3.0, snr=20)        # every 3rd transit of K: n/m alias
    stray = dict(P=40.277, t0=K['t0'] + 14.5 * 4, dur_h=3.0, snr=20)        # not an n/m <= 3 alias
    own = dict(P=40.277, t0=1503.1, dur_h=3.0, snr=20)
    frac = pipeline.shared_transit_frac(stray, K, t)
    assert pipeline.duplicate_of(copy, [K], t=t) == 14.5
    assert pipeline.duplicate_of(own, [K], t=t) is None
    assert pipeline.duplicate_of(stray, [K]) is None                        # without data times: old behaviour
    rows = pipeline.mark_duplicates([dict(vet=K), dict(vet=own)], t)
    assert [r['dup_of'] for r in rows] == [None, None]
    rows = pipeline.mark_duplicates([dict(vet=copy), dict(vet=K)], t)      # order-free: the stronger one is the original
    assert [r['dup_of'] for r in rows] == [14.5, None]
    assert frac == frac                                                     # measured (not NaN)


def test_unequal_seasons_planet_is_found_by_the_all_data_score():
    """TOI-7709.01: a 20.92-day planet on a star with one long season and two short ones. The per-season
    score is weak (each season adds its own noise bump), so the all-data (coherent) score must cover this
    period too. Before the fix it started at a third of the median season length (27 d here): a miss."""
    L = inject.periodic(fake_lc(11, seasons=((0, 351), (1080, 1107), (1890, 1971)), cad=30 / 1440., sd=1.5e-3),
                        20.92, 1503.3, 2.6, 0.0014)
    r = periodic.search(L, STAR)
    hits = [p for p in found(r, 20.92) if p['mode'] == 'coherent']
    assert hits and hits[0]['sde'] > 15, [(p['mode'], round(p['P'], 2), round(p['sde'], 1)) for p in r['peaks']]
    assert max(p['sde'] for p in found(r, 20.92) if p['mode'] == 'semi') < 12   # the per-season score alone misses it


def test_coherent_score_covers_the_whole_period_range():
    t = fake_lc(1)['t']
    assert periodic.coherent_pmin(t, 0.5) == 0.5

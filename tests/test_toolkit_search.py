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

def _spotted(seed, Prot=0.7, amp=0.01):
    L = fake_lc(seed)
    t = L['t']
    L['f'] = L['f'] * (1 + amp * np.sin(2 * np.pi * t / Prot) + 0.4 * amp * np.sin(4 * np.pi * t / Prot + 1))
    return L


def test_fast_rotator_spots_removed_and_planet_found():
    """Fix 3: a 0.7-day spot wobble (1%) swamped a 3.1-day planet; prep now divides the spot pattern out."""
    L = inject.periodic(_spotted(11), 3.1, 1501.2, 1.5, 0.004)
    t, f, sd, info = periodic.prep(L, star=STAR)
    assert info['rotation'] and abs(info['rotation']['P'] / 0.7 - 1) < 0.01
    assert sd < 2e-3                                           # the 1% wobble is gone
    r = periodic.search(L, STAR)
    assert found(r, 3.1, ratios=(1, 2, 0.5))


def test_go_red_spot_removal_switched_off_misses_the_planet():
    L = inject.periodic(_spotted(11), 3.1, 1501.2, 1.5, 0.004)
    pp = periodic.prep(L, star=STAR, derotate=False)
    assert pp[3]['rotation'] is None
    assert not found(periodic.search(L, STAR, prepped=pp), 3.1, ratios=(1, 2, 0.5))


def test_spot_removal_leaves_quiet_stars_and_transits_alone():
    L = inject.periodic(fake_lc(12), 0.93, 1500.2, 1.0, 0.02)     # deep short-period dip, no spots
    t, f, sd, info = periodic.prep(L, star=STAR)
    assert info['rotation'] is None or 'P' not in info['rotation']
    ph = ((t - 1500.2) / 0.93 + 0.5) % 1 - 0.5
    assert 1 - np.median(f[np.abs(ph * 0.93) < 0.01]) > 0.015     # the dip keeps its depth


def test_strong_short_period_planet_passes_flatness_on_long_baseline():
    """A deep 2-day planet on a 6-season star: the baseline used to sag around each transit, so the
    out-of-transit flatness value came out ~5 (gate G1_oot: < 3). Measured with the transits bridged now."""
    seas = tuple((365 * i, 365 * i + 108) for i in range(6))
    L = inject.periodic(fake_lc(5, seasons=seas), 2.0, 1500.3, 1.5, 0.002)
    r = periodic.search(L, STAR)
    pk = max(r['peaks'], key=lambda p: p['sde'])
    V = vet.measure(L, STAR, pk)
    assert abs(V['P'] / 2.0 - 1) < 0.002 and V['oot_chi2'] < 2


def test_go_red_flatness_still_catches_out_of_transit_variation():
    """An eclipsing pair's broad brightness changes between eclipses must still fail G1_oot."""
    seas = tuple((365 * i, 365 * i + 108) for i in range(6))
    L = fake_lc(6, seasons=seas)
    L['f'] = L['f'] * (1 - 0.002 * np.cos(4 * np.pi * (L['t'] - 1500.3) / 2.0))      # ellipsoidal, at P/2
    L = inject.periodic(L, 2.0, 1500.3, 1.5, 0.004)
    r = periodic.search(L, STAR)
    pk = max(r['peaks'], key=lambda p: p['sde'])
    V = vet.measure(L, STAR, pk)
    assert V['oot_chi2'] > 3


def test_masked_detrend_keeps_depth():
    L = inject.periodic(fake_lc(7), 2.0, 1500.3, 1.5, 0.003)
    t, f, sd, _ = periodic.prep(L, star=STAR, mask=(2.0, 1500.3, 1.5 / 24))
    ph = ((t - 1500.3) / 2.0 + 0.5) % 1 - 0.5
    assert abs((1 - np.mean(f[np.abs(ph * 2.0) < 0.02])) / 0.003 - 1) < 0.1


def test_flat_lined_stretch_is_dropped_not_allowed_to_zero_the_noise():
    """TIC 176873028: a stretch of identical values gave scatter 0, and the clipping then threw the real data away."""
    L = inject.periodic(fake_lc(13), 4.13, 1500.7, 1.4, 0.004)
    m = L['t'] < 1527                                  # first sector flat-lined
    L['f'] = L['f'].copy(); L['f'][m] = 1.0
    t, f, sd, info = periodic.prep(L, star=STAR)
    assert info['dead_points'] > 0 and t.min() > 1527 and 5e-4 < sd < 2e-3
    assert found(periodic.search(L, STAR), 4.13, ratios=(1, 2, 0.5))


def test_all_flat_light_curve_is_unmeasured():
    L = fake_lc(14); L['f'] = np.ones_like(L['f'])
    with pytest.raises(data.Unavailable):
        periodic.prep(L, star=STAR)


def test_coherent_score_covers_the_whole_period_range():
    t = fake_lc(1)['t']
    assert periodic.coherent_pmin(t, 0.5) == 0.5


def _two_spot_clocks(seed, a1=0.01, a2=0.006):
    """Modelled on TOI-2267 (two red dwarfs in one pixel): spot wobbles of 0.70 and 0.49 days whose strength
    and phase change from sector to sector, 8 seasons of one sector each."""
    L = fake_lc(seed, seasons=tuple((k * 200, k * 200 + 27) for k in range(8)), sd=1.5e-3)
    t, s = L['t'], L['s']
    rng = np.random.default_rng(seed + 5)
    w = np.zeros(len(t))
    for sec in np.unique(s):
        m = s == sec
        p1, p2 = rng.uniform(0, 6.28, 2); k = rng.uniform(0.5, 1.5, 2)
        tt = t[m] - t[m][0]
        ev = 1 + 0.5 * np.sin(2 * np.pi * tt / 27 + p1)            # the spots change within a sector
        w[m] = (a1 * k[0] * ev * (np.sin(2 * np.pi * tt / 0.70 + p1) + 0.4 * np.sin(4 * np.pi * tt / 0.70 + 1))
                + a2 * k[1] * (np.sin(2 * np.pi * tt / 0.49 + p2) + 0.3 * np.sin(4 * np.pi * tt / 0.49)))
    L['f'] = L['f'] * (1 + w)
    return L


def test_two_spot_clocks_are_both_removed_and_the_planet_is_found():
    """TOI-2267: with only the stronger wobble removed and the normal 0.6-day running median, the second
    star's wobble and the changing spots stayed in and hid the planets."""
    L = inject.periodic(_two_spot_clocks(21), 3.1, 1501.2, 1.0, 0.003)
    t, f, sd, info = periodic.prep(L, star=STAR)
    rot = info['rotation']
    assert rot['patterns'] > 1.5 * rot['chunks']                  # a second pattern in most stretches
    assert info['win'] <= 0.5 * rot['P'] and info['win'] < 0.5    # the shorter window, at most half a spin
    assert sd < 2e-3
    r = periodic.search(L, STAR, prepped=(t, f, sd, info))
    hits = found(r, 3.1)
    assert hits and max(p['sde'] for p in hits) > 15, [(round(p['P'], 3), round(p['sde'], 1)) for p in r['peaks'][:4]]


def test_go_red_one_pattern_and_normal_window_miss_the_planet(monkeypatch):
    L = inject.periodic(_two_spot_clocks(21), 3.1, 1501.2, 1.0, 0.003)
    monkeypatch.setattr(periodic, 'ROT_PASSES', 1)
    monkeypatch.setattr(periodic, 'ROT_WIN_SCALE', 1.0)
    # notch=False: this checks the running-median path on its own (since 29 Nov a spotted star like this one may get
    # the notch cleaning instead, which also finds the planet; that path has its own tests in test_flatness_v7.py)
    pp = periodic.prep(L, star=STAR, notch=False)
    assert pp[3]['rotation']['patterns'] == pp[3]['rotation']['chunks'] and pp[3]['win'] >= 0.5
    assert not [p for p in found(periodic.search(L, STAR, prepped=pp), 3.1) if p['sde'] > 15]


def test_shorter_window_only_where_it_can_follow_the_spin():
    """Not on a star spotted in a few stretches only, and not on one spinning faster than twice the window
    (planted planets were lost there: the running median cannot follow a 0.2-day wobble, it only eats transits)."""
    quiet = fake_lc(31)
    m = quiet['s'] == quiet['s'][0]
    quiet['f'][m] *= 1 + 0.01 * np.sin(2 * np.pi * quiet['t'][m] / 0.7)          # spots in one sector of six
    info = periodic.prep(quiet, star=STAR)[3]
    assert info['rotation']['chunks'] < 0.5 * info['rotation']['stretches'] and info['win'] >= 0.5
    info = periodic.prep(_spotted(32, Prot=0.2), star=STAR)[3]
    assert info['rotation']['chunks'] >= 0.5 * info['rotation']['stretches'] and info['win'] >= 0.5
    info = periodic.prep(_spotted(32, Prot=0.7), star=STAR)[3]
    assert info['win'] < 0.5
    assert periodic.prep(_spotted(32, Prot=0.7), star=STAR, win=0.8)[3]['win'] == 0.8   # an explicit window is kept


def test_spin_is_measured_without_the_candidates_own_dips():
    """periodic_gates_v6: a deep sub-day planet on a quiet star puts Lomb-Scargle power at its own period
    and harmonics. Cutting the transit windows out must leave no strong 'spin' at P or a fraction of it,
    while a real starspot wave on the same star is still measured, to the precision the echo gate needs."""
    import gates
    P, t0, D = 0.41, 1500.13, 0.9 / 24
    L = inject.periodic(fake_lc(5), P, t0, D * 24, 0.01)
    rp_raw, pw_raw = vet.rotation(L)
    rp, pw = vet.rotation(L, mask=(P, t0, D))
    assert pw_raw > 0.05 and gates.echo_match(P, rp_raw, dict(multiples=[1, 25], fractions=[2, 4]))[1] < 0.003
    assert pw < 0.05                                 # without its dips the star is quiet
    Ps = 0.537
    L2 = dict(L, f=L['f'] * (1 + 0.005 * np.sin(2 * np.pi * L['t'] / Ps)))
    rp2, pw2 = vet.rotation(L2, mask=(P, t0, D))
    assert pw2 > 0.2 and abs(rp2 / Ps - 1) < 1e-4    # fine-grid peak: good to 0.01%




def _cvz_lc(seed):
    """A star watched most of two years (continuous-viewing zone), 30-minute cadence."""
    return fake_lc(seed, seasons=((0, 350), (730, 1080)), cad=30 / 1440., sd=1e-3)


def test_planet_above_100_days_is_found():
    """Until 27 Nov the search stopped at 100 days, so a 150-day planet with 4 clear dips was invisible."""
    L = inject.periodic(_cvz_lc(21), 150.3, 1540.2, 5.0, 0.003)
    r = periodic.search(L, STAR)
    assert r['pmax'] > 150
    hits = [p for p in found(r, 150.3, ratios=(1, 2, 0.5)) if p['mode'] == 'coherent']
    assert hits and hits[0]['sde'] > 15, [(p['mode'], round(p['P'], 2), round(p['sde'], 1)) for p in r['peaks']]
    V = vet.measure(L, STAR, hits[0])
    assert abs(V['P'] / 150.3 - 1) < 0.002 and V['ntr'] >= 3, (V['P'], V['ntr'])


def test_go_red_old_100_day_cap_misses_the_150_day_planet():
    L = inject.periodic(_cvz_lc(21), 150.3, 1540.2, 5.0, 0.003)
    r = periodic.search(L, STAR, pmax=100.0)
    assert not found(r, 150.3)


def test_longest_period_needs_room_for_three_dips():
    t = _cvz_lc(22)['t']
    span = t[-1] - t[0]
    assert periodic.max_period(t) == min(periodic.PMAX, span / 2)
    t_short = fake_lc(1, seasons=((0, 54),))['t']                 # one 54-day stretch: at most 3 dips at 27 d
    assert periodic.max_period(t_short) <= (t_short[-1] - t_short[0]) / 2


def test_per_season_score_keeps_its_100_day_limit():
    """Above ~100 days a season holds one or two dips: the per-season score would only add up single bumps."""
    L = _cvz_lc(23)
    t, f, sd, _ = periodic.prep(L, star=STAR)
    specs = periodic._spectra(t, f, sd, periodic.ref_duration(STAR), 0.5, periodic.max_period(t))
    P = {m: p for m, p, *_ in specs}
    assert P['semi'].max() <= periodic.SEMI_PMAX * 1.01 and P['coherent'].max() > 300


def test_long_period_noise_hump_does_not_take_short_period_slots():
    """A broad noise hump at ~150 d (many neighbouring trial periods all scoring high) used to fill every
    peak slot of a score and push out a planted 14-day planet. Periods past LONG_FROM get their own slots."""
    rng = np.random.default_rng(3)
    P = np.exp(np.linspace(np.log(0.5), np.log(400), 30000))
    pw = rng.normal(100, 3, len(P))
    pw[np.abs(P / 150 - 1) < 0.03] += 80                       # the hump: hundreds of high trial periods
    j14 = np.argmin(np.abs(P - 14.0)); pw[j14] += 15           # the planet: one narrow peak, weaker than the hump
    z = np.zeros(len(P))
    spec = [('coherent', P, pw, z, np.full(len(P), 4), z)]
    got = periodic._peaks(spec, 0.13, 6)
    assert any(abs(c['P'] / 14.0 - 1) < 0.002 for c in got)
    assert sum(c['P'] > periodic.LONG_FROM for c in got) <= periodic.LONG_PEAKS
    # go-red: one shared pool of 6 slots, as before, loses the planet to the hump
    order = np.argsort(-periodic.sde(pw))
    taken = []
    for j in order:
        if len(taken) == 6:
            break
        if not any(periodic._is_harmonic(P[j], P[i]) for i in taken):
            taken.append(j)
    assert j14 not in taken

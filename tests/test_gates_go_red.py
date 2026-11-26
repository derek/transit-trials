"""Every gate must be able to fail, empty or missing input must never pass, and each rule must matter.

- go-red: for each gate, a clean synthetic signal is broken in exactly the way that gate checks,
  and that gate must be the one that stops it;
- fail-closed: empty, NaN or missing inputs give UNMEASURED or FAIL, never PASS;
- mutation canaries: switch each gate off in turn; at least one go-red case must then wrongly
  pass, proving the test suite would notice if that rule were deleted or broken.
"""
import copy, math
import pytest
import gates

GOOD = dict(P=6.2, depth=0.0015, snr=14., odd=0.0015, odd_e=1e-4, even=0.0015, even_e=1e-4, sec05=0., sec05_e=1e-4,
            oot_chi2=1., rotP=3.3, rotPow=0.01, max_ev_frac=0.05, season_snr=[5., 6.], ntr=40, dur_h=1.8,
            sde=40., dip_bump_ratio=50., search_mode='semi', oe_sig_scatter=0.5, depth_med_over_mean=0.9)
STAR = dict(rad=0.42, mass=0.42)
BREAK = {   # gate id -> (vet changes, tce periods, known periods)
    'G0_stat': (dict(sde=12., dip_bump_ratio=20.), [], []),
    'G0b_known': ({}, [], [12.4]),
    'G0b_tce': ({}, [3.1], []),
    'G1_depth': (dict(depth=-1e-4), [], []),
    'G1_snr': (dict(snr=5.), [], []),
    'G1_oe': (dict(odd=0.002, oe_sig_scatter=4.), [], []),
    'G1_sec': (dict(sec05=5e-4), [], []),
    'G1_oot': (dict(oot_chi2=5.), [], []),
    'G1_rot': (dict(rotP=12.4, rotPow=0.2), [], []),
    'G1_single': (dict(max_ev_frac=0.5), [], []),
    'G1b_consistency': (dict(depth_med_over_mean=0.3), [], []),
    'G1_seasons': (dict(season_snr=[8., 1.]), [], []),
    'G2_ntr': (dict(ntr=2), [], []),
    'G3_size': (dict(depth=0.05, odd=0.05, even=0.05), [], []),
    'G4_dur': (dict(dur_h=6.), [], []),
}
CALS = [gates.load('periodic_gates', v) for v in (1, 2, 3, 4, 5)]


def run(cal, gid, disabled=()):
    mod, tce, known = BREAK[gid]
    V = copy.deepcopy(GOOD); V.update(mod)
    return gates.evaluate(V, STAR, tce, known, cal, disabled)


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5'])
def test_clean_signal_passes(cal):
    assert gates.evaluate(GOOD, STAR, [], [], cal).passed


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5'])
def test_every_gate_goes_red(cal):
    for g in cal['gates']:
        r = run(cal, g['id'])
        assert r.first() == (g['id'], 'fail'), (g['id'], r.first())


EMPTY = [('season_snr', []), ('season_snr', [9.]), ('oot_chi2', math.nan), ('snr', None), ('dur_h', math.nan),
         ('rotP', None), ('P', None), ('depth', 'n/a'), ('sde', None), ('depth_med_over_mean', None), ('dip_bump_ratio', None)]


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5'])
@pytest.mark.parametrize('key,val', EMPTY)
def test_missing_input_never_passes(cal, key, val):
    if not any(g.get('field') == key for g in cal['gates']) and key not in ('season_snr', 'rotP', 'P', 'dur_h', 'depth', 'snr', 'oot_chi2'):
        pytest.skip(f'{key} not used by this version')
    V = copy.deepcopy(GOOD); V[key] = val
    assert not gates.evaluate(V, STAR, [], [], cal).passed


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5'])
def test_missing_star_or_catalogue_never_passes(cal):
    assert not gates.evaluate(GOOD, dict(rad=math.nan, mass=math.nan), [], [], cal).passed
    assert not gates.evaluate(GOOD, STAR, None, [], cal).passed      # TCE list unavailable = unmeasured
    assert not gates.evaluate({}, {}, [], [], cal).passed


# Rules a canary showed to be backed up by another gate. Listed on purpose, with the reason.
REDUNDANT = {'G1_depth': 'a negative depth also leaves the planet size unmeasurable, so G3 stops it'}


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5'])
def test_mutation_canaries(cal):
    for g in cal['gates']:
        if g['id'] in REDUNDANT:
            continue
        wrongly_passed = [h for h in BREAK if any(x['id'] == h for x in cal['gates']) and run(cal, h, {g['id']}).passed]
        assert wrongly_passed, f"switching off {g['id']} changed nothing: no test protects this rule"


def test_v4_cutoff_follows_search_mode():
    cal = gates.load('periodic_gates', 4)
    V = copy.deepcopy(GOOD); V.update(sde=14.0, search_mode='coherent')
    assert gates.evaluate(V, STAR, [], [], cal).first() == ('G0_stat', 'fail')      # 14 < coherent cutoff 14.86
    V['search_mode'] = 'semi'
    assert gates.evaluate(V, STAR, [], [], cal).passed                              # 14 > semi cutoff 12
    for bad in (None, 'other'):
        V['search_mode'] = bad                                                      # unknown mode: no cutoff
        assert gates.evaluate(V, STAR, [], [], cal).first() == ('G0_stat', 'unmeasured')


def _single(cal, frac, ntr):
    V = dict(GOOD, max_ev_frac=frac, ntr=ntr)
    return dict((g, o) for g, o, _, _ in gates.evaluate(V, STAR, [], [], cal).outcomes)['G1_single']


def test_v5_three_equal_transits_pass_g1_single():
    """The 3-transit bug: three equal dips carry 1/3 each. v4 rejected them all; v5 must not."""
    v4, v5 = gates.load('periodic_gates', 4), gates.load('periodic_gates', 5)
    assert _single(v4, 0.34, 3) == 'fail'          # the bug, kept on record
    assert _single(v5, 0.34, 3) == 'pass'
    assert _single(v5, 0.27, 4) == 'pass'


def test_v5_g1_single_still_goes_red():
    v5 = gates.load('periodic_gates', 5)
    assert _single(v5, 0.9, 3) == 'fail'           # one glitch dominating three "transits"
    assert _single(v5, 0.45, 4) == 'fail'          # > 1.5/4 = 0.375
    assert _single(v5, 0.31, 40) == 'fail'         # many transits: the old 0.3 still applies


@pytest.mark.parametrize('ntr', [None, float('nan'), 0])
def test_v5_g1_single_without_transit_count_is_unmeasured(ntr):
    assert _single(gates.load('periodic_gates', 5), 0.1, ntr) == 'unmeasured'

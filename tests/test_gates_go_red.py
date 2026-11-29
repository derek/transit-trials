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
    'G1_echo': (dict(rotP=1.24, rotPow=0.2), [], []),        # P = 6.2 = 5 x spin: a starspot echo
    'G1_single': (dict(max_ev_frac=0.5), [], []),
    'G1b_consistency': (dict(depth_med_over_mean=0.3), [], []),
    'G1_seasons': (dict(season_snr=[8., 1.]), [], []),
    'G2_ntr': (dict(ntr=2), [], []),
    'G3_size': (dict(depth=0.05, odd=0.05, even=0.05), [], []),
    'G4_dur': (dict(dur_h=6.), [], []),
}
CALS = [gates.load('periodic_gates', v) for v in (1, 2, 3, 4, 5, 6, 7)]


def run(cal, gid, disabled=()):
    mod, tce, known = BREAK[gid]
    V = copy.deepcopy(GOOD); V.update(mod)
    return gates.evaluate(V, STAR, tce, known, cal, disabled)


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7'])
def test_clean_signal_passes(cal):
    assert gates.evaluate(GOOD, STAR, [], [], cal).passed


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7'])
def test_every_gate_goes_red(cal):
    for g in cal['gates']:
        r = run(cal, g['id'])
        assert r.first() == (g['id'], 'fail'), (g['id'], r.first())


EMPTY = [('season_snr', []), ('season_snr', [9.]), ('oot_chi2', math.nan), ('snr', None), ('dur_h', math.nan),
         ('rotP', None), ('P', None), ('depth', 'n/a'), ('sde', None), ('depth_med_over_mean', None), ('dip_bump_ratio', None)]


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7'])
@pytest.mark.parametrize('key,val', EMPTY)
def test_missing_input_never_passes(cal, key, val):
    if not any(g.get('field') == key for g in cal['gates']) and key not in ('season_snr', 'rotP', 'P', 'dur_h', 'depth', 'snr', 'oot_chi2'):
        pytest.skip(f'{key} not used by this version')
    V = copy.deepcopy(GOOD); V[key] = val
    assert not gates.evaluate(V, STAR, [], [], cal).passed


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7'])
def test_missing_star_or_catalogue_never_passes(cal):
    assert not gates.evaluate(GOOD, dict(rad=math.nan, mass=math.nan), [], [], cal).passed
    assert not gates.evaluate(GOOD, STAR, None, [], cal).passed      # TCE list unavailable = unmeasured
    assert not gates.evaluate({}, {}, [], [], cal).passed


# Rules a canary showed to be backed up by another gate. Listed on purpose, with the reason.
REDUNDANT = {'G1_depth': 'a negative depth also leaves the planet size unmeasurable, so G3 stops it'}


@pytest.mark.parametrize('cal', CALS, ids=['v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7'])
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


# ---- v6: starspot echoes (G1_echo). Real cases from the hourly runs (hourly-searches/LEDGER.md).
ECHOES = [   # (star, signal period, measured spin) -> n x spin
    ('TIC 219773961', 1.750, 0.15909), ('TIC 219773961', 2.068, 0.15909),       # 11x, 13x: failed only G1_oot
    ('TIC 349575180', 0.6726, 0.13452), ('TIC 349575180', 1.7487, 0.13452),     # 5x, 13x
    ('TIC 141411009', 3.7122, 0.5303),                                          # 7x, passed every v5 gate
    ('TIC 47819463', 2.2084, 0.1299),                                           # 17x (500-star null)
]


def _echo(P, rotP, pw=0.3, cal=None):
    cal = cal or gates.load('periodic_gates', 6)
    V = dict(GOOD, P=P, rotP=rotP, rotPow=pw)
    return dict((g, o) for g, o, _, _ in gates.evaluate(V, STAR, [], [], cal).outcomes)['G1_echo']


@pytest.mark.parametrize('star,P,rotP', ECHOES)
def test_v6_real_echoes_fail(star, P, rotP):
    """The ledger's numbers are rounded to 4-5 digits, so give them the spin that the rounding allows."""
    n = round(P / rotP)
    assert _echo(n * rotP * (1 + 1e-5), rotP) == 'fail', star


def test_v6_echo_needs_a_real_spin_and_an_exact_ratio():
    assert _echo(5 * 1.24, 1.24, pw=0.2) == 'fail'
    assert _echo(5 * 1.24, 1.24, pw=0.01) == 'pass'            # no clear spin: nothing to echo
    assert _echo(5 * 1.24 * 1.004, 1.24) == 'pass'             # 0.4% off: TOI-2267 c sits ~5.02 x its star's spin
    assert _echo(26 * 0.2, 0.2) == 'pass'                      # beyond 25 x: left to the other gates
    assert _echo(0.2 / 3, 0.2) == 'fail'                       # a third of the spin
    assert _echo(6.2, 3.3) == 'pass'                           # 1.88 x: no whole-number ratio


@pytest.mark.parametrize('rotP,pw', [(None, 0.3), (math.nan, 0.3), (1.24, None), (0.0, 0.3), (-1.0, 0.3)])
def test_v6_echo_without_a_spin_is_unmeasured(rotP, pw):
    assert _echo(6.2, rotP, pw=pw) == 'unmeasured'

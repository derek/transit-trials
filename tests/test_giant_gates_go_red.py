"""giant_gates_v1: the giant-planet gate set (periodic_gates_v6 with the size gate set to 8-22.4 Earth radii).

- a clean giant-sized signal passes giant_gates_v1 and fails periodic_gates_v6 only on size (the two sets split
  signals by size; neither may pass the other's);
- go-red: every gate stops a giant signal broken in exactly its way, including too big (a star) and too small;
- fail-closed: no star radius or no depth means the size is unmeasured, never a pass;
- mutation canary: with G3 switched off, a star-sized eclipse wrongly passes.
"""
import copy, math
import pytest
import gates

CAL = gates.load('giant_gates', 1)
V6 = gates.load('periodic_gates', 6)
# 1.2% deep on a Sun-like star: about 11.9 Earth radii, a hot Jupiter; expected duration 2.6 h at 3 days
GOOD = dict(P=3.0, depth=0.012, snr=60., odd=0.012, odd_e=2e-4, even=0.012, even_e=2e-4, sec05=0., sec05_e=1e-4,
            oot_chi2=1., rotP=11.0, rotPow=0.01, max_ev_frac=0.05, season_snr=[30., 35.], ntr=30, dur_h=2.6,
            sde=80., search_mode='semi', oe_sig_scatter=0.4, depth_med_over_mean=0.95)
STAR = dict(rad=1.0, mass=1.0)
BREAK = {
    'G0_stat': (dict(sde=10.), [], []),
    'G0b_known': ({}, [], [6.0]),
    'G0b_tce': ({}, [1.5], []),
    'G1_depth': (dict(depth=-1e-3), [], []),
    'G1_snr': (dict(snr=5.), [], []),
    'G1_oe': (dict(oe_sig_scatter=5.), [], []),
    'G1_sec': (dict(sec05=2e-3), [], []),                 # a 0.2% second eclipse: a star, not a planet
    'G1_oot': (dict(oot_chi2=6.), [], []),
    'G1_rot': (dict(rotP=6.0, rotPow=0.2), [], []),
    'G1_echo': (dict(rotP=0.6, rotPow=0.2), [], []),       # P = 5 x spin
    'G1_single': (dict(max_ev_frac=0.6), [], []),
    'G1b_consistency': (dict(depth_med_over_mean=0.3), [], []),
    'G1_seasons': (dict(season_snr=[30., 1.]), [], []),
    'G2_ntr': (dict(ntr=2), [], []),
    'G3_size': (dict(depth=0.06, odd=0.06, even=0.06), [], []),   # 26.7 Earth radii: too big for any planet
    'G4_dur': (dict(dur_h=9.), [], []),
}


def run(gid, disabled=()):
    mod, tce, known = BREAK[gid]
    V = copy.deepcopy(GOOD); V.update(mod)
    return gates.evaluate(V, STAR, tce, known, CAL, disabled)


def test_clean_giant_passes_giant_set_and_only_size_fails_small_set():
    assert gates.evaluate(GOOD, STAR, [], [], CAL).passed
    r6 = gates.evaluate(GOOD, STAR, [], [], V6)
    assert [g for g, o, _, _ in r6.outcomes if o != 'pass'] == ['G3_size']


def test_every_gate_goes_red():
    for g in CAL['gates']:
        r = run(g['id'])
        assert r.first() == (g['id'], 'fail'), (g['id'], r.first())


@pytest.mark.parametrize('depth,re_', [(0.003, 5.98), (0.0053, 7.94), (0.0425, 22.49), (0.25, 54.55)])
def test_size_outside_giant_range_fails(depth, re_):
    V = dict(GOOD, depth=depth, odd=depth, even=depth)
    r = gates.evaluate(V, STAR, [], [], CAL)
    g = dict((x[0], x) for x in r.outcomes)['G3_size']
    assert g[1] == 'fail' and abs(g[2] - re_) < 0.05


@pytest.mark.parametrize('star,mod', [(dict(rad=None, mass=1.0), {}), (dict(rad=math.nan, mass=1.0), {}),
                                      (STAR, dict(depth=None)), (STAR, dict(depth=math.nan))])
def test_missing_size_is_never_a_pass(star, mod):
    V = dict(GOOD, **mod)
    r = gates.evaluate(V, star, [], [], CAL)
    assert not r.passed
    assert dict((x[0], x[1]) for x in r.outcomes)['G3_size'] != 'pass'


def test_canary_size_gate_off_lets_a_star_through():
    assert not run('G3_size').passed
    assert run('G3_size', disabled=('G3_size',)).passed

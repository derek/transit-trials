"""The scorecard judges a giant-sized signal with the giant-planet gate set, as real searches do (Derek, 1 Dec 2026)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import gates
import scorecard as S

STAR = dict(rad=0.35, mass=0.35)


def _vet(depth):
    return dict(P=32.07, depth=depth, depth_ppm=depth * 1e6, snr=150, sde=99, search_mode='semi', oe_sig_scatter=0.5,
                sec05=0.0, sec05_e=1e-3, oot_chi2=1.0, oot_chi2_red=1.0, max_ev_frac=0.1, depth_med_over_mean=0.9,
                season_snr=[8, 8], ntr=10, dur_h=3.0, rotP=float('nan'), rotPow=0.0)


def _size(r):
    return next(o for o in r.outcomes if o[0] == 'G3_size')


def test_giant_sized_signal_is_judged_by_the_giant_set():
    cal = gates.load('periodic_gates', 7)
    small = gates.evaluate(_vet(0.10), STAR, [], [], cal)
    assert _size(small)[1] == 'fail'                       # go-red: the small set alone rejects it by size
    ok, r = S.quality_pass(_vet(0.10), STAR, cal)
    assert _size(r)[1] == 'pass' and 'between' in str(_size(r)[3])


def test_small_and_star_sized_signals_keep_their_old_judgement():
    cal = gates.load('periodic_gates', 7)
    ok, r = S.quality_pass(_vet(0.003), STAR, cal)          # about 2 Earth radii: small set, as before
    assert str(_size(r)[3]).startswith('<')
    ok, r = S.quality_pass(_vet(0.9), STAR, cal)            # far bigger than 22.4 Earth radii: a star, still a fail
    assert not ok and _size(r)[1] == 'fail'

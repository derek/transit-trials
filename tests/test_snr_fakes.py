"""tools/snr_fakes.py sizes fake planets to a star's noise (measurement only). These check the planned strength
matches the planted dip and that a star without a size is refused, never guessed as the Sun."""
import os, sys
import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import snr_fakes
from transit import inject, periodic


def _flat(seed=1, noise=8e-4):
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.arange(0, 27, 2 / 1440), np.arange(60, 87, 2 / 1440)])
    return dict(t=t, f=1 + rng.normal(0, noise, len(t)), q=np.zeros(len(t), int), e=np.full(len(t), noise))


def test_planned_snr_matches_planted_dip():
    L, star = _flat(), dict(rad=0.8, mass=0.8)
    pre = periodic.prep(L, star=star)
    for seed in range(5):
        kw, info = snr_fakes.draw(L, star, np.random.default_rng(seed), prepped=pre)
        got = snr_fakes.expected_snr(L, star, kw, prepped=pre)
        assert 0.75 < got / info['planned_snr'] < 1.35, (got, info)
        assert kw['P'] <= periodic.max_period(pre[0]) and info['rp_re'] > 0


def test_star_without_radius_is_refused():
    """Go-red: no TIC radius must not fall back to the Sun (batches 1-4 did, on giants and white dwarfs)."""
    with pytest.raises(ValueError, match='no TIC radius'):
        snr_fakes.draw(_flat(), dict(rad=float('nan'), mass=1.0), np.random.default_rng(0))

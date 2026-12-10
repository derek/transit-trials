"""The scorecard scores the cutoff files of a DIPLO config, not the newest file in calibration/ (10 Dec 2026).

A change that ships `default: off` (the exam ladder) adds a newer cutoff file that a bare `quick` does not use; scoring
the newest file put such a change (Peel, periodic_gates_v12) on the "before" side of every later pull request."""
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import scorecard as sc  # noqa: E402

config = pytest.importorskip('transit.config')


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    monkeypatch.delenv(sc.CONFIG_ENV, raising=False)
    monkeypatch.delenv('DIPLO_PEEL', raising=False)
    sc.__dict__.pop('_GIANT', None)
    yield
    sc.__dict__.pop('_GIANT', None)


def _off_versions():
    out = []
    for v in config.shipped().get('quick', []):
        path = os.path.join(config.SHIPPED, f'quick_v{v}.yaml')
        if config._default_off(path):
            out.append(v)
    return out


def test_bare_scores_the_default_config():
    c = config.load('quick')
    assert sc.current_periodic_cal()['version'] == c.periodic_cutoffs[1]
    assert sc.current_deep_cal()['version'] == int(re.search(r'_v(\d+)', c.deep_cutoffs).group(1))
    assert sc._giant_cal()['version'] == c.giant_cutoffs[1]


def test_a_default_off_config_is_not_scored_unless_asked(monkeypatch):
    off = [v for v in _off_versions() if config.load(f'quick@{v}').periodic_cutoffs[1] > config.load('quick').periodic_cutoffs[1]]
    if not off:
        pytest.skip('no switched-off quick config has a newer periodic file than the default one')
    bare = sc.current_periodic_cal()['version']
    assert bare == config.load('quick').periodic_cutoffs[1]
    monkeypatch.setenv(sc.CONFIG_ENV, f'quick@{off[-1]}')
    assert sc.current_periodic_cal()['version'] == config.load(f'quick@{off[-1]}').periodic_cutoffs[1] > bare


def test_named_config_picks_its_own_files(monkeypatch):
    v = config.shipped()['quick'][-1]
    monkeypatch.setenv(sc.CONFIG_ENV, f'quick@{v}')
    c = config.load(f'quick@{v}')
    assert sc.current_periodic_cal()['version'] == c.periodic_cutoffs[1]
    assert sc.current_deep_cal()['version'] == int(re.search(r'_v(\d+)', c.deep_cutoffs).group(1))

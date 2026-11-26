"""Plant fake transits in real light curves, to measure what the search + gates recover.

    L2 = inject.single(L, tc, dur_h, depth)          # one trapezoid dip (15% ingress/egress per side)
    L2 = inject.periodic(L, P, t0, dur_h, depth)      # repeating trapezoid dips
    inject.random_good_time(L, rng)                   # a time with good data, for planting

Injections multiply the flux (no limb darkening). Rows go in the verdicts table with data_kind='injected'.
"""
import numpy as np

from . import data as _data


def _profile(x, ing=0.15):
    """x = |t - tc| / (dur/2). 1 inside, linear ingress/egress over `ing` of the duration on each side."""
    return np.clip((1 - x) / (2 * ing), 0, 1)


def single(L, tc, dur_h, depth):
    L2 = dict(L)
    x = np.abs(L['t'] - tc) / (dur_h / 48.)
    L2['f'] = L['f'] * (1 - depth * _profile(x))
    return L2


def periodic(L, P, t0, dur_h, depth):
    L2 = dict(L)
    ph = ((L['t'] - t0) / P + 0.5) % 1 - 0.5
    x = np.abs(ph * P) / (dur_h / 48.)
    L2['f'] = L['f'] * (1 - depth * _profile(x))
    return L2


def random_good_time(L, rng, edge=0.0):
    g = np.where(_data.good(L))[0]
    return float(L['t'][rng.choice(g)])

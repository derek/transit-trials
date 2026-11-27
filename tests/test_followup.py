"""Amateur follow-up selection (tools/transit/followup.py, calibration/followup_v1.yaml).

Known values come from ExoClock III's own model; go-red cases must each be refused; missing input is
never 'yes'."""
import math
import numpy as np
import pandas as pd
import pytest
from transit import followup as fu


def test_exoclock_known_value():
    # R = 12, 1% deep, 3 h: S/N 6 needs about a 6.7-inch telescope (derived from ExoClock eq. C7)
    assert fu.min_aperture_inch(12, 0.01, 3) == pytest.approx(6.72, abs=0.02)
    # S/N grows linearly with aperture and depth
    a = fu.ground_snr(12, 0.01, 3, d_inch=12)
    assert fu.ground_snr(12, 0.01, 3, d_inch=24) == pytest.approx(2 * a)
    assert fu.ground_snr(12, 0.005, 3, d_inch=12) == pytest.approx(a / 2)


def test_good_target_passes():
    r = fu.signal(10.5, 8000, 3.0)
    assert r['ok'] is True and r['snr'] > 6 and r['reasons'] == []


@pytest.mark.parametrize('tmag,depth,dur,why', [
    (14.0, 8000, 3.0, 'fainter'),      # too faint
    (10.5, 1500, 3.0, 'shallower'),    # too shallow
    (10.5, 8000, 8.0, 'longer'),       # no night fits it
    (12.4, 3100, 2.0, 'ground S/N'),   # passes the simple cuts but too weak for a 12-inch telescope
])
def test_go_red(tmag, depth, dur, why):
    r = fu.signal(tmag, depth, dur)
    assert r['ok'] is False and any(why in x for x in r['reasons'])


@pytest.mark.parametrize('tmag,depth,dur', [(None, 8000, 3.0), (10.5, None, 3.0), (10.5, 8000, None),
                                            (float('nan'), 8000, 3.0), (10.5, 0, 3.0), (10.5, 8000, 0)])
def test_missing_is_unmeasured(tmag, depth, dur):
    r = fu.signal(tmag, depth, dur)
    assert r['ok'] is None


def test_star_filter():
    df = pd.DataFrame({'tmag': [9.0, 12.5, 12.6, np.nan], 'dec': [10.0, -45.0, 0.0, 0.0]})
    assert fu.stars(df).tolist() == [True, True, False, False]
    assert fu.stars(df, northern=True).tolist() == [True, False, False, False]

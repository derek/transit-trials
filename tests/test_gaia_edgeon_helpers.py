"""Helper rules of the hourly Gaia edge-on eclipse hunts (tools/gaia_edgeon/helpers.py). Offline: VizieR is faked.
Each rule goes red once on purpose; an unreadable list is UNMEASURED, never 'not in the list'."""
import os, sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools', 'gaia_edgeon'))
import helpers as h  # noqa: E402

T10K_HEAD = 'recno\tTIC\tRAJ2000\tDEJ2000\tTmag\tPer\tDepth-pri\n \t \tdeg\tdeg\tmag\td\t10-3\n--\t--\t--\t--\t--\t--\t--\n'
T10K_ROW = '  1\t 309706522\t125.3\t+49.75\t12.6\t13.220066\t269\n'
SW_HEAD = '_r\trecno\tSWASP\tPer\tFlag\tFfollowup\narcsec\t \t \td\t \t \n----\t--\t--\t--\t--\t--\n'
SW_ROW = '0.33\t425\t1SWASP J080948.78+463005.9\t2.391\tEB\tSB1\n'
EMPTY = '#\n# VizieR Astronomical Server\n#\n'


class R:
    def __init__(self, text, status=200): self.text, self.status_code = text, status


def fake(tables, down=()):
    """tables: {source: text}; mirrors named in `down` answer with an HTML error page."""
    def get(url, params, timeout):
        name = 'Harvard' if 'harvard' in url else 'Strasbourg'
        if name in down: return R('<!doctype html><html>404</html>', 404)
        return R(tables[params['-source']])
    return get


def test_parse_skips_units_and_dash_rows():
    rows = h.parse_tsv('# c\n' + T10K_HEAD + T10K_ROW)
    assert len(rows) == 1 and rows[0]['TIC'] == '309706522' and rows[0]['Per'] == '13.220066'


def test_parse_no_rows_is_empty_but_html_is_an_error():
    assert h.parse_tsv(EMPTY) == []
    with pytest.raises(ValueError): h.parse_tsv('<!doctype html><html></html>')


def test_known_by_tic_not_by_period():
    out = h.known_eb_lists(309706522, 125.3, 49.75, get=fake({h.T10K: T10K_HEAD + T10K_ROW, h.SWASP: EMPTY}))
    assert '309706522' in out['tess10k'] and out['swasp'] == '' and out['xmatch_status'] == 'measured'


def test_known_swasp_by_position():
    out = h.known_eb_lists(407586428, 122.45, 46.5, get=fake({h.T10K: EMPTY, h.SWASP: SW_HEAD + SW_ROW}))
    assert 'flag EB/SB1' in out['swasp'] and out['tess10k'] == ''


def test_clean_star_is_in_neither_list():
    out = h.known_eb_lists(1, 10.0, 10.0, get=fake({h.T10K: EMPTY, h.SWASP: EMPTY}))
    assert out['tess10k'] == '' and out['swasp'] == '' and out['xmatch_status'] == 'measured'


def test_second_mirror_is_used_and_named():
    out = h.known_eb_lists(309706522, 125.3, 49.75, get=fake({h.T10K: T10K_HEAD + T10K_ROW, h.SWASP: EMPTY}, down=('Harvard',)))
    assert out['xmatch_source'] == 'Strasbourg' and out['tess10k']


def test_no_mirror_answering_is_unmeasured_never_a_pass():
    out = h.known_eb_lists(1, 10.0, 10.0, get=fake({}, down=('Harvard', 'Strasbourg')))
    assert out['xmatch_status'].startswith('UNMEASURED') and out['tess10k'] == '' and out['swasp'] == ''


def test_proper_motion_moves_position_back_to_j2000():
    ra, dec = h.j2000(100.0, 0.0, 1000.0, -1000.0)
    assert dec == pytest.approx(0.0 + 1000.0 * 17.5 / 3.6e6) and ra == pytest.approx(100.0 - 1000.0 * 17.5 / 3.6e6)
    assert h.j2000(100.0, 0.0, np.nan, None) == (100.0, 0.0)


def test_triage_old_cases_unchanged():
    assert h.passes_triage(0.007, 0.3, 30, 28, 5)            # flipped copy shows nothing: passes as before
    assert not h.passes_triage(0.2, 0.3, 30, 5, 5)           # real dip may be chance
    assert not h.passes_triage(0.007, 0.3, 30, 5, 2)         # fewer than 3 eclipses


def test_triage_flipped_peak_as_strong_as_real_still_fails():
    assert not h.passes_triage(0.007, 0.007, 33.0, 30.0, 7)   # TIC 115323006 style: flipped ~ real
    assert not h.passes_triage(0.007, 0.007, 24.5, 22.7, 5)
    assert not h.passes_triage(0.007, 0.007, 10.4, 14.8, 5)   # flipped stronger than real


def test_triage_clearly_weaker_flipped_peak_passes_and_limit_is_half():
    assert h.passes_triage(0.007, 0.007, 246.0, 42.6, 47)     # real eclipsing pair with a secondary
    assert h.passes_triage(0.007, 0.007, 40.0, 20.0, 5)
    assert not h.passes_triage(0.007, 0.007, 40.0, 20.1, 5)


def test_triage_missing_numbers_never_pass():
    assert not h.passes_triage(0.007, float('nan'), 30, 5, 5)
    assert not h.passes_triage(0.007, 0.007, float('nan'), 5, 5)

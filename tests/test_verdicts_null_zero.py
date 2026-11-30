"""Go-red test: an upside-down (inverted) verdict run whose search rows are all 0 is refused (tools/verdicts.py).

TTS-0072 (29 Nov 2026) read its run label "null" back as a missing value, so every upside-down row came out
empty (value 0) and nothing noticed. The check must fail on that run and pass on a normal one."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import verdicts as vd  # noqa: E402


def _rows(values, kind='inverted', test='search.ses'):
    return [dict(data_kind=kind, test=test, value=v, outcome='fail') for v in values]


def test_all_zero_null_is_refused():
    # the TTS-0072 bug: 400 stars, every upside-down search row 0
    with pytest.raises(vd.AllZeroNullError):
        vd.check_null_not_all_zero(_rows([0.0] * 400))


def test_normal_null_passes():
    vd.check_null_not_all_zero(_rows([0.0] * 390 + [8.3] * 10))


def test_real_runs_and_unmeasured_rows_are_not_counted():
    vd.check_null_not_all_zero(_rows([0.0] * 50, kind='real'))
    rows = [dict(data_kind='inverted', test='search.ses', value=None, outcome='unmeasured')] * 50
    vd.check_null_not_all_zero(rows)
    vd.check_null_not_all_zero(_rows([0.0] * (vd.NULL_ZERO_MIN_ROWS - 1)))     # too few rows to judge


def test_tally_spans_flushes_and_allow_override():
    t = [0, 0]
    vd.check_null_not_all_zero(_rows([0.0] * 5), t)
    with pytest.raises(vd.AllZeroNullError):
        vd.check_null_not_all_zero(_rows([0.0] * 5), t)
    vd.check_null_not_all_zero(_rows([0.0] * 50), allow=True)


def test_run_flush_refuses_before_writing(tmp_path, monkeypatch):
    monkeypatch.setattr(vd, 'RUNS', str(tmp_path))
    run = vd.Run(sample='go-red-null', code_version='test', data_kind='inverted', run_id='go-red-null')
    for i in range(20):
        run.add(1000 + i, 'search.ses', 'fail', value=0.0, threshold='> 30')
    with pytest.raises(vd.AllZeroNullError):
        run.flush()
    assert not any(tmp_path.iterdir())

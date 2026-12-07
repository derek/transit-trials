"""The pin-bump bot (tools/diplo_pin_bump.py): which version it moves to, and how it records the scorecard."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import diplo_pin_bump as pb  # noqa: E402

README = """| Metric | [0.3.0](u3) | [0.4.0](u4) |
| --- | ---: | ---: |
| `toi_signals_pass` | 10 | 10 |
| `deep_must_pass` | 2 | 2 |

Run dates: 0.3.0 2026-12-02, 0.4.0 2026-12-02 (run on the branch). 0.2.1 note.
"""


def test_moves_only_to_a_newer_official_release_below_1_0():
    rel = ['0.3.0', '0.4.0', '0.5.0rc1', '0.5.0', '0.6.0rc1', '1.0.0']
    assert pb.next_version('0.4.0', rel) == '0.5.0'
    assert pb.next_version('0.5.0', rel) is None          # a release candidate or 1.0 is never picked
    assert pb.next_version('0.4.0', ['0.4.0', '0.5.0rc1']) is None
    assert pb.next_version('0.4.0', ['0.10.0', '0.9.0']) == '0.10.0'


def test_pin_line():
    text = 'numpy\ndiplo[leo]==0.4.0   # the toolkit\n'
    assert pb.pinned(text) == '0.4.0'
    assert pb.set_pin(text, '0.5.0') == 'numpy\ndiplo[leo]==0.5.0   # the toolkit\n'


def test_readme_column():
    out = pb.add_readme_column(README, '0.5.0', 'u5', dict(toi_signals_pass=11, deep_must_pass=2, new_metric=7), 'today')
    lines = out.split('\n')
    assert lines[0].endswith('| [0.5.0](u5) |') and lines[1].endswith(' ---: | ---: |')
    assert lines[2] == '| `toi_signals_pass` | 10 | 10 | 11 |'
    assert lines[4] == '| `new_metric` | | | 7 |'
    assert 'Run dates: 0.3.0 2026-12-02, 0.4.0 2026-12-02 (run on the branch), 0.5.0 today. 0.2.1 note.' in out
    assert pb.add_readme_column(out, '0.5.0', 'u5', {}, 'x') == out    # recorded once


def test_motivated_by(tmp_path):
    p = tmp_path / 'x.yaml'
    p.write_text('version: 9\nmotivated_by: TTS-0056\n')
    assert pb.motivated_by(str(p)) == 'TTS-0056'
    p.write_text('version: 9\nmotivated_by: null\n')
    assert pb.motivated_by(str(p)) is None


def test_mirrored_data(tmp_path):
    d, t = tmp_path / 'diplo', tmp_path / 'tt'
    for root in (d, t):
        (root / 'tests/data/single_dip/scripts').mkdir(parents=True)
    (d / 'tests/data/single_dip/replay.csv.gz').write_bytes(b'new')
    (t / 'tests/data/single_dip/replay.csv.gz').write_bytes(b'old')
    (d / 'tests/data/single_dip/control_coverage.csv').write_text('a\n')
    (d / 'tests/data/single_dip/same.csv').write_text('x\n')
    (t / 'tests/data/single_dip/same.csv').write_text('x\n')
    (d / 'tests/data/single_dip/scripts/build.py').write_text('code')   # scripts are not data
    assert pb.mirrored_data(str(d), str(t)) == ['tests/data/single_dip/control_coverage.csv',
                                                'tests/data/single_dip/replay.csv.gz']


def test_nudge_starts_only_when_behind_and_nothing_is_on_the_way():
    d = pb.nudge_decision
    assert d('', set(), 0)[0] is False                # pin is newest
    assert d('0.10.0', {'0.10.0'}, 0)[0] is False     # its bump is already open
    assert d('0.10.0', set(), 1)[0] is False          # a run is already going
    assert d('0.10.0', {'0.9.0'}, 0)[0] is True       # an older open bump is superseded by the workflow
    assert d('0.10.0', set(), 0)[0] is True

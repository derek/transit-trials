"""tools/diplo_compare.py: the case-by-case check that DIPLO gives the Transit Trials toolkit's answers."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import diplo_compare as dc                                          # noqa: E402


def _res(tier='Vetted', odd='pass', snr=74.2):
    return dict(result=tier, signals=[dict(checks=[dict(test='vet.odd_even', outcome=odd, value=0.5),
                                                   dict(test='vet.snr', outcome='pass', value=snr)])])


def test_identical_runs_are_the_same():
    r = dc.compare(_res(), _res())
    assert r['status'] == 'same' and not r['outcome_diffs'] and not r['number_diffs']


def test_a_flipped_test_is_caught_even_with_the_same_tier():
    r = dc.compare(_res(odd='pass'), _res(odd='fail'))
    assert r['status'] == 'differs'
    assert r['outcome_diffs'] == [dict(test='vet.odd_even', tt='pass', dp='fail')]


def test_a_different_tier_is_caught():
    assert dc.compare(_res('Vetted'), _res('Weak candidate'))['status'] == 'differs'


def test_a_changed_number_is_listed_but_does_not_change_the_verdict_check():
    r = dc.compare(_res(snr=74.2), _res(snr=74.3))
    assert r['status'] == 'same' and r['number_diffs'][0]['test'] == 'vet.snr'


def test_a_missing_run_is_not_measured_never_same():
    for tt, dp in ((None, _res()), (_res(), None), (None, None)):
        assert dc.compare(tt, dp)['status'] == 'not measured'


def test_summary_fails_unless_every_case_is_the_same(tmp_path):
    files = []
    for i, (tt, dp) in enumerate(((_res(), _res()), (_res(), None))):
        r = dc.compare(tt, dp); r.update(case=f'TTC-{i}', name='x')
        p = tmp_path / f'{i}.json'; p.write_text(json.dumps(r)); files.append(str(p))
    assert dc.main(['summary'] + files) == 1
    assert dc.main(['summary', files[0]]) == 0


def test_a_case_with_no_comparison_file_counts_as_not_measured(tmp_path, capsys):
    r = dc.compare(_res(), _res()); r.update(case='TTC-0001', name='a')
    p = tmp_path / 'a.json'; p.write_text(json.dumps(r))
    exp = tmp_path / 'e.csv'; exp.write_text('case,tic,period_d,name\nTTC-0001,1,1.0,a\nTTC-0002,2,2.0,b\n')
    assert dc.main(['summary', str(p), '--expect', str(exp)]) == 1
    assert 'TTC-0002' in capsys.readouterr().out
    assert dc.main(['summary', '--expect', str(exp)]) == 1


def test_summary_names_the_two_runs(tmp_path, capsys):
    r = dc.compare(_res(), _res()); r.update(case='TTC-0001', name='a')
    p = tmp_path / 'a.json'; p.write_text(json.dumps(r))
    assert dc.main(['summary', str(p), '--names', 'DIPLO 0.1.0 (pinned)', 'DIPLO next-0.2']) == 0
    assert '| Case | DIPLO 0.1.0 (pinned) | DIPLO next-0.2 |' in capsys.readouterr().out

"""Fresh blind set E (searches/TTS-0231): its scoring script reports never-named, lightly touched and development-half
stars apart, scores only the named group, and keeps per-star lines in the sealed folder."""
import csv, hashlib, importlib.util, json, os, sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_set_e_scoring_reports_sources_apart_and_scores_only_the_named_group(tmp_path, monkeypatch, capsys):
    m = _load(os.path.join(HERE, '..', 'searches', 'TTS-0231', 'scripts', 'score.py'), 'score_e')
    root, folder = tmp_path / 'FBS', tmp_path / 'folder'
    (root / 'sealed').mkdir(parents=True)
    (folder / 'prereg').mkdir(parents=True)
    spec = [('giant_light', 'light', True), ('giant_dev', 'dev_half', True), ('giant', 'fresh', False),
            ('small_light', 'light', True), ('multi_dev', 'dev_half', False), ('oversize_light', 'light', True)]
    stars = [dict(blind_id=f'X-{i:03d}', tic=i, toi=f'{i}.01', label='planet' if i % 2 else 'false_positive', stratum=st,
                  source=src, lightly_touched=lt, size_group='giant', deepest_on_star=True, n_signals_on_star=1, n_ffi=2,
                  big_star=False, long_transit=False, other_signals=[]) for i, (st, src, lt) in enumerate(spec)]
    key = root / 'sealed' / 'answer_key.json'
    key.write_text(json.dumps(dict(stars=stars)))
    plan = tmp_path / 'plan.md'
    plan.write_text('Groups graded: giant\n')
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    (folder / 'prereg' / 'HASHES.txt').write_text(f'{sha(key)}  answer_key.json\n')
    (folder / 'prereg' / 'GRADING_PLANS.csv').write_text(f'release,plan_sha256,registered_utc\nr,{sha(plan)},now\n')
    calls = tmp_path / 'calls.csv'
    with open(calls, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['blind_id', 'call', 'first_failed_gate', 'other_signals_kept'])
        for s in stars:
            w.writerow([s['blind_id'], 'kept', '', 0])
    monkeypatch.setattr(m, 'KEY', str(key))
    monkeypatch.setattr(m, 'ROOT', str(root))
    monkeypatch.setattr(m, 'FOLDER', str(folder))
    monkeypatch.setattr(sys, 'argv', ['score.py', '--release', 'r', '--groups', 'giant', '--mode', 'search',
                                      '--results', str(calls), '--plan', str(plan)])
    m.main()
    assert 'X-00' not in capsys.readouterr().out                           # totals only
    now = json.load(open(root / 'graded' / 'r-giant-search' / 'totals.json'))['now']
    assert now['group/planet']['n'] == 2 and now['group/false_positive']['n'] == 2    # giant, oversize strata only (+_light/_dev)
    assert now['light/planet']['n'] == 1 and now['dev_half/planet']['n'] == 1 and now['fresh/false_positive']['n'] == 1
    assert now['tag:lightly_touched/planet']['n'] == 2                     # lightly touched, development half included
    assert 'multi/planet' not in now and 'small/planet' not in now         # other groups are not scored


def test_set_e_refuses_a_group_not_in_its_rules(monkeypatch):
    m = _load(os.path.join(HERE, '..', 'searches', 'TTS-0231', 'scripts', 'score.py'), 'score_e2')
    monkeypatch.setattr(sys, 'argv', ['score.py', '--release', 'r', '--groups', 'single', '--mode', 'search',
                                      '--results', 'x', '--plan', 'y'])
    with pytest.raises(SystemExit):
        m.main()

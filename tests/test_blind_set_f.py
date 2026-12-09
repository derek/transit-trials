"""Fresh blind set F (searches/TTS-0271, Kepler): its scoring script reads set F's key layout (a dict by blind id),
scores only the named group, prints totals only, reports false positives by the Kepler team's reason, keeps per-star
lines in the sealed folder, and refuses a plan that was not registered. Made-up keys only, never the sealed one."""
import csv, hashlib, importlib.util, json, os, sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
SCORE = os.path.join(HERE, '..', 'searches', 'TTS-0271', 'scripts', 'score.py')


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCORE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _setup(tmp_path, monkeypatch, m, register=True):
    root, folder = tmp_path / 'FBS', tmp_path / 'folder'
    (root / 'sealed').mkdir(parents=True)
    (folder / 'prereg').mkdir(parents=True)
    spec = [('small', 'planet', None, 2.0), ('mid', 'false_positive', 'eclipse', 6.0), ('small', 'false_positive', 'centroid', 3.0),
            ('giant', 'planet', None, 12.0), ('multi', 'planet', None, 2.5), ('oversize', 'false_positive', 'eclipse', 30.0)]
    group = dict(small='small', mid='small', giant='giant', oversize='giant', multi='multi')
    key = {f'Y-{i:03d}': dict(kepid=1000 + i, group=group[st], label=lab, stratum=st, fp_reason=fp, kepoi_name=f'K{i:05d}.01',
                              koi_model_snr=20.0, koi_prad=r, koi_count=3 if st == 'multi' else 1)
           for i, (st, lab, fp, r) in enumerate(spec)}
    kp = root / 'sealed' / 'answer_key.json'
    kp.write_text(json.dumps(key))
    plan = tmp_path / 'plan.md'
    plan.write_text('Groups graded: small\n')
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    (folder / 'prereg' / 'HASHES.txt').write_text(f'# comment\n{sha(kp)}  answer_key.json\n')
    reg = f'r,{sha(plan)},now\n' if register else ''
    (folder / 'prereg' / 'GRADING_PLANS.csv').write_text('release,plan_sha256,registered_utc\n' + reg)
    calls, before = tmp_path / 'calls.csv', tmp_path / 'before.csv'
    for path, kept in ((calls, set(key)), (before, {'Y-001'})):
        with open(path, 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['blind_id', 'call', 'first_failed_gate', 'other_signals_kept', 'tier'])
            for b in key:
                w.writerow([b, 'kept' if b in kept else 'ruled_out', '', 0, 'not_measured' if b in kept else ''])
    monkeypatch.setattr(m, 'KEY', str(kp))
    monkeypatch.setattr(m, 'ROOT', str(root))
    monkeypatch.setattr(m, 'FOLDER', str(folder))
    monkeypatch.setattr(sys, 'argv', ['score.py', '--release', 'r', '--groups', 'small', '--mode', 'search',
                                      '--results', str(calls), '--before', str(before), '--plan', str(plan)])
    return root


def test_set_f_scores_only_the_named_group_with_totals_only(tmp_path, monkeypatch, capsys):
    m = _load('score_f')
    root = _setup(tmp_path, monkeypatch, m)
    m.main()
    out = capsys.readouterr().out
    assert 'Y-00' not in out and 'K0000' not in out                        # totals only, no star named
    t = json.load(open(root / 'graded' / 'r-small-search' / 'totals.json'))
    now = t['now']
    assert now['group/planet']['n'] == 1 and now['group/false_positive']['n'] == 2      # strata small and mid only
    assert now['fp:eclipse/false_positive']['n'] == 1 and now['fp:centroid/false_positive']['n'] == 1
    assert 'giant/planet' not in now and 'multi/planet' not in now and 'oversize/false_positive' not in now
    assert now['group/false_positive']['kept_tiers'] == {'not_measured': 2}
    f = t['flipped_counts']['group/false_positive']
    assert f['newly_kept'] == 1 and f['no_longer_kept'] == 0               # Y-001 kept on both lines, Y-002 newly kept
    assert t['grade_number'] == 1
    sealed = os.listdir(root / 'sealed' / 'per_star')
    assert len(sealed) == 1 and not os.path.exists(root / 'graded' / 'r-small-search' / 'per_star.csv')


def test_set_f_refuses_an_unregistered_plan(tmp_path, monkeypatch):
    m = _load('score_f2')
    _setup(tmp_path, monkeypatch, m, register=False)
    with pytest.raises(SystemExit):
        m.main()


def test_set_f_refuses_a_key_that_does_not_match_its_hash(tmp_path, monkeypatch):
    m = _load('score_f3')
    root = _setup(tmp_path, monkeypatch, m)
    (root / 'sealed' / 'answer_key.json').write_text('{}')
    with pytest.raises(SystemExit):
        m.main()

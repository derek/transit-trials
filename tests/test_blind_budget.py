"""Reusable grading of sealed blind sets (tools/blind_budget.py): the budget, the sealed per-star files and
retirement each refuse once on purpose."""
import json, os, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import blind_budget as bb


def grade(root, release, slot):
    k, done, per_star = bb.admit(root, release, slot)
    os.makedirs(done, exist_ok=True)
    group, _, mode = slot.rpartition('-')
    json.dump(dict(release=release, groups=group or None, mode=mode), open(os.path.join(done, 'totals.json'), 'w'))
    os.makedirs(os.path.dirname(per_star), exist_ok=True)
    open(per_star, 'w').write('blind_id,call\n')
    return k, done, per_star


def test_budget_counts_every_grade_and_then_refuses(tmp_path):
    root = str(tmp_path)
    for i in range(bb.BUDGET):
        k, done, per_star = grade(root, f'r{i}', 'single-search')
        assert k == i + 1
        assert '/sealed/per_star/' in per_star and '/graded/' in done
        assert not os.path.exists(os.path.join(done, 'per_star.csv'))      # nothing per-star where people read
    with pytest.raises(SystemExit, match='has used its 10 grades'):
        bb.admit(root, 'one-too-many', 'single-search')
    assert bb.admit(root, 'r0', 'single-given')[0] == 1                    # another mode has its own budget
    assert bb.admit(root, 'r0', 'multi-search')[0] == 1                    # and so has another group


def test_same_release_graded_twice_counts_twice(tmp_path):
    root = str(tmp_path)
    grade(root, 'lifeboat', 'single-search')
    k, done, _ = grade(root, 'lifeboat', 'single-search')
    assert k == 2 and done.endswith('lifeboat-single-search-g2')
    assert len(bb.grades(root, 'single-search')) == 2


def test_retired_slot_is_never_graded_again(tmp_path):
    root = str(tmp_path)
    grade(root, 'a', 'given')                                               # a set with no groups: slot = mode
    bb.retire(root, 'given', 'per-star results opened')
    with pytest.raises(SystemExit, match='retired'):
        bb.admit(root, 'b', 'given')
    with pytest.raises(SystemExit, match='already retired'):
        bb.retire(root, 'given', 'again')
    assert bb.admit(root, 'b', 'search')[0] == 1
    assert bb.status(root)['given'] == dict(used=1, budget=bb.BUDGET, retired='per-star results opened')


def test_old_per_star_files_are_moved_to_the_sealed_folder(tmp_path):
    root = str(tmp_path)
    old = tmp_path / 'graded' / 'lifeboat-single-search'
    old.mkdir(parents=True)
    (old / 'totals.json').write_text(json.dumps(dict(groups='single', mode='search')))
    (old / 'per_star.csv').write_text('blind_id,call\n')
    k, _, _ = bb.admit(root, 'next', 'single-search')
    assert k == 2                                                           # the old grade counts against the budget
    assert not (old / 'per_star.csv').exists()
    assert (tmp_path / 'sealed' / 'per_star' / 'lifeboat-single-search.csv').exists()


def _load(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_set_d_scoring_script_seals_per_star_and_stops_at_the_budget(tmp_path, monkeypatch, capsys):
    """The real scoring script of set D on a made-up key: totals come out, per-star lines land only in the sealed
    folder, and the eleventh grade of one group and mode is refused."""
    import csv, hashlib
    here = os.path.join(os.path.dirname(__file__), '..', 'searches', 'TTS-0228', 'scripts', 'score.py')
    m = _load(here, 'score_d')
    root, folder = tmp_path / 'FBS', tmp_path / 'folder'
    (root / 'sealed').mkdir(parents=True)
    (folder / 'prereg').mkdir(parents=True)
    stars = [dict(blind_id=f'X-{i:03d}', tic=i, toi=f'{i}.01', label='planet' if i % 2 else 'false_positive',
                  stratum='giant' if i < 6 else 'multi', source='fresh', size_group='giant', deepest_on_star=True,
                  n_signals_on_star=1, n_ffi=2, big_star=False, long_transit=False, other_signals=[]) for i in range(8)]
    key = root / 'sealed' / 'answer_key.json'
    key.write_text(json.dumps(dict(stars=stars)))
    plan = tmp_path / 'plan.md'
    plan.write_text('Groups graded: single\n')
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    (folder / 'prereg' / 'HASHES.txt').write_text(f'{sha(key)}  answer_key.json\n')
    (folder / 'prereg' / 'GRADING_PLANS.csv').write_text(f'release,plan_sha256,registered_utc\nr,{sha(plan)},now\n')
    calls = tmp_path / 'calls.csv'
    with open(calls, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['blind_id', 'call', 'first_failed_gate', 'other_signals_kept', 'tier'])
        for s in stars:
            w.writerow([s['blind_id'], 'kept', '', 0, 'vetted' if s['label'] == 'planet' else ''])
    monkeypatch.setattr(m, 'KEY', str(key))
    monkeypatch.setattr(m, 'ROOT', str(root))
    monkeypatch.setattr(m, 'FOLDER', str(folder))
    argv = ['score.py', '--release', 'r', '--groups', 'single', '--mode', 'search', '--results', str(calls), '--plan', str(plan)]
    for i in range(bb.BUDGET):
        monkeypatch.setattr(sys, 'argv', argv)
        m.main()
    out = capsys.readouterr().out
    assert '"grade_number": 10' in out and 'X-00' not in out                # totals only: no star is ever printed
    last = json.load(open(root / 'graded' / 'r-single-search-g10' / 'totals.json'))['now']
    assert last['group/planet']['kept_tiers'] == {'vetted': 3}              # the label-blind TRICERATOPS count
    assert last['group/false_positive']['kept_tiers'] == {'not_measured': 3}   # an empty tier is never a pass
    graded = [os.path.join(dp, f) for dp, _, fn in os.walk(root / 'graded') for f in fn]
    assert len(graded) == bb.BUDGET and all(f.endswith('totals.json') for f in graded)
    assert len(os.listdir(root / 'sealed' / 'per_star')) == bb.BUDGET
    monkeypatch.setattr(sys, 'argv', argv)
    with pytest.raises(SystemExit, match='has used its 10 grades'):
        m.main()

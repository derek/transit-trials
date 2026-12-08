"""Search-number reservation (tools/tts_reserve.py): collisions are refused, numbers never repeat."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tts_reserve as tr  # noqa: E402


def git(cwd, *a):
    subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=cwd, check=True,
                   capture_output=True)


def make_repo(tmp_path):
    bare = tmp_path / 'origin.git'
    work = tmp_path / 'work'
    subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(bare)], check=True)
    work.mkdir()
    git(work, 'init', '-q', '-b', 'main')
    (work / 'searches' / 'TTS-0009').mkdir(parents=True)
    (work / 'searches' / 'TTS-0009' / 'README.md').write_text('x')
    (work / 'site' / 'content').mkdir(parents=True)
    (work / 'site' / 'content' / 'runs.yaml').write_text('- {id: a, number: TTS-0011}\n')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'init')
    git(work, 'remote', 'add', 'origin', str(bare))
    git(work, 'push', '-q', 'origin', 'main')
    return work


def test_two_reservations_get_different_numbers(tmp_path):
    work = make_repo(tmp_path)
    a = tr.reserve('s1', root=str(work))
    b = tr.reserve('s2', root=str(work))
    assert (a, b) == ('TTS-0012', 'TTS-0013')       # runs.yaml's 0011 counts even without a folder


def test_taken_branch_is_refused_and_next_is_tried(tmp_path, monkeypatch):
    work = make_repo(tmp_path)
    # a rival reserves 0012 right after we looked: our first push must lose, the retry takes 0013
    calls = {'n': 0}
    real = tr.reserved_numbers

    def stale(remote='origin', root=None):
        calls['n'] += 1
        return [] if calls['n'] == 1 else real(remote, root)
    tr.reserve('rival', root=str(work))
    monkeypatch.setattr(tr, 'reserved_numbers', stale)
    assert tr.reserve('me', root=str(work)) == 'TTS-0013'


def test_check_flags_main_collision_and_open_pr(tmp_path):
    work = make_repo(tmp_path)
    git(work, 'checkout', '-q', '-b', 'feat')
    (work / 'searches' / 'TTS-0009' / 'NEW.md').write_text('collides with a folder main has')
    (work / 'searches' / 'TTS-0020').mkdir()
    (work / 'searches' / 'TTS-0020' / 'README.md').write_text('y')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'x')
    probs = tr.check('origin/main', root=str(work), prs={77: {'TTS-0020'}})
    # TTS-0009 only had a file added inside an existing folder (a report, say): not a new search number
    assert not any('TTS-0009' in p for p in probs)
    assert any('TTS-0020' in p and '#77' in p for p in probs)
    assert not any('TTS-0011' in p for p in probs)


def test_check_passes_for_a_fresh_reserved_number(tmp_path):
    work = make_repo(tmp_path)
    git(work, 'checkout', '-q', '-b', 'feat')
    (work / 'searches' / 'TTS-0012').mkdir()
    (work / 'searches' / 'TTS-0012' / 'README.md').write_text('y')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'x')
    assert tr.check('origin/main', root=str(work), prs={}) == []


def test_a_new_readme_in_a_number_main_already_has_is_a_collision(tmp_path):
    work = make_repo(tmp_path)
    git(work, 'checkout', '-q', '-b', 'feat')
    (work / 'searches' / 'TTS-0011').mkdir()          # main's runs.yaml already uses TTS-0011
    (work / 'searches' / 'TTS-0011' / 'README.md').write_text('y')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'x')
    assert any('TTS-0011' in p for p in tr.check('origin/main', root=str(work), prs={}))

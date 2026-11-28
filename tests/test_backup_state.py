"""The nightly backup (tools/backup_state.py) must copy the live files and must never put private things in the public repo."""
import gzip
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import backup_state as bs  # noqa: E402


def _project(tmp_path):
    p = tmp_path / 'project'
    (p / 'hourly-searches').mkdir(parents=True)
    (p / 'hourly-searches' / 'LEDGER.md').write_text('# ledger\n- line 1\n')
    (p / 'hourly-searches' / 'RUNNING').write_text('lock\n')
    (p / 'shared-data' / 'verdicts' / 'runs' / 'r1').mkdir(parents=True)
    with gzip.open(p / 'shared-data' / 'verdicts' / 'runs' / 'r1' / 'part-0001.csv.gz', 'wt') as fh:
        fh.write('star_id,test,outcome,code_version\nTIC 1,vet.odd_even,pass,transit@26f2576\n')
    (p / 'shared-data' / 'verdicts' / 'tests.csv').write_text('test\nvet.odd_even\n')
    return p


def test_copies_new_then_changed_then_nothing(tmp_path):
    p, d = _project(tmp_path), tmp_path / 'ops'
    r = bs.run(str(p), str(d))
    assert len(r['new']) == 3 and not r['refused']
    assert (d / 'hourly' / 'LEDGER.md').read_text().endswith('line 1\n')
    assert not (d / 'hourly' / 'RUNNING').exists()                      # the lock file is never copied
    (p / 'hourly-searches' / 'LEDGER.md').write_text('# ledger\n- line 1\n- line 2\n')
    r = bs.run(str(p), str(d))
    assert [os.path.basename(x) for x in r['changed']] == ['LEDGER.md'] and not r['new']
    assert bs.run(str(p), str(d), check=True)['changed'] == []


def test_check_mode_writes_nothing(tmp_path):
    p, d = _project(tmp_path), tmp_path / 'ops'
    r = bs.run(str(p), str(d), check=True)
    assert len(r['new']) == 3 and not d.exists()


def test_never_copies_the_sealed_key_or_private_drafts(tmp_path):
    for part in ('sealed', 'papers-private'):
        f = tmp_path / part / 'answer_key.json'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('{}')
        with pytest.raises(bs.BackupRefused):
            bs.check_file(str(f))


def test_refuses_an_email_address_even_inside_a_gz(tmp_path):
    p, d = _project(tmp_path), tmp_path / 'ops'
    with gzip.open(p / 'shared-data' / 'verdicts' / 'runs' / 'r1' / 'part-0002.csv.gz', 'wt') as fh:
        fh.write('star_id,reason\nTIC 2,asked someone.person@example.org\n')
    r = bs.run(str(p), str(d))
    assert len(r['refused']) == 1 and 'part-0002' in r['refused'][0]
    assert not (d / 'verdicts' / 'runs' / 'r1' / 'part-0002.csv.gz').exists()
    assert bs.main(['--project', str(p), '--dest', str(d), '--check']) == 1  # a refusal fails the run


def test_refuses_big_files(tmp_path, monkeypatch):
    f = tmp_path / 'LEDGER.md'
    f.write_text('x' * 100)
    monkeypatch.setattr(bs, 'MAX_BYTES', 50)
    with pytest.raises(bs.BackupRefused):
        bs.check_file(str(f))


def test_a_vanished_source_keeps_its_copy(tmp_path):
    p, d = _project(tmp_path), tmp_path / 'ops'
    bs.run(str(p), str(d))
    os.remove(p / 'hourly-searches' / 'LEDGER.md')
    r = bs.run(str(p), str(d))
    assert (d / 'hourly' / 'LEDGER.md').exists()
    assert [os.path.basename(x) for x in r['gone']] == ['LEDGER.md']


def test_missing_source_folder_is_reported_not_skipped(tmp_path):
    r = bs.run(str(tmp_path / 'nowhere'), str(tmp_path / 'ops'))
    assert len(r['missing']) == len(bs.SOURCES)

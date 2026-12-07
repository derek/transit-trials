"""tools/ledger_archive.py: old Done entries move to the archive unchanged, nothing is lost, other sections stay."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location('ledger_archive', os.path.join(ROOT, 'tools', 'ledger_archive.py'))
la = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(la)

LEDGER = """# Hourly search ledger

## Queue
- idea A

## Done (newest last)
- CLAIMED 2026-11-26T10:03Z: run 1
  continued line of run 1
- CLAIMED 2026-11-26T11:04Z: run 2

- CLAIMED 2026-11-26T12:05Z: run 3
- CLAIMED 2026-11-26T13:05Z: run 4

## Findings for the regression-gate baseline scorecard
- finding 1
"""


def test_moves_old_entries_and_keeps_the_rest(tmp_path):
    p = tmp_path / 'LEDGER.md'
    p.write_text(LEDGER)
    r = la.run(str(p), keep=2)
    assert r['moved'] == 2
    new = p.read_text()
    arch = (tmp_path / la.ARCHIVE_NAME).read_text()
    assert 'run 1' not in new and 'run 2' not in new and 'run 3' in new and 'run 4' in new
    assert '- CLAIMED 2026-11-26T10:03Z: run 1\n  continued line of run 1\n' in arch and 'run 2' in arch
    assert '## Queue\n- idea A' in new and '## Findings' in new and 'finding 1' in new
    assert la.run(str(p), keep=2)['moved'] == 0          # second pass: nothing left to move


def test_check_mode_writes_nothing(tmp_path):
    p = tmp_path / 'LEDGER.md'
    p.write_text(LEDGER)
    assert la.run(str(p), keep=1, check=True)['moved'] == 3
    assert p.read_text() == LEDGER and not (tmp_path / la.ARCHIVE_NAME).exists()


def test_no_done_section_moves_nothing(tmp_path):
    p = tmp_path / 'LEDGER.md'
    p.write_text('# ledger\n## Queue\n- a\n')
    assert la.run(str(p), keep=1)['moved'] == 0 and p.read_text() == '# ledger\n## Queue\n- a\n'


def test_retired_ledger_is_left_alone(tmp_path):
    p = tmp_path / 'LEDGER.md'
    text = '# Hourly search ledger: RETIRED 6 Dec 2026\n' + LEDGER
    p.write_text(text)
    r = la.run(str(p), keep=1)
    assert r['moved'] == 0 and 'retired' in r['note'] and p.read_text() == text
    assert not (tmp_path / la.ARCHIVE_NAME).exists()

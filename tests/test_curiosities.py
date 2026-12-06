"""Curiosities list (site/content/curiosities.yaml, tools/curiosities.py; ops/hourly/RUNBOOK.md 3d): the real file passes,
and each rule fails once on purpose."""
import copy
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location('curiosities', os.path.join(ROOT, 'tools', 'curiosities.py'))
cur = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cur)

GOOD = {'id': 'C-0001', 'star': 'TIC 1', 'kind': 'eclipsing pair', 'noted': {'date': '2026-12-06', 'search': 'TTS-0196'},
        'what': 'Dims 5% every 4 days.', 'question': 'Is it on a list?', 'evidence': 'searches/TTS-0196/README.md',
        'catalogues': 'Not checked.', 'size': 'small', 'status': 'open'}


def test_real_file_passes():
    items = cur.load()
    assert items, 'curiosities.yaml is empty'
    assert cur.problems(items) == [] and cur.readme_problems(items) == []


def test_good_entry_passes():
    assert cur.problems([GOOD]) == []


def _bad(**change):
    c = copy.deepcopy(GOOD)
    c.update(change)
    return cur.problems([c])


def test_go_red_rules():
    assert _bad(status='solved')                                   # unknown status
    assert _bad(kind='planet')                                     # unknown kind
    assert _bad(status='explained')                                # settled without followed_up
    assert _bad(followed_up={'date': '2026-12-07', 'search': 'TTS-0210', 'outcome': 'x'})   # open with an answer
    assert _bad(what='We discovered a new eclipsing pair.')        # claim words
    assert _bad(what='TOI-1234 b is here.')                        # "b" name
    assert _bad(evidence='searches/TTS-9999/README.md')            # missing evidence
    assert _bad(status='still odd', followed_up={'date': '2026-12-07', 'search': 'TTS-0210', 'outcome': 'odd'})  # no catalogue check
    assert _bad(noted={'date': '2026-12-06', 'search': 'search 196'})
    assert cur.problems([GOOD, dict(GOOD)])                        # id twice / not increasing


def test_followup_readme_needed(tmp_path):
    (tmp_path / 'searches' / 'TTS-0300').mkdir(parents=True)
    (tmp_path / 'searches' / 'TTS-0300' / 'README.md').write_text('# x\n## Hunch\nnone\n')
    c = dict(GOOD, status='explained', followed_up={'date': '2026-12-07', 'search': 'TTS-0300', 'outcome': 'A spotted star.'})
    assert cur.readme_problems([c], str(tmp_path))
    (tmp_path / 'searches' / 'TTS-0300' / 'README.md').write_text('# x\n## Curiosity follow-up\nC-0001: explained.\n')
    assert cur.readme_problems([c], str(tmp_path)) == []


def test_claimed_from_ledger():
    led = '- CURIOSITY C-0005 CLAIMED 2026-12-06T16:37Z (hourly run)\n- CLAIMED 2026-12-06T15:37Z CURIOSITY C-0006 x\n- CLAIMED 2026-12-06T17:37Z Gaia B28p\n'
    assert cur.claimed(led) == {'C-0005', 'C-0006'}
    assert cur.next_id([GOOD]) == 'C-0002'

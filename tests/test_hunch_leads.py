"""Hunch leads (tools/hunch_leads.py): each go-red case must fail once on purpose."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hunch_leads as hl  # noqa: E402

OPEN = '- H-0182 [open, small] (TTS-0182, HD 34001 tilt) HUNCH: x. TEST: fit EBLM J0629-67. HELD UP IF: tilt misses by >1 deg.'
DONE = '- H-0170 [held up] tested in TTS-0190 (2026-12-07): 3 of 4 leads had an orbit. Astrobot: pending'


def test_good_lines_parse_and_pass():
    leads = hl.parse_ledger('text\n' + OPEN + '\n' + DONE + '\n- not a hunch line\n')
    assert [ld['ids'] for ld in leads] == [['0182'], ['0170']]
    assert [ld['settled'] for ld in leads] == [False, True]
    assert hl.line_problems(leads) == []


def test_go_red_open_lead_without_pass_condition():
    leads = hl.parse_ledger(OPEN.replace('HELD UP IF:', 'MAYBE:'))
    assert hl.line_problems(leads), 'an open lead with no stated pass condition must be flagged'


def test_go_red_settled_without_test_id_and_unknown_status():
    assert hl.line_problems(hl.parse_ledger('- H-0170 [held up] it worked'))
    assert hl.line_problems(hl.parse_ledger('- H-0170 [confirmed] tested in TTS-0190'))


def test_grouped_ids():
    leads = hl.parse_ledger('- H-0174/0175/0176 [open, small] TEST: a. HELD UP IF: b.')
    assert leads[0]['ids'] == ['0174', '0175', '0176']


def test_go_red_readme_hunch_without_ledger_line(tmp_path):
    d = tmp_path / 'TTS-0200'
    d.mkdir()
    (d / 'README.md').write_text('# x\n\n## Hunch\n\nI suspect y.\n\n## Suggested test improvements\nnone\n')
    bad = hl.readme_problems(hl.parse_ledger(OPEN), str(tmp_path), since=166)
    assert any('TTS-0200' in b for b in bad)
    ok = hl.parse_ledger(OPEN.replace('0182', '0200'))
    assert hl.readme_problems(ok, str(tmp_path), since=166) == []


def test_none_hunch_needs_no_line(tmp_path):
    d = tmp_path / 'TTS-0201'
    d.mkdir()
    (d / 'README.md').write_text('## Hunch\n\nHunch: none this run.\n\n## Suggested test improvements\nnone\n')
    assert hl.readme_problems([], str(tmp_path), since=166) == []


def test_go_red_settled_needs_follow_up_section(tmp_path):
    d = tmp_path / 'TTS-0190'
    d.mkdir()
    (d / 'README.md').write_text('# x\n\nNo follow-up section here.\n')
    leads = hl.parse_ledger(DONE)
    assert hl.readme_problems(leads, str(tmp_path), since=166)
    (d / 'README.md').write_text('# x\n\n## Hunch follow-up\n\nH-0170 held up: 3 of 4.\n')
    assert hl.readme_problems(leads, str(tmp_path), since=166) == []


def test_six_digit_scouting_ids():
    leads = hl.parse_ledger('- H-184001 [open, small] (DR4 scouting, x) HUNCH: a. TEST: b. HELD UP IF: c.')
    assert leads[0]['ids'] == ['184001'] and not hl.line_problems(leads)
    assert hl.line_problems(hl.parse_ledger('- H-184002 [open, small] HUNCH: a only.'))

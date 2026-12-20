"""tools/hunt_queue.py: queue, hunch and finding files; picking by the hour; claims; the ledger import.
No network: claim pull requests are not opened here (claim_local is the part that edits the file)."""
import datetime as dt
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import hunt_queue as hq  # noqa: E402

NOW = dt.datetime(2026, 12, 7, 1, 0, tzinfo=dt.timezone.utc)


def make(tmp_path):
    root = tmp_path / 'hunts'
    for kind in hq.KINDS:
        (root / kind).mkdir(parents=True)
    hq.new_item('queue', {'id': 'Q-0001', 'title': 'rerun A', 'slot': 'rerun', 'priority': 10}, 'old discards A', str(root))
    hq.new_item('queue', {'id': 'Q-0002', 'title': 'hunt B', 'slot': 'queue', 'priority': 20}, 'a hunt', str(root))
    hq.new_item('queue', {'id': 'Q-0003', 'title': 'follow C', 'slot': 'follow-up', 'priority': 30},
                'Follow-up on TIC 1', str(root))
    hq.new_item('queue', {'id': 'Q-0004', 'title': 'blocked D', 'slot': 'queue', 'priority': 5,
                          'blocked_by': 'WAITING for DIPLO 0.12'}, 'later', str(root))
    hq.new_item('hunches', {'id': 'H-0200', 'size': 'small', 'raised_by': 'TTS-0200', 'added': '2026-12-05'},
                'HUNCH: x. TEST: y. HELD UP IF: z.', str(root))
    hq.new_item('findings', {'id': 'F-0001', 'title': 'flatness', 'seen_in': ['TTS-0105']}, '- line', str(root))
    return str(root)


def test_files_check_clean(tmp_path):
    root = make(tmp_path)
    assert hq.problems(root) == []
    assert hq.next_id('queue', root) == 'Q-0005'


def test_go_red_malformed_files(tmp_path):
    root = make(tmp_path)
    it = hq.get('Q-0002', root)
    it['status'] = 'finished'               # not a status
    hq.save(it)
    h = hq.get('H-0200', root)
    h['_body'] = 'HUNCH: x. TEST: y.'        # no pass condition written before the test
    hq.save(h)
    f = hq.get('F-0001', root)
    f['seen_count'] = 5                      # does not match seen_in
    hq.save(f)
    bad = ' | '.join(hq.problems(root))
    assert 'Q-0002: status' in bad and 'H-0200: an open hunch' in bad and 'F-0001: seen_count' in bad


def test_slots_two_one_one(tmp_path):
    root = make(tmp_path)
    cur = [{'id': 'C-0008', 'status': 'open', 'size': 'small'}]
    assert hq.pick(2, root, cur, now=NOW)[0] == 'Q-0001'      # slots 2 and 3: re-runs first
    assert hq.pick(1, root, cur, now=NOW)[0] == 'C-0008'      # slot 1: curiosity
    assert hq.pick(1, root, [], now=NOW)[0] == 'Q-0001'       # ... falls through to re-runs
    assert hq.pick(0, root, cur, now=NOW)[0] == 'H-0200'      # slot 0: a hunch (no hunch test yet)
    # blocked lines are never picked, even with the lowest priority
    assert all(hq.pick(h, root, cur, now=NOW)[0] != 'Q-0004' for h in range(24))


def test_slot0_alternates_after_a_hunch_test(tmp_path):
    root = make(tmp_path)
    hq.claim_local(hq.get('H-0200', root), 'session_a', when=NOW - dt.timedelta(hours=1))
    assert hq.pick(0, root, [], now=NOW)[0] == 'Q-0003'       # last slot-0 work was a hunch: take a follow-up


def test_claim_then_not_free_then_stale(tmp_path):
    root = make(tmp_path)
    hq.claim_local(hq.get('Q-0001', root), 'session_a', when=NOW)
    assert hq.get('Q-0001', root)['status'] == 'running'
    assert hq.pick(2, root, [], now=NOW)[0] == 'Q-0002'       # the claimed re-run is skipped
    with pytest.raises(SystemExit):
        hq.claim_local(hq.get('Q-0001', root), 'session_b', when=NOW)   # go red: double claim
    later = NOW + dt.timedelta(hours=hq.STALE_HOURS + 1)
    assert hq.pick(2, root, [], now=later)[0] == 'Q-0001'     # a dead run's claim frees up


def test_open_claim_pr_hides_an_item(tmp_path):
    root = make(tmp_path)
    assert hq.pick(2, root, [], claimed_prs={'Q-0001': [600]}, now=NOW)[0] == 'Q-0002'


def test_finish_needs_your_own_claim(tmp_path):
    root = make(tmp_path)
    hq.claim_local(hq.get('Q-0002', root), 'session_a')
    with pytest.raises(SystemExit):
        hq.finish('Q-0002', 'session_b', 'TTS-0300', 'x', root=root)       # go red: someone else's claim
    it = hq.finish('Q-0002', 'session_a', 'TTS-0300', 'no candidate', root=root)
    assert it['status'] == 'done' and it['search'] == 'TTS-0300'


def test_hunch_finish_needs_a_verdict(tmp_path):
    root = make(tmp_path)
    hq.claim_local(hq.get('H-0200', root), 'session_a')
    with pytest.raises(SystemExit):
        hq.finish('H-0200', 'session_a', 'TTS-0301', 'x', verdict='confirmed', root=root)
    hq.finish('H-0200', 'session_a', 'TTS-0301', 'x', verdict='inconclusive', root=root)
    h = hq.get('H-0200', root)
    assert h['verdict'] == 'inconclusive' and h['tested_in'] == 'TTS-0301' and h['astrobot'] == 'pending'
    assert hq.problems(root) == []


def test_seen_counts_each_search_once(tmp_path):
    root = make(tmp_path)
    hq.seen('F-0001', 'TTS-0106', 'numbers', root)
    hq.seen('F-0001', 'TTS-0106', 'more numbers', root)
    f = hq.get('F-0001', root)
    assert f['seen_count'] == 2 and f['seen_in'] == ['TTS-0105', 'TTS-0106']


def test_curiosity_claim_file(tmp_path):
    root = make(tmp_path)
    hq.claim_curiosity_local('C-0008', 'session_a', root, when=NOW)
    assert hq.curiosity_claims(root, now=NOW) == {'C-0008'}
    assert hq.pick(1, root, [{'id': 'C-0008', 'status': 'open', 'size': 'small'}], now=NOW)[0] == 'Q-0001'


LEDGER = """# Hourly search ledger

## Hunch leads (started)
### Open hunches (oldest first)
- H-0168 [open, large] (TTS-0168, TIC 167304040) HUNCH: a. TEST: b. HELD UP IF: c. (added 2026-12-04 by TTS-0168)
### Settled hunches (newest last)
- H-0170/0174 [did not hold up] tested in TTS-0189 (2026-12-05, PR #474): numbers. Astrobot: pending

## Re-runs on the new DIPLO (built)
Intro.
- DONE 2026-12-06 (TTS-0213, PR #544): G dwarfs: all still fail.
- CLAIMED 2026-12-07T00:42Z (session_x) [hourly] Subgiant s1 (TTS-0076): 20 signals.
- [hourly] Young groups s2 (TTS-0087): 24 signals.

## Queue (take the first)
Preamble.
- (added 2026-12-05, Derek) [hourly] Stellar families: from Gaia DR4,
  a continuation line.
- [hourly] Closer look at TIC 178534327 (TTS-0149): 5.585 d.

## Thread work (NOT for hourly runs)
- (flag) Gaia B3 is now runnable.

## Waiting (hourly runs skip this section)
- WAITING for DIPLO 0.8, then 0.9 (added 2026-12-05) UNPAUSE THE NASA LEFTOVERS HUNT: resume.

## Done (newest last)
- CLAIMED 2026-12-06T22:38Z TTS-0218 done.

## Findings for the regression-gate baseline scorecard
- (2026-11-30, TTS-0105 subgiants, adds to the G1_oot long-transit finding) 3/20 fakes failed G1_oot first.
- (2026-11-30, TTS-0106 subgiants, adds to the G1_oot finding) 4/20 fakes failed G1_oot first.
- (TTS-0117, 1 Dec 2026, likely) Single-dip v4 long-dip floor costs small planets.

## Ledger review log (newest last)
- old entry
"""


def test_import_keeps_every_entry(tmp_path):
    import hunt_queue_import as imp
    led = tmp_path / 'LEDGER.md'
    led.write_text(LEDGER)
    out = tmp_path / 'hunts'
    res = imp.import_ledger(str(led), str(out), now=NOW)
    assert res['queue'] == 7 and res['hunches'] == 2 and res['findings'] == 2
    assert hq.problems(str(out)) == []
    q = {x['id']: x for x in hq.load('queue', str(out))}
    assert q['Q-0001']['status'] == 'done' and q['Q-0001']['search'] == 'TTS-0213'
    assert q['Q-0002']['status'] == 'running' and q['Q-0002']['claims'] == ['2026-12-07T00:42Z session_x']
    assert q['Q-0004']['slot'] == 'queue' and 'a continuation line' in q['Q-0004']['_body']
    assert q['Q-0005']['slot'] == 'follow-up'
    assert q['Q-0007']['who'] == 'thread' and q['Q-0006']['slot'] == 'nasa-leftovers' and q['Q-0006']['blocked_by']
    h = hq.get('H-0170', str(out))
    assert h['status'] == 'done' and h['also'] == ['H-0174'] and h['verdict'] == 'did not hold up'
    f = sorted(hq.load('findings', str(out)), key=lambda x: -x['seen_count'])[0]
    assert f['seen_in'] == ['TTS-0105', 'TTS-0106'] and f['gate'] == 'G1_oot'
    # every original line is somewhere in the new files, word for word
    bodies = '\n'.join(x['_body'] for k in hq.KINDS for x in hq.load(k, str(out)))
    for line in LEDGER.splitlines():
        if line.startswith('- ') and not line.startswith(('- CLAIMED 2026-12-06T22:38Z', '- old entry')):
            assert line in bodies, line
    assert (out / 'archive' / 'LEDGER-2026-12-07.md').read_text() == LEDGER   # Done list and review log kept whole


def test_hunch_leads_reads_the_files(tmp_path):
    import hunch_leads as hl
    import hunt_queue_import as imp
    led = tmp_path / 'LEDGER.md'
    led.write_text(LEDGER)
    out = tmp_path / 'hunts'
    imp.import_ledger(str(led), str(out), now=NOW)
    leads = hl.parse_hunts(str(out / 'hunches'))
    assert sorted(i for ld in leads for i in ld['ids']) == ['0168', '0170', '0174']
    assert hl.line_problems(leads) == []


def test_overview_has_the_headings_astrobot_reads(tmp_path):
    root = make(tmp_path)
    text = hq.overview(root)
    assert '## Queue' in text and '### Open hunches' in text and 'Q-0002' in text and 'H-0200' in text
    assert 'blocked D' in text.split('## Waiting')[1]

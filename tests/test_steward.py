"""The hourly DIPLO steward (tools/steward.py, docs/STEWARD.md): offline, no GitHub calls."""
import datetime as dt
import pathlib
import steward

ideas = steward.ideas_mod

NOW = dt.datetime(2026, 12, 7, 3, 0, tzinfo=dt.timezone.utc)
ROADMAP = """
| Stage | What it changes | State |
| --- | --- | --- |
| Now | [Pixels](docs/ideas/pixels.md) | Built |
| Next | [Lockstep](docs/ideas/lock.md) | Built |
| Next | [Peel](docs/ideas/peel.md) | Planned |
| Next | [Spotlight](docs/ideas/spot.md) | Planned |
| Next | [Kepler](docs/ideas/kepler.md) | Planned |
| Ideas | Many | Not scheduled |
"""


def idea(path, **meta):
    front = '\n'.join(f'{k}: {v}' for k, v in meta.items())
    return ideas.parse(f'---\n{front}\n---\n\nSummary.\n', path)


def all_ideas(**extra):
    out = {p: idea(p, **m) for p, m in {
        'docs/ideas/pixels.md': dict(status='now', code_name='Mosaic', pr=139),
        'docs/ideas/lock.md': dict(status='next', code_name='Lockstep', pr=127),
        'docs/ideas/peel.md': dict(status='next', code_name='Peel', findings='F-0012'),
        'docs/ideas/spot.md': dict(status='next', findings='F-0013'),
        'docs/ideas/kepler.md': dict(status='next'),
        'docs/ideas/old.md': dict(status='now', code_name='Clearing', pr=146),
        'docs/ideas/rest.md': dict(status='shelved', findings='F-0010'),
    }.items()}
    out.update(extra)
    return out


def pr(n, hours=1, draft=False, title='feat: x', ref='claude/x', labels=()):
    t = (NOW - dt.timedelta(hours=hours)).isoformat()
    return {'number': n, 'title': title, 'draft': draft, 'created_at': t, 'updated_at': t, 'head': {'ref': ref},
            'labels': [{'name': x} for x in labels]}


SHIPPED = steward.shipped_names(['DIPLO 0.11.1', 'DIPLO 0.11.0 "Clearing"', 'DIPLO 0.10.0 "Shutter"'])


def test_shipped_names_reads_release_titles():
    assert SHIPPED == {'Clearing': '0.11.0', 'Shutter': '0.10.0'}


def test_shipped_idea_needs_bookkeeping_and_is_not_in_flight():
    ids = all_ideas()
    assert steward.bookkeeping(ids, SHIPPED) == [('docs/ideas/old.md', 'Clearing', '0.11.0')]
    flight = steward.in_flight(ids, [pr(139), pr(127)], {}, {}, SHIPPED, NOW)
    assert 'docs/ideas/old.md' not in flight
    assert set(flight) == {'docs/ideas/pixels.md', 'docs/ideas/lock.md'}


def test_open_pr_editing_an_idea_file_counts_as_in_flight():
    flight = steward.in_flight(all_ideas(), [pr(150)], {150: ['docs/ideas/spot.md', 'tools/x.py']}, {}, SHIPPED, NOW)
    assert flight['docs/ideas/spot.md'].startswith('pull request #150')
    docs_only = steward.in_flight(all_ideas(), [pr(157)], {157: ['docs/ideas/spot.md', 'ROADMAP.md']}, {}, SHIPPED, NOW)
    assert 'docs/ideas/spot.md' not in docs_only


def test_release_pr_does_not_put_ideas_in_flight():
    rel = pr(156, ref='release-please--branches--main')
    flight = steward.in_flight(all_ideas(), [rel], {156: ['docs/ideas/kepler.md']}, {}, SHIPPED, NOW)
    assert 'docs/ideas/kepler.md' not in flight


def test_start_takes_top_next_not_in_flight_only_when_a_slot_is_free():
    ids = all_ideas()
    flight = steward.in_flight(ids, [pr(139), pr(127)], {}, {}, SHIPPED, NOW)
    assert steward.to_start(ROADMAP, ids, flight) == [('docs/ideas/peel.md', 'Peel', 'Peel')]
    three = steward.in_flight(ids, [pr(139), pr(127), pr(150)], {150: ['docs/ideas/spot.md', 'tools/transit/pixel.py']}, {}, SHIPPED, NOW)
    assert steward.to_start(ROADMAP, ids, three) == []


def test_started_item_stays_in_flight_until_its_pr_opens_then_expires():
    ids = all_ideas()
    recent = {'docs/ideas/peel.md': (NOW - dt.timedelta(hours=5)).isoformat()}
    assert 'docs/ideas/peel.md' in steward.in_flight(ids, [], {}, recent, SHIPPED, NOW)
    stale = {'docs/ideas/peel.md': (NOW - dt.timedelta(days=8)).isoformat()}
    assert 'docs/ideas/peel.md' not in steward.in_flight(ids, [], {}, stale, SHIPPED, NOW)


def test_stuck_rules():
    assert steward.stuck('derek/diplo', pr(1, hours=4), [], 'success', NOW).startswith('green but not merged')
    assert steward.stuck('derek/diplo', pr(1, hours=2), [], 'success', NOW) is None
    assert steward.stuck('derek/diplo', pr(1), [], 'failure', NOW) == 'a check failed'
    assert steward.stuck('derek/diplo', pr(1), [], 'failure', NOW) is not None
    assert steward.stuck('derek/diplo', pr(1, labels=['hold']), [], 'failure', NOW) is None
    assert 'Derek' in steward.stuck('derek/diplo', pr(1), ['.github/workflows/x.yml'], 'pending', NOW)
    assert steward.stuck('derek/diplo', pr(1, hours=60, draft=True), [], 'none', NOW).startswith('draft')
    assert steward.stuck('derek/transit-trials', pr(1, hours=60, draft=True), [], 'none', NOW) is None
    rel = pr(2, hours=7, title='chore(main): release 0.12.0', ref='release-please--x')
    assert steward.stuck('derek/diplo', rel, [], 'pending', NOW).startswith('release pull request')


def test_checks_state():
    assert steward.checks_state([]) == 'none'
    assert steward.checks_state([{'status': 'completed', 'conclusion': 'success'},
                                 {'status': 'in_progress', 'conclusion': None}]) == 'pending'
    assert steward.checks_state([{'status': 'completed', 'conclusion': 'failure'}]) == 'failure'
    assert steward.checks_state([{'status': 'completed', 'conclusion': 'skipped'}]) == 'success'


FINDING = """---
id: F-0001
title: 'Single-dip gates: cutoffs and checks that cost small planets'
status: open
gate: single_transit_gates
seen_in:
- TTS-0117
- TTS-0042
seen_count: 2
fix: ''
---
- (TTS-0117) numbers here.
"""


def finding(**over):
    meta, body = steward.split_front(FINDING)
    meta.update(over)
    meta['body'] = body
    return meta


def test_split_front_reads_lists_and_quotes():
    meta, body = steward.split_front(FINDING)
    assert meta['seen_in'] == ['TTS-0117', 'TTS-0042'] and meta['fix'] == [] and meta['seen_count'] == '2'
    assert meta['title'].startswith('Single-dip') and body.strip().startswith('- (TTS-0117)')


def test_findings_needing_ideas():
    ids = all_ideas()
    pick = lambda *fs, prs=(): [f['id'] for f in steward.findings_needing_ideas(list(fs), ids, list(prs))]  # noqa
    assert pick(finding()) == ['F-0001']
    assert pick(finding(seen_count='1')) == []                       # seen once: watch, not fix
    assert pick(finding(gate='environment')) == []                   # Transit Trials' own tooling
    assert pick(finding(status='done')) == []
    assert pick(finding(fix='docs/ideas/x.md')) == []
    assert pick(finding(id='F-0012')) == []                          # an idea file already names it
    assert pick(finding(), prs=[pr(200, title='docs: new idea from hunt finding F-0001')]) == []


def test_draft_idea_is_a_valid_idea_file():
    f = finding()
    text = steward.draft_idea(f, f['body'], '7 Dec 2026')
    i = ideas.parse(text, 'docs/ideas/single-dip.md')
    assert i['status'] == 'idea' and i['kind'] == 'science' and i['findings'] == 'F-0001'
    assert 'TTS-0117' in text and 'hunts/findings/F-0001.md' in text
    assert steward.slug_for(f['title'], {'single-dip-gates-cutoffs-and-checks-that.md'}).endswith('-2')


def test_revisit_shelved_idea_only_when_its_finding_grew():
    ids = all_ideas()
    grown = [finding(id='F-0010', seen_count='2')]
    assert steward.revisits(ids, grown, {'F-0010': 1}) == [('docs/ideas/rest.md', 'F-0010', 1, 2)]
    assert steward.revisits(ids, grown, {'F-0010': 2}) == []
    assert steward.revisits(ids, grown, {}) == []                    # first count is recorded silently


def test_report_quiet_and_renudge_window():
    ids = all_ideas()
    prs = [('derek/diplo', pr(139)), ('derek/diplo', pr(127)), ('derek/diplo', pr(150))]
    files = {'derek/diplo': {150: ['docs/ideas/spot.md', 'tools/transit/pixel.py']}}
    rep = steward.build_report(ROADMAP, {k: v for k, v in ids.items() if k != 'docs/ideas/old.md'}, SHIPPED, prs,
                               files, {}, [], {}, NOW)
    assert steward.quiet(rep) and steward.markdown(rep).startswith('STEWARD: quiet')
    prs.append(('derek/diplo', pr(151, hours=5)))
    checks = {'derek/diplo': {151: 'success'}}
    rep = steward.build_report(ROADMAP, ids, SHIPPED, prs, files, checks, [finding()], {}, NOW)
    assert rep['nudge'][0]['number'] == 151 and rep['bookkeeping'] and rep['new_ideas'][0]['finding'] == 'F-0001'
    state = steward.update_state({}, rep, NOW)
    again = steward.build_report(ROADMAP, ids, SHIPPED, prs, files, checks, [], state, NOW + dt.timedelta(hours=1))
    assert again['nudge'] == []
    later = steward.build_report(ROADMAP, ids, SHIPPED, prs, files, checks, [], state, NOW + dt.timedelta(hours=13))
    assert later['nudge'] and '## NUDGE' in steward.markdown(later)


def test_docs_only_pr_is_not_building():
    assert not steward.builds_something(['AGENTS.md', 'ROADMAP.md', 'docs/ideas/peel.md'])
    assert steward.builds_something(['docs/ideas/peel.md', 'tools/transit/periodic.py'])


def test_stalled_start_after_two_days_keeps_its_slot():
    ids = all_ideas()
    started = {'docs/ideas/peel.md': (NOW - dt.timedelta(hours=60)).isoformat()}
    flight = steward.in_flight(ids, [], {}, started, SHIPPED, NOW)
    assert 'docs/ideas/peel.md' in flight
    assert steward.stalled_starts(ids, flight, started, NOW) == [('docs/ideas/peel.md', 60.0)]
    young = {'docs/ideas/peel.md': (NOW - dt.timedelta(hours=10)).isoformat()}
    assert steward.stalled_starts(ids, steward.in_flight(ids, [], {}, young, SHIPPED, NOW), young, NOW) == []


WAITING = ROADMAP + """
Waiting just behind these, in the ideas: [timing](docs/ideas/ttv.md) and [moons](docs/ideas/moons.md).
"""


def test_promote_strongest_evidence_then_waiting_order_and_needs():
    ids = all_ideas(**{
        'docs/ideas/ttv.md': idea('docs/ideas/ttv.md', status='idea'),
        'docs/ideas/moons.md': idea('docs/ideas/moons.md', status='idea', needs='kepler'),
        'docs/ideas/single.md': idea('docs/ideas/single.md', status='idea', findings='F-0001'),
        'docs/ideas/quiet.md': idea('docs/ideas/quiet.md', status='idea'),
        'docs/ideas/maybe.md': idea('docs/ideas/maybe.md', status='idea', findings='F-0005', conditional='yes'),
    })
    # Next holds 4 science items (lock, peel, spot, kepler): room for 1
    assert steward.to_promote(WAITING, ids, {'F-0001': 6, 'F-0005': 9}, SHIPPED) == [('docs/ideas/single.md', 6)]
    # room for 3: evidence first, then the waiting line; moons waits for kepler; quiet has no evidence
    got = steward.to_promote(WAITING, ids, {'F-0001': 6}, SHIPPED, n_min=7)
    assert got == [('docs/ideas/single.md', 6), ('docs/ideas/ttv.md', 0)]
    assert steward.to_promote(WAITING, ids, {}, SHIPPED, n_min=4) == []
    assert steward.waiting_order(WAITING) == ['docs/ideas/ttv.md', 'docs/ideas/moons.md']


def test_findings_close_when_fix_ships_and_reopen_when_seen_again():
    ids = {'docs/ideas/a.md': idea('docs/ideas/a.md', status='released', released_as='0.8.0', findings='F-0002'),
           'docs/ideas/b.md': idea('docs/ideas/b.md', status='next', findings='F-0003'),
           'docs/ideas/c.md': idea('docs/ideas/c.md', status='released', released_as='0.6.0', findings='F-0003')}
    f2 = finding(id='F-0002', seen_count=3)
    f3 = finding(id='F-0003', seen_count=3)
    assert steward.finding_changes([f2, f3], ids) == [('F-0002', 'close', '0.8.0', 3)]   # F-0003 waits for b
    done = finding(id='F-0002', status='done', fixed_in='0.8.0', fixed_at_count=3, seen_count=3)
    assert steward.finding_changes([done], ids) == []
    again = finding(id='F-0002', status='done', fixed_in='0.8.0', fixed_at_count=3, seen_count=4)
    assert steward.finding_changes([again], ids) == [('F-0002', 'reopen', '0.8.0', 4)]
    reopened = finding(id='F-0002', status='open', reopened='0.8.0', fixed_in='0.8.0', fix='DIPLO 0.8.0', seen_count=4)
    assert steward.finding_changes([reopened], ids) == []                                  # no flip-flop
    assert [f['id'] for f in steward.findings_needing_ideas([reopened], ids, [])] == ['F-0002']   # needs a new idea
    assert steward.findings_needing_ideas([f2], ids, []) == []                              # about to close


def test_apply_finding_changes_edits_files(tmp_path):
    import shutil
    root = pathlib.Path(__file__).resolve().parents[1]
    (tmp_path / 'tools').mkdir()
    shutil.copy(root / 'tools' / 'hunt_queue.py', tmp_path / 'tools')
    (tmp_path / 'hunts' / 'findings').mkdir(parents=True)
    (tmp_path / 'hunts' / 'findings' / 'F-0001.md').write_text(FINDING)
    steward.apply_finding_changes([('F-0001', 'close', '0.8.0', 2)], tt=str(tmp_path), today='2026-12-07')
    meta, body = steward.split_front((tmp_path / 'hunts' / 'findings' / 'F-0001.md').read_text())
    assert meta['status'] == 'done' and meta['fixed_in'] == '0.8.0' and meta['fixed_at_count'] == '2'
    assert 'Closed' in body


def test_chore_and_docs_prs_never_count_as_in_flight():
    files = {157: ['docs/ideas/peel.md', 'scripts/roadmap_after_ship.py', 'tests/test_x.py']}
    chore = pr(157, title='chore: roadmap after-ship update runs itself')
    assert 'docs/ideas/peel.md' not in steward.in_flight(all_ideas(), [chore], files, {}, SHIPPED, NOW)
    feat = pr(157, title='feat: Peel takes strong signals out first')
    assert 'docs/ideas/peel.md' in steward.in_flight(all_ideas(), [feat], files, {}, SHIPPED, NOW)
    assert steward.housekeeping(pr(1, title='docs(ideas): x')) and not steward.housekeeping(pr(1, title='fix: y'))


def test_ignored_pr_is_not_nudged():
    prs = [('derek/transit-trials', pr(449, hours=30))]
    checks = {'derek/transit-trials': {449: 'failure'}}
    rep = steward.build_report(ROADMAP, all_ideas(), SHIPPED, prs, {}, checks, [], {}, NOW)
    assert rep['nudge'] and rep['nudge'][0]['number'] == 449
    rep = steward.build_report(ROADMAP, all_ideas(), SHIPPED, prs, {}, checks, [], {'ignore': ['derek/transit-trials#449']}, NOW)
    assert rep['nudge'] == []


def test_workflow_file_pr_waits_for_its_turn_in_the_release_queue():
    ids = all_ideas()
    lock = pr(127, title='feat: same numbers on any processor')
    files = {'derek/diplo': {127: ['.github/workflows/tests.yml', 'tools/x.py', 'docs/ideas/lock.md'],
                             139: ['tools/pixels.py', 'docs/ideas/pixels.md']}}
    # Mosaic (pixels, on Now) is ahead of Lockstep and still open: no ask to Derek yet
    rep = steward.build_report(ROADMAP, ids, SHIPPED, [('derek/diplo', lock), ('derek/diplo', pr(139))], files, {}, [], {}, NOW)
    assert not [x for x in rep['nudge'] if x['number'] == 127]
    # Mosaic shipped (its PR gone, idea released): now it is Lockstep's turn
    ids2 = dict(ids)
    ids2['docs/ideas/pixels.md'] = idea('docs/ideas/pixels.md', status='released', released_as='0.12.0', code_name='Mosaic')
    rep = steward.build_report(ROADMAP, ids2, SHIPPED, [('derek/diplo', lock)], files, {}, [], {}, NOW)
    assert [x for x in rep['nudge'] if x['number'] == 127 and x['needs_derek']]
    # ... but not while a release check is in flight
    rel = pr(160, title='chore(main): release 0.12.0', ref='release-please--branches--main')
    rep = steward.build_report(ROADMAP, ids2, SHIPPED, [('derek/diplo', lock), ('derek/diplo', rel)], files, {}, [], {}, NOW)
    assert not [x for x in rep['nudge'] if x['number'] == 127]

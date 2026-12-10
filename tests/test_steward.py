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
    # workflow-file changes merge themselves since 7 Dec 2026 (AUTOMERGE_TOKEN): no longer a nudge for Derek
    assert steward.stuck('derek/diplo', pr(1), ['.github/workflows/x.yml'], 'pending', NOW) is None
    assert steward.stuck('derek/transit-trials', pr(1, hours=4), ['.github/workflows/x.yml'], 'success',
                         NOW).startswith('green but not merged')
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
    prs = [('derek/diplo', pr(139, draft=True)), ('derek/diplo', pr(127, draft=True)),
           ('derek/diplo', pr(150, draft=True))]          # three still being built: every slot is in use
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


def test_stalled_start_after_half_a_day_keeps_its_slot():
    ids = all_ideas()
    started = {'docs/ideas/peel.md': (NOW - dt.timedelta(hours=60)).isoformat()}
    flight = steward.in_flight(ids, [], {}, started, SHIPPED, NOW)
    assert 'docs/ideas/peel.md' in flight
    assert steward.stalled_starts(ids, flight, started, NOW) == [('docs/ideas/peel.md', 60.0)]
    half_day = {'docs/ideas/peel.md': (NOW - dt.timedelta(hours=13)).isoformat()}   # 12 h since 7 Dec 2026
    assert steward.stalled_starts(ids, steward.in_flight(ids, [], {}, half_day, SHIPPED, NOW), half_day, NOW)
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


def test_finding_stays_open_while_its_idea_ships_switched_off(tmp_path):
    cfg = tmp_path / 'tools' / 'transit' / 'configs'
    cfg.mkdir(parents=True)
    (cfg / 'full_v16.yaml').write_text('name: full\ndefault: off   # Peel ships switched off (Derek, 9 Dec 2026)\n')
    (cfg / 'full_v17.yaml').write_text('name: full\nversion: 17\n')
    peel = dict(status='released', released_as='0.18.0', code_name='Peel', findings='F-0012')
    f12 = finding(id='F-0012', seen_count=3)

    def load(**extra):
        ids = {'docs/ideas/peel.md': idea('docs/ideas/peel.md', **{**peel, **extra})}
        return steward.mark_default_off(ids, str(tmp_path))
    ids = load()
    assert ids['docs/ideas/peel.md']['ships_off']
    assert steward.finding_changes([f12], ids) == []                       # shipped, but off: stays open
    assert steward.findings_needing_ideas([f12], ids, []) == []            # and the idea still covers it
    closed = finding(id='F-0012', status='done', fixed_in='0.18.0', fixed_at_count=3, seen_count=3)
    assert steward.finding_changes([closed], ids) == [('F-0012', 'reopen-off', '0.18.0', 3)]   # earlier closes reopen
    on = load(switched_on='0.21.0')                                         # a later release turns it on
    assert steward.finding_changes([f12], on) == [('F-0012', 'close', '0.21.0', 3)]
    assert steward.finding_changes([closed], on) == []
    both = dict(ids, **{'docs/ideas/other.md': idea('docs/ideas/other.md', status='released', released_as='0.9.0',
                                                    code_name='Haze', findings='F-0012')})
    assert steward.finding_changes([f12], steward.mark_default_off(both, str(tmp_path))) == [('F-0012', 'close', '0.9.0', 3)]


def test_apply_reopen_off_marks_the_finding(tmp_path):
    import shutil
    root = pathlib.Path(__file__).resolve().parents[1]
    (tmp_path / 'tools').mkdir()
    shutil.copy(root / 'tools' / 'hunt_queue.py', tmp_path / 'tools')
    (tmp_path / 'hunts' / 'findings').mkdir(parents=True)
    (tmp_path / 'hunts' / 'findings' / 'F-0001.md').write_text(FINDING)
    steward.apply_finding_changes([('F-0001', 'close', '0.8.0', 2)], tt=str(tmp_path), today='2026-12-07')
    steward.apply_finding_changes([('F-0001', 'reopen-off', '0.8.0', 2)], tt=str(tmp_path), today='2026-12-10')
    meta, body = steward.split_front((tmp_path / 'hunts' / 'findings' / 'F-0001.md').read_text())
    assert meta['status'] == 'open' and meta['reopened'] == '0.8.0 off' and 'switched off' in body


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


def test_held_draft_takes_no_science_slot():
    files = {157: ['docs/ideas/peel.md', 'tools/x.py']}
    held = pr(157, title='feat: Peel', draft=True, labels=['hold'])
    assert 'docs/ideas/peel.md' not in steward.in_flight(all_ideas(), [held], files, {}, SHIPPED, NOW)
    draft = pr(157, title='feat: Peel', draft=True)
    assert 'docs/ideas/peel.md' in steward.in_flight(all_ideas(), [draft], files, {}, SHIPPED, NOW)
    ready_held = pr(157, title='feat: Peel', labels=['hold'])
    assert 'docs/ideas/peel.md' in steward.in_flight(all_ideas(), [ready_held], files, {}, SHIPPED, NOW)


def test_ignored_pr_is_not_nudged():
    prs = [('derek/transit-trials', pr(449, hours=30))]
    checks = {'derek/transit-trials': {449: 'failure'}}
    rep = steward.build_report(ROADMAP, all_ideas(), SHIPPED, prs, {}, checks, [], {}, NOW)
    assert rep['nudge'] and rep['nudge'][0]['number'] == 449
    rep = steward.build_report(ROADMAP, all_ideas(), SHIPPED, prs, {}, checks, [], {'ignore': ['derek/transit-trials#449']}, NOW)
    assert rep['nudge'] == []


def test_workflow_file_pr_is_not_handed_to_derek():
    """Since 7 Dec 2026 a workflow-file pull request merges itself (AUTOMERGE_TOKEN), like any other."""
    ids = all_ideas()
    lock = pr(127, title='feat: same numbers on any processor')
    files = {'derek/diplo': {127: ['.github/workflows/tests.yml', 'tools/x.py', 'docs/ideas/lock.md']}}
    rep = steward.build_report(ROADMAP, ids, SHIPPED, [('derek/diplo', lock)], files, {}, [], {}, NOW)
    assert not [x for x in rep['nudge'] if x['number'] == 127]
    old = pr(127, hours=5, title='feat: same numbers on any processor')
    rep = steward.build_report(ROADMAP, ids, SHIPPED, [('derek/diplo', old)], files,
                               {'derek/diplo': {127: 'success'}}, [], {}, NOW)
    hit = [x for x in rep['nudge'] if x['number'] == 127]
    assert hit and not hit[0]['needs_derek'] and hit[0]['why'].startswith('green but not merged')


# ---- 7 Dec 2026 (Derek): the limit counts items still being built; shorter waits; START rehearsed

def test_built_item_waiting_to_ship_uses_no_slot():
    """Three items in flight, two of them with ready pull requests: only the draft is being built, so two slots are
    free, but the waiting items are never started a second time. Go-red: with both as drafts nothing starts."""
    ids = all_ideas()
    files = {150: ['docs/ideas/spot.md', 'tools/transit/pixel.py']}
    prs = [pr(139), pr(127), pr(150, draft=True)]
    flight = steward.in_flight(ids, prs, files, {}, SHIPPED, NOW)
    waiting = steward.waiting_to_ship(ids, prs, files, flight)
    assert waiting == {'docs/ideas/pixels.md': 139, 'docs/ideas/lock.md': 127}
    picks = [p for p, _, _ in steward.to_start(ROADMAP, ids, flight, waiting=waiting)]
    assert picks == ['docs/ideas/peel.md', 'docs/ideas/kepler.md']
    drafts = [pr(139, draft=True), pr(127, draft=True), pr(150, draft=True)]
    flight = steward.in_flight(ids, drafts, files, {}, SHIPPED, NOW)
    assert steward.waiting_to_ship(ids, drafts, files, flight) == {}
    assert steward.to_start(ROADMAP, ids, flight, waiting={}) == []
    # a ready pull request found through the idea file it edits (no pr: line) waits too
    ready = [pr(150)]
    flight = steward.in_flight(ids, ready, files, {}, SHIPPED, NOW)
    assert steward.waiting_to_ship(ids, ready, files, flight)['docs/ideas/spot.md'] == 150


def test_science_pr_adding_its_own_idea_file_is_in_flight_once():
    """diplo #171 (Silhouette) added its idea file in the same pull request, so main had no file to count and the
    steward saw a free slot that was not there."""
    ids = all_ideas()
    files = {171: ['docs/ideas/shape.md', 'tools/transit/fit.py'],
             167: ['docs/ideas/kepler.md', 'docs/ideas/extra-one.md', 'docs/ideas/extra-two.md', 'tools/gates.py'],
             172: ['docs/ideas/notes.md', 'docs/ideas/README.md']}
    prs = [pr(171, draft=True), pr(167), pr(172, title='docs: a new idea')]
    flight = steward.in_flight(ids, prs, files, {}, SHIPPED, NOW)
    assert flight['docs/ideas/shape.md'] == 'pull request #171 adds it'
    assert 'docs/ideas/kepler.md' in flight                       # #167 counts once, by the idea it edits
    assert not any('extra' in p or 'notes' in p for p in flight)
    assert steward.waiting_to_ship(ids, prs, files, flight) == {'docs/ideas/kepler.md': 167}


def test_report_counts_building_and_waiting_and_rehearsal_records_nothing():
    ids = {k: v for k, v in all_ideas().items() if k != 'docs/ideas/old.md'}
    files = {'derek/diplo': {150: ['docs/ideas/spot.md', 'tools/transit/pixel.py'],
                             154: ['docs/ideas/kepler.md', 'tools/transit/lc.py'],
                             160: ['docs/ideas/peel.md', 'tools/transit/periodic.py']}}
    prs = [('derek/diplo', pr(n, draft=d)) for n, d in ((139, False), (127, False), (150, True), (154, True), (160, True))]
    rep = steward.build_report(ROADMAP, ids, SHIPPED, prs, files, {}, [], {}, NOW)
    assert rep['building'] == 3 and rep['start'] == [] and steward.quiet(rep)
    assert steward.markdown(rep) == 'STEWARD: quiet (3 of 3 science slots in use; 2 more built and waiting to ship)'
    # one draft fewer: a slot is free and START carries the message word for word
    prs2 = [x for x in prs if x[1]['number'] != 160]
    rep = steward.build_report(ROADMAP, ids, SHIPPED, prs2, files, {}, [], {}, NOW)
    assert [x['idea'] for x in rep['start']] == ['docs/ideas/peel.md']
    msg = rep['start'][0]['message']
    assert msg.startswith('A science slot is free (2 of 3 in use). Please start a thread titled "Peel: Peel" '
                          'for `docs/ideas/peel.md`.')
    assert 'BEFORE any grading' in msg and 'sealed blind set' in msg and 'as a\n  draft' in msg
    assert '## START' in steward.markdown(rep) and '  > A science slot is free' in steward.markdown(rep)
    state = steward.update_state({}, rep, NOW)
    assert 'docs/ideas/peel.md' in state['started']
    # and the hour after, the started item holds its slot: nothing is started on top of it
    after = steward.build_report(ROADMAP, ids, SHIPPED, prs2, files, {}, [], state, NOW + dt.timedelta(hours=1))
    assert after['start'] == [] and after['building'] == 3
    # rehearsal with every slot full: shows what a free slot would start, marked, and main() never records it
    files3 = {'derek/diplo': {**files['derek/diplo'], 154: ['docs/ideas/brand-new.md', 'tools/transit/lc.py']}}
    live = steward.build_report(ROADMAP, ids, SHIPPED, prs, files3, {}, [], {}, NOW)
    assert live['building'] == 3 and live['start'] == [] and not live['rehearsal']
    full = steward.build_report(ROADMAP, ids, SHIPPED, prs, files3, {}, [], {}, NOW, rehearse=True)
    assert full['rehearsal'] and [x['idea'] for x in full['start']] == ['docs/ideas/kepler.md']
    assert steward.markdown(full).startswith('STEWARD: REHEARSAL, nothing recorded')


def test_start_message_without_a_code_name_asks_the_thread_to_pick_one():
    msg = steward.start_message('docs/ideas/spot.md', 'The pixel check', None, 1)
    assert '"<Codename>: The pixel check"' in msg and 'picks one' in msg and '(1 of 3 in use)' in msg


def test_draft_idle_is_half_a_day_for_science_and_two_days_for_the_rest():
    sci = ['docs/ideas/spot.md', 'tools/transit/pixel.py']
    assert steward.stuck('derek/diplo', pr(1, hours=13, draft=True), sci, 'none', NOW).startswith('draft')
    assert steward.stuck('derek/diplo', pr(1, hours=11, draft=True), sci, 'none', NOW) is None
    assert steward.stuck('derek/diplo', pr(1, hours=13, draft=True, title='ci: macs'), sci, 'none', NOW) is None
    assert steward.stuck('derek/diplo', pr(1, hours=13, draft=True), ['docs/x.md'], 'none', NOW) is None
    assert steward.stuck('derek/diplo', pr(1, hours=50, draft=True, title='ci: macs'), sci, 'none', NOW).startswith('draft')


def test_stuck_checks_are_flagged():
    """7 Dec 2026 (diplo #150): a run queued for hours with no jobs, or a startup failure, must be nudged."""
    old = (NOW - dt.timedelta(minutes=60)).isoformat()
    new = (NOW - dt.timedelta(minutes=10)).isoformat()
    q = lambda created, jobs=0: {'name': 'deep scorecard', 'status': 'queued', 'created_at': created, 'job_count': jobs}
    assert 'stuck in the queue for 60 min' in steward.run_problem([q(old)], NOW)
    assert steward.run_problem([q(new)], NOW) is None                      # still within the grace time
    assert steward.run_problem([q(old, jobs=3)], NOW) is None              # it has jobs: running, not stuck
    assert steward.run_problem([{'status': 'completed', 'conclusion': 'success'}], NOW) is None
    assert steward.run_problem([], NOW) is None
    assert 'startup_failure' in steward.run_problem([{'name': 'tests', 'status': 'completed',
                                                      'conclusion': 'startup_failure'}], NOW)
    why = steward.stuck('derek/diplo', pr(1), [], 'none', NOW, 'workflow "x" stuck in the queue for 60 min with no jobs')
    assert 're-run' in why and 'merge main' in why
    assert steward.stuck('derek/diplo', pr(1, labels=['hold']), [], 'none', NOW, 'x') is None


def test_stuck_checks_reach_the_report_and_renudge_rules():
    ids = all_ideas()
    prs = [('derek/diplo', pr(150))]
    prob = {'derek/diplo': {150: 'workflow "deep scorecard" stuck in the queue for 220 min with no jobs'}}
    rep = steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], {}, NOW, pr_runs=prob)
    assert [n['number'] for n in rep['nudge']] == [150] and 'stuck in the queue' in rep['nudge'][0]['why']
    state = steward.update_state({}, rep, NOW)
    again = steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], state, NOW + dt.timedelta(hours=1), pr_runs=prob)
    assert again['nudge'] == []                                            # once per RENUDGE_H, not hourly


def test_stuck_drafts_release_without_checks_and_billing_note():
    prob = 'workflow "x" failed at startup (startup_failure)'
    d = steward.stuck('derek/diplo', pr(1, draft=True), [], 'none', NOW, prob)
    assert 'startup_failure' in d and 'tell Derek once' in d
    rel = pr(2, hours=2, ref='release-please--branches--main', title='chore(main): release 0.12.0')
    assert steward.stuck('derek/diplo', rel, [], 'none', NOW).startswith('release pull request: no check has started')
    assert steward.stuck('derek/diplo', rel, [], 'pending', NOW) is None


def test_self_check_and_daily_review():
    ids = all_ideas()
    prs = [('derek/diplo', pr(150))]
    fresh = {'last_ok': NOW.isoformat(), 'last_review': NOW.isoformat()}
    ok = steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], fresh, NOW + dt.timedelta(hours=1))
    assert not ok['self_check'] and not ok['daily_review']
    # first run ever (no keys in the state): nothing fires, so existing quiet hours stay quiet
    assert not steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], {}, NOW)['daily_review']
    stale = steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], fresh, NOW + dt.timedelta(hours=5))
    assert 'missed' in stale['self_check'][0] and stale['daily_review'] and not steward.quiet(stale)
    empty = steward.build_report(ROADMAP, ids, SHIPPED, [], {}, {}, [], fresh, NOW)
    assert any('no open pull requests' in x for x in empty['self_check'])
    daily = steward.build_report(ROADMAP, ids, SHIPPED, prs, {}, {}, [], fresh, NOW + dt.timedelta(hours=25))
    assert daily['daily_review'] and '## REVIEW' in steward.markdown(daily)
    st = steward.update_state(fresh, daily, NOW + dt.timedelta(hours=25))
    assert steward.hours_since(st['last_review'], NOW + dt.timedelta(hours=25)) == 0
    assert steward.update_state({}, ok, NOW)['last_ok'] and steward.update_state({}, ok, NOW)['last_review']


def test_no_checks_nudge_key_is_stable_across_hours():
    rel = pr(2, hours=2, ref='release-please--branches--main', title='chore(main): release 0.12.0')
    a = steward.build_report(ROADMAP, all_ideas(), SHIPPED, [('derek/diplo', rel)], {}, {}, [], {}, NOW)
    state = steward.update_state({}, a, NOW)
    later = dt.datetime.fromtimestamp(NOW.timestamp() + 1800, dt.timezone.utc)
    b = steward.build_report(ROADMAP, all_ideas(), SHIPPED, [('derek/diplo', pr(2, hours=2.5, ref=rel['head']['ref'], title=rel['title']))],
                             {}, {}, [], state, later)
    assert a['nudge'] and b['nudge'] == []      # same problem 30 min later is not nudged again


def test_release_pr_with_a_red_required_check_is_named():
    t = (NOW - dt.timedelta(hours=3)).isoformat()
    sts = [{'context': 'trackway', 'state': 'failure', 'updated_at': t},
           {'context': 'trackway', 'state': 'success', 'updated_at': t},      # older, ignored
           {'context': 'deep scorecard', 'state': 'pending', 'updated_at': t},
           {'context': 'tests', 'state': 'failure', 'updated_at': t}]         # not a release gate
    red = steward.red_gates(sts, NOW)
    assert list(red) == ['trackway'] and round(red['trackway']) == 3
    rel = pr(2, hours=1, title='chore(main): release 0.17.0', ref='release-please--x')
    why = steward.stuck('derek/diplo', rel, [], 'success', NOW, red=red)
    assert 'trackway (red 180 min)' in why and 'release-fix' in why
    assert steward.stuck('derek/diplo', rel, [], 'success', NOW, red={'trackway': 0.4}) is None   # red under 30 minutes


def test_release_pr_held_for_docs_only_is_not_nudged():
    """diplo 0.17.1 (8 Dec 2026): only documentation commits, so the release bot holds it and starts no checks."""
    docs = pr(3, hours=8, ref='release-please--branches--main', title='chore(main): release 0.17.1')
    docs['body'] = '## [0.17.1](x) (2026-12-08)\n\n\n### Documentation\n\n* after-ship bookkeeping (#222)\n'
    assert steward.held_release(docs)
    assert steward.stuck('derek/diplo', docs, [], 'none', NOW) is None
    assert steward.stuck('derek/diplo', docs, [], 'pending', NOW) is None
    real = dict(docs, body=docs['body'] + '\n### Bug Fixes\n\n* a fix (#9)\n')            # go-red: a real fix is nudged
    assert not steward.held_release(real)
    assert steward.stuck('derek/diplo', real, [], 'none', NOW).startswith('release pull request: no check')
    assert not steward.held_release(dict(docs, body=''))                                  # unknown body: not held


def test_start_skips_idea_whose_pull_request_is_a_held_draft():
    held = pr(157, title='feat: Peel', draft=True, labels=['hold'])
    rep = steward.build_report(ROADMAP, all_ideas(), SHIPPED, [('derek/diplo', held)], {'derek/diplo': {157: ['docs/ideas/peel.md', 'tools/x.py']}}, {}, [], {}, NOW)
    assert 'docs/ideas/peel.md' not in [x['idea'] for x in rep['start']]

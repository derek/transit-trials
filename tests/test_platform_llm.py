"""tools/platform_llm.py: the safety rules around the model's ledger moves (no network, no key needed)."""
import platform_llm as p

LEDGER = """## Gaia focus
### B, remaining work, in this order
Intro line.
- B1. first CLAIMED 2026-12-03 by a run
- B2. second
## Queue (take the first)
Preamble.
- Q1 alpha
  continuation of alpha
- Q2 beta
## Thread work
- T1 not editable
## Waiting (skip)
- W1 blocked thing
## Done
- d1
## Ledger review log
- old entry
""".split('\n')


def parsed():
    return p.parse(LEDGER)


def test_parse_keeps_continuation_lines_and_pins_claimed():
    q = parsed()['Q'][3]
    assert len(q) == 2 and 'continuation' in q[0].text
    assert parsed()['G'][3][0].pinned and not parsed()['G'][3][1].pinned


def test_move_changes_only_position_and_adds_a_note():
    pr = parsed()
    before = p.multiset(pr)
    q1 = pr['Q'][3][0].id
    applied, skipped = p.apply_moves(pr, [{'id': q1, 'to': 'W', 'after': 'TOP', 'why': 'blocked'}], '4 Dec 05:00Z')
    assert applied == [q1] and not skipped
    assert p.multiset(pr) == before            # no line lost or edited beyond the note
    assert pr['W'][3][0].text.startswith('- (moved 4 Dec 05:00Z by nightly review: blocked) Q1 alpha')


def test_claimed_line_never_moves_go_red():
    pr = parsed()
    claimed = pr['G'][3][0].id
    applied, skipped = p.apply_moves(pr, [{'id': claimed, 'to': 'W', 'after': 'END', 'why': 'x'}], 's')
    assert not applied and skipped[0][1] == 'CLAIMED lines never move'


def test_bad_ids_sections_and_positions_are_skipped_not_guessed():
    pr = parsed()
    q1 = pr['Q'][3][0].id
    moves = [{'id': 'nope', 'to': 'Q', 'after': 'TOP'}, {'id': q1, 'to': 'Z', 'after': 'TOP'},
             {'id': q1, 'to': 'Q', 'after': 'missing'}]
    applied, skipped = p.apply_moves(pr, moves, 's')
    assert not applied and len(skipped) == 3


def test_render_round_trip_and_other_sections_untouched():
    pr = parsed()
    new = p.render(LEDGER, pr)
    assert '- T1 not editable' in new and '- d1' in new and '- old entry' in new
    assert [l for l in new if l.strip()] == [l for l in LEDGER if l.strip()]


def test_writeup_check_flags_made_up_numbers_and_banned_words():
    src = 'We searched 160 stars; 3 passed.'
    assert p.check_text('160 stars searched, 3 passed.', src) == []
    assert any('999' in x for x in p.check_text('999 stars searched.', src))
    assert any('banned' in x for x in p.check_text('A confirmed planet.', src))


def test_queue_review_moves_change_only_priority_and_blocked_by(tmp_path):
    import hunt_queue as hq
    root = str(tmp_path / 'hunts')
    for i, (slot, pri) in enumerate([('queue', 10), ('queue', 20), ('queue', 30)], 1):
        hq.new_item('queue', {'id': f'Q-000{i}', 'title': f't{i}', 'slot': slot, 'priority': pri}, f'body {i}', root)
    hq.new_item('queue', {'id': 'Q-0004', 'title': 'run', 'slot': 'queue', 'priority': 5}, 'body 4', root)
    hq.claim_local(hq.get('Q-0004', root), 'session_a')
    q = hq.load('queue', root)
    bodies = {x['id']: x['_body'] for x in q}
    applied, skipped = p.apply_queue_moves(hq, q, [
        {'id': 'Q-0003', 'to': 'Q', 'after': 'TOP', 'why': 'new kind'},
        {'id': 'Q-0001', 'to': 'W', 'after': 'END', 'why': 'waits for a fix'},
        {'id': 'Q-0004', 'to': 'W', 'after': 'END'},            # go red: running items never move
        {'id': 'Q-0002', 'to': 'Q', 'after': 'Q-0099'}], 's')  # go red: bad position
    assert applied == ['Q-0003', 'Q-0001'] and [s[0] for s in skipped] == ['Q-0004', 'Q-0002']
    after = {x['id']: x for x in hq.load('queue', root)}
    assert after['Q-0003']['priority'] < after['Q-0002']['priority']
    assert after['Q-0001']['blocked_by'].endswith('waits for a fix') and after['Q-0002']['blocked_by'] == ''
    assert {k: v['_body'] for k, v in after.items()} == bodies       # no text changed
    assert hq.problems(root) == []


def test_api_call_refused_unless_switched_on(monkeypatch):
    import pytest
    monkeypatch.delenv('PLATFORM_LLM_ON', raising=False)
    with pytest.raises(SystemExit) as e:
        p.ask('s', 'u', 'test')
    assert e.value.code == 5

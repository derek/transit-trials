"""tools/ml_opinion.py: NASA ExoMiner++ as an information-only second opinion (1 Dec 2026).

Checks the parts that decide what a case page says: which NASA detection counts as our signal, the plain line,
and that a failed look-up is 'not measured', never a score. Running NASA's container itself needs Docker and
MAST, so it is not run here."""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import ml_opinion as m


def row(P, t0=1000.0, score=0.9, std=0.05, mode='ffi', sr='56-69', uid='1-1-S56-69'):
    a, b = (sr + '-' + sr).split('-')[:2]
    return dict(uid=uid, tic=1, mode=mode, sector_run=sr, n_sectors=int(b) - int(a) + 1, tce_period=P,
                tce_time0bk=t0, tce_depth_ppm=1000.0, score=score, score_std=std)


def test_period_relation():
    assert m.period_relation(11.1827, 11.18258) == 'same'
    assert m.period_relation(11.1827, 22.3654) == 'related'           # NASA found double the period
    assert m.period_relation(11.1827, 5.59135) == 'related'           # half
    assert m.period_relation(2.30312, 884.91) is None                 # Whisper: an unrelated NASA signal
    assert m.period_relation(None, 3.0) is None


def test_single_dip_matches_on_event_time():
    # Solo: NASA folded our dip (BTJD 3575.8466) at 10.07 days from an epoch 10 days earlier
    assert m.covers_event(10.0721, 3565.7747, 3575.8466)
    assert not m.covers_event(10.0721, 3565.7747, 3580.0)
    case = dict(period=None, event_btjd=3575.8466)
    match, chosen = m.classify(case, [row(10.0721, 3565.7747, score=0.04)])
    assert match == 'nasa_version' and len(chosen) == 1
    line = m.result_line(match, chosen, case)
    assert 'does not judge our signal' in line and 'never changes the verdict' in line


def test_same_signal_line_and_unrelated_signal():
    case = dict(period=11.1827, event_btjd=None)
    match, chosen = m.classify(case, [row(11.18258, score=0.895, std=0.079), row(884.9, score=0.0)])
    assert match == 'same' and [c['tce_period'] for c in chosen] == [11.18258]
    line = m.result_line(match, chosen, case)
    assert '0.90 out of 1' in line and 'Sectors 56-69' in line and '±0.08' in line
    assert m.classify(dict(period=2.30312, event_btjd=None), [row(884.9)]) == ('none', [])


def test_no_detection_is_not_available_never_a_score():
    """Made to fail on purpose: with no NASA detection, there must be no score and the line must say so."""
    line = m.result_line('none', [], dict(period=3.0, event_btjd=None))
    assert line.startswith('Not available') and 'out of 1' not in line


def test_failed_lookup_is_unmeasured(monkeypatch, tmp_path):
    """An outage is 'not measured', never a pass and never a score."""
    case_dir = tmp_path / 'TTC-9999'
    case_dir.mkdir()
    (case_dir / 'case.yaml').write_text('number: TTC-9999\ncode_name: Test\nkind: planet-candidate\nname: TIC 1.01\n'
                                        'facts:\n  - {label: Period, value: "3.0 days"}\n')
    def outage(tic):
        raise ConnectionError('MAST down')
    monkeypatch.setattr(m, 'dv_runs', outage)
    case, res = m.opinion(str(case_dir), str(tmp_path / 'work'), 'test')
    assert res['status'] == 'unmeasured' and res['match'] is None and 'headline' not in res
    assert 'never counted as a pass' in res['result']
    test, block = m.case_yaml_entry(res)
    assert 'outcome: info' in test and 'match: unmeasured' in block and 'score:' not in block


def test_write_case_yaml_keeps_other_lines(tmp_path):
    src = os.path.join(HERE, '..', 'cases', 'TTC-0014', 'case.yaml')
    d = tmp_path / 'case'
    d.mkdir()
    shutil.copy(src, d / 'case.yaml')
    before = [l for l in (d / 'case.yaml').read_text().split('\n') if not l.startswith('  - {test: ml_opinion,')]
    res = dict(result='ExoMiner++ scores it 0.90.', image=m.IMAGE, run_utc='2026-12-01T08:00:00Z', match='same',
               headline=dict(score=0.895, spread=0.079, data='TESS full-frame data, Sectors 56-69'))
    m.write_case_yaml(str(d), res)
    m.write_case_yaml(str(d), res)                                     # twice: replaces, never duplicates
    after = (d / 'case.yaml').read_text().split('\n')
    assert sum(l.startswith('  - {test: ml_opinion,') for l in after) == 1
    assert sum(l == 'ml_opinion:' for l in after) == 1
    fpp = [i for i, l in enumerate(after) if l.startswith('  - {test: fpp,')][0]
    assert after[fpp + 1].startswith('  - {test: ml_opinion,')            # right after its peer, TRICERATOPS
    kept = [l for l in after if not l.startswith('  - {test: ml_opinion,')]
    assert [l for l in before if l and not l.startswith('ml_opinion') and not l.startswith('  ') or l.startswith('  - {test:')] == \
           [l for l in kept if l and not l.startswith('ml_opinion') and not l.startswith('  ') or l.startswith('  - {test:')]

"""The "never get worse" gate (tools/scorecard.py, tests/scorecard_baseline.json).

- every fast-tier metric is at least as good as the frozen baseline (runs on every pull request);
- the committed baseline is no worse than the one on origin/main (it only moves up);
- go-red: a loosened gate and a missing metric are both caught as WORSE.
"""
import copy, json, os, subprocess

import pytest
import scorecard as sc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope='module')
def fast_scores():
    return sc.fast(procs=os.cpu_count() or 2)


def test_no_metric_worse_than_baseline(fast_scores):
    cur, info = fast_scores
    rows = sc.compare(cur, sc.load_baseline()['metrics'])
    worse = [r for r in rows if r[3] == 'WORSE']
    assert not worse, 'Scored worse than the baseline:\n' + sc.markdown(worse) + \
        '\nSynthetic detail: ' + json.dumps([r for r in info['synthetic'] if r['kind'] == 'planet'])


def test_baseline_only_moves_up():
    try:
        old = subprocess.run(['git', 'show', 'origin/main:tests/scorecard_baseline.json'], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip('no baseline on origin/main yet (the PR that adds it)')
    old = json.loads(old)['metrics']
    new = sc.load_baseline()['metrics']
    assert sc.dominates(new, old), f'baseline lowered: {old} -> {new}'


def test_every_baseline_metric_is_known():
    assert set(sc.load_baseline()['metrics']) <= set(sc.METRICS)


def test_go_red_loosened_cutoff_raises_null_false_alarms():
    cal = copy.deepcopy(sc.current_periodic_cal())
    for g in cal['gates']:
        if g['id'] == 'G0_stat':
            g['cut_by']['cuts'] = {k: 0.0 for k in g['cut_by']['cuts']}     # "make the candidate pass"
    cur = dict(sc.load_baseline()['metrics'], null_false_alarms=sc.replay_null(cal))
    rows = {k: st for k, _, _, st in sc.compare(cur, sc.load_baseline()['metrics'])}
    assert rows['null_false_alarms'] == 'WORSE'


def test_go_red_missing_metric_is_worse_not_pass():
    base = sc.load_baseline()['metrics']
    cur = {k: v for k, v in base.items() if k != 'toi_signals_pass'}
    rows = {k: st for k, _, _, st in sc.compare(cur, base)}
    assert rows['toi_signals_pass'] == 'WORSE'


def test_dominates_ratchet():
    assert sc.dominates({'syn_planets_pass': 10, 'syn_false_alarms': 0}, {'syn_planets_pass': 9, 'syn_false_alarms': 0})
    assert not sc.dominates({'syn_planets_pass': 10, 'syn_false_alarms': 1}, {'syn_planets_pass': 9, 'syn_false_alarms': 0})
    assert not sc.dominates({'syn_planets_pass': 8}, {'syn_planets_pass': 9})
    assert not sc.dominates({}, {'syn_planets_pass': 9})

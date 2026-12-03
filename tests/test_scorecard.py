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


# ---- audit finding 1: the false-alarm side of the scorecard (pooled null, answer key, ranges) ----
def test_pooled_null_reads_every_listed_search_and_is_at_baseline():
    fa, n = sc.replay_pooled_null(sc.current_periodic_cal())
    assert n > 300, 'the pooled upside-down files were not read'
    assert fa <= sc.load_baseline()['metrics'].get('pooled_null_false_alarms', fa)


def test_go_red_loosened_cutoff_raises_pooled_null_false_alarms():
    cal = copy.deepcopy(sc.current_periodic_cal())
    for g in cal['gates']:
        if g['id'] in ('G0_stat',):
            g['cut_by']['cuts'] = {k: 0.0 for k in g['cut_by']['cuts']}
        if g['id'] == 'G1_oot':
            g['cut'] = 1e9                                   # "loosen the flatness test so more planets pass"
    assert sc.replay_pooled_null(cal)[0] > sc.replay_pooled_null(sc.current_periodic_cal())[0]


def test_wilson_range_and_rule_of_three():
    lo, hi = sc.wilson(42, 60)
    assert abs(lo - 0.575) < 0.005 and abs(hi - 0.801) < 0.005
    assert sc.range_text('deep_null_false_alarms', 0) == 'under 3.0%'
    assert sc.range_text('deep_inject_pass', 42) == '57-80%'
    assert sc.range_text('cbp_planets_pass', 5) == ''        # no fixed number of trials recorded: no range


def test_dev_half_is_a_fixed_even_split():
    picks = [sc.dev_half(t) for t in range(100000, 102000)]
    assert 900 < sum(picks) < 1100 and sc.dev_half(38699429) == sc.dev_half(38699429)


def test_small_answer_key_counts_only_its_half_and_unmeasured_is_neither(tmp_path, monkeypatch):
    import gzip
    cal = sc.current_periodic_cal()
    good = json.loads(open(os.path.join(ROOT, 'tests', 'expected_values.json')).read())
    rows = sc._jsonl(os.path.join(sc.TV, 'toi_triage.jsonl.gz'))
    ok = next(r for r in rows if 'vet' in r and sc.quality_pass(r['vet'], r['star'], cal)[0])
    bad = dict(ok['vet'], sec05=ok['vet']['depth'], sec05_e=ok['vet']['depth'] / 20)      # a clear second eclipse
    empty = {k: None for k in ok['vet']}
    dev = [t for t in range(1, 200) if sc.dev_half(t)][:3]; locked = [t for t in range(1, 200) if not sc.dev_half(t)][:1]
    key = [dict(group='planet', tic=dev[0], V=ok['vet'], star=ok['star']), dict(group='fp', tic=dev[1], V=bad, star=ok['star']),
           dict(group='fp', tic=dev[2], V=empty, star=ok['star']), dict(group='planet', tic=locked[0], V=ok['vet'], star=ok['star'])]
    f = tmp_path / 'key.jsonl.gz'
    with gzip.open(f, 'wt') as fh:
        fh.write('\n'.join(json.dumps(k) for k in key))
    monkeypatch.setattr(sc, 'SMALL_KEY', str(f))
    assert sc.small_answer_key(cal) == dict(kept=1, n_planets=1, caught=1, n_fps=2)       # the empty one is not "caught"
    assert sc.small_answer_key(cal, locked=True) == dict(kept=1, n_planets=1, caught=0, n_fps=0)
    monkeypatch.setattr(sc, 'SMALL_KEY', str(tmp_path / 'missing.gz'))
    assert sc.small_answer_key(cal) is None


def test_realistic_fake_is_limb_darkened_and_grazing_ones_are_shallower_and_shorter():
    import numpy as np
    from transit import inject
    L = sc.syn_lc(1); L = dict(L, f=np.ones(len(L['t'])))
    mid = inject.transit(L, P=5.0, t0=1502.0, rp_rs=0.05, a_rs=25.0, b=0.0)['f']
    graze = inject.transit(L, P=5.0, t0=1502.0, rp_rs=0.05, a_rs=25.0, b=1.0)['f']
    assert 1 - mid.min() > 0.05 ** 2                       # limb darkening: deeper than k^2 at the centre
    assert 0 < 1 - graze.min() < 0.5 * (1 - mid.min()) and (graze < 1).sum() < (mid < 1).sum()
    kw, info = inject.physical_draw(np.random.default_rng(1), 0.45, 0.45)
    assert 1 <= kw['P'] <= 50 and 0 <= kw['b'] <= 1 and 1 <= info['rp_re'] <= 4


def test_shards_cover_every_deep_job_exactly_once():
    jobs = [(i, False, None) for i in range(103)]
    for n in (1, 3, 8):
        parts = [sc.shard_jobs(jobs, k, n) for k in range(n)]
        assert sorted(j for p in parts for j in p) == sorted(jobs)       # none dropped, none run twice
        assert max(map(len, parts)) - min(map(len, parts)) <= 1          # evenly spread


def test_go_red_invalid_shard_is_refused():
    for k, n in ((3, 3), (-1, 4), (0, 0)):
        with pytest.raises(ValueError):
            sc.shard_jobs([1, 2, 3], k, n)

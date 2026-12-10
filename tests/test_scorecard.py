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
    assert sc.dominates(new, old, sc.accepted_tradeoffs()), f'baseline lowered: {old} -> {new}'


def test_tradeoffs_are_exact_written_decisions():
    for t in json.load(open(sc.TRADEOFFS))['tradeoffs']:
        assert t['metric'] in sc.METRICS and t['decided'] and t['decision'] and t['why']
        assert (t['to'] - t['from']) * sc.METRICS[t['metric']][1] < 0, 'a trade-off entry must be a step down'


def test_go_red_tradeoff_allows_only_the_listed_step():
    ok = {('small_fps_caught', 38, 37)}
    assert sc.dominates({'small_fps_caught': 37}, {'small_fps_caught': 38}, ok)
    assert not sc.dominates({'small_fps_caught': 36}, {'small_fps_caught': 38}, ok)      # further than accepted
    assert not sc.dominates({'small_fps_caught': 36}, {'small_fps_caught': 37}, ok)      # a second, unlisted drop
    assert not sc.dominates({'small_planets_kept': 51}, {'small_planets_kept': 52}, ok)  # another metric


def test_run_exits_clean_only_for_accepted_steps():
    ok = {('small_fps_caught', 38, 37)}
    rows = [('small_fps_caught',), ('small_planets_kept',)]
    base = {'small_fps_caught': 38, 'small_planets_kept': 52}
    still, acc = sc.split_accepted(rows[:1], base, {'small_fps_caught': 37}, ok)
    assert still == [] and acc == rows[:1]
    still, acc = sc.split_accepted(rows, base, {'small_fps_caught': 37, 'small_planets_kept': 51}, ok)
    assert still == rows[1:] and acc == rows[:1]                      # another metric still fails the run
    still, acc = sc.split_accepted(rows[:1], base, {'small_fps_caught': 36}, ok)
    assert still == rows[:1] and acc == []                            # further than the accepted step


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


def test_fast_tier_saved_on_another_machine_scores_the_same(tmp_path, monkeypatch, capsys):
    # the deep scorecard workflow runs the fast tier beside the real-star slices and scores from its saved file;
    # the table must be exactly what one machine running both would print (5 Dec 2026, release-cycle speed)
    base = sc.load_baseline()['metrics']
    fake = {k: v for k, v in base.items() if sc.METRICS[k][0] == 'fast'}
    info = dict(calibration='x', denominators={k: 10 for k in fake})
    monkeypatch.setattr(sc, 'fast', lambda procs=4: (dict(fake), dict(info)))
    f = tmp_path / 'fast.json'
    assert sc.main(['--fast-only', '--out', str(f)]) == 0
    capsys.readouterr()
    rc1 = sc.main(['--markdown'])
    one_machine = capsys.readouterr().out
    monkeypatch.setattr(sc, 'fast', lambda procs=4: (_ for _ in ()).throw(AssertionError('must not rerun the fast tier')))
    rc2 = sc.main(['--markdown', '--fast-from', str(f)])
    assert (rc1, one_machine) == (rc2, capsys.readouterr().out)


def test_go_red_fast_only_needs_somewhere_to_save():
    with pytest.raises(SystemExit):
        sc.main(['--fast-only'])


def test_sharded_deep_totals_equal_an_unsharded_run(tmp_path, monkeypatch):
    # prove splitting the real-star searches over machines cannot move a number: every job's result is stored under
    # a name made from the job itself, so n slices merged = one run (stubbed search, real job list and real scoring)
    import hashlib
    from transit import data
    monkeypatch.setattr(data, 'star', lambda tic: dict(rad=1.0))
    import numpy as np
    monkeypatch.setattr(data, 'load', lambda tic: dict(t=np.linspace(0, 27, 500), f=np.ones(500), q=np.zeros(500, int),
                                                       e=np.full(500, 1e-4)))

    def fake(job):
        h = int(hashlib.sha256(repr(job).encode()).hexdigest(), 16)
        return dict(tic=job[0], signals=[dict(P=float(h % 7 + 1), ok=bool(h % 3), verdict='x', dup_of=None)])
    monkeypatch.setattr(sc, '_deep_search_triage', fake)
    class P:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def imap_unordered(self, f, it, chunksize=1): return map(f, it)
        def map(self, f, it, chunksize=1): return list(map(f, it))
    monkeypatch.setattr(sc, 'Pool', lambda n: P())
    whole_m, whole_i = sc.deep(1, n_null=20, n_inject=6, n_long=4, n_phys=4)
    merged = tmp_path / 'merged'
    for k in range(8):
        sc.deep(1, n_null=20, n_inject=6, n_long=4, n_phys=4, resume_dir=str(tmp_path / f's{k}'), shard=(k, 8))
        import shutil
        shutil.copytree(tmp_path / f's{k}', merged, dirs_exist_ok=True)
    part_m, part_i = sc.deep(1, n_null=20, n_inject=6, n_long=4, n_phys=4, resume_dir=str(merged))
    assert part_m == whole_m
    assert part_i == whole_i


def test_shards_by_measured_seconds_finish_together_and_still_cover_every_job_once():
    jobs = [(i, False, None) for i in range(60)]
    costs = {sc.job_key(j): (400.0 if j[0] % 10 == 0 else 20.0 + j[0]) for j in jobs}          # a few slow jobs
    for n in (4, 12):
        parts = [sc.shard_jobs(jobs, k, n, costs) for k in range(n)]
        assert sorted(j for p in parts for j in p) == sorted(jobs)
        loads = [sum(costs[sc.job_key(j)] for j in p) for p in parts]
        assert max(loads) < 1.25 * sum(loads) / n
        assert parts == [sc.shard_jobs(jobs, k, n, costs) for k in range(n)]                 # the same answer every time
    # too few timed jobs (or none): the old every-n-th sharing
    assert sc.shard_jobs(jobs, 1, 4, {}) == [j for i, j in enumerate(jobs) if i % 4 == 1]
    assert sc.shard_jobs(jobs, 1, 4, {sc.job_key(jobs[0]): 5.0}) == [j for i, j in enumerate(jobs) if i % 4 == 1]


def test_job_timings_are_kept_next_to_each_saved_result(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, '_deep_search_triage', lambda j: dict(tic=j[0], signals=[]))
    jobs = [(1, False, None), (2, False, None)]
    sc._map_resumable(jobs, 1, str(tmp_path))
    out = tmp_path / 'costs.json'
    assert sc.write_costs(str(tmp_path), str(out)) == 2
    assert set(json.load(open(out))) == {sc.job_key(j) for j in jobs}
    again = sc._map_resumable(jobs, 1, str(tmp_path))                  # saved results are read back unchanged
    assert [r['tic'] for r in again] == [1, 2] and all('secs' not in r for r in again)


def test_a_damaged_saved_result_is_run_again_not_trusted(tmp_path, monkeypatch):
    # 6 Dec 2026: the deep scorecard on diplo PR 138 crashed with "Extra data" on a saved result made of two copies
    # run together. A damaged file must make the job run again (go red: json.load used to raise and end the run).
    monkeypatch.setattr(sc, '_deep_search_triage', lambda j: dict(tic=j[0], signals=[]))
    jobs = [(1, False, None), (2, False, None)]
    sc._map_resumable(jobs, 1, str(tmp_path))
    bad = tmp_path / (sc.job_key(jobs[0]) + '.json')
    bad.write_text(bad.read_text() + bad.read_text())                 # two copies run together
    (tmp_path / (sc.job_key(jobs[1]) + '.json')).write_text('{"tic": 2, "sig')   # cut off half way
    again = sc._map_resumable(jobs, 1, str(tmp_path))
    assert [r['tic'] for r in again] == [1, 2]
    assert json.loads(bad.read_text())['tic'] == 1                     # and the file is written whole again


def test_a_job_listed_twice_goes_to_one_slice_and_runs_once(tmp_path, monkeypatch):
    # 6 Dec 2026 (diplo PR 138): 36 jobs were listed twice in the deep job list, two slices ran each and both saved the
    # same file; collecting the slices then wrote that file twice at once, two copies run together. Go red: before
    # this fix both copies of a job went to different slices.
    jobs = [(i, False, None) for i in range(30)] + [(3, False, None), (7, False, None), (3, False, None)]
    for costs in ({}, {sc.job_key(j): 10.0 + j[0] for j in jobs}):
        for n in (4, 16):
            parts = [sc.shard_jobs(jobs, k, n, costs) for k in range(n)]
            flat = [j for p in parts for j in p]
            assert sorted(flat) == sorted(set(jobs))                    # every distinct job once, on one slice
    log = tmp_path / 'calls.txt'                                        # the jobs run in worker processes

    def job(j):
        with open(log, 'a') as fh:
            fh.write(f'{j[0]}\n')
        return dict(tic=j[0], signals=[])
    monkeypatch.setattr(sc, '_deep_search_triage', job)
    res = sc._map_resumable(jobs, 1, str(tmp_path / 'resume'))
    assert [r['tic'] for r in res] == [j[0] for j in jobs]
    assert sorted(map(int, log.read_text().split())) == sorted(j[0] for j in set(jobs))   # repeated jobs ran once each


def test_scorecard_reads_stars_as_diplos_config_does(monkeypatch):
    """DIPLO Cadence: the scorecard enters data.plan.for_config('quick') when the installed DIPLO has it, and does
    nothing with an older DIPLO (so its numbers stay exactly the older ones)."""
    from transit import data
    monkeypatch.delenv(sc.PLAN_ENV, raising=False)
    if not hasattr(data.plan if hasattr(data, 'plan') else None, 'for_config'):
        assert sc.use_diplo_lightcurves() is None
        assert sc.PLAN_ENV not in os.environ
    entered = []

    class FakePlan:
        def __enter__(self):
            entered.append(True)
            return self

    class FakeFactory:
        @staticmethod
        def for_config(ref):
            assert ref == 'quick'
            return FakePlan()
    monkeypatch.setattr(data, 'plan', FakeFactory, raising=False)
    assert isinstance(sc.use_diplo_lightcurves(), FakePlan) and entered == [True]
    assert os.environ[sc.PLAN_ENV] == 'quick'


def test_planted_fakes_plan_file_gives_same_jobs(tmp_path, monkeypatch):
    """The planted-fake job lists saved by one step and read by the next have exactly the same job names (so exactly the
    same saved results), without loading a light curve the second time."""
    import numpy as np
    from transit import data
    import scorecard as sc
    calls = []

    def star(tic):
        return dict(rad=1.0, mass=1.0)

    def load(tic):
        calls.append(tic)
        return dict(t=np.arange(0, 50, 0.1) + 1500.0)
    monkeypatch.setattr(data, 'star', star)
    monkeypatch.setattr(data, 'load', load)
    monkeypatch.setattr(sc, 'long_injections', lambda stars, n: [(stars[0], (30.0, 1510.0, 3.0, 1e-3))])
    monkeypatch.setattr(sc, 'physical_injections', lambda stars, n: [(stars[0], dict(P=5.0, t0=1501.5, rp=0.01))])
    null = list(range(100, 110))
    plan = str(tmp_path / 'plan.json')
    built = sc._planted_fakes(null, 7, 5, 1, 1, plan)
    n_calls = len(calls)
    assert n_calls > 0
    again = sc._planted_fakes(null, 7, 5, 1, 1, plan)
    assert len(calls) == n_calls
    for x, y in zip(built, again):
        assert [sc.job_key(j) for j in x] == [sc.job_key(j) for j in y]


# ---- measuring stage kept and reused (9 Dec 2026): a deep job's measured dips saved under a hash of what measuring reads
def _old_triage(args):
    """The deep job as it was before the measuring stage was split from the judging (a frozen copy, for comparison)."""
    tic, invert, inj = args
    from transit import pipeline, data, periodic, inject, vet
    cal = sc.current_periodic_cal()
    L = data.load(tic); st = data.star(tic)
    if inj and isinstance(inj, dict):
        L = inject.transit(L, **inj)
    elif inj:
        L = inject.periodic(L, *inj)
    res = periodic.search(L, st, invert=invert)
    prepped = periodic.prep(L, invert=invert, star=st)
    sig = [dict(vet=vet.measure(L, st, pk, prepped=prepped, invert=invert)) for pk in res['peaks']]
    for d in sig:
        d['ok'], d['res'] = sc.quality_pass(d['vet'], st, cal)
    pipeline.mark_duplicates(sig, prepped[0])
    return dict(tic=tic, signals=[dict(P=d['vet']['P'], ok=bool(d['ok']), verdict=d['res'].verdict, dup_of=d['dup_of'],
                                       nonpass={g: o for g, o, _, _ in d['res'].outcomes
                                                if o != 'pass' and g not in sc.KNOWN_GATES}) for d in sig])


@pytest.fixture
def syn_stars(monkeypatch):
    from transit import data
    cases = dict((c[0], c) for c in sc.syn_cases())
    lcs = {1: sc.build_syn(cases['planet P=3.7 d=0.004'][2]), 2: sc.build_syn(cases['noise 0'][2]),
           3: sc.build_syn(cases['eclipsing binary, odd/even'][2])}
    monkeypatch.setattr(data, 'load', lambda tic: {k: (v.copy() if hasattr(v, 'copy') else v) for k, v in lcs[tic].items()})
    monkeypatch.setattr(data, 'star', lambda tic: dict(sc.SYN_STAR, tic=tic))
    for k in ('SCORECARD_MEASURE_FP', 'SCORECARD_MEASURE_IN', 'SCORECARD_MEASURE_OUT', 'SCORECARD_MEASURE_VERIFY'):
        monkeypatch.delenv(k, raising=False)
    return lcs


JOBS = [(1, False, None), (2, True, None), (3, False, None)]


def test_split_job_gives_the_old_result(syn_stars):
    for j in JOBS:
        assert sc._deep_search_triage(j) == _old_triage(j)


def test_saved_dips_are_reused_and_judged_again(syn_stars, tmp_path, monkeypatch):
    monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-one')
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    first = [sc._deep_search_triage(j) for j in JOBS]
    assert first == [_old_triage(j) for j in JOBS]
    assert len(os.listdir(tmp_path / 'a')) == len(JOBS)
    # second run reads them: nothing is measured (a measuring call would fail)
    from transit import periodic
    monkeypatch.setenv('SCORECARD_MEASURE_IN', str(tmp_path / 'a'))
    monkeypatch.setattr(periodic, 'search', lambda *a, **k: pytest.fail('measured again'))
    assert [sc._deep_search_triage(j) for j in JOBS] == first


def test_reuse_judges_with_todays_cutoffs(syn_stars, tmp_path, monkeypatch):
    monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-one')
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    sc._deep_search_triage(JOBS[0])
    monkeypatch.setenv('SCORECARD_MEASURE_IN', str(tmp_path / 'a'))
    monkeypatch.setattr(sc, 'quality_pass', lambda V, st, cal: (False, type('R', (), dict(verdict='fail', outcomes=[('G1', 'fail', 0, 0)]))()))
    r = sc._deep_search_triage(JOBS[0])
    assert r['signals'] and all(not s['ok'] and s['nonpass'] == {'G1': 'fail'} for s in r['signals'])


@pytest.mark.parametrize('what', ['fingerprint', 'light curve', 'direction', 'flag', 'stage'])
def test_anything_different_is_measured(syn_stars, tmp_path, monkeypatch, what):
    monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-one')
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    sc._deep_search_triage(JOBS[0])
    monkeypatch.setenv('SCORECARD_MEASURE_IN', str(tmp_path / 'a'))
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'b'))
    job = JOBS[0]
    if what == 'fingerprint':
        monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-two')
    elif what == 'light curve':
        syn_stars[1]['f'] = syn_stars[1]['f'] * (1 + 1e-9)
    elif what == 'direction':
        job = (1, True, None)
    elif what == 'flag':                                  # the flags are set from the cutoff file when it is loaded
        real_cal = sc.current_periodic_cal
        monkeypatch.setattr(sc, 'current_periodic_cal', lambda: (lambda c: (os.environ.__setitem__('DIPLO_MIRROR', 'changed'), c)[1])(real_cal()))

    elif what == 'stage':
        monkeypatch.setattr(sc, 'MEASURE_STAGE_VERSION', 2)
    calls = []
    from transit import periodic
    real = periodic.search
    monkeypatch.setattr(periodic, 'search', lambda *a, **k: (calls.append(1), real(*a, **k))[1])
    sc._deep_search_triage(job)
    assert calls, f'a changed {what} must be measured again'


@pytest.mark.parametrize('damage', ['garbage', 'other key', 'no rows'])
def test_a_saved_file_that_does_not_check_out_is_measured(syn_stars, tmp_path, monkeypatch, damage):
    monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-one')
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    sc._deep_search_triage(JOBS[0])
    f = tmp_path / 'a' / os.listdir(tmp_path / 'a')[0]
    d = json.load(open(f))
    open(f, 'w').write({'garbage': '{"rows": [', 'other key': json.dumps(dict(d, key='x' * 32)),
                        'no rows': json.dumps(dict(d, rows='none'))}[damage])
    monkeypatch.setenv('SCORECARD_MEASURE_IN', str(tmp_path / 'a'))
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'b'))
    calls = []
    from transit import periodic
    real = periodic.search
    monkeypatch.setattr(periodic, 'search', lambda *a, **k: (calls.append(1), real(*a, **k))[1])
    assert sc._deep_search_triage(JOBS[0]) == _old_triage(JOBS[0]) and calls


def test_no_fingerprint_means_nothing_saved_or_reused(syn_stars, tmp_path, monkeypatch):
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    sc._deep_search_triage(JOBS[0])
    assert not (tmp_path / 'a').exists()


def test_verify_mode_measures_anyway_and_says_whether_reuse_would_have_matched(syn_stars, tmp_path, monkeypatch):
    monkeypatch.setenv('SCORECARD_MEASURE_FP', 'fp-one')
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'a'))
    sc._deep_search_triage(JOBS[0])
    monkeypatch.setenv('SCORECARD_MEASURE_IN', str(tmp_path / 'a'))
    monkeypatch.setenv('SCORECARD_MEASURE_OUT', str(tmp_path / 'b'))
    monkeypatch.setenv('SCORECARD_MEASURE_VERIFY', '1')
    assert sc._deep_search_triage(JOBS[0]) == _old_triage(JOBS[0])
    v = [json.load(open(tmp_path / 'b' / f)) for f in os.listdir(tmp_path / 'b') if f.startswith('verify-')]
    assert len(v) == 1 and v[0]['same_rows'] and v[0]['same_judged']


def test_the_gaia_lookup_is_not_part_of_what_measuring_reads(syn_stars):
    L, st = syn_stars[1], dict(sc.SYN_STAR, tic=1)
    a = sc.measure_key(L, dict(st, gaia=None, gaia_error='timeout'), False, 'fp')
    assert a == sc.measure_key(L, dict(st, gaia=dict(x=1)), False, 'fp')
    assert a != sc.measure_key(L, dict(st, rad=0.5), False, 'fp')


def test_light_curve_labels_are_not_part_of_what_measuring_reads(syn_stars):
    L, st = syn_stars[1], dict(sc.SYN_STAR, tic=1)
    a = sc.measure_key(dict(L), st, False, 'fp')
    assert a == sc.measure_key(dict(L, source='tess-spoc', lc_source={1: 'spoc2min'}), st, False, 'fp')
    assert a != sc.measure_key(dict(L, f=L['f'] * 1.0001), st, False, 'fp')


# ---- deep-test lines (9 Dec 2026): DIPLO's deep tests on settled small TOIs, report only
def test_deep_test_set_is_fixed_dev_half_and_balanced():
    a, b = sc.deep_test_set(), sc.deep_test_set()
    assert a == b and len(a) == 2 * sc.DEEP_N
    assert sum(x['group'] == 'planet' for x in a) == sum(x['group'] == 'fp' for x in a) == sc.DEEP_N
    assert all(sc.dev_half(x['tic']) for x in a)                       # never the locked half
    assert all(x['disposition'] in ('CP', 'KP') for x in a if x['group'] == 'planet')
    assert all(x['disposition'] == 'FP' for x in a if x['group'] == 'fp')
    assert len({(x['tic'], x['toi']) for x in a}) == len(a)
    assert sc.deep_test_set(5)[:5] == a[:5]                            # a smaller n is a prefix, not a re-draw


def test_deep_test_metrics_unmeasured_is_neither_kept_nor_ruled_out():
    items = [dict(group='planet', tic=1, toi='1.01'), dict(group='planet', tic=2, toi='2.01'),
             dict(group='planet', tic=3, toi='3.01'), dict(group='fp', tic=4, toi='4.01'),
             dict(group='fp', tic=5, toi='5.01'), dict(group='fp', tic=6, toi='6.01')]
    res = [dict(call='pass'), dict(call='fail', why='x'), dict(call='unmeasured'),
           dict(call='fail'), dict(call='pass'), dict(error='MAST down')]
    m, d = sc.deep_test_metrics(items, res)
    assert m == dict(deep_tests_planets_kept=1, deep_tests_fps_ruled_out=1)    # a pass on a false positive is not a catch
    assert d['errors'] == 1 and d['not_settled'] == 1
    m0, _ = sc.deep_test_metrics(items, [dict(call='unmeasured')] * 6)         # go red: nothing measured scores nothing
    assert m0 == dict(deep_tests_planets_kept=0, deep_tests_fps_ruled_out=0)


def test_report_only_lines_are_never_worse_and_never_enter_the_baseline(tmp_path, monkeypatch):
    base = {k: v for k, v in sc.load_baseline()['metrics'].items()}
    rows = sc.compare(dict(base, deep_tests_planets_kept=0, deep_tests_fps_ruled_out=0), base)   # go red: zero is still not 'WORSE'
    assert [r[3] for r in rows if r[0].startswith('deep_tests_')] == ['report only'] * 2
    assert not [r for r in rows if r[3] == 'WORSE']
    assert set(sc.REPORT_ONLY) <= set(sc.METRICS)
    assert not set(sc.REPORT_ONLY) & set(base)                          # the bar is not set until noise is measured


def test_deep_job_crash_is_an_error_not_a_pass(monkeypatch):
    from transit import pipeline

    def boom(*a, **k):
        raise RuntimeError('archive down')
    monkeypatch.setattr(pipeline, 'deep_periodic', boom)
    r = sc._deep_tests_job(('deeptests', 1, dict(P=1.0, t0=0.0, dur_h=1.0, depth=1e-3)))
    assert 'error' in r and 'call' not in r
    assert sc._deep_search_triage(('deeptests', 1, dict(P=1.0, t0=0.0, dur_h=1.0, depth=1e-3))).get('error')

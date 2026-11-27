"""Held-out check (tools/transit/holdout.py, deep_tests_v6; docs/METHOD_AUDIT.md finding 6).

- a real repeating dip is seen again when half of its dips are held back (pass);
- go-red: dips that exist in only one half of the data are called missing (fail);
- too few dips, a broken record or an empty light curve are unmeasured, never a pass;
- it is recorded only: through the pipeline its outcome is 'info' and it cannot change a verdict;
- mutation canary: with the 'missing' rule switched off the go-red case no longer fails.
"""
import copy

import numpy as np
import yaml, os

import scorecard as sc
from transit import holdout, inject, periodic, pipeline
from transit.outcome import Check, FAIL, INFO, PASS, UNMEASURED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = yaml.safe_load(open(os.path.join(ROOT, 'calibration', 'deep_tests_v6.yaml')))
CFG = CAL['holdout']
P, T0, DUR_H, DEPTH = 6.3, 1502.1, 2.0, 0.004


def lc(planted='all', seed=5):
    L = sc.syn_lc(seed)
    if planted == 'all':
        L = inject.periodic(L, P, T0, DUR_H, DEPTH)
    elif planted == 'first_half':                       # dips only in the first season: nothing to see again later
        L2 = inject.periodic(L, P, T0, DUR_H, DEPTH)
        early = L['t'] < 1700
        L = dict(L, f=np.where(early, L2['f'], L['f']))
    t, f, sd, _ = periodic.prep(L, star=sc.SYN_STAR, derotate=False)
    return t, f, sd


V = dict(P=P, t0=T0, dur_h=DUR_H, depth=DEPTH)


def test_real_signal_is_seen_again_both_ways():
    c, det = holdout.run(*lc('all'), V, CFG)
    assert c.outcome == PASS, c.reason
    assert det['earlier_predicts_later']['snr_heldout'] > 5 and det['later_predicts_earlier']['snr_heldout'] > 5
    assert 0.7 < det['earlier_predicts_later']['ratio'] < 1.4


def test_go_red_dips_in_one_half_only_are_called_missing():
    c, det = holdout.run(*lc('first_half'), V, CFG)
    assert c.outcome == FAIL, (c.outcome, c.reason)
    assert 'missing' in c.reason


def test_noise_only_is_never_a_pass():
    c, _ = holdout.run(*lc('none'), V, CFG)
    assert c.outcome in (UNMEASURED, FAIL)


def test_too_few_dips_is_unmeasured():
    t, f, sd = lc('all')
    c, _ = holdout.run(t, f, sd, dict(V, P=70.0), CFG)        # 2-3 dips in the data: none can be held back
    assert c.outcome == UNMEASURED and 'dips observed' in c.reason


def test_broken_record_and_empty_data_are_unmeasured():
    t, f, sd = lc('all')
    assert holdout.run(t, f, sd, dict(V, P=float('nan')), CFG)[0].outcome == UNMEASURED
    assert holdout.run(t, f, sd, dict(P=P), CFG)[0].outcome == UNMEASURED
    assert holdout.run(np.array([]), np.array([]), sd, V, CFG)[0].outcome == UNMEASURED


def test_recorded_only_so_it_cannot_change_a_verdict():
    assert holdout.TEST in CAL['record_only_tests'] and holdout.TEST not in CAL['kill_tests']
    for outcome in (PASS, FAIL, UNMEASURED):
        c = pipeline.record_only(Check(holdout.TEST, outcome, 1.0, '', 'x'), CAL)
        assert c.outcome == INFO and c.extra['recorded_outcome'] == outcome
    base = [Check('pixel.host', PASS, 1, '', ''), Check('stellar.density_match', PASS, 1, '', ''),
            Check('shape.radius_ratio', PASS, 1, '', ''), Check('vet.leo', PASS, 1, '', '')]
    v0 = pipeline.overall(base, CAL)[0]
    v1 = pipeline.overall(base + [pipeline.record_only(Check(holdout.TEST, FAIL, 0.1, '', 'missing'), CAL)], CAL)[0]
    assert v0 == v1


def test_v6_changes_no_v5_cutoff():
    v5 = yaml.safe_load(open(os.path.join(ROOT, 'calibration', 'deep_tests_v5.yaml')))
    for k, v in v5.items():
        if k in ('version', 'changes_from_v4', 'record_only_tests'):
            continue
        assert CAL[k] == v, k
    assert set(CAL['record_only_tests']) == set(v5['record_only_tests']) | {holdout.TEST}


def test_mutation_canary_missing_rule_off():
    cfg = copy.deepcopy(CFG); cfg['absent_snr'] = -1e9         # switch the "missing" rule off
    c, _ = holdout.run(*lc('first_half'), V, cfg)
    assert c.outcome != FAIL and c.outcome != PASS

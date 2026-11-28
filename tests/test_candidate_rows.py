"""One shared rule for which rows of a star count as signals (pipeline.candidate_rows), applied to real and
upside-down runs alike (docs/METHOD_AUDIT.md finding 4).

- the same signal seen by both search scores is one signal, and passes if either score passes;
- a copy of a different, stronger signal is dropped, and a copy of a copy too;
- the rule gives the same answer whatever the orientation: nothing in it looks at `invert`;
- go-red: an upside-down copy can no longer raise the cutoff, and a null signal in its own right still does.
"""
import copy

import gates
from transit import pipeline


def row(P, t0, snr, sde, mode, verdict='PASS', dup_of=None, invert=False, outcomes=None):
    V = dict(P=P, t0=t0, dur_h=2.0, snr=snr, sde=sde, search_mode=mode)
    o = outcomes if outcomes is not None else [['G0_stat', 'pass' if verdict == 'PASS' else 'fail', sde, '>'],
                                               ['G1_snr', 'pass', snr, '> 7']]
    return dict(tic=1, invert=invert, vet=V, verdict=verdict, dup_of=dup_of, outcomes=o)


def test_same_signal_in_both_scores_is_one_signal_and_passes_if_either_passes():
    # TIC 289623211 on 27 Nov: all-data score 38.4 passes, per-season 10.2 does not, and the passing row was
    # labelled a copy of the failing one because its S/N was 0.1 lower.
    rows = [row(2.30312, 1500.1, 11.5, 10.2, 'semi', verdict='G0 search statistic above null'),
            row(2.30312, 1500.1, 11.4, 38.4, 'coherent', dup_of=2.30312)]
    c = pipeline.candidate_rows(rows)
    assert len(c) == 1 and c[0]['verdict'] == 'PASS' and c[0]['vet']['search_mode'] == 'coherent'
    assert c[0]['n_modes'] == 2 and c[0]['dup_of'] is None


def test_both_scores_failing_stays_failing():
    rows = [row(2.3, 1500.1, 11.5, 10.2, 'semi', verdict='G0'), row(2.3, 1500.1, 11.4, 9.0, 'coherent', verdict='G0', dup_of=2.3)]
    c = pipeline.candidate_rows(rows)
    assert len(c) == 1 and c[0]['verdict'] != 'PASS'


def test_copy_of_a_different_signal_is_dropped_even_when_it_passes():
    rows = [row(0.5303, 1500.0, 30, 50, 'semi', verdict='G1 not rotation'),
            row(3.7122, 1500.0, 9, 20.4, 'semi', dup_of=0.5303),
            row(3.7122, 1500.0, 8.9, 26.3, 'coherent', dup_of=0.5303)]
    c = pipeline.candidate_rows(rows)
    assert [round(r['vet']['P'], 4) for r in c] == [0.5303]


def test_same_period_but_other_epoch_is_not_merged():
    rows = [row(5.0, 1500.0, 12, 20, 'semi'), row(5.0, 1502.5, 10, 20, 'coherent')]
    assert len(pipeline.candidate_rows(rows)) == 2


def test_rows_without_a_measurement_are_dropped():
    assert pipeline.candidate_rows([dict(tic=1, error='archive down', verdict='UNMEASURED')]) == []


def test_rule_is_identical_for_real_and_upside_down():
    real = [row(0.5303, 1500.0, 30, 50, 'semi', verdict='G1 not rotation'), row(3.7122, 1500.0, 9, 20.4, 'semi', dup_of=0.5303),
            row(7.7, 1501.0, 8, 16.0, 'coherent'), row(7.7, 1501.0, 8.2, 11.0, 'semi', verdict='G0')]
    inv = [dict(copy.deepcopy(r), invert=True) for r in real]
    key = lambda rows: [(round(r['vet']['P'], 4), r['verdict'], r['n_modes']) for r in pipeline.candidate_rows(rows)]
    assert key(real) == key(inv)


def test_null_cutoffs_ignore_copies_and_count_real_null_signals():
    cal = gates.load('periodic_gates', 6)
    frozen = dict(next(g for g in cal['gates'] if g['id'] == 'G0_stat')['cut_by']['cuts'])
    ok = lambda sde: [['G0_stat', 'pass', sde, '>'], ['G1_snr', 'pass', 9, '> 7']]
    star_a = [row(0.5303, 1500.0, 30, 50, 'semi', verdict='G1 not rotation', invert=True,
                  outcomes=[['G0_stat', 'pass', 50, '>'], ['G1_rot', 'fail', 0.53, '']]),
              row(3.7122, 1500.0, 9, 26.3, 'coherent', dup_of=0.5303, invert=True, outcomes=ok(26.3))]
    cuts, passers = pipeline.null_cutoffs([star_a], cal)
    assert cuts == frozen and passers == []                       # the slice-3 copy no longer moves the cutoff
    star_b = [row(28.6, 1510.0, 9, 19.0, 'coherent', invert=True, outcomes=ok(19.0))]
    cuts, passers = pipeline.null_cutoffs([star_a, star_b], cal)
    assert cuts['coherent'] == 19.0 and cuts['semi'] == frozen['semi'] and len(passers) == 1   # go-red: a real null signal does


def test_null_cutoffs_never_go_below_the_frozen_cutoff():
    cal = gates.load('periodic_gates', 6)
    frozen = dict(next(g for g in cal['gates'] if g['id'] == 'G0_stat')['cut_by']['cuts'])
    weak = [row(9.9, 1500.0, 8, 12.5, 'coherent', invert=True, verdict='G0',
                outcomes=[['G0_stat', 'fail', 12.5, '>'], ['G1_snr', 'pass', 8, '> 7']])]
    cuts, passers = pipeline.null_cutoffs([weak], cal)
    assert cuts == frozen and len(passers) == 1

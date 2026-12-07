"""What counts as a used star for sealed blind sets (tools/blind_use.py). When in doubt a star is used."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import blind_use as bu

V = 'verdicts table (all runs but the TOI study)'


def test_only_list_matches_and_timing_leave_a_star_lightly_touched():
    by = {V: {1, 2, 3, 4, 5}, 'repo searches/TTS-0074': {1}, 'repo searches/TTS-0055': {2}, 'repo cases/TTC-0007': {6}}
    rows = [(1, 'etv.screened', 'searches/TTS-0074/'), (1, 'gaia.ruwe', ''),
            (2, 'gaia.ruwe', ''),                                            # only light rows, but a scorecard folder names it
            (3, 'novelty.ephem_match', 'x'), (3, 'search.screened', 'searches/TTS-0070'),   # the transit search ran
            (4, 'vet.odd_even', 'discovery-vetting-tests/data/merged_dev.csv'),              # answer-key study only
            (7, 'vet.odd_even', 'searches/TTS-0100')]                        # in the table, in no source list
    c = bu.classify(by, rows)
    assert c[1] == 'light' and c[4] == 'light'
    assert c[2] == 'used' and c[3] == 'used' and c[6] == 'used' and c[7] == 'used'
    assert c[5] == 'used'                                                    # named by the table with no row to check
    c2 = bu.classify({}, [(9, 'vet.odd_even', 'discovery-vetting-tests/data/merged_holdout.csv')])
    assert 9 not in c2                                                       # answer-key rows alone do not name a star
    assert 10 not in bu.classify({}, [(10, 'gaia.ruwe', '')])               # nor does a bulk Gaia look-up
    assert 8 not in c                                                        # named nowhere: never used


def test_an_unknown_place_or_test_family_means_used():
    assert bu.classify({'repo searches/TTS-9999': {1}}, [])[1] == 'used'
    assert bu.classify({V: {1}}, [(1, 'brandnew.test', 's')])[1] == 'used'
    assert bu.classify({V: {1}}, [(1, 'ttv.fit', 's')])[1] == 'light'


def test_union_lists_are_dropped_when_merging():
    m = bu.merge_sources([{'set A exclusion list (FBS-A, 5 Dec)': [1, 2], 'repo cases/TTC-0001': [3]}, {'repo cases/TTC-0001': [4]}])
    assert m == {'repo cases/TTC-0001': {3, 4}}

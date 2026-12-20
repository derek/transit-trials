"""Fresh-star scorecard (tools/fresh_scorecard.py, docs/FRESH_SCORECARD.md).

- the seed comes from the pre-registration's fingerprint: one changed character changes it;
- used stars are never drawn, and the draw is the same every time for the same seed;
- unmeasured stars are never a find or a pass;
- go-red: a planted drop on fresh stars raises the overfitting warning, an equal score does not.
"""
import csv, os

import numpy as np
import pandas as pd
import pytest

import fresh_scorecard as fs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = {'set': 'T', 'counts': {'planets': 2, 'false_positives': 2, 'upside_down': 3, 'fakes': 1},
         'toi_pool': {'planet': ['CP', 'KP'], 'false_positive': ['FP'], 'period_days': [0.5, 30], 'radius_earth_max': 8},
         'star_pool': {'spoc_ffi_sectors_min': 2, 'null_tmag': [9, 13.5], 'null_teff': [3000, 7000], 'null_logg_min': 4.0,
                       'null_needs_radius_and_mass': True, 'null_not_toi_or_ctoi_host': True}}


def test_seed_changes_with_one_character(tmp_path):
    a, b = tmp_path / 'a.md', tmp_path / 'b.md'
    a.write_text('rules\n'); b.write_text('rules.\n')
    assert fs.seed_of(a) == fs.seed_of(a) and fs.seed_of(a) != fs.seed_of(b)


def test_prereg_rules_parse():
    p = os.path.join(ROOT, 'searches', 'TTS-0069', fs.PREREG)
    r = fs.rules_of(p)
    assert r['set'] == 'FS-01' and r['counts'] == {'planets': 40, 'false_positives': 40, 'upside_down': 100, 'fakes': 40}


def _pools():
    key = pd.DataFrame(dict(TOI=[1.01, 2.01, 3.01, 4.01, 5.01, 6.01], tic=[11, 12, 13, 14, 15, 16],
                            **{'TFOPWG Disposition': ['CP', 'KP', 'FP', 'FP', 'CP', 'FP']},
                            split=['holdout', 'holdout', 'holdout', 'holdout', 'dev', 'holdout'],
                            P=[3.0, 5.0, 2.0, 7.0, 4.0, 40.0], t0_btjd=[1500.0] * 6, dur_h=[2.0] * 6, depth_ppm_toi=[500.0] * 6))
    live = pd.DataFrame({'TOI': [1.01, 2.01, 3.01, 4.01, 5.01, 6.01, 7.01, 8.01], 'TIC ID': [11, 12, 13, 14, 15, 16, 17, 18],
                         'TFOPWG Disposition': ['CP', 'KP', 'FP', 'FP', 'CP', 'FP', 'CP', 'PC'],
                         'Planet Radius (R_Earth)': [2.0, 12.0, 3.0, 4.0, 2.0, 2.0, 1.5, 2.0],
                         'Period (days)': [3.0, 5.0, 2.0, 7.0, 4.0, 40.0, 9.0, 3.0], 'Epoch (BJD)': [2458500.0] * 8,
                         'Duration (hours)': [2.0] * 8, 'Depth (ppm)': [300.0] * 8})
    spoc = {t: 3 for t in range(11, 19)}
    return key, live, spoc


def test_toi_pool_rules_and_used_stars():
    key, live, spoc = _pools()
    pl, fp, funnel = fs.toi_pools(key, live, RULES, used={14}, spoc=spoc)
    # 11 kept; 12 too big; 15 is in the development half; 17 settled after the key (new pool); 13 kept; 14 used; 16 period
    assert pl.tic.tolist() == [11, 17] and fp.tic.tolist() == [13]
    assert set(pl.pool) == {'answer key, held-out half', 'settled after the answer key'}
    assert abs(pl.set_index('tic').loc[17, 't0_btjd'] - 1500.0) < 1e-9          # BJD -> BTJD
    spoc[11] = 1                                                                 # one sector only: not eligible
    pl2, _, _ = fs.toi_pools(key, live, RULES, used=set(), spoc=spoc)
    assert 11 not in pl2.tic.tolist()


def test_null_draw_repeatable_and_filtered():
    pool = np.arange(100, 200)
    ok = lambda chunk: {t for t in chunk if t % 3}                              # stand-in for the TIC rules
    a, _ = fs.draw_null(pool, 10, np.random.default_rng(5), ok, batch=7)
    b, _ = fs.draw_null(pool, 10, np.random.default_rng(5), ok, batch=7)
    assert a == b and len(set(a)) == 10 and all(t % 3 for t in a)


def test_null_tic_rules():
    good = dict(Tmag=11.0, Teff=5200, logg=4.5, rad=0.9, mass=0.9)
    S = RULES['star_pool']
    assert fs.null_ok(good, S)
    for k, v in (('Tmag', 14.0), ('Teff', 8000), ('logg', 3.5), ('rad', None), ('mass', float('nan')), ('Teff', None)):
        assert not fs.null_ok(dict(good, **{k: v}), S), k


def test_used_stars_include_repo_cases_and_blind_sample():
    used = fs.union(fs.used_tics(verdicts=None))
    assert 38699429 in used                                                      # TIC 38699429, a case
    blind = [int(r['tic']) for r in csv.DictReader(open(fs.BLIND_SAMPLE))]
    assert set(blind) <= used
    # the answer key itself is the pool, not a use: a held-out TOI named only there stays eligible
    held = pd.read_csv(fs.ANSWER_KEY)
    assert not set(held.tic) <= used


def _sample():
    return [dict(role='planet', tic='1', P='3.0'), dict(role='planet', tic='2', P='5.0'),
            dict(role='false_positive', tic='3', P='2.0'), dict(role='upside_down', tic='4', P=''),
            dict(role='upside_down', tic='5', P=''), dict(role='fake_host', tic='6', P=''), dict(role='fake_host', tic='7', P='')]


def test_tally_counts_and_unmeasured_never_pass():
    sig = lambda P, ok, dup=None: dict(P=P, ok=ok, dup_of=dup)
    res = {('planet', 1): dict(signals=[sig(3.0005, True)]),
           ('planet', 2): dict(error='FetchError: archive down'),                   # unmeasured
           ('false_positive', 3): dict(signals=[sig(2.0, True)]),
           ('upside_down', 4): dict(signals=[sig(1.1, True), sig(2.2, True, dup=0)]),       # one false alarm, one copy
           ('upside_down', 5): dict(signals=[sig(1.7, False)]),
           ('fake_host', 6): dict(signals=[sig(9.0, False)])}
    m, c = fs.tally(_sample(), res, fakes={6: dict(P=9.0)})                      # host 7: no fake fitted
    assert m['fresh_planets_found'] == 1 and m['fresh_planets_pass'] == 1
    assert m['fresh_fps_pass'] == 1 and m['fresh_null_false_alarms'] == 1
    assert m['fresh_fakes_found'] == 1 and m['fresh_fakes_pass'] == 0
    assert c['unmeasured']['planet'] == 1 and c['measured']['planet'] == 1 and c['fakes_not_planted'] == 1


BASE = dict(deep_toi_pass=16, deep_null_false_alarms=0, deep_phys_inject_found=22, deep_phys_inject_pass=15)


def _counts(n):
    return dict(measured=dict(planet=n, upside_down=100, fake_host=n))


def test_warning_go_red_on_a_planted_drop():
    # fixed stars: 16 of 24 planets pass; fresh stars: 5 of 40. Ranges 47-82% vs 5-26%: a warning.
    m = dict(fresh_planets_pass=5, fresh_null_false_alarms=0, fresh_fakes_found=22, fresh_fakes_pass=15)
    rows = {r['line']: r for r in fs.compare(m, _counts(40), BASE)}
    assert rows['fresh_planets_pass']['warning'] is True
    assert rows['fresh_fakes_found']['warning'] is False
    # false alarms: 12 of 100 fresh vs 0 of 100 fixed is beyond chance
    m['fresh_null_false_alarms'] = 12
    assert {r['line']: r for r in fs.compare(m, _counts(40), BASE)}['fresh_null_false_alarms']['warning'] is True


def test_no_warning_within_chance_or_better():
    m = dict(fresh_planets_pass=22, fresh_null_false_alarms=1, fresh_fakes_found=30, fresh_fakes_pass=12)
    assert not any(r['warning'] for r in fs.compare(m, _counts(40), BASE))


def test_nothing_measured_is_not_a_pass():
    m = dict(fresh_planets_pass=0, fresh_null_false_alarms=0, fresh_fakes_found=0, fresh_fakes_pass=0)
    rows = fs.compare(m, dict(measured=dict(planet=0, upside_down=0, fake_host=0)), BASE)
    assert all(r['warning'] is None and r['note'] == 'not measured' for r in rows)


def test_flips():
    assert fs.flips({'planet': {'1': True, '2': False, '3': True}}, {'planet': {'1': False, '2': True}}) == {'planet': [1, 1]}

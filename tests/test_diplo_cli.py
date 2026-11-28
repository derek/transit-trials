"""DIPLO step 2: the automatic tier (transit.cli.tier). Each tier must come out on planted test outcomes,
and each guard must fail on purpose: an unmeasured test never lifts a signal, novelty never drops one."""
import pytest

from transit import cli
from transit.outcome import Check, PASS, FAIL, UNMEASURED, INFO

DCAL = dict(kill_tests=['pixel.host', 'stellar.density_match', 'shape.radius_ratio', 'vet.leo'],
            triceratops=dict(validate_below=0.015))
OK = [Check('vet.odd_even', PASS, 0.5, '<3', ''), Check('vet.secondary', PASS, 1.0, '<3', '')]


def deep(host=PASS, dens=PASS, shape=PASS, leo=PASS, fpp=0.004, runs=20):
    out = [Check('pixel.host', host, None, '', ''), Check('stellar.density_match', dens, None, '', ''),
           Check('shape.radius_ratio', shape, None, '', ''), Check('vet.leo', leo, None, '', '')]
    if fpp is not None:
        out.append(Check('fpp.triceratops', INFO, fpp, '', '', extra=dict(runs=[[fpp, 0]] * runs)))
    return out


def test_strong_needs_every_test_and_fpp_under_the_line_over_five_runs():
    assert cli.tier(OK, deep(fpp=0.004, runs=20), True, DCAL)[0] == 'strong'
    assert cli.tier(OK, deep(fpp=0.004, runs=3), True, DCAL)[0] == 'vetted'      # too few runs
    assert cli.tier(OK, deep(fpp=0.02), True, DCAL)[0] == 'vetted'               # over the line
    assert cli.tier(OK, deep(fpp=None), True, DCAL)[0] == 'vetted'               # not run (--quick)


def test_any_failure_rules_out():
    assert cli.tier(OK, deep(host=FAIL), True, DCAL)[0] == 'ruled_out'
    assert cli.tier(OK + [Check('vet.secondary', FAIL, 9, '<3', '')], None, True, DCAL)[0] == 'ruled_out'


def test_go_red_unmeasured_never_lifts_a_signal():
    assert cli.tier(OK, deep(leo=UNMEASURED), True, DCAL)[0] == 'weak'
    assert cli.tier(OK, deep(host=UNMEASURED, dens=UNMEASURED, shape=UNMEASURED), True, DCAL)[0] == 'unconfirmed'
    assert cli.tier(OK + [Check('vet.size', UNMEASURED, None, '', '')], None, True, DCAL)[0] == 'unconfirmed'


def test_below_this_stars_upside_down_cutoff_is_only_unconfirmed():
    assert cli.tier(OK, deep(), False, DCAL)[0] == 'unconfirmed'


def test_already_known_is_information_not_a_rule_out():
    row = dict(outcomes=[['G0b_known', 'fail', 1, 'not known'], ['G1_oe', 'pass', 0.4, '<3']])
    ch = cli._cheap_checks(row)
    assert ch[0].outcome == INFO and 'already known' in ch[0].reason
    assert cli.tier(ch, deep(), True, DCAL)[0] == 'strong'


def test_command_line_takes_tic_in_either_form(monkeypatch):
    seen = {}
    monkeypatch.setattr(cli, 'run', lambda tic, period, out, quick, argv=(): seen.update(tic=tic, period=period) or dict(result='x'))
    cli.main(['TIC', '402710280', '--period', '36.34'])
    assert seen == dict(tic=402710280, period=36.34)
    cli.main(['402710280'])
    assert seen['tic'] == 402710280 and seen['period'] is None
    with pytest.raises(SystemExit):
        cli.main(['TIC', 'abc'])


def test_too_weak_is_unconfirmed_not_ruled_out():
    """Failing only the search strength means too weak to tell; a real test failure still rules it out."""
    weak = OK + [Check('search.sde', FAIL, 11.9, '>14.86', '')]
    assert cli.tier(weak, None, False, DCAL)[0] == 'unconfirmed'
    assert cli.tier(weak + [Check('vet.odd_even', FAIL, 9.9, '<3', '')], None, False, DCAL)[0] == 'ruled_out'
    assert 'Odd' in cli.tier(weak + [Check('vet.odd_even', FAIL, 9.9, '<3', '')], None, False, DCAL)[1]

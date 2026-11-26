"""Verdicts writing and the case-folder report."""
import gzip, glob, io, os
import pandas as pd
import pytest
import gates
import verdicts as vd
from transit import record, report
from transit.outcome import Check


@pytest.fixture
def tmp_vd(tmp_path, monkeypatch):
    monkeypatch.setattr(vd, 'RUNS', str(tmp_path / 'runs'))
    return vd


def _rows(path):
    return pd.read_csv(io.BytesIO(gzip.open(path).read()))


def test_model_is_required(tmp_vd):
    with pytest.raises(ValueError):
        record.Recorder('toolkit-test', 'periodic_gates_v2', model='', vd=tmp_vd)


def test_rows_written_with_model_and_unmeasured(tmp_vd):
    r = record.Recorder('toolkit-test', 'periodic_gates_v2', model='test-model', vd=tmp_vd)
    V = dict(P=6.2, depth=0.0015, snr=14., odd=0.0015, odd_e=1e-4, even=0.0015, even_e=1e-4, sec05=0., sec05_e=1e-4,
             oot_chi2=1., rotP=3.3, rotPow=0.01, max_ev_frac=0.05, season_snr=[5., 6.], ntr=40, dur_h=1.8,
             sde=40., oe_sig_scatter=0.5, depth_med_over_mean=0.9)
    res = gates.evaluate(V, dict(rad=0.42, mass=0.42), None, [], gates.load('periodic_gates', 2))   # TCE list down
    r.periodic(1, 'P=6.2d', res)
    r.checks(1, 'P=6.2d', [Check('pixel.host', 'unmeasured', None, 'x', 'TESScut outage'),
                           Check('C9', 'pass', 7.0, '>= 5', extra={'test': 'single.local_depth'})])
    r.verdict(1, 'P=6.2d', 'unmeasured', 'pixel test not run')
    p = r.flush()
    d = _rows(p)
    assert d.code_version.str.contains('model=test-model').all()
    assert d[d.test == 'novelty.spoc_tce'].outcome.iloc[0] == 'unmeasured'
    assert d[d.test == 'pixel.host'].outcome.iloc[0] == 'unmeasured'
    assert d[d.test == 'single.local_depth'].outcome.iloc[0] == 'pass'
    assert set(d.test) <= set(vd.tests().name)


def test_every_periodic_gate_has_a_verdicts_name():
    for v in (1, 2, 4):
        for g in gates.load('periodic_gates', v)['gates']:
            assert g['id'] in record.PERIODIC_TEST
    names = set(vd.tests().name)
    assert set(record.PERIODIC_TEST.values()) <= names
    assert {'vet.leo', 'pixel.faint_neighbour', 'fpp.triceratops', 'shape.radius_ratio', 'stellar.density_match'} <= names


def test_report_is_plain_and_honest(tmp_path):
    checks = [Check('search.sde', 'pass', 40.0, '> 26'), Check('pixel.host', 'fail', 183.0, 'x',
              'dip is on Gaia DR3 5208246569137992192 (G=19.0, 23.3" away), not the target')]
    p = report.write_case(str(tmp_path / 'case'), 278139343, dict(title='test', plain='A dip every 6.2 days.',
                          numbers=[('Period (days)', 6.2018, 'results.json')]), checks, {'toi': '2026-11-26'}, model='test-model')
    txt = open(p).read()
    assert 'Ruled out' in txt and '23.3" away' in txt and 'TOI 2026-11-26' in txt
    assert os.path.exists(tmp_path / 'case' / 'results.json')
    p2 = report.write_case(str(tmp_path / 'c2'), 1, dict(plain=''), [Check('pixel.host', 'pass', 30.0, 'x')], {}, model='m')
    t2 = open(p2).read()
    assert 'candidate' in t2 and 'not a planet' in t2
    p3 = report.write_case(str(tmp_path / 'c3'), 1, dict(plain=''), [Check('pixel.host', 'unmeasured', None, 'x')], {}, model='m')
    assert 'not every test could be run' in open(p3).read()


def test_case_yaml_for_site():
    from transit import report
    from transit.outcome import Check
    ch = [Check('pixel.host', 'fail', 64.0, 'x', 'dip is on a neighbour'), Check('vet.leo', 'pass', 26.0, 'x', 'ok'),
          Check('fpp.triceratops', 'info', 0.11, 'x', 'FPP 0.11; not validated')]
    s = dict(title='A test dip.', plain='Plain words.', numbers=[('Period', 11.7, 'results.json')])
    d = report.case_yaml(1, 'periodic', ch, s, 'planet-run-4', '2026-12-01', overall='fail')
    assert d['verdict'] == 'convicted' and d['kind'] == 'impostor' and not d['name'].endswith('b')
    assert any(t['test'] == 'pixels' and t['outcome'] == 'fail' for t in d['tests'])   # site needs a shown fail
    assert all(f['source'] for f in d['facts'])
    d2 = report.case_yaml(1, 'periodic', ch[1:], s, 'planet-run-4', '2026-12-01', overall='unmeasured')
    assert d2['verdict'] == 'lead' and d2['name'] == 'TIC 1.01'
    assert report.case_yaml(1, 'single', ch[1:2], s, 'r', 'd', overall='pass')['kind'] == 'single-transit'


def test_write_case_emits_case_yaml(tmp_path):
    import yaml
    from transit import report
    from transit.outcome import Check
    ch = [Check('pixel.host', 'pass', 200.0, 'x', 'target is the best host')]
    s = dict(title='A dip.', plain='Words.', numbers=[('Period (days)', 11.7, 'results.json')])
    report.write_case(str(tmp_path), 5, s, ch, {'toi': '2026-11-26'}, model='m',
                      site=dict(kind='periodic', run_id='planet-run-4', date='2026-12-01', overall='pass'))
    d = yaml.safe_load(open(tmp_path / 'case.yaml'))
    assert d['id'] == 'TIC 5' and d['verdict'] == 'survives' and d['found']['run'] == 'planet-run-4'

"""Fresh fakes bench (tools/fakes_bench.py): the draw follows the release label, and the report never counts an
unmeasured star as a find, a pass or a clean star."""
import csv, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import fakes_bench as fb


def test_new_label_new_stars_same_label_same_stars():
    pool = list(range(1000, 3000))
    ok = lambda chunk: {t for t in chunk if t % 3}
    a, _ = fb.pick(pool, 50, fb.seed_of('0.12.0'), ok)
    b, _ = fb.pick(pool, 50, fb.seed_of('0.12.0'), ok)
    c, _ = fb.pick(pool, 50, fb.seed_of('0.12.1'), ok)
    assert a == b and a != c and len(set(a)) == 50 and all(t % 3 for t in a)


def _bench(tmp_path, before, after):
    d = str(tmp_path)
    sample = [('fake_host', t) for t in range(1, 9)] + [('upside_down', t) for t in range(11, 15)]
    with open(os.path.join(d, 'sample.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['role', 'tic']); w.writerows(sample)
    json.dump(dict(label='x', seed=1, fakes=8, upside_down=4, pool=1234), open(os.path.join(d, 'draw.json'), 'w'))
    for name, rows in (('before', before), ('after', after)):
        os.makedirs(os.path.join(d, name))
        json.dump(dict(diplo='0', calibration='v', rows=rows), open(os.path.join(d, name, 'raw_0.json'), 'w'))
    return d


def test_report_counts_flips_and_keeps_unmeasured_apart(tmp_path):
    f = lambda t, found, kept: dict(role='fake_host', tic=t, found=found, kept=kept, P=3.0)
    u = lambda t, n: dict(role='upside_down', tic=t, false_alarms=n)
    before = [f(1, True, True), f(2, True, False), f(3, False, False), f(4, False, False), f(5, True, True),
              dict(role='fake_host', tic=6, error='archive down'), dict(role='fake_host', tic=7, not_planted=True),
              u(11, 0), u(12, 2), u(13, 0)]                                  # fake host 8 and star 14: slice died
    after = [f(1, True, True), f(2, True, True), f(3, True, True), f(4, False, False), f(5, True, False),
             f(6, True, True), dict(role='fake_host', tic=7, not_planted=True), f(8, True, True),
             u(11, 0), u(12, 0), u(13, 1), dict(role='upside_down', tic=14, error='timeout')]
    r = fb.report(_bench(tmp_path, before, after), 'before', 'after')
    b, a = r['lines']['before'], r['lines']['after']
    assert (b['fakes'], b['fakes_unmeasured'], b['not_planted'], b['found'], b['kept']) == (7, 2, 1, 3, 2)
    assert (b['null'], b['null_unmeasured'], b['false_alarms'], b['false_alarm_stars']) == (4, 1, 2, 1)
    assert (a['fakes_unmeasured'], a['found'], a['kept'], a['null_unmeasured'], a['false_alarms']) == (0, 6, 5, 1, 1)
    assert r['flips_kept'] == dict(gained=2, lost=1, both_measured=5, sign_test_p=1.0)   # stars 6 and 8 are in neither count
    md = open(os.path.join(str(tmp_path), 'report.md')).read()
    assert '3 of 5' in md and 'treat this report as not measured' in md     # 2 of 7 hosts unmeasured before: over a fifth


def test_a_line_with_nothing_measured_says_so(tmp_path):
    r = fb.report(_bench(tmp_path, [], [dict(role='fake_host', tic=1, error='x')]), 'before', 'after')
    assert r['lines']['after']['found'] == 0 and r['lines']['after']['fakes_unmeasured'] == 8
    assert open(os.path.join(str(tmp_path), 'report.md')).read().count('not measured') >= 4


def test_multi_draw_and_period_clash(tmp_path):
    csvp = tmp_path / 'm.csv'
    csvp.write_text('toi,tic,period,disposition,depth_ppm,weaker\n1.01,5,10.0,CP,1,0\n1.02,5,3.0,CP,1,1\n2.01,9,7.0,CP,1,0\n')
    fb.draw_multi('x', 3, str(tmp_path / 'o'), path=str(csvp))
    rows = list(csv.DictReader(open(tmp_path / 'o' / 'sample.csv')))
    assert sum(r['role'] == 'fake_host' for r in rows) == 6 and sum(r['role'] == 'upside_down' for r in rows) == 2
    assert {(r['tic'], r['rep']) for r in rows if r['role'] == 'fake_host'} == {('5', '0'), ('5', '1'), ('5', '2'), ('9', '0'), ('9', '1'), ('9', '2')}
    assert fb.clashes(10.05, [10.0]) and fb.clashes(5.0, [10.0]) and fb.clashes(15.0, [10.0]) and not fb.clashes(11.0, [10.0, 3.0])
    assert fb.key_of(dict(role='fake_host', tic='5')) == ('fake_host', 5, 0)

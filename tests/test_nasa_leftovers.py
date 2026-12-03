"""tools/nasa_leftovers.py chooses stars only; these check it reads NASA's report and never counts a failure."""
import csv, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import nasa_leftovers as nl

XML = b"""<?xml version="1.0"?><dv xmlns="http://www.nasa.gov/2018/TESS/DV">
<radius provenance="TIC8.2" value="0.42" uncertainty="0.01"/>
<planetResults planetNumber="1"><planetCandidate orbitalPeriodInDays="11.718294" maxMultipleEventSigma="11.9"
 observedTransitCount="16" suspectedEclipsingBinary="false"/><allTransitsFit>
 <modelParameter name="planetRadiusEarthRadii" value="2.71"/></allTransitsFit></planetResults>
<planetResults planetNumber="2"><planetCandidate orbitalPeriodInDays="3.1" maxMultipleEventSigma="40"
 observedTransitCount="20" suspectedEclipsingBinary="true"/><allTransitsFit>
 <modelParameter name="planetRadiusEarthRadii" value="2.0"/></allTransitsFit></planetResults></dv>"""


def test_reads_nasa_signals():
    s = nl.dv_signals(XML)
    assert [round(x['period'], 3) for x in s] == [11.718, 3.1] and s[0]['radius_re'] == 2.71
    assert nl.planet_like(s[0]) and not nl.planet_like(s[1])       # eclipsing-pair flag is not planet-like


def test_screen_counts_a_failed_download_as_not_measured(tmp_path, monkeypatch):
    """Go-red: an outage must be 'not measured', never planet-like and never silently dropped."""
    monkeypatch.setattr(nl, 'POOL_DIR', str(tmp_path))
    with open(tmp_path / 'pool.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['row', 'tic', 'dvr_url'])
        w.writerows([[1, 111, 'u1'], [2, 222, 'u2'], [3, 333, 'u3']])
    monkeypatch.setattr(nl, 'known_tics', lambda: ({'333'}, {'toi': 'x', 'ctoi': 'x'}))
    def get(url):
        if url == 'u2':
            raise OSError('archive down')
        return XML
    monkeypatch.setattr(nl, '_get', get)
    out = nl.screen(1, 3)
    assert [s['outcome'] for s in out['stars']] == ['planet-like', 'not measured: OSError', 'now a TOI or CTOI: skipped']
    assert out['planet_like_tics'] == [111] and out['counts']['not_measured'] == 1
    assert json.load(open(tmp_path / 'batch_1_3.json'))['rows'] == [1, 3]


def test_star_rules_skip_stars_nasa_could_not_size(tmp_path, monkeypatch):
    """Go-red: a star NASA sized as the Sun (no TIC radius), a big star, and a star whose strongest signal is an
    eclipse are skipped before their signals are looked at; a sized dwarf is kept. Selection only."""
    sig = nl.dv_signals(XML)
    assert nl.dv_star(XML) == dict(radius=0.42, provenance='TIC8.2') and nl.star_ok(nl.dv_star(XML), sig) is None
    sun = XML.replace(b'provenance="TIC8.2" value="0.42"', b'provenance="Solar" value="1.0"')
    assert 'no star radius' in nl.star_ok(nl.dv_star(sun), sig)
    big = XML.replace(b'value="0.42"', b'value="2.1"')
    assert 'larger than' in nl.star_ok(nl.dv_star(big), sig)
    ecl = XML.replace(b'value="2.0"', b'value="24.0"')
    assert 'eclipse' in nl.star_ok(nl.dv_star(ecl), nl.dv_signals(ecl))
    assert 'no star radius' in nl.star_ok(nl.dv_star(XML.replace(b'<radius provenance', b'<x provenance')), sig)
    monkeypatch.setattr(nl, 'POOL_DIR', str(tmp_path))
    with open(tmp_path / 'pool.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['row', 'tic', 'dvr_url'])
        w.writerows([[1, 111, 'ok'], [2, 222, 'sun']])
    monkeypatch.setattr(nl, 'known_tics', lambda: (set(), {'toi': 'x', 'ctoi': 'x'}))
    monkeypatch.setattr(nl, '_get', lambda url: XML if url == 'ok' else sun)
    out = nl.screen(1, 2)
    assert [s['outcome'] for s in out['stars']] == ['planet-like', 'star skipped']
    assert out['planet_like_tics'] == [111] and out['counts']['star skipped'] == 1

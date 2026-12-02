"""tools/nasa_leftovers.py chooses stars only; these check it reads NASA's report and never counts a failure."""
import csv, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import nasa_leftovers as nl

XML = b"""<?xml version="1.0"?><dv xmlns="http://www.nasa.gov/2018/TESS/DV">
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

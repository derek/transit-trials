"""Asteroid gate input: only a VOTable with QUERY_STATUS OK counts; anything else is unmeasured."""
from transit import asteroid

VOT = '''<?xml version="1.0"?><vot:VOTABLE xmlns:vot="http://www.ivoa.net/xml/VOTable/v1.3"><vot:RESOURCE>
<vot:INFO name="QUERY_STATUS" value="{st}">x</vot:INFO><vot:TABLE><vot:FIELD name="Name"/><vot:FIELD name="Mv"/><vot:FIELD name="d"/>
<vot:DATA><vot:TABLEDATA>{rows}</vot:TABLEDATA></vot:DATA></vot:TABLE></vot:RESOURCE></vot:VOTABLE>'''


class R:
    def __init__(self, text, code=200): self.text, self.status_code = text, code


def getter(*answers):
    it = iter(answers)
    return lambda *a, **k: next(it)


def test_asteroid_found_fails():
    rows = '<vot:TR><vot:TD>Pales</vot:TD><vot:TD>12.5</vot:TD><vot:TD>117</vot:TD></vot:TR>'
    s, hits = asteroid.near(10, 10, 2000, get=getter(R(VOT.format(st='OK', rows=rows))))
    assert s == 'OK_C57' and hits and hits[0][0] == 'Pales'


def test_no_asteroid_ok():
    assert asteroid.near(10, 10, 2000, get=getter(R(VOT.format(st='OK', rows='')))) == ('OK_C57', [])


def test_faint_asteroid_ignored():
    rows = '<vot:TR><vot:TD>Faint</vot:TD><vot:TD>21.0</vot:TD><vot:TD>10</vot:TD></vot:TR>'
    assert asteroid.near(10, 10, 2000, get=getter(R(VOT.format(st='OK', rows=rows)))) == ('OK_C57', [])


def test_empty_text_and_errors_are_unmeasured():
    bad = [R(''), R('', 500), R(VOT.format(st='ERROR', rows='')), R('<html>down</html>')]
    # C57 tried 3 times, then geocentric fallback 3 times: all bad -> UNMEASURED
    seq = [bad[i % 4] for i in range(6)]
    assert asteroid.near(10, 10, 2000, get=getter(*seq))[0] == 'UNMEASURED'


def test_network_exception_is_unmeasured():
    def boom(*a, **k):
        raise ConnectionError('proxy 502')
    assert asteroid.near(10, 10, 2000, get=boom) == ('UNMEASURED', None)


def test_c57_error_uses_geocentric_fallback():
    s, hits = asteroid.near(10, 10, 2000, get=getter(R(VOT.format(st='ERROR', rows='')), R(VOT.format(st='OK', rows=''))))
    assert s == 'OK_GEO_FALLBACK' and hits == []

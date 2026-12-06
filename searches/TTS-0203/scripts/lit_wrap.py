"""Run tools/literature.py with SIMBAD tried once with a 30 s limit per copy (Harvard, then Strasbourg), copied from
searches/TTS-0202/scripts/lit_wrap.py (SIMBAD part only; DIPLO is installed here, so positions and VSX come from lccache
as usual). On 6 Dec 2026 ~07:50 UTC the Harvard SIMBAD TAP again gave no answer within 15 s. A SIMBAD failure is
written as 'not reached' by literature.py itself (unmeasured, never 'no papers'). ADS and VizieR unchanged.
Usage (from the repo root): python searches/TTS-0203/scripts/lit_wrap.py TIC --out DIR"""
import sys, runpy
sys.path.insert(0, 'tools'); import literature as L
COPIES = ['https://simbad.harvard.edu/simbad/sim-tap/sync', 'https://simbad.cds.unistra.fr/simbad/sim-tap/sync']
def _simbad(q):
    err = []
    for u in COPIES:
        try:
            r = L._request('POST', u, tries=1, timeout=30, data=dict(request='doQuery', lang='adql', format='csv', query=q))
            t = r.text.strip()
            if t.startswith('<') or not t: raise L.Unavailable('SIMBAD returned an error page')
            return [l.strip().strip('"') for l in t.splitlines()[1:] if l.strip()]
        except L.Unavailable as e: err.append(str(e))
    raise L.Unavailable('SIMBAD (Harvard and Strasbourg copies): ' + '; '.join(err))
L._simbad = _simbad

sys.exit(L.main(sys.argv[1:]))

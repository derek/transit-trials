"""Run tools/literature.py with SIMBAD tried once with a 30 s limit per copy (Harvard, then Strasbourg), because on
6 Dec 2026 ~06:55 UTC the Harvard SIMBAD TAP did not answer within 20 s and Strasbourg's TAP gave HTTP 404.
A SIMBAD failure is written as 'not reached' by literature.py itself (unmeasured, never 'no papers'). ADS and VizieR unchanged."""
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
# DIPLO (lccache) is not installed in this analysis-only run: the star's position comes from the slice's own Gaia sample
# (J2016, moved to J2000 like the lists) and VSX from VizieR B/vsx/vsx (Harvard copy first), the same catalogue lccache reads.
import pandas as pd
sys.path.insert(0, 'tools/gaia_edgeon'); import helpers as H
_POS = {}
for s_ in ('TTS-0152', 'TTS-0169', 'TTS-0170', 'TTS-0172', 'TTS-0173'):
    for r in pd.read_csv(f'searches/{s_}/data/sample.csv').itertuples():
        _POS[int(r.tic)] = H.j2000(r.ra, r.dec, r.pmra, r.pmdec)
def star_position(tic):
    if int(tic) not in _POS: raise L.Unavailable('TIC position: not in the slice samples')
    return _POS[int(tic)]
def vsx_at(tic, radius_arcsec=L.RADIUS_ARCSEC * 2):
    ra, de = star_position(tic)
    try: rows, m = H.query('B/vsx/vsx', {'-c': f'{ra:.6f} {de:+.6f}', '-c.rs': radius_arcsec})
    except H.Unmeasured as e: raise L.Unavailable(f'VSX: {e}'[:200])
    return [dict(name=x.get('Name', '?'), sep_arcsec=round(float(x.get('_r') or 0), 1)) for x in rows]
L.star_position = star_position; L.vsx_at = vsx_at
# Re-run for stars whose all-catalogue VizieR cone was cut off on the Harvard copy (ChunkedEncodingError): VIZIER_COPY=strasbourg
import os
if os.environ.get('VIZIER_COPY') == 'strasbourg': L.VIZIER_ASU = 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'
sys.exit(L.main(sys.argv[1:]))

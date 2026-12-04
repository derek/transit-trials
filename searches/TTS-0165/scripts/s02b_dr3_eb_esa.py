"""Gaia DR3 eclipsing-binary table (gaiadr3.vari_eclipsing_binary, ESA TAP) within 120" of each lead."""
import io, time, numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
SM = pd.read_csv('sample.csv').set_index('tic'); S = pd.read_csv('stars.csv'); S = S[S.cls.str.startswith('uncat')]
U = 'https://gea.esac.esa.int/tap-server/tap/sync'
def job(tic):
    sm = SM.loc[tic]; ra, dec = sm.ra, sm.dec
    q = (f"SELECT e.source_id, e.frequency, g.phot_g_mean_mag, DISTANCE(POINT('ICRS',g.ra,g.dec), POINT('ICRS',{ra:.7f},{dec:.7f}))*3600 AS sep "
         f"FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON e.source_id=g.source_id "
         f"WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',{ra:.7f},{dec:.7f},{120/3600:.6f})) ORDER BY sep")
    for i in range(3):
        try:
            r = requests.post(U, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=150)
            if r.status_code == 200:
                e = pd.read_csv(io.StringIO(r.text))
                return dict(tic=int(tic), status='measured (ESA TAP, Gaia DR3)', n=len(e), rows=' | '.join(f"{int(a.source_id)} P={1/a.frequency:.5f} sep={a.sep:.0f}\"" for a in e.itertuples()))
            err = f'{r.status_code} {r.text[:150]}'
        except Exception as ex: err = str(ex)[:150]
        time.sleep(3)
    return dict(tic=int(tic), status=f'UNMEASURED {err}', n=None, rows='')
with ThreadPoolExecutor(2) as ex: rows = list(ex.map(job, S.tic.astype(int)))
pd.DataFrame(rows).to_csv('out/step2b.csv', index=False); print(pd.DataFrame(rows).to_string())

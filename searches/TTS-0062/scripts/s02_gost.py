"""Ask ESA's Gaia Observation Forecast Tool (GOST, https://gaia.esac.esa.int/gost/) when Gaia
looked at each template star. GOST returns one event per CCD crossing; we group them into
field-of-view transits (the unit of Gaia epoch photometry) and keep the mean barycentric time of
the AF-CCD crossings, in Gaia's time unit (BJD_TCB - 2455197.5, as DR3 g_transit_time).
Writes data/gost_transits.csv.gz (source_id, t, fov) and data/gost_log.csv (status per star).
A failed or empty answer is recorded as unmeasured, never filled in."""
import sys, re, time, numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
URL = 'https://gaia.esac.esa.int/gost/'
EV = re.compile(r'<event><details><kind>(\w+)</kind>.*?<fov>(FOV\d)</fov>.*?<eventTcbBarycentricJulianDateAtBarycentre>([\d.]+)<', re.S)
def one(row):
    for attempt in range(3):
        try:
            s = requests.Session(); s.get(URL + 'index.jsp', timeout=60)
            r = s.get(URL + 'GostServlet', params=dict(ra=f'{row.ra:.6f}', dec=f'{row.dec:.6f}'), timeout=300)
            r.raise_for_status()
            m = re.search(r'<endTime>([^<]+)</endTime>', r.text)
            ev = [(k, fv, float(t)) for k, fv, t in EV.findall(r.text) if k == 'AF']
            if not ev: raise ValueError('no events')
            E = pd.DataFrame(ev, columns=['kind', 'fov', 'bjd']).sort_values('bjd')
            E['t'] = E.bjd - 2455197.5
            g = (E.t.diff().fillna(1) > 0.01).cumsum()          # AF1..AF9 of one transit lie within ~1 min
            T = E.groupby(g).agg(t=('t', 'mean'), fov=('fov', 'first'), n_af=('t', 'size')).reset_index(drop=True)
            T['source_id'] = row.source_id
            return T, dict(source_id=row.source_id, status='ok', n_transits=len(T), gost_end=m.group(1) if m else '')
        except Exception as e:
            err = repr(e)[:200]; time.sleep(5 * (attempt + 1))
    return None, dict(source_id=row.source_id, status='unmeasured', n_transits=0, gost_end='', error=err)
if __name__ == '__main__':
    S = pd.read_csv('data/templates.csv')
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, S.itertuples()))
    pd.concat([r[0] for r in R if r[0] is not None]).to_csv('data/gost_transits.csv.gz', index=False)
    L = pd.DataFrame([r[1] for r in R]); L.to_csv('data/gost_log.csv', index=False)
    print(L.status.value_counts().to_dict(), L.n_transits.describe().to_dict())

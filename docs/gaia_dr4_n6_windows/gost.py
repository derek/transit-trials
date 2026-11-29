"""Ask ESA's Gaia Observation Forecast Tool (GOST, https://gaia.esac.esa.int/gost/) when Gaia looked at each star.

In plain words: GOST computes, from Gaia's published scanning law, every time a position on the sky crossed
Gaia's two fields of view. One CSV upload (name, ra, dec in degrees; no header line; up to 10,000 rows) gives all
looks for all stars. GOST's queryable range is 2014-07-25T10:31:26 to 2025-01-15 (TCB), so it covers all of
Gaia DR4 (2014-07-25 10:30 to 2020-01-20 22:00 UTC). These are *predicted* looks: DR4 will lack some of them
(dead time, data gaps, rejected measurements), so on release day only the snapshots DR4 actually has are used.

The flow (28 Nov 2026): GET index.jsp for a session cookie; POST GostServlet (multipart: inputmode=file,
csvfilename, serviceCode=1, from, to); then GET export.jsp?id=<JSESSIONID>/<report id>&format=csv.
The REST API advertised in gostwebproperties.js answered 403.

Usage: python3 gost.py targets.csv out.csv   (targets.csv: name,ra,dec with a header line)
"""
import re, sys, time

import requests

BASE = 'https://gaia.esac.esa.int/gost/'


def query(rows, start='2014-07-25T10:31:26', end='2020-02-01T00:00:00'):
    s = requests.Session()
    s.get(BASE + 'index.jsp', timeout=60)
    body = ''.join(f'{n},{ra:.8f},{dec:.8f}\n' for n, ra, dec in rows)
    r = s.post(BASE + 'GostServlet', files={'csvfilename': ('t.csv', body, 'text/csv')},
               data=dict(inputmode='file', serviceCode='1', **{'from': start, 'to': end}), timeout=600)
    m = re.search(r'Submitted with id (\d+)', r.text)
    if not m:
        raise RuntimeError('GOST refused the request: ' + re.sub('<[^>]+>', ' ', r.text)[:300])
    sid = s.cookies.get('JSESSIONID')
    for _ in range(30):
        out = s.get(BASE + f'export.jsp?id={sid}/{m.group(1)}&format=csv', timeout=300).text
        if out.count('\n') > len(rows):
            return out
        time.sleep(20)
    raise RuntimeError('GOST result not ready')


if __name__ == '__main__':
    import csv
    rows = [(r['name'], float(r['alpha']), float(r['delta'])) for r in csv.DictReader(open(sys.argv[1]))]
    open(sys.argv[2], 'w').write(query(rows))

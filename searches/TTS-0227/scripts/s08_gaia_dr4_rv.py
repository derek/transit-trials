"""C-0009: does Gaia DR4 see TIC 372850612's speed change? A heavy companion (a small star) on a 1.31-day orbit would
swing the star's speed by tens of km/s; a planet by well under 1 km/s. Cone 2" on gaiadr4.gaia_source: Heidelberg
TAP first, then ESA TAP (same release). Writes data/gaia_dr4_rv.json with the copy that answered."""
import json, subprocess, urllib.parse, datetime
Q = ("SELECT * FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',98.11543,-61.96029,0.0006))")
out = dict(query=Q, tried=[])
for url in ('https://gaia.ari.uni-heidelberg.de/tap/sync', 'https://gea.esac.esa.int/tap-server/tap/sync'):
    r = subprocess.run(['curl', '-sS', '-m', '90', '-w', '\n%{http_code}', '--data-urlencode', f'QUERY={Q}', '-d', 'REQUEST=doQuery',
                        '-d', 'LANG=ADQL', '-d', 'FORMAT=csv', url], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition('\n'); out['tried'].append(f'{url}: HTTP {code} {r.stderr[:100]}')
    if code == '200' and body.count('\n') >= 1 and 'source_id' in body:
        import csv, io
        rows = list(csv.DictReader(io.StringIO(body)))
        out.update(copy=url, n=len(rows), rows=rows); break
out['checked_utc'] = datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%MZ')
json.dump(out, open('data/gaia_dr4_rv.json', 'w'), indent=1)
print(out['tried'], out.get('n'))
for r in out.get('rows', []):
    print({k: v for k, v in r.items() if v and any(s in k for s in ('source_id', 'radial_velocity', 'rv_', 'vbroad', 'phot_g_mean_mag', 'ruwe', 'non_single', 'teff', 'nss'))})

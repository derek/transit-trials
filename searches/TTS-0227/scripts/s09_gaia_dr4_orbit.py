"""C-0009: Gaia DR4 gives TIC 372850612's speed from a two-body orbit (radial_velocity_origin = nss_two_body_orbit).
Fetch that orbit: period, speed swing K1 (and K2 if both stars are seen), eccentricity. Heidelberg TAP first, then ESA.
Writes data/gaia_dr4_orbit.json."""
import json, subprocess, datetime, csv, io
Q = "SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id=5478288617784841216"
out = dict(query=Q, tried=[])
for url in ('https://gaia.ari.uni-heidelberg.de/tap/sync', 'https://gea.esac.esa.int/tap-server/tap/sync'):
    r = subprocess.run(['curl', '-sS', '-m', '120', '-w', '\n%{http_code}', '--data-urlencode', f'QUERY={Q}', '-d', 'REQUEST=doQuery',
                        '-d', 'LANG=ADQL', '-d', 'FORMAT=csv', url], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition('\n'); out['tried'].append(f'{url}: HTTP {code} {r.stderr[:100]}')
    if code == '200' and 'source_id' in body:
        rows = list(csv.DictReader(io.StringIO(body))); out.update(copy=url, n=len(rows), rows=rows); break
out['checked_utc'] = datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%MZ')
json.dump(out, open('data/gaia_dr4_orbit.json', 'w'), indent=1)
print(out['tried'], out.get('n'))
for r in out.get('rows', []): print({k: v for k, v in r.items() if v})

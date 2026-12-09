"""TOI hosts (ExoFOP 2026-12-08) x Gaia DR4 nss_two_body_orbit: cones of 3 arcsec around each host, moved to Gaia epoch 2017.5
with the ExoFOP proper motion; 40 hosts per query, 6 queries at once. Source: Heidelberg TAP, ESA TAP as the second copy."""
import io, math, sys, time, requests, pandas as pd, concurrent.futures as cf
h = pd.read_csv('data/toi_hosts.csv').fillna({'pmra': 0, 'pmdec': 0})
h['ra_g'] = h.ra_d + h.pmra*17.5/3.6e6/h.dec_d.apply(lambda d: max(math.cos(math.radians(d)), 1e-3))
h['dec_g'] = h.dec_d + h.pmdec*17.5/3.6e6
COLS = 'source_id,solution_type,period,period_error,eccentricity,inclination,inclination_error,semi_major_axis,parallax,parallax_error,mass_ratio,ra,dec'
COPIES = (('Heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap/sync'), ('ESA', 'https://gea.esac.esa.int/tap-server/tap/sync'))
def one(i):
    c = h.iloc[i:i+40]
    cond = ' OR '.join("1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))" % (r, d, 3/3600) for r, d in zip(c.ra_g, c.dec_g))
    q = 'SELECT %s FROM gaiadr4.nss_two_body_orbit WHERE %s' % (COLS, cond)
    err = []
    for attempt in range(3):
        for name, url in COPIES:
            try:
                r = requests.post(url, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}, timeout=300)
                if r.status_code == 200 and not r.text.lstrip().startswith('<'):
                    df = pd.read_csv(io.StringIO(r.text)); df['copy'] = name; return i, df, None
                err.append('%s %s' % (name, r.status_code))
            except Exception as e:
                err.append('%s %s' % (name, str(e)[:60]))
        time.sleep(5)
    return i, None, err
out, bad = [], []
with cf.ThreadPoolExecutor(6) as ex:
    for i, df, err in ex.map(one, range(0, len(h), 40)):
        if df is None: bad.append((i, err)); print('FAILED chunk', i, err, flush=True)
        else: out.append(df); print('chunk', i, len(df), df['copy'].iloc[0] if len(df) else '', flush=True)
if out:
    pd.concat(out).drop_duplicates(['source_id', 'solution_type']).to_csv('data/dr4_orbits_near_toi_hosts.csv', index=False)
print('failed chunks', bad)

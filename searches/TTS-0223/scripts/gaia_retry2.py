"""TTS-0223 (after the coordinator's note, 7 Dec 2026): third try at the Gaia DR4 part of the pre-filter for the 10 stars
gaia_retry.py left unmeasured. One multi-cone query (5 arcsec around each TIC position) on gaiadr4.gaia_source, then the
nearest source's id checked against the cached DR4 transit/compact/wobble lists (shared-data/lists/gaia_dr4/, the same
files tools/prefilter.py reads) and against gaiadr4.vari_eclipsing_binary by id. Copies tried in order: Heidelberg TAP,
ESA TAP, each up to 3 times with a 120 s timeout. Writes data/gaia_retry2.csv.   python3 scripts/gaia_retry2.py"""
import csv, io, time, requests, pandas as pd
COPIES = (('Heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap/sync'), ('ESA', 'https://gea.esac.esa.int/tap-server/tap/sync'))
L = '/mnt/project-files/shared-data/lists/gaia_dr4/'
def tap(q):
    errs = []
    for name, url in COPIES:
        for k in range(3):
            try:
                r = requests.post(url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120)
                if r.status_code == 200 and not r.text.lstrip().startswith('<'):
                    return pd.read_csv(io.StringIO(r.text)), name
                errs.append(f'{name} HTTP {r.status_code}')
            except Exception as e:
                errs.append(f'{name} {type(e).__name__}')
            time.sleep(10)
    raise RuntimeError('; '.join(errs))
prev = list(csv.DictReader(open('data/gaia_retry.csv')))
todo = [r['tic'] for r in prev if r['error']]
pos = {r['tic']: (float(r['ra']), float(r['dec'])) for r in csv.DictReader(open('data/prefilter.csv'))}
out = []
for t in todo:
    ra, dec = pos[t]
    q = ("SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep "
         "FROM gaiadr4.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.7f))" % (ra, dec, ra, dec, 5 / 3600))
    row = dict(tic=t, gaia_dr4_source_id='', g_mag='', sep_arcsec='', copy='', on_list='', error='')
    try:
        df, c = tap(q); row['copy'] = c
        if len(df):
            b = df.sort_values('sep').iloc[0]; row.update(gaia_dr4_source_id=int(b.source_id), g_mag=round(b.phot_g_mean_mag, 2), sep_arcsec=round(b.sep, 2))
        else:
            row['on_list'] = 'no Gaia DR4 source within 5 arcsec'
    except Exception as e:
        row['error'] = 'unmeasured: ' + str(e)[:150]
    print(row, flush=True); out.append(row)
ids = [r['gaia_dr4_source_id'] for r in out if r['gaia_dr4_source_id'] != '']
lists = {n: set(pd.read_csv(L + f'gaia_dr4_{n}.csv').source_id.astype('int64')) for n in ('transit', 'compact', 'wobble')}
eb, ebc = set(), ''
if ids:
    try:
        d, ebc = tap('SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (%s)' % ', '.join(map(str, ids)))
        eb = set(d.source_id.astype('int64'))
    except Exception as e:
        ebc = 'unmeasured: ' + str(e)[:150]
for r in out:
    if r['gaia_dr4_source_id'] == '': continue
    s = int(r['gaia_dr4_source_id'])
    hits = [n for n, v in lists.items() if s in v] + (['eclipsing_binary'] if s in eb else [])
    r['on_list'] = ' '.join(hits) or ('none' if not ebc.startswith('unmeasured') else 'none of transit/compact/wobble; eclipsing_binary ' + ebc)
    r['copy'] += ' (cone); eclipsing_binary: ' + ebc + '; transit/compact/wobble: shared-data cached lists'
pd.DataFrame(out).to_csv('data/gaia_retry2.csv', index=False)
print(pd.DataFrame(out).to_string())

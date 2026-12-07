"""TTS-0223: Gaia DR4 match for the three bright stars with no plausible source within 5 arcsec (TIC 19976193, 93716498:
none; TIC 207556694: only a G 19.6 neighbour). A 30 arcsec cone, keeping sources brighter than G 10 (the stars are
TESS magnitude 6.7-8.5), then the same list checks as gaia_retry2.py. Writes data/gaia_bright_match.csv."""
import csv, pandas as pd, sys
sys.argv = sys.argv[:1]
import importlib.util
spec = importlib.util.spec_from_file_location('r2', 'scripts/gaia_retry2.py')
src = open('scripts/gaia_retry2.py').read().split('prev = list')[0]   # reuse tap() and constants only
exec(src)
pos = {r['tic']: (float(r['ra']), float(r['dec'])) for r in csv.DictReader(open('data/prefilter.csv'))}
lists = {n: set(pd.read_csv(L + f'gaia_dr4_{n}.csv').source_id.astype('int64')) for n in ('transit', 'compact', 'wobble')}
out = []
for t in ('19976193', '93716498', '207556694'):
    ra, dec = pos[t]
    q = ("SELECT source_id, phot_g_mean_mag, pmra, pmdec, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep "
         "FROM gaiadr4.gaia_source WHERE phot_g_mean_mag < 10 AND 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.7f))" % (ra, dec, ra, dec, 30 / 3600))
    df, c = tap(q)
    row = dict(tic=t, n_bright_within_30=len(df), copy=c)
    if len(df):
        b = df.sort_values('sep').iloc[0]; s = int(b.source_id)
        e, c2 = tap(f'SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id = {s}')
        row.update(gaia_dr4_source_id=s, g_mag=round(b.phot_g_mean_mag, 2), sep_arcsec=round(b.sep, 2), pm_mas_yr=round((b.pmra**2 + b.pmdec**2) ** .5, 1),
                   on_list=' '.join([n for n, v in lists.items() if s in v] + (['eclipsing_binary'] if len(e) else [])) or 'none', copy=f'{c} (cone, eclipsing_binary {c2}); cached lists')
    print(row, flush=True); out.append(row)
pd.DataFrame(out).to_csv('data/gaia_bright_match.csv', index=False)

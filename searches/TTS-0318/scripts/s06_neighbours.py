"""Gaia DR3 neighbours within 63" (3 TESS pixels) that are no more than 3 mag fainter than the target, for each star."""
from transit import data
lc = data.lc
for tic in (220490049, 54514785, 235160288, 93734046, 455370684, 30989907):
    try:
        r = lc.gaia_cone(tic, radius_arcsec=63)
    except Exception as e:
        print(tic, 'UNMEASURED', str(e)[:120]); continue
    rows = list(r) if not hasattr(r, 'to_dict') else r.to_dict('records')
    if not rows: print(tic, 'UNMEASURED: empty cone'); continue
    if tic == 220490049: print('keys', list(rows[0].keys()))
    sep = lambda x: x.get('sep', x.get('separation', x.get('sep_arcsec')))
    me = min(rows, key=sep); gm = me['phot_g_mean_mag']
    nb = sorted((round(sep(x), 1), round(x['phot_g_mean_mag'], 2)) for x in rows if x is not me and x.get('phot_g_mean_mag') is not None and x['phot_g_mean_mag'] < gm+3)
    print(tic, 'target G', round(gm, 2), 'sep of target', round(sep(me), 2), 'neighbours (sep", G):', nb, 'total sources', len(rows))

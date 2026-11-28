# Cross-match: TOIs, CTOIs and SPOC TCEs within 10' at period ratios n/m <= 10 (0.3%), VSX within 5'.
# Generalised from toi-revet/TIC279475441/scripts/xmatch.py. Quotes each list's fetched_utc.
import sys, numpy as np, pandas as pd
from common import *
from astropy.coordinates import SkyCoord; import astropy.units as u
tic = int(sys.argv[1]); tg = target(tic); st = load(tic, 'star.json'); RA, DE = st['gaia']['ra'], st['gaia']['dec']; P = tg['P']
c0 = SkyCoord(RA * u.deg, DE * u.deg)
def rm(p):
    try: p = float(p)
    except: return None
    if not np.isfinite(p) or p <= 0: return None
    for n in range(1, 11):
        for m in range(1, 11):
            if abs(p / (P * n / m) - 1) < 0.003: return f'{n}/{m}'
    return None
out = {}
toi = lc.toi_table(); out['toi_fetched_utc'] = toi.attrs.get('fetched_utc')
c = SkyCoord(toi['RA'].astype(str).values, toi['Dec'].astype(str).values, unit=(u.hourangle, u.deg))
toi = toi.assign(sep=c0.separation(c).arcsec); near = toi[(toi.sep < 600)]
out['tois_within_10arcmin'] = [dict(TOI=float(r.TOI), TIC=int(r['TIC ID']), sep=round(float(r.sep), 1), P=float(r['Period (days)']), disp=str(r['TFOPWG Disposition']), ratio=rm(r['Period (days)'])) for _, r in near.iterrows()]
ct = lc.ctoi_table(); out['ctoi_fetched_utc'] = ct.attrs.get('fetched_utc')
rc = [k for k in ct.columns if k.lower().startswith('ra')][0]; dc = [k for k in ct.columns if k.lower().startswith('dec')][0]
pc = [k for k in ct.columns if 'period' in k.lower() and 'err' not in k.lower()][0]
cc = SkyCoord(pd.to_numeric(ct[rc], errors='coerce').values * u.deg, pd.to_numeric(ct[dc], errors='coerce').values * u.deg)
ct = ct.assign(sep=c0.separation(cc).arcsec); n2 = ct[ct.sep < 600]
out['ctois_within_10arcmin'] = [dict(CTOI=str(r.get('CTOI')), TIC=str(r.get('TIC ID')), sep=round(float(r.sep), 1), P=str(r[pc]), ratio=rm(r[pc])) for _, r in n2.iterrows()]
tce = lc.tce_tables(); out['tce_fetched_utc'] = tce.attrs.get('fetched_utc') or 'not recorded in table attrs (monthly cache)'
try:
    from astroquery.mast import Catalogs
    tics = Catalogs.query_region(f'{RA} {DE}', radius=600 / 3600, catalog='TIC')['ID'].astype(int)
    m = tce[tce.ticid.isin(tics)]
    out['tces_within_10arcmin'] = [dict(tic=int(r.ticid), P=float(r.tce_period), ratio=rm(r.tce_period), depth=float(r.tce_depth), sectors=str(r.sectors),
                                        dicco_msky=float(r.tce_dicco_msky) if 'tce_dicco_msky' in r and pd.notna(r.tce_dicco_msky) else None) for _, r in m.iterrows()]
    out['tces_on_target'] = [x for x in out['tces_within_10arcmin'] if x['tic'] == tic]
    out['n_tic_in_cone'] = int(len(tics))
except Exception as ex: out['tces_within_10arcmin'] = 'UNMEASURED: ' + repr(ex)[:200]
try:
    v = pd.DataFrame(lc.vsx_cone(ra=RA, dec=DE, radius_arcsec=300)); out['vsx_n'] = len(v); out['vsx_within_5arcmin'] = v.astype(str).to_dict('records')
except Exception as ex: out['vsx_within_5arcmin'] = 'UNMEASURED: ' + repr(ex)[:200]
others = [x for x in out['tois_within_10arcmin'] if x['TIC'] != tic and x['ratio']] + [x for x in out.get('tces_within_10arcmin', []) if isinstance(x, dict) and x['tic'] != tic and x['ratio']]
out['period_matches_on_other_stars'] = others
print(tic, 'TOIs', [(x['TOI'], x['sep'], x['ratio']) for x in out['tois_within_10arcmin']], 'TCEs', [(x['tic'], round(x['P'], 3), x['ratio']) for x in out['tces_within_10arcmin']] if isinstance(out['tces_within_10arcmin'], list) else out['tces_within_10arcmin'], 'VSX', out.get('vsx_n'), 'others', others)
save(tic, 'xmatch.json', out)

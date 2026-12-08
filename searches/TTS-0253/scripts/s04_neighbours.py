"""Second star near each dark-companion star? Co-moving, same-distance neighbours in Gaia DR4 within 60", with a
shifted-sky control (same cuts around 6 empty offset positions). Source: ESA TAP (gea.esac.esa.int), DR4 gaia_source."""
import sys, json, io, csv, numpy as np, pandas as pd, requests, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
df = pq.read_table('/tmp/bh/bh.parquet').to_pandas()
df = df[(df.confidence_level <= 2) & (df.period >= 300)].reset_index(drop=True)
R = 60.0
def q(ra, dec):
    adql = (f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,phot_g_mean_mag,ruwe "
            f"FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{R/3600})) AND parallax_over_error>3")
    for t in range(4):
        try:
            r = requests.post(TAP, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql), timeout=120)
            if r.ok and r.text.startswith('source_id'): return pd.read_csv(io.StringIO(r.text))
        except Exception: pass
    return None
def match(c, tgt):
    """cuts: not the target; |dplx| < 3 sigma; relative tangential speed below a bound-orbit limit for 20 Msun."""
    if c is None or len(c) == 0: return c
    c = c.copy()
    s = np.hypot((c.ra - tgt['ra']) * np.cos(np.radians(tgt['dec'])), c.dec - tgt['dec']) * 3600
    c['sep_arcsec'] = s; c = c[s > 0.05]
    dpl = np.abs(c.parallax - tgt['parallax']); sp = np.hypot(c.parallax_error, tgt['parallax_error'])
    dmu = np.hypot(c.pmra - tgt['pmra'], c.pmdec - tgt['pmdec']); smu = np.hypot(np.hypot(c.pmra_error, tgt['pmra_error']), np.hypot(c.pmdec_error, tgt['pmdec_error']))
    d_pc = 1000.0 / tgt['parallax']; r_au = c.sep_arcsec * d_pc
    vlim = 2.0 * np.sqrt(2 * 4.30e-3 * 20 / (r_au / 206265.0)) / 1.0        # km/s; G in pc km2/s2/Msun
    dv = 4.74 * dmu / tgt['parallax']; dvs = 4.74 * smu / tgt['parallax']
    return c[(dpl < 3 * sp) & (dv - 2 * dvs < vlim)]
def work(i):
    t = df.iloc[i]; tgt = dict(ra=t.ra, dec=t.dec, parallax=t.parallax, parallax_error=t.parallax_error, pmra=t.pmra, pmra_error=t.pmra_error, pmdec=t.pmdec, pmdec_error=t.pmdec_error)
    real = match(q(t.ra, t.dec), tgt); n_real = None if real is None else len(real)
    ctrl = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1.5, 1.5), (-1.5, -1.5)):
        cc = q(t.ra + dx / np.cos(np.radians(t.dec)), t.dec + dy)         # offsets of ~1-2 degrees
        ctrl.append(None if cc is None else len(match(cc, tgt)))
    row = dict(source_id=int(t.source_id), name=t.gaia_black_hole_name, conf=int(t.confidence_level), n_real=n_real, controls=ctrl,
               matches=([] if real is None else real[['source_id', 'sep_arcsec', 'parallax', 'phot_g_mean_mag']].round(4).to_dict('records')))
    print(row, flush=True); return row
with ThreadPoolExecutor(4) as ex: out = list(ex.map(work, range(len(df))))
json.dump(out, open('/home/user/transit-trials/searches/TTS-0253/data/neighbours.json', 'w'), indent=1)

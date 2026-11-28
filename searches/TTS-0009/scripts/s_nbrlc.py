# Neighbour light curves: for every Gaia star within 120" bright enough to cause the dip (dG <= -2.5 log10 depth), find its
# TIC id and any QLP / TESS-SPOC light curve, and measure the box depth at the TOI ephemeris. If the neighbour were the
# source, its own light curve would show at least depth_target * F_target / F_nbr (its own aperture holds less of the target's
# light than the target's aperture holds of it). A measured depth far below that excludes the neighbour.
import sys, numpy as np
from common import *
from astroquery.mast import Catalogs
tic = int(sys.argv[1]); tg = target(tic); st = load(tic, 'star.json'); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
b = load(tic, 'basic.json'); src0 = 'tess-spoc' if 'tess-spoc' in b else 'qlp'; dep = b[src0]['all']['depth_ppm'] * 1e-6
dmax = -2.5 * np.log10(dep); G0 = st['inputs']['G']
gc = lc.gaia_cone(ra=st['gaia']['ra'], dec=st['gaia']['dec'], radius_arcsec=120)
gc = gc[(gc.phot_g_mean_mag - G0 <= dmax) & (gc.sep_arcsec > 1)].sort_values('phot_g_mean_mag')
tics = Catalogs.query_region(f"{st['gaia']['ra']} {st['gaia']['dec']}", radius=125 / 3600, catalog='TIC').to_pandas()
out = []
for r in gc.itertuples():
    m = tics[tics.GAIA.astype(str) == str(int(r.source_id))]
    rec = dict(source_id=str(int(r.source_id)), G=float(r.phot_g_mean_mag), sep=float(r.sep_arcsec), tic=int(m.ID.iloc[0]) if len(m) else None,
               required_ppm=float(dep * 10 ** (0.4 * (r.phot_g_mean_mag - G0)) * 1e6))
    if rec['tic']:
        for src in ['tess-spoc', 'qlp']:
            try:
                d = lc.lightcurve(rec['tic'], src)
                if not d.sectors: continue
                g = d.good(); t = np.asarray(g['time'], float); f = np.asarray(g[flux_col(src)], float); s = np.asarray(g['sector'])
                ok = np.isfinite(t) & np.isfinite(f) & (f > 0); t, f, s = t[ok], f[ok], s[ok]
                for sec in np.unique(s): mm = s == sec; f[mm] /= np.median(f[mm])
                x = phase(t, P, T0); inn = np.abs(x) < 0.35 * D; oo = (np.abs(x) > 1.5 * D) & (np.abs(x) < 1.5 * D + 0.5)
                if inn.sum() < 10: continue
                # local baseline per transit (removes slow trends without detrending)
                n = np.round((t - T0) / P).astype(int); ds = []
                for k in np.unique(n[inn]):
                    a = inn & (n == k); o = oo & (n == k)
                    if a.sum() >= 3 and o.sum() >= 10: ds.append(np.median(f[o]) - f[a].mean())
                ds = np.array(ds)
                rec[src] = dict(depth_ppm=float(np.mean(ds) * 1e6), err_ppm=float(np.std(ds, ddof=1) / np.sqrt(len(ds)) * 1e6), n_transits=len(ds), sectors=len(d.sectors))
                break
            except Exception as ex: rec[src] = 'UNMEASURED: ' + repr(ex)[:100]
    L = rec.get('tess-spoc') if isinstance(rec.get('tess-spoc'), dict) else rec.get('qlp') if isinstance(rec.get('qlp'), dict) else None
    if L:
        rec['excluded'] = bool(L['depth_ppm'] + 3 * L['err_ppm'] < rec['required_ppm']); rec['measured'] = L
    else: rec['excluded'] = None
    out.append(rec); print(tic, rec['G'], round(rec['sep'], 1), rec['tic'], 'need %.0f' % rec['required_ppm'], 'got', L and '%.0f+-%.0f (%d tr)' % (L['depth_ppm'], L['err_ppm'], L['n_transits']), 'excluded', rec['excluded'], flush=True)
save(tic, 'nbrlc.json', dict(depth_target=dep, dmag_max=dmax, neighbours=out))

"""Outside vetters, one call each: LEO-Vetter (Kunimoto et al. 2025) and TRICERATOPS (Giacalone et al.).

Both return a Check. Any exception, missing package or failed archive query is UNMEASURED.
LEO-Vetter is a second opinion, never the only vetter: it missed an injected V-shaped eclipse and a
large diluted eclipse that our own shape test caught (process guide, lesson 10).

TRICERATOPS needs two fixes in this environment, applied at call time (no edits to the package):
1. pytransit 2.12 removed `evaluate_pv`; a shim maps it to `evaluate(k, ldc, t0, p, a, i, e, w)`.
2. The ESA Gaia archive returns HTML (Nov 2026); the field-star query goes to the Heidelberg mirror.
Its FPP < 0.015 is the usual bar to *validate* a planet. Failing it does not rule a candidate out;
it means more evidence is needed (TIC 38699429.01: about 7%).
"""
import io, os, contextlib
import numpy as np

from .outcome import Check, PASS, FAIL, UNMEASURED, INFO
from . import data as _data


def leo(tic, t, f, e, P, t0, dur_d, sm, st):
    """sm: star.measure() output (or None -> TIC values); st: data.star()."""
    try:
        from leo_vetter.main import TCELightCurve
        from leo_vetter.stellar import quadratic_ldc
        from leo_vetter.thresholds import check_thresholds
        R = sm['R'] if sm else st['rad']; Re = sm['R_e'] if sm else 0.1 * st['rad']
        M = sm['M'] if sm else st['mass']; Me = sm['M_e'] if sm else 0.1 * st['mass']
        T = st.get('teff'); lg = st.get('logg')
        if not all(np.isfinite([R, M, T, lg])):
            return Check('vet.leo', UNMEASURED, None, 'no FA/FP flag', 'star parameters missing')
        u1, u2 = quadratic_ldc(float(T), float(lg))
        rho = M / R ** 3
        star = dict(tic=int(tic), rad=R, e_rad=Re, mass=M, e_mass=Me, Teff=float(T), e_Teff=150., logg=float(lg),
                    e_logg=0.1, rho=rho, e_rho=rho * np.hypot(Me / M, 3 * Re / R), u1=float(u1), u2=float(u2))
        o = np.argsort(t)
        tl = TCELightCurve(int(tic), t[o], f[o], f[o], e[o], P, t0, dur_d)
        with contextlib.redirect_stdout(io.StringIO()):
            tl.compute_flux_metrics(star, verbose=False)
            fa = check_thresholds(tl.metrics, 'FA', verbose=False)
            fp = check_thresholds(tl.metrics, 'FP', verbose=False)
        keys = ['MES', 'N_transit', 'SHP', 'DMM', 'CHI', 'sig_pri', 'sig_sec', 'sig_oe', 'V_shape', 'Rp', 'rho']
        met = {k: float(tl.metrics[k]) for k in keys if k in tl.metrics and np.ndim(tl.metrics[k]) == 0}
        flagged = bool(fa) or bool(fp)
        return Check('vet.leo', FAIL if flagged else PASS, met.get('MES'), 'no FA/FP flag',
                     f"FA={bool(fa)} FP={bool(fp)}", extra=dict(metrics=met, FA=bool(fa), FP=bool(fp)))
    except Exception as ex:
        return Check('vet.leo', UNMEASURED, None, 'no FA/FP flag', f'{type(ex).__name__}: {ex}'[:300])


def _patch_triceratops():
    import pytransit
    for name in ('QuadraticModel', 'RoadRunnerModel'):
        cls = getattr(pytransit, name, None)
        if cls is not None and not hasattr(cls, 'evaluate_pv'):
            def evaluate_pv(self, pvp, ldc):
                pvp = np.atleast_2d(pvp)
                return self.evaluate(pvp[:, 0], ldc, pvp[:, 1], pvp[:, 2], pvp[:, 3], pvp[:, 4], pvp[:, 5], pvp[:, 6])
            cls.evaluate_pv = evaluate_pv
    import astroquery.gaia as aqg
    if getattr(aqg.Gaia, '_heidelberg_shim', False):
        return

    class _Job:
        def __init__(self, tbl): self.tbl = tbl
        def get_results(self): return self.tbl

    class _Shim:
        _heidelberg_shim = True
        ROW_LIMIT = -1

        def launch_job(self, adql, verbose=False):
            from astropy.table import Table
            b = _data.lc._tap_csv(_data.lc.GAIA_TAP, adql)
            return _Job(Table.read(io.BytesIO(b if isinstance(b, bytes) else b.encode()), format='csv'))
        launch_job_async = launch_job
    aqg.Gaia = _Shim()


def triceratops(tic, sectors, phase, flux, flux_err, P, depth, apertures=None, ra=None, dec=None, validate_below=0.015):
    """phase: time from mid-transit (days), flux near transit. Returns Check('fpp.triceratops')."""
    lab = f'FPP < {validate_below} validates (failing does not rule out)'
    try:
        _patch_triceratops()
        import triceratops.triceratops as tr
        with contextlib.redirect_stdout(io.StringIO()):
            T = tr.target(ID=int(tic), sectors=np.array(sectors), search_radius=10)
            if apertures is None:
                apertures = []
                for i in range(len(sectors)):
                    tx, ty = T.pix_coords[i][0]
                    cx, cy = int(np.floor(tx + 0.5)), int(np.floor(ty + 0.5))
                    apertures.append(np.array([[cx + dx, cy + dy] for dx in range(-2, 3) for dy in range(-2, 3)
                                               if np.hypot(cx + dx - tx, cy + dy - ty) < 1.5]))
            T.calc_depths(tdepth=float(depth), all_ap_pixels=apertures)
            T.calc_probs(time=np.asarray(phase), flux_0=np.asarray(flux), flux_err_0=float(flux_err), P_orb=float(P),
                         parallel=False)
        fpp, nfpp = float(T.FPP), float(T.NFPP)
        if not np.isfinite(fpp):
            return Check('fpp.triceratops', UNMEASURED, None, lab, 'FPP not finite')
        top = T.probs.sort_values('prob', ascending=False).head(5)[['ID', 'scenario', 'prob']].values.tolist()
        return Check('fpp.triceratops', PASS if fpp < validate_below else INFO, fpp, lab,
                     f'NFPP {nfpp:.2g}' + ('' if fpp < validate_below else f'; not validated (needs < {validate_below}); not a rejection'),
                     extra=dict(NFPP=nfpp, top=top))
    except Exception as ex:
        return Check('fpp.triceratops', UNMEASURED, None, lab, f'{type(ex).__name__}: {ex}'[:300])

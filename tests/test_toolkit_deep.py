"""Deep tests go red on planted fakes and come out unmeasured on missing input.

- pixels: a synthetic image with a dip on a faint neighbour must fail; the same dip on the target must
  pass; a dip too weak to see is unmeasured; no cutouts is unmeasured;
- density / shape / LEO / TRICERATOPS: missing or failing inputs are unmeasured, never pass;
- shape test: a V-shaped, diluted eclipse is flagged, a planet-like transit is not.
"""
import math
import numpy as np
import pandas as pd
import pytest
import yaml
from astropy.io import fits
from astropy.wcs import WCS

from transit import pixels, star, fit, vetters, inject
from transit.outcome import PASS, FAIL, UNMEASURED

CAL = yaml.safe_load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'calibration', 'deep_tests_v2.yaml')))
RA0, DE0 = 100.0, -30.0


def _wcs(n=15):
    w = WCS(naxis=2)
    w.wcs.crpix = [n / 2 + 0.5, n / 2 + 0.5]; w.wcs.cdelt = [-21 / 3600., 21 / 3600.]
    w.wcs.crval = [RA0, DE0]; w.wcs.ctype = ['RA---TAN', 'DEC--TAN']
    return w


def make_cutout(path, host_offset_pix, depth, P=3.0, t0=2000.3, dur=0.12, seed=0, n=15, sector=40, amps=(5000, 400), host=None):
    rng = np.random.default_rng(seed)
    w = _wcs(n)
    t = np.arange(2000.0, 2026.0, 10 / 1440.)
    yy, xx = np.mgrid[:n, :n]
    cx, cy = [float(v) for v in w.world_to_pixel_values(RA0, DE0)]
    tgt = amps[0] * pixels.psf(xx, yy, cx, cy, 0.9)
    nb = amps[1] * pixels.psf(xx, yy, cx + host_offset_pix[0], cy + host_offset_pix[1], 0.9)
    intr = pixels.in_transit(t, dict(kind='periodic', P=P, t0=t0, dur=dur), 0.5)
    host = (nb if host_offset_pix != (0, 0) else tgt) if host is None else (tgt if host == 'target' else nb)
    flux = (tgt + nb + 50)[None] * np.ones((len(t), 1, 1))
    frac = depth * (tgt.sum() + nb.sum()) / host.sum()       # depth is the dip in the total light
    flux[intr] -= frac * host
    flux += rng.normal(0, 3, flux.shape)
    cols = fits.ColDefs([fits.Column('TIME', 'D', array=t), fits.Column('FLUX', f'{n*n}E', dim=f'({n},{n})', array=flux.astype(np.float32)),
                         fits.Column('QUALITY', 'J', array=np.zeros(len(t), int))])
    hdul = fits.HDUList([fits.PrimaryHDU(), fits.BinTableHDU.from_columns(cols), fits.ImageHDU(np.zeros((n, n)), header=w.to_header())])
    hdul.writeto(path, overwrite=True)
    sky = w.pixel_to_world_values(cx + host_offset_pix[0], cy + host_offset_pix[1]) if host_offset_pix != (0, 0) else None
    sky = None if sky is None else tuple(float(v) for v in sky)
    return {sector: str(path)}, sky


def gaia_rows(nb_sky):
    rows = [dict(source_id=1, ra=RA0, dec=DE0, pmra=0., pmdec=0., phot_g_mean_mag=12.0, sep_arcsec=0.0)]
    if nb_sky is not None:
        rows.append(dict(source_id=2, ra=float(nb_sky[0]), dec=float(nb_sky[1]), pmra=0., pmdec=0., phot_g_mean_mag=15.0, sep_arcsec=50.))
    else:
        rows.append(dict(source_id=2, ra=RA0 + 0.012, dec=DE0 + 0.008, pmra=0., pmdec=0., phot_g_mean_mag=15.0, sep_arcsec=50.))
    return rows


EPH = dict(kind='periodic', P=3.0, t0=2000.3, dur=0.12)
ST = dict(gaia=dict(source_id=1, ra=RA0, dec=DE0, pmra=0., pmdec=0., phot_g_mean_mag=12.0))


def _run(tmp_path, monkeypatch, offset, depth):
    cut, sky = make_cutout(tmp_path / 'c.fits', offset, depth)
    if sky is None:
        _, sky = None, (RA0 + 0.012, DE0 + 0.008)
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(sky)))
    return pixels.run(1, EPH, depth, ST, CAL, cutouts=cut)


def test_dip_on_neighbour_fails(tmp_path, monkeypatch):
    h, c, d = _run(tmp_path, monkeypatch, (2.4, 1.3), 0.004)
    assert h.outcome == FAIL and d['best_host'] == 2, (h, d.get('ranking'))


def test_dip_on_target_passes(tmp_path, monkeypatch):
    h, c, d = _run(tmp_path, monkeypatch, (0, 0), 0.004)
    assert h.outcome == PASS and d['best_host'] == 1 and d['control_best'] == 1, (h, d.get('ranking'))


def test_faint_target_beside_bright_neighbour(tmp_path, monkeypatch):
    # Regression (TIC 38699429): a faint target 2.5 px from a star 15x brighter. Centring on the target
    # alone slid onto the neighbour; registering the whole scene must keep the dip on the target, and the
    # same scene with the dip on the bright neighbour must still fail.
    for host, want_best, want in (('target', 1, PASS), ('nb', 2, FAIL)):
        cut, sky = make_cutout(tmp_path / f'f_{host}.fits', (2.0, 1.5), 0.01, amps=(300, 4500), host=host)
        rows = gaia_rows(sky); rows[0]['phot_g_mean_mag'] = 15.0; rows[1]['phot_g_mean_mag'] = 12.0
        monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(rows))
        st = dict(gaia=dict(ST['gaia'], phot_g_mean_mag=15.0))
        h, c, d = pixels.run(1, EPH, 0.01, st, CAL, cutouts=cut)
        assert max(d['shifts_pix']) < 0.3, d['shifts_pix']
        assert h.outcome == want and d['best_host'] == want_best, (host, h, d.get('ranking'))


def test_too_weak_is_unmeasured(tmp_path, monkeypatch):
    h, c, d = _run(tmp_path, monkeypatch, (0, 0), 0.00002)
    assert h.outcome == UNMEASURED


def test_no_cutouts_is_unmeasured(monkeypatch):
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(None)))
    assert pixels.run(1, EPH, 0.004, ST, CAL, cutouts={})[0].outcome == UNMEASURED
    def boom(*a, **k):
        raise pixels._data.lc.FetchError('TESScut timeout')
    monkeypatch.setattr(pixels._data.lc, 'tesscut', boom)
    assert pixels.run(1, EPH, 0.004, ST, CAL)[0].outcome == UNMEASURED
    assert pixels.run(1, EPH, 0.004, dict(gaia=None), CAL)[0].outcome == UNMEASURED


def test_star_measure_and_density_check():
    st = dict(kmag=8.0, e_kmag=0.02, teff=3500, mass=0.4,
              gaia=dict(parallax=50.0, parallax_error=0.05, phot_g_mean_mag=11.0))
    sm = star.measure(st)
    assert 0.3 < sm['R'] < 0.6 and sm['rho'] > 3 and 'Mann' in sm['method']
    good = dict(rho=sm['rho'], rho_e=0.1 * sm['rho'], b=0.3)
    assert star.density_check(good, sm, CAL).outcome == PASS
    assert star.density_check(dict(good, rho=sm['rho'] / 10), sm, CAL).outcome == FAIL       # diluted EB / wrong star
    assert star.density_check(dict(good, b=0.95), sm, CAL).outcome == FAIL                  # grazing
    assert star.density_check(None, sm, CAL).outcome == UNMEASURED
    assert star.density_check(dict(good, rho=math.nan), sm, CAL).outcome == UNMEASURED
    assert star.measure(dict(kmag=8.0, gaia=dict(parallax=None))) is None                    # no parallax -> unmeasured
    sun = star.measure(dict(kmag=3.3, teff=5772, mass=1.0, gaia=dict(parallax=100.0, parallax_error=0.05, phot_g_mean_mag=4.67)))
    assert 0.85 < sun['R'] < 1.15                                                             # Sun at 10 pc


def _transit_lc(shape, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(1500, 1527, 2 / 1440.); s = np.full(len(t), 60)
    P, t0, sd = 3.0, 1500.7, 4e-4
    if shape == 'planet':
        M = fit.Model(t, s, P, t0)
        f = M(t0, P, 0.08, 0.2, np.log10(1.0), 0.4, 0.3)
    else:                                                   # V-shaped diluted eclipse, same depth
        ph = ((t - t0) / P + 0.5) % 1 - 0.5
        f = 1 - 0.0075 * np.clip(1 - np.abs(ph * P) / 0.06, 0, None)
    return t, f + rng.normal(0, sd, len(t)), s, sd, P, t0


@pytest.mark.parametrize('shape,expect', [('planet', PASS), ('V', FAIL)])
def test_shape_test_goes_red_on_v_shape(shape, expect):
    t, f, s, sd, P, t0 = _transit_lc(shape)
    r = fit.fit_periodic(t, f, s, sd, P, t0, 0.11, steps=0)
    assert r is not None
    c = fit.shape_check(fit.shape_test(r), CAL)
    assert c.outcome == expect, (c, c.extra)


def test_fit_recovers_density():
    t, f, s, sd, P, t0 = _transit_lc('planet', 1)
    r = fit.fit_periodic(t, f, s, sd, P, t0, 0.11, steps=300, walkers=20)
    assert abs(r['rho'] - 1.0) < 3 * max(r['rho_e'], 0.05) and abs(r['k'] - 0.08) < 0.01
    assert fit.shape_check(None, CAL).outcome == UNMEASURED
    assert fit.fit_periodic(t[:10], f[:10], s[:10], sd, P, t0, 0.11) is None


def test_outside_vetters_fail_closed():
    t = np.linspace(0, 10, 100); f = np.ones(100)
    assert vetters.leo(1, t, f, f * 1e-3, 3.0, 1.0, 0.1, None, dict(rad=np.nan, mass=np.nan, teff=np.nan, logg=np.nan)).outcome == UNMEASURED
    assert vetters.triceratops(1, [1], [0.0], [1.0], 1e-3, 3.0, 0.001, apertures=[None]).outcome == UNMEASURED


def test_registration_in_a_crowded_field():
    # Regression (TIC 193980106, Cygnus): 180 catalogued stars in the cutout made the flux fit degenerate
    # (target flux 0, shift 1 px). Only the brightest stars are used now, with fluxes >= 0.
    rng = np.random.default_rng(3)
    n = 15; w = _wcs(n); yy, xx = np.mgrid[:n, :n]
    rows = [dict(source_id=1, ra=RA0, dec=DE0, pmra=0., pmdec=0., phot_g_mean_mag=10.6)]
    img = 3000 * pixels.psf(xx, yy, *[float(v) for v in w.world_to_pixel_values(RA0, DE0)], 0.75) + 40
    for i in range(180):
        x, y = rng.uniform(-1, n), rng.uniform(-1, n)
        ra, de = [float(v) for v in w.pixel_to_world_values(x, y)]
        g = rng.uniform(15, 19); rows.append(dict(source_id=i + 2, ra=ra, dec=de, pmra=0., pmdec=0., phot_g_mean_mag=g))
        img = img + 3000 * 10 ** (-0.4 * (g - 10.6)) * pixels.psf(xx, yy, x, y, 0.75)
    img = img + rng.normal(0, 2, img.shape)
    reg = pixels.register(dict(O=img, wcs=w, year=2016.0), pd.DataFrame(rows), 1, 1.0)
    assert reg is not None and reg[0] > 1000 and np.hypot(reg[1], reg[2]) < 0.2, reg


def test_shape_check_needs_evidence_both_ways():
    sh = lambda lk, vf: dict(min_dchi2_large_k=lk, V_minus_flat_dchi2=vf)
    assert fit.shape_check(sh(25, 5), CAL).outcome == PASS            # big body ruled out
    assert fit.shape_check(sh(-20, 5), CAL).outcome == FAIL           # big body fits much better
    assert fit.shape_check(sh(25, -20), CAL).outcome == FAIL          # V fits much better
    assert fit.shape_check(sh(0.0, 17), CAL).outcome == UNMEASURED    # cannot tell (TIC 38699429)
    assert fit.shape_check(sh(-0.2, 1.4), CAL).outcome == UNMEASURED
    assert fit.shape_check(sh(math.nan, 1), CAL).outcome == UNMEASURED


def test_fit_gives_the_same_answer_every_run():
    """Go-red: before 29 Nov 2026 the sampler drew from numpy's global random state, so the same star got a
    different density, impact parameter and size on every run (TIC 278139343: rho 1.46, 1.33, 1.31)."""
    t, f, s, sd, P, t0 = _transit_lc('planet', 1)
    np.random.seed(1); a = fit.fit_periodic(t, f, s, sd, P, t0, 0.11, steps=60, walkers=20)
    np.random.seed(2); b = fit.fit_periodic(t, f, s, sd, P, t0, 0.11, steps=60, walkers=20)
    assert (a['rho'], a['b'], a['k'], a['t0']) == (b['rho'], b['b'], b['k'], b['t0'])

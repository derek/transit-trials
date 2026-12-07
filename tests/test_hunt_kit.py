"""tools/hunt_kit.py (ops/hourly/RUNBOOK.md section 2): the TESScut aperture sits on the target, not a brighter
neighbour (the TTS-0208 trap, which the old brightest-pixel rule fails on purpose here), and the DIPLO loader patch
falls back to our light curve without recursing and is undone afterwards."""
import importlib.util
import os

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location('hunt_kit', os.path.join(ROOT, 'tools', 'hunt_kit.py'))
hk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hk)


def _cube(n_t=400, n=15, target=(7, 7), neighbour=(7, 8), depth=0.015, period=50):
    """Faint target with a 1.5% dip every `period` cadences, a 4x brighter steady neighbour one pixel away."""
    rng = np.random.default_rng(1)
    yy, xx = np.mgrid[:n, :n]
    def psf(rc, amp):
        return amp * np.exp(-((yy - rc[0]) ** 2 + (xx - rc[1]) ** 2) / (2 * 0.45 ** 2))
    t = np.arange(n_t) * 0.02
    dip = np.where((np.arange(n_t) % period) < 4, 1 - depth, 1.0)
    cube = (psf(target, 1000.0)[None] * dip[:, None, None] + psf(neighbour, 4000.0)[None] + 50.0
            + rng.normal(0, 1.0, (n_t, n, n)))
    return t, cube, dip < 1


def _depth(f, in_dip):
    return 1 - np.median(f[in_dip]) / np.median(f[~in_dip])


def test_aperture_on_target_sees_full_dip():
    t, cube, in_dip = _cube()
    r = hk.photometry(cube, np.zeros(len(t), int), t, (7, 7), half=0)
    assert _depth(r['flux'], in_dip) > 0.01        # some neighbour light leaks in, but most of the 1.5% dip shows
    assert r['brightest_offset'] == (0, 1)        # the run can see a brighter neighbour next door


def test_old_brightest_pixel_rule_fails_on_purpose():
    """The pre-6-Dec rule (aperture on the brightest of the middle 3x3) lands on the neighbour and dilutes the dip."""
    t, cube, in_dip = _cube()
    med = np.nanmedian(cube, axis=0)
    sub = med[6:9, 6:9]
    j = np.unravel_index(np.nanargmax(sub), sub.shape)
    old = hk.photometry(cube, np.zeros(len(t), int), t, (6 + j[0], 6 + j[1]), half=0)
    assert _depth(old['flux'], in_dip) < 0.005    # diluted: this is the bug the kit removes


def test_target_pixel_falls_back_to_middle_without_wcs():
    rc, how = hk.target_pixel({}, {}, (15, 15))
    assert rc == (7, 7) and how == 'middle'


def test_loader_patch_falls_back_and_restores(tmp_path, monkeypatch):
    data = pytest.importorskip('transit.data')
    t = np.linspace(0, 27, 2000)
    np.savez_compressed(tmp_path / '42.npz', time=t, flux=1000 + np.random.default_rng(2).normal(0, 1, t.size),
                        quality=np.zeros(t.size, int), sector=np.full(t.size, 70), bkg=np.zeros(t.size),
                        cx=np.full(t.size, 7.0), cy=np.full(t.size, 7.0))

    def no_spoc(tic, *a, **k):
        raise data.Unavailable('no SPOC file')
    monkeypatch.setattr(data, 'load', no_spoc)
    monkeypatch.setattr(data.lc, 'lightcurve', lambda tic, src: None)
    with hk.loader_for_pipeline(str(tmp_path)):
        L = data.load(42)                          # through the patch: our TESScut file, no recursion
        assert np.isfinite(L['f']).sum() > 1000
        with pytest.raises(data.Unavailable):
            data.load(43)                          # no file anywhere: still unavailable, never a made-up curve
    assert data.load is no_spoc                     # restored

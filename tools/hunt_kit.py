#!/usr/bin/env python3
"""Shared helpers for hourly hunts, so runs stop copying the same scripts from the last search folder.

In plain words: most hourly hunts need the same three things. (1) For each star, which light curve exists: NASA's
2-minute one (TESS-SPOC), MIT's full-frame one (QLP), or neither, in which case we make our own from the TESS
full-frame images (TESScut). (2) Our own TESScut light curve, measured on the target's pixel. (3) A way to hand that
same light curve to DIPLO's vetting steps (`pipeline.triage_star`, `deep_periodic`), which normally load NASA's file
themselves. Until 6 Dec 2026 each run copied these from the previous search (searches/TTS-0198..0208/scripts) and
patched them by hand.

This file only gets and measures light curves. It never changes a DIPLO gate or cutoff (ops/hourly/RUNBOOK.md section 2).

    python3 tools/hunt_kit.py sources sample.csv [--out data/sources.json]   # spoc / qlp / [last 4 sectors] per star
    python3 tools/hunt_kit.py tesscut data/sources.json [--out data/tesscut_lc] # own photometry for the rest

    import hunt_kit as hk
    L, src = hk.load(tic, tesscut_dir='data/tesscut_lc')      # SPOC, else QLP, else own TESScut
    with hk.loader_for_pipeline('data/tesscut_lc'):           # DIPLO's triage_star / deep_periodic see the same curve
        rows = pipeline.triage_star(rec, cal)

Fix carried here (found in TTS-0208): the old TESScut script put its 3x3 aperture on the brightest of the nine middle
pixels. Next to a brighter neighbour that is the neighbour, not the target (TIC 332506555 read ~1,100 ppm instead of
~15,000 ppm on its own pixel). The aperture now sits on the target's pixel, found from the cutout's sky coordinates
(WCS); each sector's record keeps how far the brightest pixel is from it, so a run can see a neighbour.
Keep the TESScut folder in place until the deep tests finish: TRICERATOPS worker processes load the light curve again.
"""
import argparse
import contextlib
import json
import os
import sys
import time

import numpy as np

TESSCUT_SIZE = 15        # pixels on a side, as in TTS-0052..0208
LAST_SECTORS = 4         # TESScut only the newest sectors, as TTS-0205..0208 did


# ---------------------------------------------------------------- photometry on one TESScut file
def target_pixel(header_primary, header_aperture, shape):
    """(row, col) of the target in the cutout: from RA_OBJ/DEC_OBJ and the aperture extension's WCS.
    Falls back to the middle pixel (TESScut centres the cutout on the target) when either is missing."""
    n_y, n_x = shape
    mid = (n_y // 2, n_x // 2)
    try:
        from astropy.wcs import WCS
        ra, dec = float(header_primary['RA_OBJ']), float(header_primary['DEC_OBJ'])
        x, y = WCS(header_aperture).all_world2pix([[ra, dec]], 0)[0]
        r, c = int(round(float(y))), int(round(float(x)))
        if 0 <= r < n_y and 0 <= c < n_x:
            return (r, c), 'wcs'
    except Exception:
        pass
    return mid, 'middle'


def photometry(flux_cube, quality, time_, target_rc, half=1):
    """Sum a (2*half+1)^2 box on the target pixel, minus a per-cadence background (median of the faintest far pixels).
    Returns a dict of arrays plus how far (in pixels) the cutout's brightest pixel is from the target."""
    fl = np.asarray(flux_cube, float)
    n_t, n_y, n_x = fl.shape
    yy, xx = np.mgrid[:n_y, :n_x]
    cy, cx = target_rc
    med = np.nanmedian(fl, axis=0)
    ap = (np.abs(yy - cy) <= half) & (np.abs(xx - cx) <= half)
    far = np.hypot(yy - cy, xx - cx) > 4
    bkpix = far & (med <= np.nanmedian(med[far]))
    bk = np.nanmedian(fl[:, bkpix], axis=1)
    f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum()
    w = np.clip(fl[:, ap] - bk[:, None], 0, None)
    ws = w.sum(1)
    with np.errstate(all='ignore'):
        cxs = (w * xx[ap]).sum(1) / ws
        cys = (w * yy[ap]).sum(1) / ws
    by, bx = np.unravel_index(np.nanargmax(med), med.shape)
    return dict(time=np.asarray(time_, float), flux=f, quality=np.asarray(quality), bkg=bk, cx=cxs, cy=cys,
                brightest_offset=(int(by - cy), int(bx - cx)))


def photometry_file(path, half=1):
    from astropy.io import fits
    with fits.open(path) as h:
        d = h[1].data
        cube = np.asarray(d['FLUX'], float)
        rc, how = target_pixel(h[0].header, h[2].header if len(h) > 2 else {}, cube.shape[1:])
        out = photometry(cube, d['QUALITY'], d['TIME'], rc, half=half)
    out['target_from'] = how
    return out


# ---------------------------------------------------------------- which light curve each star has
def source_for(tic, sectors=None):
    """'spoc', 'qlp', or a list of the newest TESScut sectors to fetch (empty list = never observed / unknown)."""
    from transit import data
    try:
        data.load(int(tic))
        return 'spoc'
    except Exception:
        pass
    try:
        d = data.lc.lightcurve(int(tic), 'qlp')
        if d is not None and len(d.get('time', [])):
            return 'qlp'
    except Exception:
        pass
    return sorted(int(s) for s in (sectors or []))[-LAST_SECTORS:]


def tesscut_star(tic, sectors, out_dir):
    """Fetch the cutouts (shared cache first, lccache) and write out_dir/<tic>.npz. Returns a log record."""
    import lccache as lc
    try:
        cuts = lc.tesscut(int(tic), sectors=list(sectors), size=TESSCUT_SIZE, workers=3)
    except Exception as e:
        return dict(tic=int(tic), err=repr(e)[:300])
    if not cuts:
        return dict(tic=int(tic), err='no cutouts', asked=list(sectors))
    parts, per = [], {}
    for s, p in sorted(cuts.items()):
        try:
            r = photometry_file(p)
        except Exception as e:
            per[int(s)] = dict(err=repr(e)[:200])
            continue
        r['sector'] = np.full(len(r['time']), int(s))
        parts.append(r)
        per[int(s)] = dict(target_from=r['target_from'], brightest_offset_px=r['brightest_offset'])
    if not parts:
        return dict(tic=int(tic), err='photometry failed', sectors=per)
    cat = {k: np.concatenate([p[k] for p in parts]) for k in ('time', 'flux', 'quality', 'sector', 'bkg', 'cx', 'cy')}
    os.makedirs(out_dir, exist_ok=True)
    np.savez_compressed(os.path.join(out_dir, f'{int(tic)}.npz'), **cat)
    return dict(tic=int(tic), ok=sorted(per), missing=sorted(set(map(int, sectors)) - set(map(int, cuts))), sectors=per)


# ---------------------------------------------------------------- loading for the search and for DIPLO's vetting
class _Bundle(dict):
    meta = {}


def _qlp_bundle(d):
    nan = np.full(len(d['time']), np.nan)
    ks, kse = d.get('kspsap_flux', nan), d.get('kspsap_flux_err', nan)
    dt, dte = d.get('det_flux', nan), d.get('det_flux_err', nan)
    use = np.isfinite(ks)
    b = _Bundle(time=d['time'], sector=d['sector'], pdcsap_flux=np.where(use, ks, dt),
                pdcsap_flux_err=np.where(use, kse, dte), quality=d['quality'], sap_bkg=d['sap_bkg'],
                mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {})
    return b


def _tesscut_bundle(path):
    z = np.load(path)
    f = z['flux']
    ok = np.isfinite(f)
    err = np.full(len(f), np.nanstd(np.diff(f[ok])) / np.sqrt(2) if ok.sum() > 2 else np.nan)
    return _Bundle(time=z['time'], sector=z['sector'], pdcsap_flux=f, pdcsap_flux_err=err, quality=z['quality'],
                   sap_bkg=z['bkg'], mom_centr1=z['cx'], mom_centr2=z['cy'])


def load(tic, tesscut_dir=None, _spoc=None):
    """(light curve, source): TESS-SPOC, else QLP, else our TESScut file in tesscut_dir. Raises data.Unavailable."""
    from transit import data
    spoc = _spoc or data.load
    try:
        return spoc(int(tic)), 'spoc'
    except data.Unavailable:
        pass
    d = data.lc.lightcurve(int(tic), 'qlp')
    if d is not None and len(d.get('time', [])) > 0:
        return data.from_bundle(_qlp_bundle(d)), 'qlp'
    p = os.path.join(tesscut_dir, f'{int(tic)}.npz') if tesscut_dir else None
    if not p or not os.path.exists(p):
        raise data.Unavailable('no SPOC, QLP or TESScut light curve')
    return data.from_bundle(_tesscut_bundle(p)), 'tesscut'


@contextlib.contextmanager
def loader_for_pipeline(tesscut_dir=None):
    """Inside this block DIPLO's own loader (transit.data.load, used by pipeline.triage_star and deep_periodic) falls back
    to QLP and our TESScut file, so the vetting sees the same light curve the search used. The original loader is kept
    and called directly, so there is no recursion (the TTS-0205 trap), and it is restored on exit."""
    from transit import data
    orig = data.load

    def patched(tic, *a, **k):
        try:
            return orig(tic, *a, **k)
        except data.Unavailable:
            return load(tic, tesscut_dir, _spoc=lambda t: orig(t, *a, **k))[0]

    data.load = patched     # pipeline.data is this same module, so triage_star and deep_periodic see the patch
    try:
        yield
    finally:
        data.load = orig


# ---------------------------------------------------------------- command line
def _main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('sources', help='which light curve each star has (csv with columns tic[,sectors])')
    a.add_argument('sample')
    a.add_argument('--out', default='data/sources.json')
    b = sub.add_parser('tesscut', help='own TESScut photometry for every star whose source is a sector list')
    b.add_argument('sources')
    b.add_argument('--out', default='data/tesscut_lc')
    b.add_argument('--log', default='logs/tesscut_fetch.jsonl')
    b.add_argument('--threads', type=int, default=5)
    args = ap.parse_args(argv)
    from concurrent.futures import ThreadPoolExecutor
    if args.cmd == 'sources':
        import pandas as pd
        s = pd.read_csv(args.sample)
        rows = [(int(r.tic), json.loads(r.sectors) if 'sectors' in s.columns and isinstance(r.sectors, str) else [])
                for r in s.itertuples()]
        with ThreadPoolExecutor(6) as ex:
            res = dict(zip([t for t, _ in rows], ex.map(lambda r: source_for(*r), rows)))
        os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)
        json.dump({str(k): v for k, v in res.items()}, open(args.out, 'w'), indent=1)
        n = {k: sum(1 for v in res.values() if (v == k if k != 'tesscut' else isinstance(v, list) and v))
             for k in ('spoc', 'qlp', 'tesscut')}
        print(f"{len(res)} stars: {n['spoc']} TESS-SPOC, {n['qlp']} QLP, {n['tesscut']} need TESScut, "
              f"{len(res) - sum(n.values())} with no sector -> {args.out}")
        return 0
    src = json.load(open(args.sources))
    jobs = [(int(t), v) for t, v in src.items() if isinstance(v, list) and v]
    os.makedirs(os.path.dirname(args.log) or '.', exist_ok=True)
    t0 = time.time()
    with open(args.log, 'a') as log, ThreadPoolExecutor(args.threads) as ex:
        for r in ex.map(lambda j: tesscut_star(j[0], j[1], args.out), jobs):
            log.write(json.dumps(r) + '\n')
            log.flush()
            off = {s: v.get('brightest_offset_px') for s, v in r.get('sectors', {}).items()}
            print(r['tic'], r.get('err') or f"{len(r['ok'])} sectors, brightest-pixel offset {off}",
                  round(time.time() - t0), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(_main())

#!/usr/bin/env python3
"""Fetch the two real pictures shown at the top of a case page, and cache them in the repo.

    python3 site/tools/fetch_case_images.py TTC-0007 [TTC-...] [TTC-0007:45 to use sector 45]

For each case it writes site/content/case-images/<folder>/:
  sky.jpg      a 4 x 4 arcminute colour photo of the star's patch of sky from the Digitized Sky Survey
               (DSS2, photographic plates from the 1980s-90s), cut out by CDS hips2fits, north up, east left
  tess.png     the same patch as TESS's camera recorded it: the median of one sector's full-frame images,
               11 x 11 pixels of 21 arcseconds each, cut out by MAST TESScut; one square = one TESS pixel
  images.json  where each came from (URLs, survey, sector, fetched_utc) and where the target and its catalogued
               neighbours fall on each picture, so the page can mark them without editing the pictures

Neighbours come from the case's own charts.json sky chart (Gaia positions already used by the vetting tests)
when it has one, otherwise from the TIC. Positions are the TIC's epoch 2000 coordinates; a fast-moving star can
sit a few arcseconds off in the old plates, and the caption says so.

Run by hand, like make_charts.py; the output is committed so the site build needs no network.
"""
import datetime
import io
import json
import math
import os
import sys
import urllib.parse
import urllib.request
import zipfile

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'site', 'content', 'case-images')
FOV_ARCMIN = 4.0
SKY_PX = 600
TESS_N = 11
MAST = 'https://mast.stsci.edu/api/v0/invoke'
HIPS2FITS = 'https://alasky.cds.unistra.fr/hips-image-services/hips2fits'
TESSCUT = 'https://mast.stsci.edu/tesscut/api/v0.1'
UA = {'User-Agent': 'transit-trial-site/1.0'}


def get(url, data=None, timeout=180):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def tic_row(tic):
    q = {'service': 'Mast.Catalogs.Filtered.Tic', 'format': 'json',
         'params': {'columns': 'ID,ra,dec,Tmag,GAIAmag,pmRA,pmDEC', 'filters': [{'paramName': 'ID', 'values': [str(tic)]}]}}
    rows = json.loads(get(MAST, urllib.parse.urlencode({'request': json.dumps(q)}).encode()))['data']
    if not rows:
        raise SystemExit(f'TIC {tic} not found')
    return rows[0]


def tic_cone(ra, dec, radius_deg):
    q = {'service': 'Mast.Catalogs.Tic.Cone', 'format': 'json',
         'params': {'ra': ra, 'dec': dec, 'radius': radius_deg}}
    return json.loads(get(MAST, urllib.parse.urlencode({'request': json.dumps(q)}).encode()))['data']


def neighbours(folder, star):
    """Offsets in arcseconds (dx east, dy north) of the target and its neighbours."""
    cj = os.path.join(ROOT, 'cases', folder, 'charts.json')
    if os.path.exists(cj):
        for ch in json.load(open(cj, encoding='utf-8'))['charts']:
            if ch.get('type') == 'sky':
                return [{'dx': s['dx'], 'dy': s['dy'], 'mag': s['g'], 'band': 'Gaia G', 'role': s['role']}
                        for s in ch['stars']], f'cases/{folder}/charts.json (sky chart, Gaia DR3)'
    out = []
    for r in tic_cone(star['ra'], star['dec'], FOV_ARCMIN / 60 / 2 * 1.42):
        if r['Tmag'] is None or r['Tmag'] > star['Tmag'] + 5:
            continue
        dx = (r['ra'] - star['ra']) * math.cos(math.radians(star['dec'])) * 3600
        dy = (r['dec'] - star['dec']) * 3600
        out.append({'dx': round(dx, 2), 'dy': round(dy, 2), 'mag': round(r['Tmag'], 2), 'band': 'TESS',
                    'role': 'target' if int(r['ID']) == int(star['ID']) else 'neighbour'})
    return out, 'TIC v8.2 cone search at MAST'


def sky_image(star, folder):
    p = {'hips': 'CDS/P/DSS2/color', 'width': SKY_PX, 'height': SKY_PX, 'fov': FOV_ARCMIN / 60,
         'projection': 'TAN', 'coordsys': 'icrs', 'ra': star['ra'], 'dec': star['dec'], 'format': 'jpg'}
    url = f'{HIPS2FITS}?{urllib.parse.urlencode(p)}'
    data = get(url)
    with open(os.path.join(OUT, folder, 'sky.jpg'), 'wb') as fh:
        fh.write(data)
    return {'file': 'sky.jpg', 'survey': 'DSS2 colour (CDS/P/DSS2/color)', 'url': url,
            'fov_arcmin': FOV_ARCMIN, 'px': SKY_PX, 'north_up': True}


def tess_image(star, folder, stars, sector=None):
    from astropy.io import fits
    from astropy.wcs import WCS
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    sectors = json.loads(get(f'{TESSCUT}/sector?ra={star["ra"]}&dec={star["dec"]}&radius=0'))['results']
    if not sectors:
        raise SystemExit('TESScut: no sector covers this star')
    sector = sector or max(int(s['sector']) for s in sectors)     # newest, unless a cleaner one is named
    url = f'{TESSCUT}/astrocut?ra={star["ra"]}&dec={star["dec"]}&y={TESS_N}&x={TESS_N}&sector={sector}'
    z = zipfile.ZipFile(io.BytesIO(get(url, timeout=600)))
    name = [n for n in z.namelist() if n.endswith('.fits')][0]
    with fits.open(io.BytesIO(z.read(name))) as hd:
        flux = hd[1].data['FLUX']
        q = hd[1].data['QUALITY']
        wcs = WCS(hd[2].header)
        cam, ccd = hd[0].header.get('CAMERA'), hd[0].header.get('CCD')
    good = (q == 0) & np.isfinite(flux).all(axis=(1, 2))
    img = np.nanmedian(flux[good], axis=0)
    bg = np.nanpercentile(img, 3)                           # sky level; a soft (asinh) stretch keeps faint stars visible
    noise = max(np.nanstd(img[img <= np.nanpercentile(img, 50)]), 1e-3)
    st = np.arcsinh(np.clip(img - bg, 0, None) / (3 * noise))
    norm = np.clip(st / np.nanmax(st), 0, 1)
    # turn the picture (by quarter turns and/or a mirror, never resampling a pixel) so north is nearest up and
    # east nearest left, like the sky photo; the compass on the page shows what tilt remains
    dec0 = math.radians(star['dec'])
    pc, = wcs.all_world2pix([[star['ra'], star['dec']]], 0)
    pn, = wcs.all_world2pix([[star['ra'], star['dec'] + 30 / 3600]], 0)
    pe, = wcs.all_world2pix([[star['ra'] + 30 / 3600 / math.cos(dec0), star['dec']]], 0)

    def frac(p):            # pixel coords -> picture fractions (x right, y down), before any turn
        return np.array([(p[0] + 0.5) / TESS_N, 1 - (p[1] + 0.5) / TESS_N])

    def turn(f, k, flip):   # the same quarter turns / mirror applied to a point (fractions about the centre)
        x, y = f[0] - .5, f[1] - .5
        if flip:
            x = -x
        for _ in range(k):  # np.rot90 turns the picture a quarter counter-clockwise on screen
            x, y = y, -x
        return np.array([x + .5, y + .5])

    def ang(v):
        return math.degrees(math.atan2(-v[1], v[0]))
    best = None
    for flip in (False, True):
        for k in range(4):
            n = turn(frac(pn), k, flip) - turn(frac(pc), k, flip)
            e = turn(frac(pe), k, flip) - turn(frac(pc), k, flip)
            err = abs((ang(n) - 90 + 180) % 360 - 180) + abs((ang(e) - 180 + 180) % 360 - 180)
            if best is None or err < best[0]:
                best = (err, k, flip, round(ang(n), 1), round(ang(e), 1))
    _, k, flip, north, east = best
    rgb = plt.get_cmap('magma')(norm)[:, :, :3][::-1]       # row 0 of the array is the bottom of the picture
    if flip:
        rgb = rgb[:, ::-1]
    rgb = np.rot90(rgb, k)
    big = np.kron(rgb, np.ones((40, 40, 1)))
    plt.imsave(os.path.join(OUT, folder, 'tess.png'), big)
    for s in stars:
        ra = star['ra'] + s['dx'] / 3600 / math.cos(dec0)
        de = star['dec'] + s['dy'] / 3600
        px, py = wcs.all_world2pix([[ra, de]], 0)[0]
        s['tess'] = [round(float(v), 4) for v in turn(frac((px, py)), k, flip)]
    return {'file': 'tess.png', 'sector': sector, 'camera': cam, 'ccd': ccd, 'url': url, 'pixels': TESS_N,
            'arcsec_per_pixel': 21, 'frames': int(good.sum()), 'north_deg': north, 'east_deg': east,
            'turned': {'quarter_turns_ccw': k, 'mirrored': flip},
            'note': 'Median of the sector\'s good full-frame images, soft (asinh) brightness scale.'}


def main(folders):
    for arg in folders:
        folder, _, sec = arg.partition(':')        # TTC-0007:45 picks sector 45 (e.g. when the newest is at a chip edge)
        folder = folder.upper()
        with open(os.path.join(ROOT, 'cases', folder, 'case.yaml'), encoding='utf-8') as fh:
            tic = int(yaml.safe_load(fh)['id'].split()[1])
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        star = tic_row(tic)
        stars, nsrc = neighbours(folder, star)
        sky = sky_image(star, folder)
        half = FOV_ARCMIN * 30
        for s in stars:
            s['sky'] = [round(0.5 - s['dx'] / (2 * half), 4), round(0.5 - s['dy'] / (2 * half), 4)]
        tess = tess_image(star, folder, stars, int(sec) if sec else None)
        meta = {'tic': tic, 'ra': star['ra'], 'dec': star['dec'], 'epoch': 'J2000 (TIC v8.2)',
                'pm_mas_yr': [star['pmRA'], star['pmDEC']], 'fetched_utc': datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat(timespec='seconds') + 'Z',
                'made_by': 'site/tools/fetch_case_images.py', 'neighbours_from': nsrc,
                'sky': sky, 'tess': tess, 'stars': stars}
        with open(os.path.join(OUT, folder, 'images.json'), 'w', encoding='utf-8') as fh:
            json.dump(meta, fh, indent=1)
        print(folder, 'sector', tess['sector'], len(stars), 'stars')


if __name__ == '__main__':
    main(sys.argv[1:])

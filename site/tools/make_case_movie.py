#!/usr/bin/env python3
"""Make a short movie of real TESS images through one eclipse or dip, for the top of a case page.

    python3 site/tools/make_case_movie.py TTC-0003 --sector 87 --near 3673.63 \
        --period 6.620050 --t0 2203.9768 --neighbour 64143376 --own-depth "about a third of its light" \
        --label-brightest

It writes site/content/case-images/<folder>/:
  movie.mp4         the TESScut full-frame cut-out (15 x 15 pixels of 21 arcseconds) through one eclipse, frame by
                    frame, beside a "change from normal brightness" picture and the pixel's light curve with a
                    moving marker
  movie-poster.png  the frame closest to mid-eclipse, shown before the movie plays
  movie.json        where it came from (sector, ephemeris, frames, fetched_utc), the fade measured in the target's
                    pixel, and the time range, so the page caption quotes numbers from the data, not by hand

The eclipse picked is the one of --period/--t0 nearest to --near (BTJD); its middle is then refined to the
faintest point within 0.1 days. --own-depth is the case's own deblended depth in words, quoted in the
footnote because neighbouring light makes the pixel's fade smaller. Run by hand (needs MAST through the shared
lccache), like fetch_case_images.py; the output is committed so the site build needs no network.
"""
import argparse
import datetime
import json
import os
import shlex
import shutil
import subprocess
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import yaml
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Circle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'site', 'content', 'case-images')
sys.path.insert(0, '/mnt/project-files/shared-data')

HALF = 0.40              # days either side of mid-eclipse
STEP, SMOOTH = 2, 3      # every 2nd frame, each shown as a 3-frame average
FPS = 15


def utc(btjd):
    return Time(btjd + 2457000, format='jd', scale='tdb').utc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--sector', type=int, required=True)
    ap.add_argument('--near', type=float, required=True, help='BTJD close to the eclipse to show')
    ap.add_argument('--period', type=float, required=True)
    ap.add_argument('--t0', type=float, help='reference time (BTJD); without it --near is taken as the middle')
    ap.add_argument('--neighbour', type=int, help='TIC of a neighbour to mark')
    ap.add_argument('--own-depth', help="the star's own (deblended) depth, in words, when neighbours share the pixel")
    ap.add_argument('--label-brightest', action='store_true', help='label the brightest star in the cut-out as steady')
    ap.add_argument('--blurb', help='one line under the title; {period} is filled in')
    a = ap.parse_args()
    STARS = ('eclipsing-binary', 'triple-star')

    import lccache as lc
    case = yaml.safe_load(open(os.path.join(ROOT, 'cases', a.folder, 'case.yaml'), encoding='utf-8'))
    tic = int(case['id'].split()[-1])
    stars = case['kind'] in STARS
    ev = 'eclipse' if stars else 'dip'
    if not a.blurb:
        a.blurb = ('One star of a pair passes in front of the other every {period:.2f} days.' if stars else
                   'Something passes in front of the star every {period:.2f} days and blocks a little of its light.')
    half = min(HALF, 0.22 * a.period)    # short-period pairs: stop before the next eclipse
    path = lc.tesscut(tic, sectors=[a.sector], size=15)[a.sector]
    tr = lc.tic_info(tic)
    tgt = (float(tr['ra']), float(tr['dec']))
    nbr = None
    if a.neighbour:
        nr = lc.tic_info(a.neighbour)
        nbr = (float(nr['ra']), float(nr['dec']))
        brighter = float(nr['Tmag']) < float(tr['Tmag'])

    f = fits.open(path)
    d = f[1].data
    t, F, q = d['TIME'], d['FLUX'], d['QUALITY']
    w = WCS(f[2].header)
    tx, ty = [float(v) for v in w.all_world2pix(*tgt, 0)]
    ix, iy = int(round(tx)), int(round(ty))

    emid = a.t0 + np.round((a.near - a.t0) / a.period) * a.period if a.t0 else a.near
    win = (abs(t - emid) < half) & (q == 0) & np.all(np.isfinite(F), axis=(1, 2))
    tw, Fw = t[win], F[win]
    ref = np.median(Fw[abs(tw - emid) > half / 2], axis=0)
    lcv = Fw[:, iy, ix] / ref[iy, ix]
    sm = np.convolve(lcv, np.ones(9) / 9, mode='same')
    near = abs(tw - emid) < min(0.1, half / 3)
    emid = float(tw[near][np.argmin(sm[near])])
    hrs = (tw - emid) * 24
    # "normal brightness" of every pixel at every moment: a gentle curve (2nd order in time) through the frames
    # well outside the event, so slow drifts and scattered light don't show up as change
    out = abs(hrs) > 24 * half / 2
    x = (tw - emid) / half
    coef = np.polynomial.polynomial.polyfit(x[out], Fw[out].reshape(out.sum(), -1), 2)
    model = np.polynomial.polynomial.polyval(x, coef).T.reshape(Fw.shape)
    lcv = Fw[:, iy, ix] / model[:, iy, ix]
    depth = float(1 - np.median(lcv[abs(hrs) < 0.5 * min(1, half / 0.4)]))
    out_lc = lcv[abs(hrs) > 24 * half / 2]    # frame-to-frame scatter, robust to slow drifts
    noise = float(1.4826 * np.median(np.abs(np.diff(out_lc))) / np.sqrt(2))
    print(f'fade {100 * depth:.2f}%, frame noise {100 * noise:.2f}%')
    if depth < 0.02 or depth < 5 * noise:
        raise SystemExit(f'only a {100 * depth:.1f}% fade in the target pixel (frame noise {100 * noise:.1f}%): '
                         'too small to see; pick another event or case')
    vlim = max(3, int(np.ceil(130 * depth)))
    print(f'sector {a.sector}: {ev} at BTJD {emid:.4f}, {win.sum()} frames, {100 * depth:.1f}% fade in the target pixel')

    by, bx = np.unravel_index(np.argmax(ref), ref.shape)
    lo, hi = np.percentile(ref, 2), np.percentile(ref, 99.7)
    norm = lambda x: np.sqrt(np.clip((x - lo) / (hi - lo), 0, 1))
    frames = list(range(SMOOTH // 2, len(tw) - SMOOTH // 2, STEP))
    img = lambda i: Fw[i - SMOOTH // 2:i + SMOOTH // 2 + 1].mean(axis=0)
    scale = float(np.median(model[:, iy, ix]))    # change shown as a share of the star's own pixel
    mod = lambda i: model[i - SMOOTH // 2:i + SMOOTH // 2 + 1].mean(axis=0)

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
    fig = plt.figure(figsize=(10, 7.2), facecolor='#0e1117')
    gs = fig.add_gridspec(2, 2, height_ratios=[1.7, 1], hspace=0.22, wspace=0.05,
                          left=0.09, right=0.95, top=0.87, bottom=0.14)
    axA, axB, axL = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    txt = '#e6e6e6'
    fig.text(0.5, 0.955, f"{case['code_name']} ({case['id']}, case {case['number']}): one {ev} in real TESS images",
             ha='center', color=txt, fontsize=14, weight='bold')
    fig.text(0.5, 0.915, a.blurb.format(period=a.period) + ' Each square is one TESS pixel, 21 arcseconds across.',
             ha='center', color='#b0b0b0', fontsize=10.5)
    imA = axA.imshow(norm(img(frames[0])), origin='lower', cmap='gray', vmin=0, vmax=1, interpolation='nearest')
    axA.set_title('What TESS saw', color=txt, fontsize=12)
    imB = axB.imshow(100 * (img(frames[0]) - mod(frames[0])) / scale, origin='lower', cmap='RdBu', vmin=-vlim, vmax=vlim,
                     interpolation='nearest')
    axB.set_title('Change from normal brightness', color=txt, fontsize=12)
    cb = fig.colorbar(imB, ax=axB, fraction=0.046, pad=0.03)
    cb.set_label("change, as % of the star's pixel", color='#b0b0b0', fontsize=9)
    cb.ax.tick_params(colors='#b0b0b0', labelsize=8)
    for ax in (axA, axB):
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color('#444')
        ax.add_patch(Circle((tx, ty), 1.1, fill=False, ec='#ffcc33', lw=1.8))
        ax.annotate(case['code_name'], (tx + 0.8, ty - 0.8), (tx + 3.0, ty - 3.3), color='#ffcc33', fontsize=10,
                    arrowprops=dict(arrowstyle='-', color='#ffcc33', lw=1))
        if nbr:
            nx, ny = [float(v) for v in w.all_world2pix(*nbr, 0)]
            ax.plot(nx, ny, marker='+', color='#66ccff', ms=11, mew=1.6)
            ax.annotate(('brighter' if brighter else 'fainter') + '\nneighbour', (nx - 0.3, ny + 0.3),
                        (nx - 6.0, ny + 4.2), color='#66ccff', fontsize=9,
                        arrowprops=dict(arrowstyle='-', color='#66ccff', lw=1))
        sc = 'white' if ax is axA else '#333333'
        ax.plot([0.5, 0.5 + 60 / 21], [0.6, 0.6], color=sc, lw=2)
        ax.text(0.5 + 30 / 21, 1.0, '1 arcminute', color=sc, fontsize=8, ha='center')
        if ax is axA and a.label_brightest and (bx, by) != (ix, iy):
            ax.annotate('a bright star\nthat stays steady', (bx - 0.6, by - 0.4), (bx - 7.0, by - 3.2),
                        color='#bbbbbb', fontsize=8.5, arrowprops=dict(arrowstyle='-', color='#bbbbbb', lw=1))
    stamp = axA.text(0.98, 0.02, '', transform=axA.transAxes, va='bottom', ha='right', color='white', fontsize=9.5,
                     bbox=dict(fc='#000000aa', ec='none', pad=3))
    axL.set_facecolor('#161b22')
    axL.plot(hrs, 100 * lcv, '.', color='#8b949e', ms=3)
    axL.set_xlim(hrs.min(), hrs.max())
    axL.set_ylim(100 * (1 - depth) - 4, 104)
    axL.set_xlabel(f'hours from the middle of the {ev}', color=txt)
    axL.set_ylabel(f"brightness of the\n{case['code_name']} pixel (%)", color=txt)
    axL.tick_params(colors='#b0b0b0')
    for s in axL.spines.values():
        s.set_color('#444')
    vline = axL.axvline(hrs[frames[0]], color='#ffcc33', lw=1.5)
    dot, = axL.plot([], [], 'o', color='#ffcc33', ms=8)
    cad = round(float(np.median(np.diff(tw))) * 86400)
    foot = (f"Data: NASA TESS full-frame images (sector {a.sector}, {utc(emid).strftime('%d %b %Y')}), "
            f"{cad}-second exposures, via MAST TESScut.\n")
    foot += (f"Light from neighbouring stars also falls on this pixel, so the fade looks smaller (~{round(100 * depth)}%) "
             f"than the star's own ({a.own_depth})." if a.own_depth else
             f"The pixel fades by about {round(100 * depth)}%. Each frame averages {SMOOTH} exposures to calm the noise.")
    fig.text(0.5, 0.012, foot,
             ha='center', color='#8b949e', fontsize=8)

    def update(j):
        i = frames[j]
        im = img(i)
        imA.set_data(norm(im))
        imB.set_data(100 * (im - mod(i)) / scale)
        vline.set_xdata([hrs[i], hrs[i]])
        dot.set_data([hrs[i]], [100 * lcv[i - SMOOTH // 2:i + SMOOTH // 2 + 1].mean()])
        stamp.set_text('%s UTC\n%+.1f h from mid-%s' % (utc(tw[i]).strftime('%Y-%m-%d %H:%M'), hrs[i], ev))

    dst = os.path.join(OUT, a.folder)
    os.makedirs(dst, exist_ok=True)
    update(int(np.argmin(abs(hrs[frames]))))
    fig.savefig(os.path.join(dst, 'movie-poster.png'), dpi=80, facecolor=fig.get_facecolor())
    update(0)
    tmp = os.path.join(dst, 'movie.tmp.mp4')
    FuncAnimation(fig, update, frames=len(frames)).save(
        tmp, writer=FFMpegWriter(fps=FPS, bitrate=2000, extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart']),
        dpi=110, savefig_kwargs={'facecolor': fig.get_facecolor()})
    shutil.move(tmp, os.path.join(dst, 'movie.mp4'))
    meta = {
        'file': 'movie.mp4', 'poster': 'movie-poster.png', 'width': 1100, 'height': 792,
        'tic': tic, 'sector': a.sector, 'event': ev, 'cadence_s': cad, 'ephemeris': {'period_days': a.period, 't0_btjd': a.t0},
        'mid_eclipse_btjd': round(emid, 5), 'mid_eclipse_utc': utc(emid).iso[:16],
        'hours_shown': round(float(hrs.max() - hrs.min()), 1), 'images_used': int(win.sum()),
        'seconds': round(len(frames) / FPS, 1), 'pixel_fade_percent': round(100 * depth, 1), 'frame_noise_percent': round(100 * noise, 2),
        'own_depth': a.own_depth, 'neighbour_tic': a.neighbour,
        'source': 'MAST TESScut 15x15 full-frame cut-out via the shared lccache',
        'made_by': 'python3 site/tools/make_case_movie.py ' + shlex.join(sys.argv[1:]),
        'fetched_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    json.dump(meta, open(os.path.join(dst, 'movie.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == '__main__':
    main()

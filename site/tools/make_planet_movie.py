#!/usr/bin/env python3
"""Make a stacked-transit movie of real TESS images for a planet-candidate case page.

    python3 site/tools/make_planet_movie.py TTC-0023 [--period P --t0 BTJD] [--sectors 64,99]

A planet's dip (usually well under 2%) can't be seen in one TESS image, so this does what a person can't: it
lines up every transit TESS caught, stacks the images at each point of the cycle (median of all the images at
that point) and plays the stack from just before the dip to just after, with the brightness chart underneath.
It writes site/content/case-images/<folder>/:
  movie.mp4, movie-poster.png, movie.json   (movie.json has "stacked": true; the site caption is built from it)

Honest limits, enforced here (the tool exits with a reason, and the case then goes in site/content/case-media.yaml
under no_movie, reason too-shallow, with the numbers it printed):
  - the stacked dip in the star's own 3x3 pixels must be at least 5 times its error bar (the error comes from how much the
    individual transits disagree with each other), so the chart shows a real dip, not noise;
  - the loss must be centred on the star's own pixels (within 1.5 pixels), not on a neighbour;
  - at least 5 clean transits (noisy or scattered-light orbits are skipped, and the rule is the same for every case).
Images from different sectors are stacked only when the camera orientation matches (within 2 degrees) and the
target lands within 0.35 pixel of the same place; otherwise the sector with most transits is used alone.
The pixel dip is smaller than the case's own depth because neighbouring light shares the pixels; the page says so.
The ephemeris is --period/--t0, or read from cases/<folder>/data/fit_*.json ({"t0": [lo, mid, hi], "P": ...}) or
predictions/timing.json. Run by hand (needs MAST through the shared lccache); the output is committed so the
site build needs no network. Part of case generation: docs/PROCESS_GUIDE.md, "Case media".
"""
import argparse
import datetime
import glob
import json
import os
import shlex
import shutil
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import yaml
from astropy.io import fits
from astropy.wcs import WCS
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Circle
from scipy.ndimage import shift as ndshift

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'site', 'content', 'case-images')
sys.path.insert(0, '/mnt/project-files/shared-data')

WIN, PLOT, NB, FPS = 0.45, 0.35, 48, 8    # days: fit window, plotted half-width; frames; frames per second
MIN_TRANSITS, MIN_SIGMA, MAX_CAD, MAX_NOISE = 5, 5.0, 700, 0.03


def ephemeris(folder):
    d = os.path.join(ROOT, 'cases', folder)
    for p in sorted(glob.glob(os.path.join(d, 'data', 'fit_qlp.json')) + glob.glob(os.path.join(d, 'data', 'fit_*.json'))
                    + glob.glob(os.path.join(d, 'predictions', 'timing.json'))):
        try:
            j = json.load(open(p))
        except ValueError:
            continue
        P = j.get('P', j.get('period_d'))
        t0 = j.get('t0', j.get('t0_btjd'))
        if P is None:
            P = period_from_case(d)
        if P is None or t0 is None:
            continue
        P = P[1] if isinstance(P, list) and len(P) == 3 else P[0] if isinstance(P, list) else P
        t0 = t0[1] if isinstance(t0, list) and len(t0) == 3 else t0[0] if isinstance(t0, list) else t0
        return float(P), float(t0), os.path.relpath(p, ROOT)
    return None


def period_from_case(d):
    import re
    try:
        c = yaml.safe_load(open(os.path.join(d, 'case.yaml'), encoding='utf-8'))
    except OSError:
        return None
    for f in c.get('facts', []):
        if str(f.get('label', '')).lower().startswith('period'):
            m = re.search(r'(\d+\.\d+)\s*days?', str(f.get('value')))
            if m:
                return float(m.group(1))
    return None


def angle(w):
    cd = w.pixel_scale_matrix
    return float(np.degrees(np.arctan2(cd[0, 1], cd[0, 0])))


def load_sector(path, tgt, P, t0, max_noise=MAX_NOISE):
    f = fits.open(path)
    d = f[1].data
    t, F, q = d['TIME'], d['FLUX'], d['QUALITY']
    w = WCS(f[2].header)
    tx, ty = [float(v) for v in w.all_world2pix(*tgt, 0)]
    ix, iy = int(round(tx)), int(round(ty))
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2))
    t, F = t[ok], F[ok]
    if len(t) < 100 or np.median(np.diff(t)) * 86400 > MAX_CAD:
        return None
    cad = float(np.median(np.diff(t)) * 86400)
    # small timing refinement per sector: slide the schedule to where the dip in the star's 3x3 pixels is deepest
    ap = F[:, iy - 1:iy + 2, ix - 1:ix + 2].sum(axis=(1, 2))
    best, off0 = 0.0, 0.0
    for off in np.arange(-0.04, 0.0401, 0.004):
        ph = (t - (t0 + off)) / P
        dt = (ph - np.round(ph)) * P
        m, o = abs(dt) < 0.03, (abs(dt) > 0.12) & (abs(dt) < 0.4)
        if m.sum() > 5 and o.sum() > 20:
            dep = 1 - np.median(ap[m]) / np.median(ap[o])
            if dep > best:
                best, off0 = dep, float(off)
    n = np.round((t - (t0 + off0)) / P)
    dt = t - (t0 + off0 + n * P)
    used = []
    for k in np.unique(n):
        m = (n == k) & (abs(dt) < WIN)
        out = m & (abs(dt) > 0.15)
        if m.sum() < 0.6 * (2 * WIN * 86400 / cad) or out.sum() < 0.3 * (1.5 * WIN * 86400 / cad) \
                or (abs(dt[m]) < 0.04).sum() < 4:
            continue
        c = np.polynomial.polynomial.polyfit(dt[out], F[out].reshape(out.sum(), -1), 1)
        mod = np.polynomial.polynomial.polyval(dt[m], c).T.reshape(F[m].shape)
        mod = np.where(mod > 0, mod, np.nan)
        r = F[m] / mod
        if not np.all(np.isfinite(r[:, iy, ix])) or np.std(r[:, iy, ix][abs(dt[m]) > 0.15]) > max_noise:
            continue    # a gap, scattered light or a noisy orbit
        used.append((dt[m], r))
    return dict(sector=int(f[0].header.get('SECTOR', 0)), path=path, cad=cad, t=t, tx=tx, ty=ty, ix=ix, iy=iy,
                ang=angle(w), orbits=used, off=off0, F=F)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--period', type=float)
    ap.add_argument('--t0', type=float, help='BTJD of one transit middle')
    ap.add_argument('--sectors', help='comma list; default: every sector TESS took full-frame images of the star')
    ap.add_argument('--faint', action='store_true', help='make the movie even when the stack misses the limits below: the '
                    'page then says the stacked dip is not detectable in TESS\'s pixels (Derek, 30 Nov 2026: every planet page gets a movie)')
    ap.add_argument('--scan-t0', action='store_true', help='no transit time on file: find the time of the deepest dip in the '
                    'images of the one sector given by --sectors (the movie then says the schedule came from these images)')
    ap.add_argument('--own-depth', help="the case's own depth in words, for the caption; default read from case.yaml")
    a = ap.parse_args()
    import lccache as lc
    case = yaml.safe_load(open(os.path.join(ROOT, 'cases', a.folder, 'case.yaml'), encoding='utf-8'))
    tic = int(case['id'].split()[-1])
    eph = ephemeris(a.folder) if not (a.period and a.t0) and not a.scan_t0 else None
    if a.scan_t0:
        P, t0, src = a.period, 0.0, ''
    elif a.period and a.t0:
        P, t0, src = a.period, a.t0, 'command line'
    elif eph:
        P, t0, src = eph
    else:
        raise SystemExit('no ephemeris: pass --period and --t0 (BTJD)')
    tr = lc.tic_info(tic)
    tgt = (float(tr['ra']), float(tr['dec']))
    if a.scan_t0:
        assert a.period and (not a.sectors or ',' not in a.sectors), '--scan-t0 needs --period and at most one --sectors value'
        allp = lc.tesscut(tic, sectors=[int(a.sectors)] if a.sectors else None, size=15)
        a.sectors = str(max(allp))    # the newest sector unless one is given
        f0 = fits.open(allp[int(a.sectors)])
        t_, F_, q_ = f0[1].data['TIME'], f0[1].data['FLUX'], f0[1].data['QUALITY']
        w0 = WCS(f0[2].header)
        x0, y0 = [int(round(float(v))) for v in w0.all_world2pix(*tgt, 0)]
        k_ = (q_ == 0) & np.isfinite(t_) & np.all(np.isfinite(F_), axis=(1, 2))
        t_, A_ = t_[k_], F_[k_][:, y0 - 1:y0 + 2, x0 - 1:x0 + 2].sum(axis=(1, 2))
        A_ = A_ / np.median(A_)
        best_ = (-1.0, 0.0)
        for o in np.arange(0, P, 0.002):
            m_ = abs(((t_ - o) / P + 0.5) % 1 - 0.5) * P < 0.03
            if m_.sum() > 5 and 1 - np.median(A_[m_]) > best_[0]:
                best_ = (1 - float(np.median(A_[m_])), float(o))
        t0 = best_[1] + P * round((float(np.median(t_)) - best_[1]) / P)
        src = 'found from the same images (deepest dip in one sector)'
    paths = lc.tesscut(tic, sectors=[int(s) for s in a.sectors.split(',')] if a.sectors else None, size=15)
    secs = [s for s in (load_sector(p, tgt, P, t0, 0.08 if a.faint else MAX_NOISE) for p in paths.values()) if s]
    secs = [s for s in secs if s['orbits']]
    if not secs:
        raise SystemExit('unmeasured: no sector with clean full-frame transits (or no TESS full-frame images)')
    ref = max(secs, key=lambda s: len(s['orbits']))
    grp = [ref] + [s for s in secs if s is not ref and abs(s['ang'] - ref['ang']) < 2
                   and abs((s['tx'] - ref['tx']) - round(s['tx'] - ref['tx'])) < 0.35
                   and abs((s['ty'] - ref['ty']) - round(s['ty'] - ref['ty'])) < 0.35]
    tx, ty, ix, iy = ref['tx'], ref['ty'], ref['ix'], ref['iy']
    dts, Rs, per = [], [], []
    for s in grp:
        sh = (round(ty - s['ty']), round(tx - s['tx']))
        for dt, r in s['orbits']:
            dts.append(dt)
            per.append(1 - float(np.mean(r[abs(dt) < 0.03][:, iy - 1:iy + 2, ix - 1:ix + 2].mean(axis=(1, 2)))))
            Rs.append(r if sh == (0, 0) else np.stack([ndshift(x, sh, order=0, mode='nearest') for x in r]))
    ntr = sum(len(s['orbits']) for s in grp)
    dt, R = np.concatenate(dts), np.concatenate(Rs)
    print(f'sectors {[s["sector"] for s in grp]}: {ntr} transits, {len(dt)} images')
    refused = []
    if ntr < MIN_TRANSITS:
        refused.append(f'only {ntr} clean transits (need {MIN_TRANSITS})')
        if not a.faint:
            raise SystemExit('too-shallow/unmeasured: ' + refused[-1])
    edges = np.linspace(-PLOT, PLOT, NB + 1)
    ctr = (edges[:-1] + edges[1:]) / 2
    idx = np.digitize(dt, edges) - 1
    cnt = np.array([(idx == b).sum() for b in range(NB)])
    if cnt.min() < (1 if a.faint else 5):
        raise SystemExit('too few images in some phase bins')
    A = R[:, iy - 1:iy + 2, ix - 1:ix + 2].mean(axis=(1, 2))
    img = np.array([np.median(R[idx == b], axis=0) for b in range(NB)])
    star = np.array([A[idx == b].mean() for b in range(NB)])
    # the error bar of a bin comes from the scatter of that star's out-of-dip frames (robust to the dip itself)
    sc = 1.4826 * np.median(np.abs(A[abs(dt) > 0.15] - np.median(A[abs(dt) > 0.15])))
    err = sc / np.sqrt(cnt)
    core = abs(ctr) < 0.03
    depth = float(1 - np.average(star[core], weights=cnt[core]))
    # the error bar comes from how much the transits disagree with each other (it includes slow drifts, which the
    # frame-to-frame scatter of a single orbit would miss)
    per = np.array(per)
    derr = float(np.std(per, ddof=1) / np.sqrt(len(per))) if len(per) > 2 else float(sc / np.sqrt(cnt[core].sum()))
    sig = depth / derr
    # where is the loss: the pixel of the 15x15 cut-out that fades most, in the middle of the dip
    chg = 1 - np.median(img[core], axis=0)
    by, bx = np.unravel_index(np.argmax(np.where(np.isfinite(chg), chg, -9)), chg.shape)
    off_px = float(np.hypot(bx - tx, by - ty))
    print(f'dip in the star\'s 3x3 pixels {100 * depth:.3f}% +- {100 * derr:.3f}% ({sig:.1f} sigma); '
          f'biggest loss {off_px:.1f} px from the target')
    if sig < MIN_SIGMA:
        refused.append(f'stacked dip {100 * depth:.3f}% is only {sig:.1f} sigma (need {MIN_SIGMA:g})')
        if not a.faint:
            raise SystemExit('too-shallow: ' + refused[-1] + f'; {ntr} transits')
    if off_px > 1.5:
        refused.append(f'the biggest loss is {off_px:.1f} px from the target')
        if not a.faint:
            raise SystemExit(f'not centred: {refused[-1]} (neighbour or systematics); no movie')
    detected = not refused

    raw = np.nanmedian(ref['F'], axis=0)
    lo, hi = np.percentile(raw, 2), np.percentile(raw, 99.7)
    norm = lambda x: np.sqrt(np.clip((x - lo) / (hi - lo), 0, 1))
    vlim = max(1.0, round(4 * max(depth, 0) * 100, 1)) if detected else 2.0
    txt = '#e6e6e6'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
    fig = plt.figure(figsize=(10, 7.2), facecolor='#0e1117')
    gs = fig.add_gridspec(2, 2, height_ratios=[1.7, 1], hspace=0.25, wspace=0.05, left=0.09, right=0.95, top=0.87, bottom=0.14)
    axA, axB, axL = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    fig.text(0.5, 0.955, f"{case['code_name']} ({case['id']}, case {case['number']}): the dip, stacked from {ntr} transits of real TESS images",
             ha='center', color=txt, fontsize=13, weight='bold')
    fig.text(0.5, 0.915, f'Something passes in front of the star every {P:.2f} days. Each frame is the median of all the images at one '
             'point in that cycle.', ha='center', color='#b0b0b0', fontsize=9.5)
    imA = axA.imshow(norm(raw * img[NB // 2]), origin='lower', cmap='gray', vmin=0, vmax=1, interpolation='nearest')
    axA.set_title('What TESS saw (no change you can see)', color=txt, fontsize=11)
    imB = axB.imshow(100 * (img[0] - 1), origin='lower', cmap='RdBu', vmin=-vlim, vmax=vlim, interpolation='nearest')
    axB.set_title('Change from normal brightness', color=txt, fontsize=11)
    cb = fig.colorbar(imB, ax=axB, fraction=0.046, pad=0.03)
    cb.set_label('change, % of each pixel', color='#b0b0b0', fontsize=9)
    cb.ax.tick_params(colors='#b0b0b0', labelsize=8)
    for ax in (axA, axB):
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color('#444')
        ax.add_patch(Circle((tx, ty), 1.5, fill=False, ec='#ffcc33', lw=1.8))
        ax.annotate(case['code_name'], (tx + 1.1, ty - 1.1), (tx + 3.0, ty - 3.8), color='#ffcc33', fontsize=10,
                    arrowprops=dict(arrowstyle='-', color='#ffcc33', lw=1))
        sc_ = 'white' if ax is axA else '#333333'
        ax.plot([0.5, 0.5 + 60 / 21], [0.6, 0.6], color=sc_, lw=2)
        ax.text(0.5 + 30 / 21, 1.0, '1 arcminute', color=sc_, fontsize=8, ha='center')
    hrs = ctr * 24
    axL.set_facecolor('#161b22')
    axL.plot(dt * 24, 100 * A, '.', color='#4a5058', ms=1.5)
    axL.errorbar(hrs, 100 * star, 100 * err, fmt='o', color='#8b949e', ms=3)
    axL.set_xlim(hrs.min(), hrs.max())
    lo_, hi_ = np.min(100 * (star - err)), np.max(100 * (star + err))
    pad = max(0.15, 0.25 * (hi_ - lo_))
    axL.set_ylim(lo_ - pad, hi_ + pad)
    axL.set_xlabel('hours from the middle of the dip', color=txt)
    axL.set_ylabel('star brightness\n(3x3 pixels, %)', color=txt)
    axL.tick_params(colors='#b0b0b0')
    for s in axL.spines.values():
        s.set_color('#444')
    vl = axL.axvline(hrs[0], color='#ffcc33', lw=1.5)
    dot, = axL.plot([], [], 'o', color='#ffcc33', ms=9)
    fig.text(0.5, 0.012, f"Data: NASA TESS full-frame images, sector{'s' if len(grp) > 1 else ''} "
             f"{', '.join(str(s['sector']) for s in grp)}, via MAST TESScut. Stacked over {ntr} transits; "
             f"{'the dip is too small to see in a single image.' if detected else 'no dip is detectable in these pixels.'}", ha='center', color='#8b949e', fontsize=8)

    def up(b):
        imA.set_data(norm(raw * img[b]))
        imB.set_data(100 * (img[b] - 1))
        vl.set_xdata([hrs[b]] * 2)
        dot.set_data([hrs[b]], [100 * star[b]])
    dst = os.path.join(OUT, a.folder)
    os.makedirs(dst, exist_ok=True)
    up(NB // 2)
    fig.savefig(os.path.join(dst, 'movie-poster.png'), dpi=80, facecolor=fig.get_facecolor())
    up(0)
    tmp = os.path.join(dst, 'movie.tmp.mp4')
    FuncAnimation(fig, up, frames=NB).save(
        tmp, writer=FFMpegWriter(fps=FPS, bitrate=2000, extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart']),
        dpi=110, savefig_kwargs={'facecolor': fig.get_facecolor()})
    shutil.move(tmp, os.path.join(dst, 'movie.mp4'))
    own = a.own_depth or next((f['value'] for f in case.get('facts', []) if str(f.get('label', '')).lower().startswith('dip depth')), None)
    meta = {
        'file': 'movie.mp4', 'poster': 'movie-poster.png', 'width': 1100, 'height': 792, 'stacked': True,
        'tic': tic, 'sector': ', '.join(str(s['sector']) for s in grp), 'sectors': [s['sector'] for s in grp],
        'event': 'dip', 'cadence_s': round(ref['cad']), 'transits_stacked': ntr, 'images_used': int(len(dt)),
        'ephemeris': {'period_days': P, 't0_btjd': t0, 'from': src},
        'hours_shown': round(2 * PLOT * 24, 1), 'seconds': round(NB / FPS, 1),
        'pixel_fade_percent': round(100 * depth, 2), 'pixel_fade_error_percent': round(100 * derr, 3),
        'pixel_fade_sigma': round(sig, 1), 'loss_offset_pixels': round(off_px, 1), 'own_depth': own,
        'detected': detected, 'not_detected_because': refused,
        'source': 'MAST TESScut 15x15 full-frame cut-out via the shared lccache',
        'made_by': 'python3 site/tools/make_planet_movie.py ' + shlex.join(sys.argv[1:]),
        'fetched_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    json.dump(meta, open(os.path.join(dst, 'movie.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Build the small chart-data files the website draws (cases/TTC-NNNN/charts.json).

Run by hand when a case is added or its numbers change; the site build itself
(site/build.py) only reads the committed JSON, so it needs no network.

    python3 site/tools/make_charts.py            # all cases that have a recipe
    python3 site/tools/make_charts.py 38699429   # one case

Light curves come through the shared cache (tools/lccache.py). Everything
written here is re-binned public data: no number on the site's fact tables is
taken from these files.
"""
import csv, datetime, json, math, os, sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
for p in ('/mnt/project-files/shared-data', os.path.join(ROOT, 'tools')):
    if os.path.isdir(p):
        sys.path.insert(0, p)
        break
import lccache as lc  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import case_ids  # noqa: E402

RETEST = os.path.join(ROOT, 'searches', 'TTS-0002', 'stellar-retest-2026-11-26', 'data')
EBS = os.path.join(ROOT, 'searches', 'TTS-0001', 'data')


# ---------- helpers ----------
def r(a, n=5):
    return [None if not np.isfinite(v) else round(float(v), n) for v in a]


def load_spoc(tic):
    d = lc.lightcurve(tic, 'tess-spoc')
    g = d.good()
    t = np.asarray(g['time'], float)
    f = np.asarray(g['pdcsap_flux'], float)
    s = np.asarray(g['sector']) if 'sector' in g else None
    ok = np.isfinite(t) & np.isfinite(f)
    return t[ok], f[ok], (s[ok] if s is not None else None), list(d.sectors)


def load_csv_phot(path):
    d = pd.read_csv(path)
    return d['BTJD'].values, d['rel_flux'].values, d['sector'].values, sorted(set(d['sector']))


def segments(t, gap=0.5):
    cut = np.where(np.diff(t) > gap)[0] + 1
    return np.split(np.arange(len(t)), cut)


def detrend(t, f, mask, window_d):
    """Divide by a running median of the out-of-event points (event points
    are bridged by interpolation, so the dip itself is not flattened)."""
    out = np.full(len(t), np.nan)
    for idx in segments(t):
        if len(idx) < 20:
            continue
        tt, ff, mm = t[idx], f[idx], mask[idx]
        if (~mm).sum() < 10:
            continue
        s = pd.Series(ff[~mm], index=pd.to_timedelta(tt[~mm], unit='D'))
        med = s.rolling(f'{window_d * 24:.3f}h', center=True, min_periods=5).median().values
        good = np.isfinite(med)
        if good.sum() < 5:
            continue
        trend = np.interp(tt, tt[~mm][good], med[good])
        out[idx] = ff / trend
    return out


def phase(t, P, t0):
    return ((t - t0) / P + 0.5) % 1.0 - 0.5


def binned(x, y, edges, min_n=3):
    xs, ys, es = [], [], []
    k = np.digitize(x, edges) - 1
    for i in range(len(edges) - 1):
        v = y[k == i]
        v = v[np.isfinite(v)]
        if len(v) < min_n:
            continue
        xs.append(0.5 * (edges[i] + edges[i + 1]))
        ys.append(np.median(v) if len(v) > 8 else np.mean(v))
        es.append(1.4826 * np.median(np.abs(v - np.median(v))) / math.sqrt(len(v)) if len(v) > 3
                  else np.std(v) / math.sqrt(len(v)))
    return np.array(xs), np.array(ys), np.array(es)


def series(name, x, y, e=None, mark='dots', nx=4, ny=5):
    s = {'name': name, 'mark': mark, 'x': r(x, nx), 'y': r(y, ny)}
    if e is not None:
        s['e'] = r(e, ny)
    return s


def fold_charts(t, fl, P, t0, dur_h, label, sec_phase=None, sec_dur_h=None,
                zoom=True, odd_even=True, full=True, nbin_full=200, pct=True,
                seasons=None, zoom_half_h=None, binmin=None):
    """Standard set of phase-fold charts for a periodic dip."""
    scale = 100.0 if pct else 1e6
    unit = '%' if pct else 'ppm'
    ph = phase(t, P, t0)
    hours = ph * P * 24
    half = zoom_half_h or max(3 * dur_h, 4)
    binmin = binmin or max(10, round(dur_h * 60 / 8 / 5) * 5)
    edges = np.arange(-half, half + 1e-9, binmin / 60)
    charts = []
    dy = (fl - 1) * scale
    if zoom:
        x, y, e = binned(hours, dy, edges)
        charts.append({
            'id': 'fold', 'type': 'xy', 'title': 'The dip, all orbits stacked',
            'caption': f'Every observed orbit folded on the {P:.5g}-day period and averaged in '
                       f'{binmin:.0f}-minute bins. Bars show the uncertainty of each bin.',
            'xlabel': 'Hours from mid-' + label, 'ylabel': f'Change in brightness ({unit})',
            'zero': True, 'series': [series('All data', x, y, e)]})
    if odd_even:
        n = np.round((t - t0) / P).astype(int)
        e2 = np.arange(-half, half + 1e-9, 2 * binmin / 60)
        xo, yo, eo = binned(hours[n % 2 == 1], dy[n % 2 == 1], e2)
        xe, ye, ee = binned(hours[n % 2 == 0], dy[n % 2 == 0], e2)
        charts.append({
            'id': 'oddeven', 'type': 'xy', 'title': 'Odd against even orbits',
            'caption': 'Two stars eclipsing each other usually give alternating deep and shallow dips. '
                       'If odd and even orbits match, that explanation loses ground.',
            'xlabel': 'Hours from mid-' + label, 'ylabel': f'Change in brightness ({unit})',
            'zero': True, 'series': [series('Odd orbits', xo, yo, eo), series('Even orbits', xe, ye, ee)]})
    if full:
        edges = np.linspace(-0.25, 0.75, nbin_full + 1)
        p2 = (ph + 0.25) % 1.0 - 0.25
        x, y, e = binned(p2, dy, edges)
        c = {'id': 'orbit', 'type': 'xy', 'title': 'The whole orbit',
             'caption': 'One full orbit, folded. A second dip near phase 0.5 would mean the companion '
                        'gives off its own light, as a star does.',
             'xlabel': 'Orbital phase (0 = main dip)', 'ylabel': f'Change in brightness ({unit})',
             'zero': True, 'series': [series('All data', x, y, e, nx=4)]}
        if sec_phase is not None:
            c['marks'] = [{'x': sec_phase, 'label': 'second eclipse'}]
        charts.append(c)
    if seasons:
        fac = []
        e2 = np.arange(-half, half + 1e-9, 2 * binmin / 60)
        for name, lo, hi in seasons:
            m = (t >= lo) & (t < hi)
            if m.sum() < 50:
                continue
            x, y, e = binned(hours[m], dy[m], e2)
            fac.append(series(name, x, y, e))
        charts.append({
            'id': 'seasons', 'type': 'xy', 'facets': True, 'title': 'Season by season',
            'caption': 'The same fold, split by observing season. A real orbit shows the same dip every time; '
                       'a fluke lives in one season.',
            'xlabel': 'Hours from mid-' + label, 'ylabel': f'Change ({unit})', 'zero': True, 'series': fac})
    return charts


def sky_chart(stars, title, caption, points=None, radius=60, source=None):
    return {'id': 'sky', 'type': 'sky', 'title': title, 'caption': caption, 'radius': radius,
            'pixel_arcsec': 21, 'stars': stars, 'points': points or [], 'source': source}


def gaia_neighbours(tic, radius=62):
    """Target-centred offsets (arcsec east, north) of Gaia stars from the re-test table."""
    d = pd.read_csv(os.path.join(RETEST, 'gaia_neighbours.csv'))
    d = d[d.tic == tic].sort_values('sep')
    tg = d.iloc[0]
    out = []
    for _, s in d.iterrows():
        dx = (s.ra - tg.ra) * math.cos(math.radians(tg.dec)) * 3600
        dy = (s.dec - tg.dec) * 3600
        if math.hypot(dx, dy) > radius:
            continue
        out.append({'dx': round(dx, 2), 'dy': round(dy, 2), 'g': round(float(s.phot_g_mean_mag), 2),
                    'role': 'target' if s.sep < 0.5 else 'neighbour'})
    return out


def oc_chart(tic, P_note):
    """Eclipse-timing (observed minus calculated) chart from the re-test tables."""
    ser = []
    for kind, name in (('pri', 'Primary eclipses'), ('sec', 'Secondary eclipses')):
        p = os.path.join(RETEST, f'eclipse_times_TIC{tic}_{kind}.csv')
        if not os.path.exists(p):
            continue
        d = pd.read_csv(p)
        d = d[d.good.astype(str) == 'True']
        yr = 2014.9966 + d['T'].values / 365.25   # BTJD 0 = JD 2457000.0 = 2014-12-08
        ser.append(series(name, yr, d['oc_min'].values, d['eT_min'].values, nx=4, ny=2))
    return {'id': 'timing', 'type': 'xy', 'title': 'Eclipses arriving early and late',
            'caption': 'Each point is one eclipse: how many minutes early (below zero) or late (above) it arrived, '
                       'compared with a perfectly regular clock. ' + P_note,
            'xlabel': 'Year', 'ylabel': 'Minutes late', 'zero': True, 'xfmt': 'year', 'series': ser}


def linear_ephem(tic):
    d = pd.read_csv(os.path.join(RETEST, f'eclipse_times_TIC{tic}_pri.csv'))
    d = d[d.good.astype(str) == 'True']
    P, t0 = np.polyfit(d['k'].values, d['T'].values, 1)
    return float(P), float(t0)


# ---------- per-case recipes ----------
def case_38699429():
    P, t0, dur = 11.718161, 1329.5278, 1.43      # cases/TTC-0007/paper/data/tfit.json
    t, f, s, secs = load_spoc(38699429)
    m = np.abs(phase(t, P, t0) * P * 24) < dur
    fl = detrend(t, f, m, 0.5)
    seasons = [('2018-19', 1300, 1700), ('2020-21', 2030, 2400), ('2023', 2950, 3250)]
    ch = fold_charts(t, fl, P, t0, dur, 'transit', seasons=seasons, zoom_half_h=5, binmin=10)
    g = pd.read_csv(os.path.join(ROOT, 'cases/TTC-0007/falsify/data/gaia_field.csv'))
    tg = g.iloc[0]
    stars = []
    for _, q in g.iterrows():
        dx = (q.ra - tg.ra) * math.cos(math.radians(tg.dec)) * 3600
        dy = (q.dec - tg.dec) * 3600
        if math.hypot(dx, dy) <= 62:
            stars.append({'dx': round(dx, 2), 'dy': round(dy, 2), 'g': round(float(q.phot_g_mean_mag), 2),
                          'role': 'target' if q['sep'] < 3 else 'neighbour'})
    ch.append(sky_chart(stars, 'The neighbourhood, to scale',
                        'Every star Gaia lists within 60 arcseconds, on the grid of TESS pixels (21 arcseconds each). '
                        'Bigger dots are brighter. The pixel test fits each of these as the possible source of the dip; '
                        'the dip sits on the target.', source={'dx': 0, 'dy': 0, 'label': 'dip measured here'}))
    return ch, f'TESS-SPOC full-frame light curves, sectors {secs[0]}-{secs[-1]} ({len(secs)} sectors), PDCSAP flux'


def case_278139343():
    P, t0, dur = 6.20161044619168, 1325.5195920103613, 1.9   # data/fit_278139343.json
    t, f, s, secs = load_spoc(278139343)
    m = np.abs(phase(t, P, t0) * P * 24) < dur
    fl = detrend(t, f, m, 0.5)
    ch = fold_charts(t, fl, P, t0, dur, 'dip', pct=False, zoom_half_h=6, binmin=20, nbin_full=120)
    h = pd.read_csv(os.path.join(ROOT, 'cases/TTC-0016/data/hostfit.csv'))
    tg = h[h.gaia_id == 5208248046606743168].iloc[0]
    stars = []
    for _, q in h.iterrows():
        dx = (q.ra - tg.ra) * math.cos(math.radians(tg.dec)) * 3600
        dy = (q.dec - tg.dec) * 3600
        role = 'target' if q.gaia_id == tg.gaia_id else ('culprit' if q.dchi2_vs_best == 0 else 'neighbour')
        stars.append({'dx': round(dx, 2), 'dy': round(dy, 2), 'g': round(float(q.g), 2), 'role': role})
    dc = json.load(open(os.path.join(ROOT, 'cases/TTC-0016/data/diffcen.json')))
    pts = [{'dx': round(d['dE'], 1), 'dy': round(d['dN'], 1), 'label': f"sector {d['sector']}"}
           for d in dc if isinstance(d, dict) and d.get('err', 99) < 12]
    ch.append(sky_chart(stars, 'Where the dip really comes from',
                        'Small crosses: where the missing light sits in each well-measured TESS sector. They cluster '
                        'to the south-west of the target, toward a star 160 times fainter and 23 arcseconds away.',
                        points=pts))
    return ch, f'TESS-SPOC full-frame light curves, {len(secs)} sectors, PDCSAP flux'


def case_193980106():
    t0, dur = 3575.8466, 8.8          # cases/TTC-0012/data/fit.json
    t, f, s, secs = load_spoc(193980106)
    m = np.abs(t - t0) < 0.75 * dur / 24 * 1.5
    fl = detrend(t, f, m, 2.0)
    dy = (fl - 1) * 100
    w = np.abs(t - t0) < 6
    x, y, e = binned(t[w] - t0, dy[w], np.arange(-6, 6.001, 1 / 24))
    w2 = np.abs(t - t0) < 1.0
    x2, y2, e2 = binned((t[w2] - t0) * 24, dy[w2], np.arange(-24, 24.001, 0.5))
    ch = [
        {'id': 'event', 'type': 'xy', 'title': 'The one dip',
         'caption': 'Half-hour averages around the event of 22 September 2024 (TESS sector 83). '
                    'The star dims by 0.68% for about 8.8 hours and recovers.',
         'xlabel': 'Hours from mid-event', 'ylabel': 'Change in brightness (%)', 'zero': True,
         'series': [series('TESS-SPOC', x2, y2, e2)]},
        {'id': 'context', 'type': 'xy', 'title': 'Twelve days around it',
         'caption': 'Hourly averages for six days either side. Nothing else of that depth happens in the sector; '
                    'gaps are where TESS was sending data home or the points were flagged.',
         'xlabel': 'Days from mid-event', 'ylabel': 'Change in brightness (%)', 'zero': True,
         'series': [series('TESS-SPOC', x, y, e)]},
    ]
    return ch, f'TESS-SPOC full-frame light curve, sector 83 of {len(secs)} observed sectors, PDCSAP flux'


def eb_case(tic, P, t0, dur_h, sec_phase, title_note):
    t, f, s, secs = load_csv_phot(os.path.join(EBS, f'tesscut_photometry_TIC{tic}.csv'))
    ph = phase(t, P, t0)
    psec = ((ph - sec_phase + 0.5) % 1.0) - 0.5
    m = (np.abs(ph) * P * 24 < dur_h) | (np.abs(psec) * P * 24 < dur_h)
    fl = detrend(t, f, m, max(1.0, 4 * dur_h / 24))
    ch = fold_charts(t, fl, P, t0, dur_h, 'eclipse', sec_phase=sec_phase, zoom_half_h=1.6 * dur_h,
                     binmin=10, nbin_full=250)
    try:
        st = gaia_neighbours(tic)
        ch.append(sky_chart(st, 'The neighbourhood, to scale',
                            'Gaia stars within 60 arcseconds on the grid of TESS pixels. ' + title_note,
                            source={'dx': 0, 'dy': 0, 'label': 'light is lost here'}))
    except Exception as ex:      # unmeasured, not a pass: just no map
        print('  no sky map for', tic, ex)
    return ch, f'our own photometry from TESS image cut-outs, sectors {", ".join(str(int(x)) for x in secs)}'


def case_53820968():
    return eb_case(53820968, 4.992027, 2202.2618, 4.0, 0.5,
                   'The difference images put the lost light 0.8 arcseconds from the target.')


def case_64143368():
    return eb_case(64143368, 6.620050, 2203.9768, 5.0, 0.525,
                   'The eclipses were first noticed in the light of the brighter neighbour 22 arcseconds away.')


def triple(tic, dur_h, note, radius=62):
    P, t0 = linear_ephem(tic)
    ch = [oc_chart(tic, note)]
    t, f, s, secs = load_spoc(tic)
    ph = phase(t, P, t0)
    m = (np.abs(ph) * P * 24 < dur_h) | (np.abs(np.abs(ph) - 0.5) * P * 24 < dur_h)
    fl = detrend(t, f, m, max(1.0, 4 * dur_h / 24))
    ch += fold_charts(t, fl, P, t0, dur_h, 'eclipse', zoom=True, odd_even=False, full=False,
                      zoom_half_h=1.5 * dur_h, binmin=10)
    ch[-1]['title'] = 'The eclipsing pair itself'
    ch[-1]['caption'] = (f'The main eclipse from all {len(secs)} TESS sectors, folded on the average {P:.4f}-day period. '
                         'Because the eclipses drift in time, the stack is slightly smeared; that smearing is the signal.')
    try:
        ch.append(sky_chart(gaia_neighbours(tic), 'The neighbourhood, to scale',
                            'Gaia stars within 60 arcseconds on the grid of TESS pixels. The pixel test places the '
                            'eclipses on the target.', source={'dx': 0, 'dy': 0, 'label': 'eclipses measured here'}))
    except Exception as ex:
        print('  no sky map for', tic, ex)
    return ch, f'TESS-SPOC full-frame light curves, {len(secs)} sectors; eclipse times from the 26 Nov 2026 re-test'


def case_300560295():
    """Timing and depth of both eclipses from the three-star orbit model (cases/TTC-0006/orbit-model)."""
    D = os.path.join(case_ids.case_dir(300560295, ROOT), 'orbit-model', 'data')
    P0, T0, SEC = 10.294157548508283, 1603.5695134619502, 0.8105   # mean period, epoch, phase of the shallow eclipse
    yr = lambda t: 2014.9966 + np.asarray(t, float) / 365.25
    pri = pd.read_csv(os.path.join(D, 'primary_eclipse_times.csv'))
    sec = pd.read_csv(os.path.join(D, 'secondary_eclipse_times.csv'))
    ocp = (pri.t_btjd - (T0 + pri.k * P0)) * 1440
    ocs = (sec.t_btjd - (T0 + (sec.k + SEC) * P0)) * 1440
    ocs = ocs - np.median(ocs)
    timing = {'id': 'timing', 'type': 'xy', 'title': 'Eclipses arriving early and late',
              'caption': 'Each point is one eclipse: how many minutes early (below zero) or late (above) it arrived, '
                         'compared with a perfectly regular 10.294-day clock. The two kinds of eclipse drift '
                         'differently, which is the mark of a third star\'s gravity.',
              'xlabel': 'Year', 'ylabel': 'Minutes late', 'zero': True, 'xfmt': 'year', 'facets': True,
              'series': [series('Deep eclipse', yr(pri.t_btjd), ocp.values, pri.err_d.values * 1440, nx=4, ny=2),
                         series('Shallow eclipse', yr(sec.t_btjd), ocs.values, sec.err_d.values * 1440, nx=4, ny=2)]}
    depth = {'id': 'depth', 'type': 'xy', 'title': 'Both eclipses are getting deeper',
             'caption': 'Depth of each eclipse as a share of the total light. The pair\'s orbit is slowly turning '
                        'towards us under the bright star\'s pull.',
             'xlabel': 'Year', 'ylabel': 'Depth (% of total light)', 'xfmt': 'year', 'facets': True,
             'series': [series('Deep eclipse', yr(pri.t_btjd), pri.depth.values * 100, np.zeros(len(pri)), nx=4, ny=3),
                        series('Shallow eclipse', yr(sec.t_btjd), sec.depth.values * 100, np.zeros(len(sec)), nx=4, ny=3)]}
    ch = [timing, depth]
    try:
        ch.append(sky_chart(gaia_neighbours(300560295), 'The neighbourhood, to scale',
                            'Gaia stars within 60 arcseconds on the grid of TESS pixels. The pixel test places the '
                            'eclipses on the target.', source={'dx': 0, 'dy': 0, 'label': 'eclipses measured here'}))
    except Exception as ex:
        print('  no sky map', ex)
    return ch, 'TESS SPOC 2-minute light curves, 42 sectors; eclipse fits from cases/TTC-0006/orbit-model'


RECIPES = {
    38699429: case_38699429,
    278139343: case_278139343,
    193980106: case_193980106,
    53820968: case_53820968,
    64143368: case_64143368,
    300560295: case_300560295,
    167208380: lambda: triple(167208380, 8, 'The swing here is about two hours, far too big for light-travel time alone.'),
    55369219: lambda: triple(55369219, 5, 'A clean 623-day cycle, with both kinds of eclipse moving together.'),
    167304040: lambda: triple(167304040, 6, 'The two kinds of eclipse also drift apart (a slowly turning oval orbit); '
                                           'the shared curve underneath is the lead.'),
}


def main():
    want = [int(a) for a in sys.argv[1:]] or list(RECIPES)
    for tic in want:
        print('TIC', tic)
        charts, src = RECIPES[tic]()
        out = {'tic': tic, 'generated_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
               'made_by': 'site/tools/make_charts.py', 'data_source': src, 'charts': charts}
        p = os.path.join(case_ids.case_dir(tic, ROOT), 'charts.json')
        with open(p, 'w') as fh:
            json.dump(out, fh, separators=(',', ':'))
        print('  wrote', p, os.path.getsize(p) // 1024, 'KB', [c['id'] for c in charts])


if __name__ == '__main__':
    main()

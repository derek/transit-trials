#!/usr/bin/env python3
"""Build the data for the "Spot the planet" game (site/content/spot-game.json).

Run by hand; the site build only reads the committed JSON, so it needs no network.

    python3 site/tools/make_spot_game.py

Every round is a real TESS light curve from the public archive, read through the shared cache
(tools/lccache.py) the same way the toolkit reads it (tools/transit/data.py: SPOC full-frame light curves,
PDCSAP flux, QUALITY == 0). Each star is cleaned the same way: divide by a running median with the dips
(at phase 0 and 0.5) bridged, fold on the period, bin. The planted rounds use the scorecard's own way of
planting a fake planet (tools/transit/inject.py transit(): limb-darkened, batman) in a star from the
scorecard's quiet-star list.

The answers come from NASA's TESS Objects of Interest list as published on ExoFOP (TFOPWG disposition,
fetched through lc.toi_table(); its fetched_utc is written into the JSON). Only public stars and public
dispositions are used. Nothing here is from the sealed blind-test key.

All numbers shown in a round (depth, odd and even depths, the dip halfway round, the size the dip implies)
are measured here from the binned data and written into the JSON with the method; the page text fills them
in from that file, so the words cannot drift from the numbers.
"""
import datetime, json, math, os, sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
for p in ('/mnt/project-files/shared-data', os.path.join(ROOT, 'tools')):
    if os.path.isdir(p):
        sys.path.insert(0, p)
        break
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.dirname(__file__))
import lccache as lc  # noqa: E402
from transit import data, inject  # noqa: E402
from make_charts import detrend, binned, phase, r  # noqa: E402

OUT = os.path.join(ROOT, 'site', 'content', 'spot-game.json')
R_EARTH_PER_SUN = 109.1

# The rounds, in play order. `toi` rounds take their period, mid-time and duration from the TOI list;
# `plant` rounds plant a fake planet (rp in Earth sizes) in a quiet star and use what was planted.
ROUNDS = [
    {'key': 'hatp11', 'toi': 1144.01},          # known planet, Neptune-sized
    {'key': 'neb589', 'toi': 589.01},           # dip on a fainter neighbour star
    {'key': 'eb184', 'toi': 184.01},            # two stars, secondary eclipse
    {'key': 'toi270', 'toi': 270.01},           # small planet round a small star
    {'key': 'plant1', 'plant': {'tic': None, 'P': 5.37, 'rp': 2.0, 'b': 0.3, 'seed': 11}},
    {'key': 'eb463', 'toi': 463.01},            # two stars, odd and even dips differ
    {'key': 'sv522', 'toi': 522.01},            # a star that brightens and dims by itself
    {'key': 'pimen', 'toi': 144.01},            # shallow but real
    {'key': 'eb1142', 'toi': 1142.01},          # V-shaped, odd/even
    {'key': 'plant2', 'plant': {'tic': None, 'P': 3.81, 'rp': 1.3, 'b': 0.2, 'seed': 12}},
]


def quiet_stars():
    import csv
    path = os.path.join(ROOT, 'searches', 'TTS-0013', 'data', 'null500.csv')
    return [int(r_['tic']) for r_ in csv.DictReader(open(path))]


def clean(L, P, t0, dur_h):
    g = data.good(L)
    t, f, s = L['t'][g], L['f'][g], L['s'][g]
    ph = phase(t, P, t0)
    half = max(1.0, dur_h / 24 / P)           # fraction of an orbit hidden from the trend, each side
    w = 0.75 * dur_h / 24 / P
    mask = (np.abs(ph) < w) | (np.abs(np.abs(ph) - 0.5) < w)
    win = max(1.0, 3 * dur_h / 24)
    fl = detrend(t, f, mask, win)
    ok = np.isfinite(fl)
    return t[ok], fl[ok], s[ok]


def depth_at(hours, dy, centre_h, dur_h):
    """Mean change in brightness inside the middle half of the dip, against the nearby out-of-dip level, with
    its error. Units of dy."""
    inn = np.abs(hours - centre_h) < 0.25 * dur_h
    out = (np.abs(hours - centre_h) > 0.75 * dur_h) & (np.abs(hours - centre_h) < 2.5 * dur_h)
    if inn.sum() < 5 or out.sum() < 20:
        return None, None
    d = np.mean(dy[out]) - np.mean(dy[inn])
    e = math.sqrt(np.var(dy[inn]) / inn.sum() + np.var(dy[out]) / out.sum())
    return float(d), float(e)


def build_round(spec, tois, quiet, used_quiet):
    out = {'key': spec['key']}
    if 'toi' in spec:
        row = tois[tois['TOI'] == spec['toi']].iloc[0]
        tic = int(row['TIC ID'])
        P, t0, dur_h = float(row['Period (days)']), float(row['Epoch (BJD)']) - 2457000.0, float(row['Duration (hours)'])
        out.update(kind='toi', toi=f'{spec["toi"]:.2f}', tic=tic, disposition=str(row['TFOPWG Disposition']),
                   toi_comment=str(row.get('Comments') or ''),
                   planet_name=(str(row['Planet Name']) if isinstance(row.get('Planet Name'), str) else None))
        L = data.load(tic)
        st = data.star(tic, gaia=False)
    else:
        pl = spec['plant']
        rng = np.random.default_rng(pl['seed'])
        for tic in quiet:
            if tic in used_quiet:
                continue
            try:
                st = data.star(tic, gaia=False)
                if not (0.35 < st['rad'] < 0.75 and st['tmag'] < 11.6):   # the quiet list is red dwarfs
                    continue
                L = data.load(tic)
            except Exception:
                continue
            if len(np.unique(L['s'])) < 2:
                continue
            break
        else:
            raise RuntimeError('no quiet star fits')
        used_quiet.add(tic)
        P = pl['P']
        g = data.good(L)
        t0 = float(L['t'][g][0] + rng.uniform(0, P))
        rp_rs = pl['rp'] / R_EARTH_PER_SUN / st['rad']
        M = st['mass'] if np.isfinite(st['mass']) else 1.0
        a_au = (M * (P / 365.25) ** 2) ** (1 / 3)
        a_rs = a_au * 215.03 / st['rad']
        L = inject.transit(L, P, t0, rp_rs, a_rs, pl['b'])
        dur_h = P * 24 / math.pi * math.asin(math.sqrt((1 + rp_rs) ** 2 - pl['b'] ** 2) / a_rs)
        out.update(kind='planted', tic=int(tic), planted={'P': P, 'rp_re': pl['rp'], 'b': pl['b'], 'rp_rs': round(rp_rs, 5),
                                                         'a_rs': round(a_rs, 2), 'seed': pl['seed']})
    t, fl, s = clean(L, P, t0, dur_h)
    dy = (fl - 1) * 100.0
    ph = phase(t, P, t0)
    hours = ph * P * 24
    halfwin = max(3 * dur_h, 4.0)
    binmin = max(10, round(dur_h * 60 / 8 / 5) * 5)
    edges = np.arange(-halfwin, halfwin + 1e-9, binmin / 60)
    x, y, e = binned(hours, dy, edges)
    n = np.round((t - t0) / P).astype(int)
    e2 = np.arange(-halfwin, halfwin + 1e-9, 2 * binmin / 60)
    xo, yo, eo = binned(hours[n % 2 == 1], dy[n % 2 == 1], e2)
    xe, ye, ee = binned(hours[n % 2 == 0], dy[n % 2 == 0], e2)
    p2 = (ph + 0.25) % 1.0 - 0.25
    xf, yf, ef = binned(p2, dy, np.linspace(-0.25, 0.75, 161))
    d, de = depth_at(hours, dy, 0.0, dur_h)
    do, doe = depth_at(hours[n % 2 == 1], dy[n % 2 == 1], 0.0, dur_h)
    dv, dve = depth_at(hours[n % 2 == 0], dy[n % 2 == 0], 0.0, dur_h)
    h2 = ((ph + 1.0) % 1.0 - 0.5) * P * 24      # hours from the halfway point of the orbit
    ds, dse = depth_at(h2, dy, 0.0, dur_h)
    rad = float(st['rad']) if np.isfinite(st['rad']) else None
    size = (math.sqrt(d / 100) * rad * R_EARTH_PER_SUN) if (rad and d and d > 0) else None
    oe_sig = abs(do - dv) / math.hypot(doe, dve) if None not in (do, dv, doe, dve) else None
    out.update(
        P=round(P, 5), dur_h=round(dur_h, 2), sectors=sorted(int(v) for v in np.unique(s)),
        n_orbits=int(len(np.unique(n))), star_radius_rsun=(round(rad, 2) if rad else None), tmag=round(float(st['tmag']), 2),
        stats={'depth_pct': d, 'depth_err': de, 'odd_pct': do, 'odd_err': doe, 'even_pct': dv, 'even_err': dve,
               'oe_sigma': oe_sig, 'half_pct': ds, 'half_err': dse, 'size_re': size},
        zoom={'x': r(x, 3), 'y': r(y, 5), 'e': r(e, 5), 'bin_min': binmin},
        oddeven={'odd': {'x': r(xo, 3), 'y': r(yo, 5), 'e': r(eo, 5)}, 'even': {'x': r(xe, 3), 'y': r(ye, 5), 'e': r(ee, 5)}},
        orbit={'x': r(xf, 4), 'y': r(yf, 5), 'e': r(ef, 5)})
    return out


def main():
    tois = lc.toi_table()
    fetched = tois.attrs.get('fetched_utc')
    quiet = quiet_stars()
    used = set()
    rounds = []
    for spec in ROUNDS:
        print('round', spec['key'], flush=True)
        rounds.append(build_round(spec, tois, quiet, used))
        st = rounds[-1]['stats']
        print('  ', rounds[-1].get('disposition', 'planted'), {k: (round(v, 4) if isinstance(v, float) else v) for k, v in st.items()}, flush=True)
    doc = {'generated_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
           'made_by': 'site/tools/make_spot_game.py',
           'data_source': 'TESS-SPOC full-frame light curves (PDCSAP flux) from MAST, through the shared cache',
           'answers_source': 'NASA TESS Objects of Interest list on ExoFOP (TFOPWG disposition)',
           'toi_list_fetched_utc': str(fetched),
           'method': 'running-median clean with dips bridged, fold on the period, bin; depth = mean of the middle '
                     'half of the dip against the level 0.75-2.5 dip lengths away; size = sqrt(depth) x star radius',
           'rounds': rounds}
    with open(OUT, 'w') as fh:
        json.dump(doc, fh, separators=(',', ':'))
    print('wrote', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()

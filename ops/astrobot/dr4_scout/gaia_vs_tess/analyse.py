"""Gaia DR4 vs TESS: pool the per-star results of the B28 hunts (TTS-0186 to TTS-0208) into one table.

Reads only files already in the repository: the scout list (../gaia_troi_not_on_nasa_toi_lists.csv) and each search
folder's data/fold.csv, data/sample.csv and data/numbers.json. Writes stars.csv and summary.json next to this file.
One rule for every star, the one used since TTS-0198: a star "dips at Gaia's period" when the box fold at Gaia's period
and duration has signal-to-noise >= 7 and more than twice the upside-down fold at the same period. TTS-0192's two
long-period stars that pass only through one lone dip are set aside (TTS-0192 README). The outcome of each dipping star
is copied from its search README (OUTCOME below), not re-judged here.
Run from the repository root: python3 ops/astrobot/dr4_scout/gaia_vs_tess/analyse.py
"""
import csv, json, math, os, statistics as st
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SEARCHES = ['0186', '0187', '0188', '0191', '0192', '0194', '0196', '0198', '0200', '0201', '0203', '0204', '0205',
            '0207', '0208']
LONE_DIP = {'329602120', '424431647'}          # TTS-0192: one dip only, no period
OUTCOME = {                                   # from each search README
    'on another published list': ['106734003', '63526031', '323979120', '365662265', '452932652', '358463507',
                                  '400123783'],
    'our own case (Goliath)': ['93622019'],
    'signs of two stars': ['110107016', '87433458', '54788537', '131498839', '470889000', '39465912', '263104481',
                           '332154665', '203009377'],
    'giant-sized': ['210523180', '343804430', '41203815', '339045240', '114150604', '388560514', '358681723',
                    '431909928', '125604205', '91033313', '293809890', '152368325', '367168585', '28638278',
                    '332506555', '72182758'],
    'small, passes cheap tests': ['373806689', '120592592', '121931822', '331695337'],
}
MMAG_TO_PPM = 1e6 * (1 - 10 ** (-0.4 * 1e-3))   # 1 mmag ~ 921 ppm
BINS = [(11.0, 12.5), (12.5, 13.0), (13.0, 13.5), (13.5, 14.0), (14.0, 14.9)]


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * max(0, c - h)), round(100 * min(1, c + h))]


def is_clean(r):
    f = lambda k, d: float(r[k]) if r[k] else d
    return (r['gaia_review'] != 'REJECTED' and r['eb'] == 'False' and int(r['num_in_transit']) >= 10
            and f('ruwe', 99) < 1.4 and 0.3 <= f('duration_vs_sun_density_expected', -1) <= 1.3)


def main():
    gaia = {r['gaia_candidate_id']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'gaia_troi_not_on_nasa_toi_lists.csv')))}
    outcome = {t: k for k, v in OUTCOME.items() for t in v}
    stars = {}
    for s in SEARCHES:
        d = os.path.join('searches', f'TTS-{s}', 'data')
        fold = defaultdict(dict)
        for r in csv.DictReader(open(os.path.join(d, 'fold.csv'))):
            inv = r['inverted'] in ('True', 'true', '1')
            snr = float(r['snr']) if r['snr'] not in ('', 'nan') else 0.0
            dep = float(r['depth_ppm']) if r['depth_ppm'] not in ('', 'nan') else None
            fold[r['gaia']][(inv, round(float(r['ratio']), 3))] = (snr, dep, r['tic'], r['source'])
        samp = {r['gaia_candidate_id']: r for r in csv.DictReader(open(os.path.join(d, 'sample.csv')))}
        num = json.load(open(os.path.join(d, 'numbers.json')))
        fake = {}
        for k, x in (((str(x.get('tic')), x) for x in num) if isinstance(num, list) else num.items()):
            if k in samp:
                k = str(samp[k]['tic'])
            if 'fake_found' in x:
                fake[k] = x['fake_found']
            elif 'fake' in x:                    # TTS-0191 layout: fake at 0.67 d, coherent bar SDE 14.86
                fake[k] = any(abs(p - 0.67) / 0.67 < 0.02 and sde > 14.86 for p, sde in x['fake'])
        for gid, f in fold.items():
            r1, i1 = f.get((False, 1.0)), f.get((True, 1.0))
            if r1 is None or gid in stars:
                continue
            g, tic = gaia.get(gid, {}), r1[2]
            snr_inv = i1[0] if i1 else 0.0
            dips = r1[0] >= 7 and r1[0] > 2 * snr_inv and tic not in LONE_DIP
            noise = abs(r1[1]) / r1[0] if r1[1] and r1[0] > 0.05 else None
            gppm = float(g['transit_depth']) * MMAG_TO_PPM
            stars[gid] = dict(gaia=gid, tic=tic, search=f'TTS-{s}', light_curve=r1[3], G=float(g['phot_g_mean_mag']),
                              gaia_period_d=float(g['transit_period']), gaia_depth_ppm=round(gppm),
                              gaia_review=g['gaia_review'] or 'none', clean=is_clean(g),
                              fold_snr_real=round(r1[0], 2), fold_snr_upside_down=round(snr_inv, 2),
                              tess_depth_ppm=round(r1[1]) if r1[1] is not None else None,
                              dips_at_gaia_period=dips, fake_found=fake.get(tic),
                              expected_snr_if_gaia_right=round(gppm / noise, 1) if noise else None,
                              gaia_over_tess_depth=round(gppm / r1[1], 2) if dips and r1[1] else None,
                              outcome=outcome.get(tic, '') if dips else '')
    rows = sorted(stars.values(), key=lambda x: x['G'])
    with open(os.path.join(HERE, 'stars.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    clean = [x for x in rows if x['clean']]
    dip = [x for x in clean if x['dips_at_gaia_period']]
    assert all(x['outcome'] for x in dip), [x['tic'] for x in dip if not x['outcome']]
    nclean_list = sum(is_clean(r) for r in gaia.values())
    summ = dict(
        clean_list=nclean_list, clean_measured=len(clean),
        clean_not_measured=sorted(set(k for k, r in gaia.items() if is_clean(r)) - set(stars)),
        dips=len(dip), dips_ci95=wilson(len(dip), len(clean)),
        outcomes={k: sum(x['outcome'] == k for x in dip) for k in OUTCOME},
        by_brightness=[], by_light_curve={}, by_gaia_depth=[],
        ultra_short=dict(n=sum(x['gaia_period_d'] < 1 for x in clean),
                         dips=sum(x['gaia_period_d'] < 1 and x['dips_at_gaia_period'] for x in clean)),
        quiet_stars_expected_snr={'n': 0, 'at_least_20': 0, 'at_least_10': 0},
        depth_ratio_median=st.median(x['gaia_over_tess_depth'] for x in dip),
        depth_ratio_over_3=[x['tic'] for x in dip if x['gaia_over_tess_depth'] > 3],
        rejected=dict(n=sum(x['gaia_review'] == 'REJECTED' for x in rows),
                      dips=sum(x['gaia_review'] == 'REJECTED' and x['dips_at_gaia_period'] for x in rows)),
    )
    for a, b in BINS:
        x = [s for s in clean if a <= s['G'] < b]; k = sum(s['dips_at_gaia_period'] for s in x)
        f = [s['fake_found'] for s in x if s['fake_found'] is not None]
        summ['by_brightness'].append(dict(G=f'{a}-{b}', n=len(x), dips=k, dips_ci95=wilson(k, len(x)),
                                          fake_found=sum(f), fake_tried=len(f), fake_ci95=wilson(sum(f), len(f)),
                                          gaia_depth_median_ppm=round(st.median(s['gaia_depth_ppm'] for s in x)),
                                          light_curves={q: sum(s['light_curve'] == q for s in x) for q in ('spoc', 'qlp', 'tesscut')}))
    for q in ('spoc', 'qlp', 'tesscut'):
        x = [s for s in clean if s['light_curve'] == q]; f = [s['fake_found'] for s in x if s['fake_found'] is not None]
        summ['by_light_curve'][q] = dict(n=len(x), dips=sum(s['dips_at_gaia_period'] for s in x),
                                         fake_found=sum(f), fake_tried=len(f), fake_ci95=wilson(sum(f), len(f)))
    for a, b in [(0, 9210), (9210, 13815), (13815, 1e9)]:
        x = [s for s in clean if a <= s['gaia_depth_ppm'] < b]; k = sum(s['dips_at_gaia_period'] for s in x)
        summ['by_gaia_depth'].append(dict(ppm=f'{a}-{b}', n=len(x), dips=k, dips_ci95=wilson(k, len(x))))
    q = [s for s in clean if not s['dips_at_gaia_period'] and s['expected_snr_if_gaia_right'] is not None]
    summ['quiet_stars_expected_snr'] = dict(n=len(q), at_least_20=sum(s['expected_snr_if_gaia_right'] >= 20 for s in q),
                                            at_least_10=sum(s['expected_snr_if_gaia_right'] >= 10 for s in q))
    json.dump(summ, open(os.path.join(HERE, 'summary.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == '__main__':
    main()

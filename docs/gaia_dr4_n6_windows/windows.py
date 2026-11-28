"""Which Gaia DR4 snapshots should land inside a dip, and how deep (Gaia focus A2, for pre-registered test N6).

In plain words: Gaia photographed each star about 70 to 150 times between July 2014 and January 2020, on a
schedule that ESA publishes in advance (its scanning law, through the forecasting tool GOST). TESS gives each
dip's schedule from 2018 on. Carrying that schedule back in time, with its error growing every orbit, tells us
which of Gaia's snapshots caught the star mid-dip. On release day test N6 is then a look-up: compare the star's
brightness in those snapshots with all the others.

A snapshot only counts as "in the dip" if it is inside the dip for every schedule the errors allow (3 sigma,
plus the gap between our timing and the catalogue's, plus any eclipse-timing swing). If the allowed range is
wider than the dip itself, the snapshot is "window too wide": unmeasured, never a pass.

Usage: python3 windows.py inputs.yaml ephem.json gost.csv cases_gaia.json out_windows.csv out_summary.csv
"""
import csv, json, math, sys
from datetime import datetime, timezone

import numpy as np
import yaml

DR4_START_UTC = '2014-07-25T10:30:00'   # cosmos.esa.int/web/gaia/dr4, read 2026-11-28
DR4_END_UTC = '2020-01-20T22:00:00'
L_B = 1.550519768e-8                    # IAU 2006 B3: TDB = TCB - L_B (JD_TCB - T0) 86400 s + TDB0
T0_TCB = 2443144.5003725
TDB0_S = -6.55e-5
N_SIGMA = 3.0
THIN_INFLATE = 3.0   # fewer than 4 timing groups and no catalogue timing: error bar untested, so tripled

STATUS_IN = 'in_dip'
STATUS_EDGE = 'unsure'
STATUS_OUT = 'out_of_dip'
STATUS_WIDE = 'window_too_wide'


def tcb_to_tdb(jd_tcb):
    jd_tcb = np.asarray(jd_tcb, float)
    return jd_tcb - L_B * (jd_tcb - T0_TCB) + TDB0_S / 86400.


def trapezoid(dt, depth, t14, f_edge):
    a = np.abs(np.asarray(dt, float))
    half = t14 / 2.
    edge = max(f_edge, 1e-3) * t14
    return np.where(a <= half - edge, depth, np.where(a < half, depth * (half - a) / edge, 0.0))


def classify(dt, half_width, t14):
    """dt: offset of the snapshot from the nominal mid-dip (days); half_width: how far the true mid-dip may be
    from the nominal one (days). Returns one of the four statuses."""
    half = t14 / 2.
    if abs(dt) - half_width >= half:
        return STATUS_OUT
    if half_width >= half:
        return STATUS_WIDE
    if abs(dt) + half_width <= half:
        return STATUS_IN
    return STATUS_EDGE


def predict(eph, t):
    """Nominal mid-dip time nearest t, its epoch and 1-sigma error (days) from T0, P and their covariance."""
    E = np.round((t - eph['T0']) / eph['P'])
    tc = eph['T0'] + E * eph['P']
    var = eph['sig_T0'] ** 2 + (E * eph['sig_P']) ** 2 + 2 * E * eph.get('cov_T0_P', 0.0)
    return E, tc, np.sqrt(np.maximum(var, 0))


def snapshot_noise_ppm(g):
    """Per-snapshot G noise, as in docs/gaia_dr4_expectations/pred.py (A1): flux_error/flux * sqrt(n_obs) / 3
    (about nine CCD looks per snapshot). Real variability of the star inflates it."""
    try:
        return float(g['phot_g_mean_flux_error']) / float(g['phot_g_mean_flux']) * math.sqrt(float(g['phot_g_n_obs'])) / 3 * 1e6
    except Exception:
        return math.nan


def load_gost(path):
    rows = []
    with open(path) as fh:
        rd = csv.reader(fh, skipinitialspace=True)
        hdr = [h.strip() for h in next(rd)]
        for r in rd:
            rows.append(dict(zip(hdr, [x.strip() for x in r])))
    return rows


def depth_model_at(path, iso_utc, which):
    """Carousel: the three-star model's eclipse depth (fraction of total light) at a date (year fraction)."""
    import pandas as pd
    d = pd.read_csv(path)
    dt = datetime.fromisoformat(iso_utc)
    yr = dt.year + (dt.timetuple().tm_yday - 1) / 365.25
    col = 'primary_depth' if which == 'primary' else 'secondary_depth'
    return float(np.interp(yr, d['year'], d[col]))


def main(inp, ephp, gostp, gaiap, outp, sump):
    cfg = yaml.safe_load(open(inp))
    eph_all = json.load(open(ephp))
    gaia = json.load(open(gaiap))
    gost = load_gost(gostp)
    by_target = {}
    for r in gost:
        by_target.setdefault(r['Target'], []).append(r)
    out_rows, sum_rows = [], []
    for c in cfg['cases']:
        case = c['case']
        g = gaia.get(case, {}).get('gaia', {})
        info = gaia.get(case, {})
        snaps = [r for r in by_target.get(case, []) if DR4_START_UTC <= r['ObservationTimeAtGaia[UTC]'][:19] <= DR4_END_UTC]
        noise = snapshot_noise_ppm(g)
        base = dict(case=case, code_name=info.get('code_name'), tic=c['tic'], gaia_dr3_source_id=g.get('source_id'),
                    kind=info.get('kind'), verdict=info.get('verdict'))
        if not c.get('signals'):
            sum_rows.append(dict(base, signal='', n_snapshots_dr4=len(snaps), forecast='not periodic: ' + c.get('not_periodic', '')))
            continue
        for s in c['signals']:
            m = eph_all.get(case, {}).get(s['name'], {})
            alt = s.get('alt')
            if m.get('measured'):
                eph = dict(P=m['P'], T0=m['T0'], sig_P=m['sig_P'], sig_T0=m['sig_T0'], cov_T0_P=m['cov_T0_P'])
                eph_src = 'measured here (ephem.py) from TESS ' + '+'.join(m['sources'])
                shape = m['shape']
            elif alt:
                eph = dict(P=alt['P'], T0=alt['T0'], sig_P=alt['sig_P'], sig_T0=alt['sig_T0'])
                eph_src = alt['source']
                shape = m.get('shape') or dict(depth=s['depth'], t14=s['t14_h'] / 24., f_edge=0.15)
            else:
                sum_rows.append(dict(base, signal=s['name'], n_snapshots_dr4=len(snaps),
                                     forecast='unmeasured: no timing with an error bar (' + m.get('why', 'not measured') + ')'))
                continue
            t14, depth, fe = shape['t14'], shape['depth'], shape['f_edge']
            etv = c.get('etv_allow_min', 0.0) / 1440.
            thin = bool(m.get('measured') and m.get('n_groups', 0) < 4)
            counts = {STATUS_IN: 0, STATUS_EDGE: 0, STATUS_OUT: 0, STATUS_WIDE: 0}
            dep_in = []
            max_half = 0.0
            for r in snaps:
                bjd = float(tcb_to_tdb(float(r['ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]'])))
                t = bjd - 2457000.
                E, tc, sig = predict(eph, t)
                sig_alt, gap = 0.0, 0.0
                if alt and m.get('measured'):
                    Ea, tca, siga = predict(dict(P=alt['P'], T0=alt['T0'], sig_P=alt['sig_P'], sig_T0=alt['sig_T0']), t)
                    sig_alt, gap = float(siga), float(tca - tc)
                    if abs(gap) > eph['P'] / 2:   # a different dip of the other schedule: not comparable
                        gap = math.nan
                sig_use = max(float(sig), sig_alt)
                if thin and not alt:
                    sig_use *= THIN_INFLATE
                gap_use = 0.0 if not np.isfinite(gap) else gap
                half_w = math.hypot(N_SIGMA * sig_use, gap_use) + etv
                max_half = max(max_half, half_w)
                dt = float(t - tc)
                st = classify(dt, half_w, t14)
                counts[st] += 1
                d_here = depth
                if c.get('depth_model'):
                    d_here = depth_model_at(c['depth_model'], r['ObservationTimeAtGaia[UTC]'][:19], s['name'])
                frac_nom = float(trapezoid(dt, 1.0, t14, fe))
                grid = np.linspace(dt - half_w, dt + half_w, 41)
                frac_min = float(trapezoid(grid, 1.0, t14, fe).min())
                if st == STATUS_IN:
                    dep_in.append(d_here * frac_min)
                out_rows.append(dict(base, signal=s['name'],
                                     obs_utc=r['ObservationTimeAtGaia[UTC]'], fov=r['Fov[FovP=preceding/FovF=following]'],
                                     ccd_row=r['CcdRow[1-7]'], bjd_tdb=round(bjd, 6), epoch=int(E),
                                     predicted_mid_bjd_tdb=round(float(tc) + 2457000., 6),
                                     offset_from_mid_h=round(dt * 24, 3), t14_h=round(t14 * 24, 3),
                                     sigma_mid_min=round(sig_use * 1440, 2), method_gap_min=(round(gap * 1440, 2) if np.isfinite(gap) else ''),
                                     etv_allow_min=round(etv * 1440, 1), half_window_min=round(half_w * 1440, 2), status=st,
                                     expected_depth_ppm=round(d_here * frac_nom * 1e6, 1),
                                     expected_depth_min_ppm=round(d_here * frac_min * 1e6, 1),
                                     snapshot_noise_ppm=round(noise, 1)))
            n_in = counts[STATUS_IN]
            n_out = counts[STATUS_OUT]
            if n_in:
                dmean = float(np.mean(dep_in))
                sig_mean = noise * 1e-6 * math.sqrt(1 / n_in + (1 / n_out if n_out else 0))
                snr = dmean / sig_mean if sig_mean > 0 else math.nan
            else:
                dmean, snr = math.nan, math.nan
            if counts[STATUS_WIDE] and not n_in:
                fc = 'unmeasured: the timing window is wider than the dip'
            elif not n_in:
                fc = 'unmeasured: no snapshot is surely inside a dip'
            elif not np.isfinite(snr) or snr < 3:
                fc = 'unmeasured expected: even the full dip would be under 3 sigma'
            elif snr < 9:
                fc = 'can pass (full dip above 3 sigma) but a missing dip could not reach the fail line'
            else:
                fc = 'decisive either way'
            note = ''
            if m.get('measured') and m.get('n_groups', 0) < 4:
                note = (f"only {m['n_groups']} timing groups, so the error bar is not checked against their scatter"
                        + ('; the catalogue timing is used where its error is larger' if alt else f'; error tripled'))
            if info.get('verdict') == 'convicted':
                note = (note + '; ' if note else '') + 'ruled out: the dip was traced to another star, so the target itself is expected not to dim'
            if c.get('etv_allow_min'):
                note = (note + '; ' if note else '') + f"eclipse-timing swing allowed: {c['etv_allow_min']:.1f} min ({c['etv_source']})"
            if c.get('depth_model'):
                note = (note + '; ' if note else '') + f"depths from the three-star model by date ({c['depth_model']})"
            if info.get('kind') in ('eclipsing-binary', 'triple-star'):
                note = (note + '; ' if note else '') + 'eclipse depth is in the TESS band (Gaia G is bluer, so depths differ); snapshot noise is inflated by the eclipses themselves'
            cmp = {}
            if alt and m.get('measured'):
                cmp = dict(alt_P_days=alt['P'], alt_sig_P_days=alt['sig_P'],
                           P_diff_sigma=round((m['P'] - alt['P']) / math.hypot(m['sig_P'], alt['sig_P']), 2))
            sum_rows.append(dict(base, signal=s['name'], timing_source=eph_src, **cmp,
                                 P_days=eph['P'], sig_P_days=eph['sig_P'], T0_btjd=eph['T0'], sig_T0_days=eph['sig_T0'],
                                 alt_timing=(alt['source'] + ' ' + alt.get('id', '') if alt else ''),
                                 t14_h=round(t14 * 24, 3), depth_ppm=round(depth * 1e6, 1),
                                 max_half_window_min=round(max_half * 1440, 1),
                                 n_snapshots_dr4=len(snaps), n_in_dip=n_in, n_unsure=counts[STATUS_EDGE],
                                 n_window_too_wide=counts[STATUS_WIDE], n_out_of_dip=n_out,
                                 mean_depth_in_dip_ppm=(round(dmean * 1e6, 1) if np.isfinite(dmean) else ''),
                                 snapshot_noise_ppm=round(noise, 1),
                                 snr_full_depth=(round(snr, 2) if np.isfinite(snr) else ''), forecast=fc, note=note))
    for path, rows in ((outp, out_rows), (sump, sum_rows)):
        keys = []
        for r in rows:
            keys += [k for k in r if k not in keys]
        with open(path, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader(); w.writerows(rows)
    print(f'{len(out_rows)} snapshot rows, {len(sum_rows)} summary rows')


if __name__ == '__main__':
    main(*sys.argv[1:7])

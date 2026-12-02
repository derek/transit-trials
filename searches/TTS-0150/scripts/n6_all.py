"""Gaia B2: test N6 on every periodic case in table A2 (docs/gaia_dr4_n6_windows/).

N6 (frozen 26 Nov 2026, discovery-vetting-tests/prereg/02_new_tests.yaml): Gaia DR4 snapshots surely inside a
predicted TESS dip, in-dip mean vs out-of-dip mean. fail if the target shows under 1/3 of the TESS depth at more
than 3 sigma (d + 3s < depth/3); pass if it shows at least 2/3 of the depth at more than 3 sigma; otherwise
unmeasured. Same arithmetic as cases/TTC-0007/gaia_dr4/scripts/n6.py (Ember, Goliath, Carousel runs of 2 Dec),
with one change written down before any result was read: the out-of-dip baseline uses only looks that are
out_of_dip for EVERY signal of the case (for eclipsing pairs the other eclipse is kept out of the baseline).
The older per-signal baseline is reported too (n6_per_signal_baseline), so both can be compared.

Usage: python3 n6_all.py WINDOWS_CSV DR4_IDS_CSV DL_DIR OUT_JSON
"""
import json, sys
import numpy as np, pandas as pd

wpath, idpath, dl, outp = sys.argv[1:5]
W = pd.read_csv(wpath, dtype={'gaia_dr3_source_id': str})
IDS = pd.read_csv(idpath, dtype=str).set_index('number')
TCB_TDB_S = 18.6          # same offset as the windows (docs/gaia_dr4_n6_windows/README.md step 1)
MATCH_S = 60              # a predicted look counts as present if a DR4 snapshot is within 60 s


def verdict(d, s, depth):
    if not np.isfinite(d) or not np.isfinite(s) or s <= 0 or not np.isfinite(depth) or depth <= 0:
        return 'unmeasured'
    if d >= 2 / 3 * depth and d / s > 3:
        return 'pass'
    if d + 3 * s < depth / 3:
        return 'fail'
    return 'unmeasured'


out = {}
for case, Wc in W.groupby('case', sort=True):
    sid = IDS.loc[case, 'dr4_source_id']
    rec = dict(case=case, code_name=Wc.code_name.iloc[0], verdict_case=Wc.verdict.iloc[0], kind=Wc.kind.iloc[0],
               dr4_source_id=sid, dr4_match=IDS.loc[case, 'dr4_match'], signals={})
    try:
        E = pd.read_csv(f'{dl}/epoch_photometry_{sid}.csv')
    except FileNotFoundError:
        rec['N6'] = 'unmeasured (DR4 epoch photometry not retrieved)'
        out[case] = rec
        continue
    rec['dr4_rows'] = int(len(E))
    E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)].copy()
    rec['dr4_g_points'] = int(len(E))
    E['bjd_tdb'] = E.g_obs_time + 2455197.5 - TCB_TDB_S / 86400
    t = E.bjd_tdb.values
    # match every predicted look (all signals) to the nearest DR4 snapshot
    rows = []
    for _, w in Wc.iterrows():
        dt = np.abs(t - w.bjd_tdb) * 86400
        j = int(np.argmin(dt)) if len(dt) else -1
        rows.append(dict(signal=w.signal, obs_utc=w.obs_utc, bjd=w.bjd_tdb, status=w.status,
                         off_h=w.offset_from_mid_h, exp_ppm=w.expected_depth_ppm,
                         dt_s=float(dt[j]) if j >= 0 else np.inf,
                         f=float(E.g_flux.values[j]) if j >= 0 else np.nan,
                         e=float(E.g_flux_error.values[j]) if j >= 0 else np.nan))
    M = pd.DataFrame(rows)
    M = M[M.dt_s < MATCH_S]
    # a look is clean baseline only if out_of_dip for every signal of the case
    look_status = M.groupby('obs_utc').status.apply(lambda s: 'clean' if (s == 'out_of_dip').all() else 'not')
    clean = M[M.obs_utc.isin(look_status[look_status == 'clean'].index)].drop_duplicates('obs_utc')
    rec['looks_predicted'] = int(Wc.obs_utc.nunique())
    rec['looks_in_dr4'] = int(M.obs_utc.nunique())
    rec['baseline_n'] = int(len(clean))
    if len(clean) >= 5:
        med = float(np.median(clean.f))
        sc = float(1.4826 * np.median(np.abs(clean.f - med)) / med)
        rec['baseline_scatter_frac'] = sc
        rec['baseline_median_err_frac'] = float(np.median(clean.e / clean.f))
    else:
        med, sc = np.nan, np.nan
    for sig, Ms in M.groupby('signal'):
        Wd = Wc[Wc.signal == sig]
        ind = Ms[Ms.status == 'in_dip']; uns = Ms[Ms.status == 'unsure']
        depth = float(Wd[Wd.status == 'in_dip'].expected_depth_ppm.mean()) / 1e6 if (Wd.status == 'in_dip').any() else np.nan
        r = dict(predicted_looks=int(len(Wd)), matched=int(len(Ms)), in_dip_predicted=int((Wd.status == 'in_dip').sum()),
                 in_dip_in_dr4=int(len(ind)), unsure_in_dr4=int(len(uns)), tess_depth_expected=depth)
        if len(ind) and np.isfinite(med):
            x = ind.f.values / med; d = float(1 - x.mean()); s = float(np.sqrt(sc ** 2 / len(ind) + sc ** 2 / len(clean)))
            r.update(in_depths=[round(1 - v, 5) for v in x], in_utc=list(ind.obs_utc), in_offset_h=list(ind.off_h),
                     depth_meas=d, depth_err=s, snr=d / s if s > 0 else np.nan,
                     frac_of_tess=d / depth if np.isfinite(depth) and depth > 0 else np.nan)
            r['N6'] = verdict(d, s, depth)
            if r['N6'] == 'unmeasured':
                r['why'] = ('dip too shallow for Gaia snapshots: neither 2/3 of the depth at >3 sigma nor under 1/3 '
                            'at 3 sigma' if np.isfinite(depth) else 'no expected depth')
            # older per-signal baseline (as in the 2 Dec Ember/Goliath script) for comparison
            oot = Ms[Ms.status == 'out_of_dip']
            m2 = float(np.median(oot.f)); s2 = float(1.4826 * np.median(np.abs(oot.f - m2)) / m2)
            d2 = float(1 - (ind.f.values / m2).mean()); e2 = float(np.sqrt(s2 ** 2 / len(ind) + s2 ** 2 / len(oot)))
            r['n6_per_signal_baseline'] = dict(depth_meas=d2, depth_err=e2, N6=verdict(d2, e2, depth))
        elif len(ind):
            r['N6'] = 'unmeasured'; r['why'] = 'too few clean out-of-dip looks for a baseline'
        else:
            r['N6'] = 'unmeasured'
            r['why'] = ('no look surely inside a dip in DR4' if r['in_dip_predicted'] == 0 else
                        f"{r['in_dip_predicted']} in-dip look(s) predicted but missing from DR4")
        if len(uns) and np.isfinite(med):
            r['unsure_depths_info_only'] = [round(1 - v, 5) for v in uns.f.values / med]
        rec['signals'][sig] = r
    out[case] = rec

json.dump(out, open(outp, 'w'), indent=1, default=float)
for c, r in out.items():
    sigs = r.get('signals', {})
    print(c, r['code_name'], r.get('looks_in_dr4'), '/', r.get('looks_predicted'), 'base', r.get('baseline_n'),
          ' | '.join(f"{k}: {v['N6']} {v.get('depth_meas', float('nan'))*100:.3f}%+-{v.get('depth_err', float('nan'))*100:.3f} "
                     f"vs {v['tess_depth_expected']*100:.3f}% n={v['in_dip_in_dr4']}" for k, v in sigs.items()) or r.get('N6'))

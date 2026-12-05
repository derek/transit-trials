"""Gaia B25: test N6 on cases TTC-0026 onward, using the DR4 snapshot times directly (no forecast needed).

Same rules as searches/TTS-0150/scripts/n6_all.py (N6 frozen 26 Nov 2026): a snapshot counts as 'in dip' only if it lies
inside the dip for every schedule the errors allow (3 sigma + the case's eclipse-timing swing, windows.classify);
pass if the in-dip snapshots are at least 2/3 of the expected TESS depth at >3 sigma; fail if under 1/3 at 3 sigma;
else unmeasured. Baseline = snapshots that are out of dip for every signal of the case. Noise = robust scatter of the baseline.
Usage: python3 n6_direct.py EPHEM_JSON INPUTS_YAML EPOCH_DIR OUT_JSON
"""
import json, sys, math
import numpy as np, pandas as pd, yaml
sys.path.insert(0, '/home/user/transit-trials/docs/gaia_dr4_n6_windows')
import windows as W

ephp, inp, ed, outp = sys.argv[1:5]
E_ALL = json.load(open(ephp)); cfg = yaml.safe_load(open(inp))
N_SIG = W.N_SIGMA


def verdict(d, s, depth):
    if not all(np.isfinite([d, s, depth])) or s <= 0 or depth <= 0:
        return 'unmeasured'
    if d >= 2 / 3 * depth and d / s > 3:
        return 'pass'
    if d + 3 * s < depth / 3:
        return 'fail'
    return 'unmeasured'


out = {}
for c in cfg['cases']:
    case = c['case']
    D = pd.read_csv(f'{ed}/ep_{case}.csv.gz')
    D = D[np.isfinite(D.g_flux) & (D.g_flux > 0)].copy()
    D['bjd'] = D.g_obs_time + 2455197.5
    D['btjd'] = W.tcb_to_tdb(D.bjd.values) - 2457000.0
    D['btjd'] = D.btjd.values  # TDB, TESS time scale
    # DR4 span only (all of it is DR4): keep every snapshot
    etv = c.get('etv_allow_min', 0.0) / 1440.
    stat = {}
    for s in c['signals']:
        m = E_ALL[case][s['name']]
        if not m.get('measured'):
            stat[s['name']] = None; continue
        eph = dict(P=m['P'], T0=m['T0'], sig_P=m['sig_P'], sig_T0=m['sig_T0'], cov_T0_P=m['cov_T0_P'])
        sh = m['shape']; t14 = sh['t14']; dep = sh['depth']; fe = sh['f_edge']
        thin = m.get('n_groups', 0) < 4
        rows = []
        for t in D.btjd.values:
            Ep, tc, sg = W.predict(eph, t)
            sg = sg * (W.THIN_INFLATE if thin else 1.0)
            hw = math.hypot(N_SIG * sg, 0.0) + etv
            dt = float(t - tc)
            st = W.classify(dt, hw, t14)
            grid = np.linspace(dt - hw, dt + hw, 41)
            fmin = float(W.trapezoid(grid, 1.0, t14, fe).min())
            rows.append((st, dep * fmin, dep * float(W.trapezoid(dt, 1.0, t14, fe)), hw * 1440))
        stat[s['name']] = pd.DataFrame(rows, columns=['status', 'exp_min', 'exp_nom', 'hw_min'])
    rec = dict(case=case, n_snapshots=int(len(D)), signals={})
    names = [n for n in stat if stat[n] is not None]
    if not names:
        rec['N6'] = 'unmeasured (no schedule measured)'; out[case] = rec; continue
    clean = np.ones(len(D), bool)
    for n in names:
        clean &= (stat[n].status.values == 'out_of_dip')
    f = D.g_flux.values
    rec['baseline_n'] = int(clean.sum())
    if clean.sum() >= 5:
        med = float(np.median(f[clean])); sc = float(1.4826 * np.median(np.abs(f[clean] - med)) / med)
        rec['baseline_scatter_frac'] = sc
    else:
        med = sc = np.nan
    for n in names:
        S = stat[n]; st = S.status.values
        r = dict(n_in_dip=int((st == 'in_dip').sum()), n_unsure=int((st == 'unsure').sum()),
                 n_window_too_wide=int((st == 'window_too_wide').sum()), n_out=int((st == 'out_of_dip').sum()),
                 max_half_window_min=float(S.hw_min.max()), tess_t14_h=float(E_ALL[case][n]['shape']['t14'] * 24))
        ind = st == 'in_dip'
        if ind.any():
            depth = float(S.exp_min[ind].mean()); r['tess_depth_expected'] = depth
            if np.isfinite(med):
                x = f[ind] / med; d = float(1 - x.mean()); s_ = float(np.sqrt(sc ** 2 / ind.sum() + sc ** 2 / clean.sum()))
                r.update(depth_meas=d, depth_err=s_, snr=d / s_ if s_ > 0 else None, frac_of_tess=d / depth,
                         in_depths=[round(1 - v, 4) for v in x], in_utc=list(pd.to_datetime(D.bjd[ind] - 2440587.5, unit='D').dt.strftime('%Y-%m-%dT%H:%M')))
                r['N6'] = verdict(d, s_, depth)
                if r['N6'] == 'unmeasured':
                    r['why'] = 'dip too shallow or too noisy for Gaia snapshots: neither 2/3 of the depth at >3 sigma nor under 1/3 at 3 sigma'
            else:
                r['N6'] = 'unmeasured'; r['why'] = 'too few clean out-of-dip snapshots for a baseline'
        else:
            r['N6'] = 'unmeasured'
            r['why'] = ('timing window as wide as the dip' if r['n_window_too_wide'] else 'no snapshot surely inside a dip')
        rec['signals'][n] = r
    out[case] = rec
json.dump(out, open(outp, 'w'), indent=1, default=float)
for c, r in out.items():
    print(c, r['n_snapshots'], 'base', r.get('baseline_n'), 'sc', round(r.get('baseline_scatter_frac', float('nan')) * 100, 2), '|',
          ' | '.join(f"{k}: {v['N6']} in={v['n_in_dip']} unsure={v['n_unsure']} wide={v['n_window_too_wide']} d={v.get('depth_meas', float('nan')) * 100:.2f}+-{v.get('depth_err', float('nan')) * 100:.2f} exp={v.get('tess_depth_expected', float('nan')) * 100:.2f} hw={v['max_half_window_min']:.0f}" for k, v in r['signals'].items()))

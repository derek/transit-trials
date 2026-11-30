"""Triage + timing for one EB. Writes etv/<tic>.npz and returns a summary dict."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, '/root/work5/scripts'); import etv2 as E
OUT = os.environ.get('ETV_OUT', '/root/work5/etv')
CAT = pd.read_csv('/root/work5/targets.csv').drop_duplicates('TIC').set_index('TIC')

def num(x):
    try: x = float(x); return x if np.isfinite(x) else np.nan
    except Exception: return np.nan

def run(tic, cat=None, flux_sign=1.0, data=None, save=True):
    r = (cat if cat is not None else CAT).loc[tic]
    P = num(r.Per); t0 = num(r.BJD0)
    wp = num(r['Wp-pf']);  wp = wp if np.isfinite(wp) else num(r['Wp-2g'])
    if not np.isfinite(wp): wp = 0.05
    half = float(np.clip(0.5 * wp * P * 1.1, 0.02, 0.12 * P))
    res = {'tic': int(tic), 'P_cat': P, 'half_d': half}
    d = data if data is not None else E.load(tic)
    if d is None: res['status'] = 'unmeasured: no full-frame data'; return res
    t, f, e, s = d[:4]
    if flux_sign < 0: f = 2 - f
    res.update(nsec=int(len(np.unique(s))), span=float(t.max() - t.min()))
    if res['nsec'] < 3 or res['span'] < 300:
        res['status'] = 'skipped: fewer than 3 sectors or under 300 d'; return res
    # refine the primary centre in phase first (catalogue t0 can be off by a few minutes)
    pc = E.period_check(t, f, P, t0, half)
    res.update({'pc_' + k: v for k, v in pc.items() if k != 'P_cat'})
    Pu = P
    if pc['decision'] == 'double': Pu = 2 * P
    elif pc['decision'] == 'halve': Pu = P / 2
    elif pc['decision'] == 'unmeasured': res['status'] = 'unmeasured: period check'; return res
    if Pu < 0.2: res['status'] = 'skipped: period under 0.2 d'; return res
    half = min(half, 0.12 * Pu)
    res['P_used'] = Pu
    sp, sd, ssnr = E.find_secondary(t, f, Pu, t0, half)
    res.update(sec_phase=float(sp), sec_depth=float(sd), sec_snr=float(ssnr))
    store = {}
    for lab, off in (('p', 0.0), ('s', sp if ssnr > 10 else None)):
        if off is None: continue
        tm = E.time_eclipse(t, f, e, s, Pu, t0 + off * Pu, half)
        if tm is None: continue
        out, oc, good, sec = tm['out'], tm['oc'], tm['good'], tm['sec']
        res[lab + '_n'] = int(good.sum()); res[lab + '_P'] = float(tm['eph'][1])
        res[lab + '_mederr_min'] = float(np.median(out[good, 2]) * 1440)
        res[lab + '_depth_cv'] = float(np.std(out[good, 3]) / np.median(out[good, 3]))
        b = E.binned(out[:, 1], oc, out[:, 2], sec, good)
        if len(b) >= 5:
            cm = E.chi_models(b[:, 1], b[:, 2] * 1440, b[:, 3] * 1440)
            res.update({lab + '_' + k: v for k, v in cm.items()})
        store[lab] = np.column_stack([out, oc, good, sec]); store[lab + '_bin'] = b; store[lab + '_tpl'] = tm['tpl']
    # common (third body) and difference (turning orbit) signals from sectors with both
    if 'p_bin' in store and 's_bin' in store:
        bp = pd.DataFrame(store['p_bin'], columns=['sec', 'T', 'oc', 'e', 'n']).set_index('sec')
        bs = pd.DataFrame(store['s_bin'], columns=['sec', 'T', 'oc', 'e', 'n']).set_index('sec')
        j = bp.join(bs, lsuffix='_p', rsuffix='_s', how='inner')
        if len(j) >= 5:
            for nm, y in (('avg', (j.oc_p + j.oc_s) / 2), ('dif', (j.oc_p - j.oc_s) / 2)):
                ee = 0.5 * np.hypot(j.e_p, j.e_s)
                cm = E.chi_models(j.T_p.values, y.values * 1440, ee.values * 1440)
                res.update({nm + '_' + k: v for k, v in cm.items()})
    for lab in ('p', 'avg'):
        if lab + '_chi_lin' in res:
            n = res.get(lab + '_nbin', 5)
            res[lab + '_score'] = res[lab + '_chi_lin'] - res[lab + '_chi_sin']
            res[lab + '_chir_sin'] = res[lab + '_chi_sin'] / max(n - 5, 1)
    res['status'] = 'timed' if store else 'unmeasured: timing failed'
    if save and store:
        os.makedirs(OUT, exist_ok=True); np.savez(f'{OUT}/{tic}.npz', **store)
    return res

if __name__ == '__main__':
    print(json.dumps(run(int(sys.argv[1])), indent=1, default=float))

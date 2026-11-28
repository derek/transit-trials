"""Score the TTV run: calibrate errors and cutoffs from the set-A fakes (noise/starspot baseline),
then judge real planets, held-out pure-noise fakes (set B) and injected-TTV fakes (set C) with the
same frozen cutoffs.

  python3 analyze.py calibrate   -> data/null_calibration.json (cutoffs; copied into calibration/ttv_gates_v1.yaml)
  python3 analyze.py score       -> data/scores_real.csv, scores_heldout.csv, scores_injected.csv, numbers.txt
"""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttvlib as T
import ttvgates as G

D = '/mnt/project-files/discovery-tess-planets/ttv/data/'
RES = os.path.expanduser('~/ttv/results/')


def load():
    out = []
    for f in sorted(glob.glob(RES + '*.json')):
        out.append(json.load(open(f)))
    return out


def fake_rows(r):
    rows = []
    for k in r.get('fakes', []):
        s = k.get('stats') or {}
        rows.append(dict(toi=r['toi'], tic=r['tic'], set=k['set'], phase=k['phase'], fstatus=k['status'],
                         sstatus=s.get('status'), N=s.get('N'), chi2r=s.get('chi2r_lin'), dchi2_sin=s.get('dchi2_sin'),
                         dchi2_quad=s.get('dchi2_quad'), amp=s.get('ttv_amp_min'), quad=s.get('quad_coef_min'),
                         per=s.get('ttv_period_d'), inj_k=k.get('inj_k', 0), inj_amp=k.get('inj_amp_min', 0),
                         inj_per=k.get('inj_per_d', 0), med_err=s.get('med_err_min'), r_oc_depth=s.get('r_oc_depth')))
    return pd.DataFrame(rows)


def good(df):
    return df[(df.sstatus == 'ok') & (df.N >= G.MIN_TRANSITS)]


def beta_of(Afakes, exclude_phase=None):
    a = Afakes if exclude_phase is None else Afakes[Afakes.phase != exclude_phase]
    if len(a) < G.MIN_FAKES:
        return np.nan
    return float(np.sqrt(max(1.0, np.median(a.chi2r))))


def calibrate(rs):
    vals_s, vals_q = [], []
    per_star = {}
    for r in rs:
        if r.get('status') != 'ok':
            continue
        f = good(fake_rows(r))
        A = f[f.set == 'A']
        for _, x in A.iterrows():
            b = beta_of(A, exclude_phase=x.phase)          # leave-one-out: a fake does not calibrate itself
            if np.isfinite(b):
                vals_s.append(x.dchi2_sin / b ** 2); vals_q.append(x.dchi2_quad / b ** 2)
    vals_s, vals_q = np.array(vals_s), np.array(vals_q)
    out = dict(n_null_series=int(len(vals_s)), dchi2_sin_cal_max=float(vals_s.max()), dchi2_quad_cal_max=float(vals_q.max()),
               dchi2_sin_cal_p99=float(np.percentile(vals_s, 99)), dchi2_quad_cal_p99=float(np.percentile(vals_q, 99)),
               dchi2_sin_cal_median=float(np.median(vals_s)))
    json.dump(out, open(D + 'null_calibration.json', 'w'), indent=1)
    np.savetxt(D + 'null_dchi2_sin_cal.txt', np.sort(vals_s), fmt='%.3f')
    print(out)
    return out


def leave_one_sector_out(times, P, span, beta):
    d = pd.DataFrame(times); d = d[d.status == 'ok']
    worst = np.inf
    for s in d.sector.unique():
        k = d[d.sector != s]
        st = T.stats(k.epoch.values, k.tc.values, k.err.values, P, span)
        if st.get('status') != 'ok':
            return np.nan
        worst = min(worst, max(st['dchi2_sin'], st['dchi2_quad']) / beta ** 2)
    return worst


def score_series(stats_d, A, cut):
    """Apply the gates to one series (real or fake) given that star's set-A fakes."""
    beta = beta_of(A)
    amax = float(A.amp.max()) if len(A) >= G.MIN_FAKES else np.nan
    qmax = float(A.quad.abs().max()) if len(A) >= G.MIN_FAKES else np.nan
    s = stats_d
    ok = s.get('status') == 'ok'
    rec = dict(N=s.get('N'), beta=beta,
               dchi2_sin_cal=(s['dchi2_sin'] / beta ** 2) if ok and np.isfinite(beta) else np.nan,
               dchi2_quad_cal=(s['dchi2_quad'] / beta ** 2) if ok and np.isfinite(beta) else np.nan,
               amp_min=s.get('ttv_amp_min'), ttv_per_d=s.get('ttv_period_d'), quad_min=s.get('quad_coef_min'),
               amp_ratio=(s['ttv_amp_min'] / amax) if ok and amax > 0 else np.nan,
               quad_ratio=(abs(s['quad_coef_min']) / qmax) if ok and qmax > 0 else np.nan,
               med_err_min=s.get('med_err_min'), rms_min=s.get('rms_min'), r_oc_depth=s.get('r_oc_depth'))
    g = G.evaluate(rec, cut)
    rec.update(g)
    return rec


def score(rs, cal):
    cut = G.load_cutoffs()
    assert abs(cut['dchi2_sin_cal'] - cal['dchi2_sin_cal_max']) < 1e-3 and abs(cut['dchi2_quad_cal'] - cal['dchi2_quad_cal_max']) < 1e-3, 'frozen cutoff differs from calibration output'
    real, held, inj = [], [], []
    for r in rs:
        base = dict(toi=r['toi'], tic=r['tic'], disp=r.get('disp'))
        if r.get('status') != 'ok':
            real.append(dict(base, outcome='unmeasured', first_fail='T0_data', reason=r.get('reason'))); continue
        f = fake_rows(r); fg = good(f)
        A = fg[fg.set == 'A']
        rec = score_series(r['real'], A, cut)
        # leave-one-sector-out only for real series that pass the main gates (costly)
        if rec['outcome'] == 'pass':
            span = max(r['real']['times']['tc'][i] for i in range(len(r['real']['times']['tc'])) if np.isfinite(r['real']['times']['tc'][i])) - \
                   min(r['real']['times']['tc'][i] for i in range(len(r['real']['times']['tc'])) if np.isfinite(r['real']['times']['tc'][i]))
            rec['loso_min_dchi2_cal'] = leave_one_sector_out(r['real']['times'], r['real']['P'], span, rec['beta'])
            g2 = G.robustness(rec, cut)
            rec.update(g2)
        real.append(dict(base, **rec, n_A=len(A), sources=','.join(r.get('sources', [])), P=r['real'].get('P')))
        for _, x in f[f.set.isin(['B', 'C'])].iterrows():
            if not (x.sstatus == 'ok'):
                (held if x.set == 'B' else inj).append(dict(base, set=x.set, phase=x.phase, inj_k=x.inj_k, inj_amp=x.inj_amp,
                                                           inj_per=x.inj_per, outcome='unmeasured')); continue
            sd = dict(status='ok', N=x.N, dchi2_sin=x.dchi2_sin, dchi2_quad=x.dchi2_quad, ttv_amp_min=x.amp,
                      ttv_period_d=x.per, quad_coef_min=x.quad, med_err_min=x.med_err, r_oc_depth=x.r_oc_depth)
            rr = score_series(sd, A, cut)
            (held if x.set == 'B' else inj).append(dict(base, set=x.set, phase=x.phase, inj_k=x.inj_k, inj_amp=x.inj_amp,
                                                       inj_per=x.inj_per, **rr))
    real, held, inj = pd.DataFrame(real), pd.DataFrame(held), pd.DataFrame(inj)
    real.to_csv(D + 'scores_real.csv', index=False); held.to_csv(D + 'scores_heldout.csv', index=False)
    inj.to_csv(D + 'scores_injected.csv', index=False)
    L = []
    L.append(f"planets: {len(real)}; measured: {(real.outcome != 'unmeasured').sum()}; unmeasured: {(real.outcome == 'unmeasured').sum()}")
    L.append(f"real pass all gates: {(real.outcome == 'pass').sum()}")
    L.append('real first_fail counts: ' + json.dumps(real.first_fail.value_counts(dropna=False).to_dict()))
    hm = held[held.outcome != 'unmeasured']
    L.append(f"held-out noise fakes measured: {len(hm)}; passing all main gates: {(hm.outcome == 'pass').sum()}")
    for k in sorted(inj.inj_k.unique()):
        ik = inj[(inj.inj_k == k) & (inj.outcome != 'unmeasured')]
        rec_ = (ik.outcome == 'pass').mean() if len(ik) else np.nan
        pok = ik[(ik.outcome == 'pass')]
        pm = (np.abs(pok.ttv_per_d / pok.inj_per - 1) < 0.2).mean() if len(pok) else np.nan
        L.append(f"injected {k}x timing error: n={len(ik)} recovered={rec_:.3f} period-within-20%-of-recovered={pm:.3f} "
                 f"median injected amp={ik.inj_amp.median():.2f} min")
    open(D + 'numbers.txt', 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    return real, held, inj


if __name__ == '__main__':
    rs = load()
    if sys.argv[1] == 'calibrate':
        calibrate(rs)
    else:
        score(rs, json.load(open(D + 'null_calibration.json')))

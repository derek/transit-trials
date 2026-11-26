"""Recompute every headline number of this search from the raw outputs. Writes headline.json."""
import json, numpy as np, pandas as pd
H = {}
def jl(fn): return [json.loads(l) for l in open(fn)]
# exocomets
Er = jl('E_real.jsonl'); En = jl('E_null.jsonl')
H['E_targets'] = len(pd.read_csv('targets_E.csv'))
H['E_searched'] = sum(1 for r in Er if not r.get('err')); H['E_no_data'] = sum(1 for r in Er if r.get('err'))
H['E_sectors_searched'] = sum(len(r['secs']) for r in Er if not r.get('err'))
H['E_median_sector_noise_ppm'] = float(np.median([s['sig'] for r in Er if not r.get('err') for s in r['secs']]) * 1e6)
EV = pd.read_csv('E_events.csv')
for k in ('real', 'inverted'):
    x = EV[EV.kind == k]; ok = x[x.first_fail.isna()]
    H[f'E_{k}_events_measured'] = len(x); H[f'E_{k}_pass_gates'] = len(ok)
    H[f'E_{k}_max_ses_passing'] = float(ok.ses.max())
    H[f'E_{k}_first_fail'] = x.first_fail.fillna('PASS').value_counts().to_dict()
okr = EV[(EV.kind == 'real') & EV.first_fail.isna()]
H['E_real_above_cutoff_52.1'] = int((okr.ses > 52.1).sum()); H['E_real_above_28'] = okr[okr.ses > 28][['tic', 'ses']].values.tolist()
okn = EV[(EV.kind == 'inverted') & EV.first_fail.isna()].sort_values('ses', ascending=False)
H['E_null_top2'] = okn[['tic', 's', 'ses']].head(2).values.tolist()
for fn, cut in (('inj_E_result.csv', '52.1'), ('inj_E_result_28.csv', '28')):
    I = pd.read_csv(fn); I['bin'] = pd.cut(I.depth, [1e-4, 3e-4, 1e-3, 3e-3, 1e-2])
    H[f'E_inj_recovered_cut{cut}'] = {str(b): f'{(g.first_fail == "PASS").sum()}/{len(g)}' for b, g in I.groupby('bin', observed=True)}
    H[f'E_inj_outcomes_cut{cut}'] = I.first_fail.value_counts().to_dict()
bp = [json.loads(l) for l in open('bpic_2min.jsonl')][0]
e = max((e for e in bp['ev'] if abs(e['t0'] - 1486.0) < 1), key=lambda e: e['ses'])
H['E_betapic_2min_event'] = {'t0': e['t0'], 'ses': e['ses'], 'amp_ppm': e['amp'] * 1e6, 'dchi2_rev': e['dchi2_rev']}
# crumbling planets
Dr = jl('D_real.jsonl'); Dn = jl('D_null.jsonl')
H['D_targets'] = len(pd.read_csv('targets_D.csv'))
H['D_searched'] = sum(1 for r in Dr if not r.get('err') and r.get('Smax')); H['D_unmeasured'] = H['D_targets'] - H['D_searched']
H['D_sectors_searched'] = sum(r['nsec'] for r in Dr if not r.get('err'))
NR = pd.read_csv('D_null.csv').sort_values('null_ratio', ascending=False)
H['D_null_max_ratio'] = float(NR.null_ratio.iloc[0]); H['D_null_2nd_ratio'] = float(NR.null_ratio.iloc[1]); H['D_null_max_tic'] = int(NR.tic.iloc[0])
P = pd.read_csv('D_peaks.csv'); P = P[P['rank'].notna()]
H['D_peaks'] = len(P); H['D_peaks_above_cutoff'] = int((P.ratio > 4.33).sum()); H['D_stars_above_cutoff'] = int(P[P.ratio > 4.33].tic.nunique())
H['D_first_fail'] = P.first_fail.fillna('PASS').value_counts().to_dict()
H['D_stars_failing_only_single'] = int(P[P.first_fail == 'G1_single'].tic.nunique())
I = pd.read_csv('inj_D_result.csv'); I['bin'] = pd.cut(I.depth_mean, [5e-4, 1e-3, 2e-3, 5e-3, 1e-2])
H['D_inj_recovered'] = {str(b): f'{(g.result == "PASS").sum()}/{len(g)}' for b, g in I.groupby('bin', observed=True)}
H['D_inj_total'] = f'{(I.result == "PASS").sum()}/{len(I)}'; H['D_inj_outcomes'] = I.result.value_counts().to_dict()
K = pd.read_csv('D_known_tois.csv'); H['D_known_tois_in_range'] = len(K); H['D_known_tois_detected'] = int((K.ratio > 4.33).sum())
bd = json.loads(open('bd.jsonl').read()); p = bd['peaks'][0]
H['D_bd05_4868'] = {'P': p['P'], 'depth': p['depth'], 'tr_chi2r': p['tr_chi2r'], 'tail_sigma': p['tail_sigma'], 'sec_sigma': p['sec_sigma'], 'oot_chi2r': p['oot_chi2r']}
json.dump(H, open('headline.json', 'w'), indent=1, default=str); print(json.dumps(H, indent=1, default=str))

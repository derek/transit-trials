"""TTS-0065: summarise s01_plant.py output (Wilson 95% ranges), write numbers.json and the verdict rows.
Run: python3 -I s02_analyse.py   (from searches/TTS-0065)"""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
os.environ.setdefault('TT_MODEL', 'claude-opus-5-5')

def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (round(100 * max(0, c - h), 1), round(100 * min(1, c + h), 1))

d = pd.read_json('data/planted.jsonl.gz', lines=True)
def frac(m, label):
    k, n = int(m.sum()), int(len(m)); lo, hi = wilson(k, n)
    return dict(label=label, k=k, n=n, pct_lo=lo, pct_hi=hi) if k else dict(label=label, k=0, n=n, pct_lo=0.0, pct_hi=hi, note=f'under 3/{n}')
out = dict(source='searches/TTS-0065/data/planted.jsonl.gz', n_orbits=len(d), rows=[])
P = d.gb5 == 'pass'
out['rows'].append(frac(P, 'GB5 pass, all planted orbits'))
for c in ['ok_period', 'ok_fM', 'ok_shuffle', 'ok_jackknife']:
    out['rows'].append(frac(d[c], c + ' (single condition)'))
for lab, m in [('true fM >= 10 Msun', d.fM_true >= 10), ('true fM < 10 Msun', d.fM_true < 10),
               ('G < 15', d.G < 15), ('G >= 15', d.G >= 15),
               ('P < 500 d', d.P < 500), ('P >= 500 d', d.P >= 500),
               ('a0/sigma >= 10', d.a0_over_sig >= 10), ('a0/sigma < 10', d.a0_over_sig < 10)]:
    out['rows'].append(frac(P[m], 'GB5 pass, ' + lab))
out['first_fail_counts'] = {}
for _, r in d.iterrows():
    if r.gb5 == 'pass': continue
    for c in ['ok_period', 'ok_shuffle', 'ok_fM', 'ok_jackknife']:
        if not r[c]:
            out['first_fail_counts'][c] = out['first_fail_counts'].get(c, 0) + 1; break
out['fM_lo_over_true_median'] = float(np.median(d.fit_fM_lo2s / d.fM_true))
out['jk_over_true_median'] = float(np.median(d.fit_jackknife_min_fM_lo2s / d.fM_true))
out['secs_median'] = float(d.secs.median())
json.dump(out, open('numbers.json', 'w'), indent=1)
for r in out['rows']: print(r)
print('first fails', out['first_fail_counts'], 'median fM_lo/true', round(out['fM_lo_over_true_median'], 2),
      'jackknife/true', round(out['jk_over_true_median'], 2))
if '--verdicts' in sys.argv:
    run = vd.Run(sample='gaia-dr4-bh-gb5-planted', threshold_version='prereg_bh_v1', data_kind='injected',
                 code_version='TTS-0065 s01_plant.py on bh_gb5.refit + bh_gates.V1, ' + os.environ['TT_MODEL'])
    for _, r in d.iterrows():
        run.add(f'Gaia DR3 {r.gost_star}', 'bh.GB5', r.gb5, value=float(r.dP_sigma), threshold='all four hold',
                signal_id=f'planted {r.k} P={r.P:.1f}d fM={r.fM_true:.2f}',
                reason=(f'planted BH-like orbit on GOST look times (fake data, not this star); G {r.G:.1f} a0/sig {r.a0_over_sig:.1f}; '
                        f'fM_lo {r.fit_fM_lo2s:.2f} jk {r.fit_jackknife_min_fM_lo2s:.2f} dchi2 {r.fit_dchi2:.0f} vs shuffled max {r.fit_shuffle_max_dchi2:.0f}'))
    run.flush(); print('verdict run', getattr(run, 'run_id', '?'))

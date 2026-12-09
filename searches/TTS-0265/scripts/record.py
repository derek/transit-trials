"""TTS-0265 (Q-0011): summary table, verdict rows, provenance. Measures only."""
import os, sys, glob, json, csv
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
NAMES = {470124714:'Chorus (TTC-0032)',396486931:'BD+81 47',434437489:'V919 Cep',270204401:'HD 210055',312230566:'HD 228426',
         300560295:'Carousel (TTC-0005)',55369219:'Metronome (TTC-0002)',167208380:'Jitter (TTC-0004)',167304040:'Trinity (TTC-0006)'}
# first orbit fits that do not describe the data (residual rms over 5 minutes): second orbit unmeasured
BAD_FIRST = {300560295, 55369219, 167208380}
rows = [json.load(open(f)) for f in sorted(glob.glob('searches/TTS-0265/data/results/*.json'))]
run = vd.Run(sample='Q-0011-eclipse-timing-r3', code_version='diplo 0.17.0 (hunt) / second_orbit.py / claude-sonnet-5-5',
             threshold_version='second_orbit rule in searches/TTS-0265/README.md', source='searches/TTS-0265/README.md')
out = []
for r in rows:
    t = r['tic']; un = t in BAD_FIRST
    r['name'] = NAMES[t]; r['status'] = 'unmeasured' if un else ('second orbit' if r['counts'] else 'no second orbit')
    sens = r['smallest_recovered_amp_by_period']
    if un: run.add(t, 'etv.second_ltte', 'unmeasured', reason='first (third-star) orbit alone does not fit these timings (rms %.0f min), so leftovers are not meaningful' % r['resid_rms_min'])
    else: run.add(t, 'etv.second_ltte', 'fail', value=round(r['best_gain'], 1), threshold=round(r['null95'], 1),
                  reason='best sine-wave gain %.1f against null 95th percentile %.1f; smallest planted wobble recovered %s min by period' % (r['best_gain'], r['null95'], sens))
    out.append({k: (json.dumps(v) if isinstance(v, dict) else v) for k, v in r.items()})
w = csv.DictWriter(open('searches/TTS-0265/data/summary.csv', 'w'), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0265', inputs=['searches/TTS-0265/data/summary.csv'], calibration=[],
                 extra=dict(sample='Q-0011-eclipse-timing-r3', diplo='0.17.0'), model='claude-sonnet-5-5')

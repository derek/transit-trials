"""TTS-0309 (Q-0121): summary table, verdict rows, provenance. Measures only."""
import os, sys, glob, json, csv
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
run = vd.Run(sample='Q-0121-third-star-crossing', code_version='diplo 0.20.0 (hunt, release 4cf2446a) / crossing_ffi.py / claude-sonnet-5-5',
             threshold_version='lead rule in searches/TTS-0309/scripts/crossing_ffi.py', source='searches/TTS-0309/README.md')
rows = []
for f in sorted(glob.glob('searches/TTS-0309/data/res/res_*.json')):
    r = json.load(open(f)); t = r['tic']
    tested = [w for w in r['windows'] if w['status'] in ('flat', 'DIP')]
    sens = {d: v for d, v in r['fakes'].items()}
    ok1 = sens['0.01'][1] > 0 and sens['0.01'][0] / sens['0.01'][1] >= 0.75
    ok3 = sens['0.003'][1] > 0 and sens['0.003'][0] / sens['0.003'][1] >= 0.75
    if not tested:
        st = 'unmeasured'; why = 'none of %d predicted crossing windows has enough TESS coverage' % r['n_windows']
    elif not ok1:
        st = 'unmeasured'; why = 'test too noisy: planted 1%% dips recovered %d/%d' % tuple(sens['0.01'])
    elif any(w['status'] == 'DIP' for w in tested):
        st = 'fail'; why = 'a dip beat the upside-down limit'
    else:
        st = 'pass'; why = '%d window(s) flat; planted 1%% dips back %d/%d, 0.3%% %d/%d' % (len(tested), *sens['0.01'], *sens['0.003'])
    run.add(t, 'etv.third_star_crossing', st, reason=why)
    rows.append(dict(tic=t, name=r.get('name',''), windows=r['n_windows'], measured=len(tested), limit_1e4=round(r['null_up_max']*1e4, 1),
                     fakes_1pct=sens['0.01'], fakes_0p3pct=sens['0.003'], fakes_0p1pct=sens['0.001'], status=st, note=why))
w = csv.DictWriter(open('searches/TTS-0309/data/summary.csv', 'w'), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(run.rows), 'rows ->', run.flush())
for r in rows: print(r)
provenance.write('searches/TTS-0309', inputs=['searches/TTS-0309/data/summary.csv'], calibration=[],
                 extra=dict(sample='Q-0121-third-star-crossing', diplo='0.20.0'), model='claude-sonnet-5-5')

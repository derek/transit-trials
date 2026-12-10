"""TTS-0302 (Q-0118): verdict rows for the top peaks of the fresh search (periodic_gates_v12), old vs new table, provenance."""
import os, sys, csv, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
OLD = {6418456: 0.90181, 159503663: 0.26796, 245763892: 0.53473, 191489289: 0.6240}
G = json.load(open('searches/TTS-0302/data/gates_v12.json'))
run = vd.Run(sample='Q-0118-fresh-search', code_version='diplo 0.19.0 (hunt) / cutoffs periodic_gates_v12 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v12', source='searches/TTS-0302/README.md')
rows = []
for r in G:
    if r.get('invert'): continue
    v = r.get('vet') or r.get('peak') or {}; tic = r['tic']; P = v.get('P')
    bad = [o[0] for o in r.get('outcomes', []) if o[1] != 'pass']
    oot = next((o for o in r.get('outcomes', []) if o[0] == 'G1_oot'), None)
    num = oot[2] if oot and isinstance(oot[2], (int, float)) else None
    run.add(tic, 'vet.oot_chi2', 'fail' if oot and oot[1] == 'fail' else 'unmeasured', value=num, threshold='<3',
            signal_id=f'P={P:.5f}d', reason='fresh search, periodic_gates_v12: fails ' + ', '.join(bad))
    rows.append(dict(tic=tic, old_period=OLD[tic], new_period=round(P, 5), sde=round(v.get('sde', 0), 1), oot_chi2=round(num, 1) if num else '', fails=' '.join(bad)))
w = csv.DictWriter(open('searches/TTS-0302/data/new_peaks.csv', 'w'), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0302', inputs=['searches/TTS-0302/data/search.jsonl', 'searches/TTS-0302/data/gates_v12.json'],
                 calibration=[], extra=dict(sample='Q-0118-fresh-search', diplo='0.19.0', cutoffs='periodic_gates_v12 (shipped with DIPLO 0.19.0)'), model='claude-sonnet-5-5')

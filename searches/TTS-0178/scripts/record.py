"""One verdicts row per case signal for test gaia.dr4_in_transit (N6), from data/n6_results.json and data/not_run.json.
Usage: CODE_VERSION=... python3 record.py data/n6_results.json data/not_run.json"""
import csv, json, os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
ids = {r['number']: r for r in csv.DictReader(open(os.path.join(os.path.dirname(__file__), '..', '..', 'TTS-0148', 'data', 'dr4_ids.csv')))}
res = json.load(open(sys.argv[1])); nr = json.load(open(sys.argv[2]))
run = vd.Run(sample='gaia-dr4-n6-cases-26-41', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='N6 frozen 2026-11-26 (discovery-vetting-tests/prereg/02_new_tests.yaml); info only on cases',
             source='searches/TTS-0178/README.md')
n = 0
for case, r in res.items():
    star, dr3 = ids[case]['id'], ids[case]['dr3_source_id']; nm = ids[case]['code_name']
    if not r.get('signals'):
        run.add(star, 'gaia.dr4_in_transit', 'unmeasured', gaia_dr3=dr3, signal_id=case, reason=f"{nm}: no schedule with an error bar could be measured from TESS (QLP-only star, fewer than 2 season groups)"); n += 1; continue
    for sig, s in r['signals'].items():
        out = s['N6'] if s['N6'] in ('pass', 'fail') else 'unmeasured'
        val = s.get('depth_meas')
        why = f"{nm} {sig}: {s['n_in_dip']} DR4 snapshot(s) surely in a dip ({s['n_unsure']} unsure, {s['n_window_too_wide']} window too wide); "
        if val is not None:
            why += f"in-dip {val*100:.3f}+-{s['depth_err']*100:.3f}% vs TESS-expected {s['tess_depth_expected']*100:.3f}% (baseline {r['baseline_n']} snapshots out of every dip)"
        else:
            why += s.get('why', '')
        thr = f">=2/3 of {s['tess_depth_expected']:.5f} at >3 sigma; fail <1/3" if s.get('tess_depth_expected') else None
        run.add(star, 'gaia.dr4_in_transit', out, value=val, threshold=thr, gaia_dr3=dr3, signal_id=f'{case}.{sig}', reason=why); n += 1
for case, s in nr.items():
    if case in res: continue
    run.add(ids[case]['id'], 'gaia.dr4_in_transit', 'unmeasured', gaia_dr3=ids[case]['dr3_source_id'], signal_id=case,
            reason=f"{ids[case]['code_name']}: N6 not run ({s['source']}; {s['n_snapshots']} DR4 snapshots, one-snapshot scatter {s['scatter_frac']*100:.2f}%)"); n += 1
print(n, 'rows ->', run.flush())

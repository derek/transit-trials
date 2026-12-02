"""Write one verdicts row per case signal for test gaia.dr4_in_transit (N6), from data/n6_results.json.

Ember, Goliath, Carousel (run gaia-dr4-case-checks) and Metronome, Trinity (run gaia-dr4-wave2) already have
N6 rows from 2 Dec 2026; they are re-measured here only as a cross-check and not recorded again.
Usage: CODE_VERSION=... python3 record.py data/n6_results.json
"""
import json, os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd

ALREADY = {'TTC-0002', 'TTC-0005', 'TTC-0006', 'TTC-0007', 'TTC-0023'}
TIC = {}
import csv
for r in csv.DictReader(open(os.path.join(os.path.dirname(__file__), '..', '..', 'TTS-0148', 'data', 'dr4_ids.csv'))):
    TIC[r['number']] = (r['id'], r['dr3_source_id'])

res = json.load(open(sys.argv[1]))
run = vd.Run(sample='gaia-dr4-n6-cases', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='N6 frozen 2026-11-26 (discovery-vetting-tests/prereg/02_new_tests.yaml); info only on cases',
             source='searches/TTS-0150/README.md')
n = 0
for case, r in res.items():
    if case in ALREADY:
        continue
    star, dr3 = TIC[case]
    if not r.get('signals'):
        run.add(star, 'gaia.dr4_in_transit', 'unmeasured', gaia_dr3=dr3, signal_id=case,
                reason=f"{r['code_name']}: {r.get('N6', 'no DR4 epoch photometry')}")
        n += 1
        continue
    for sig, s in r['signals'].items():
        out = s['N6'] if s['N6'] in ('pass', 'fail') else 'unmeasured'
        val = s.get('depth_meas')
        why = (f"{r['code_name']} {sig}: {s['in_dip_in_dr4']} DR4 snapshot(s) surely in a dip "
               f"({s['in_dip_predicted']} predicted); ")
        if val is not None:
            why += (f"in-dip {val*100:.3f}+-{s['depth_err']*100:.3f}% vs TESS-expected {s['tess_depth_expected']*100:.3f}% "
                    f"(baseline {r['baseline_n']} looks out of every dip)")
        else:
            why += s.get('why', '')
        thr = (f">=2/3 of {s['tess_depth_expected']:.5f} at >3 sigma; fail <1/3"
               if s.get('tess_depth_expected') == s.get('tess_depth_expected') else '')
        run.add(star, 'gaia.dr4_in_transit', out, value=val, threshold=thr or None, gaia_dr3=dr3,
                signal_id=f'{case}.{sig}', reason=why)
        n += 1
print(n, 'rows ->', run.flush())

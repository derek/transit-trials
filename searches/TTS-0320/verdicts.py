"""Verdict rows for TTS-0320: one row per star and test (orbit.dip_time, orbit.dip_length). TT_MODEL=<model id> python searches/TTS-0320/verdicts.py"""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = json.load(open(os.path.join(HERE, 'numbers.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=HERE).stdout.strip()
run = vd.Run(sample='gaia-wobble-known-dips-check', code_version=f'TTS-0320 scripts@{sha};diplo=0.11.2 (TTS-0229 s09/s10);model=' + os.environ.get('TT_MODEL', 'claude-sonnet-5-5'),
             threshold_version='labelled check, no cutoff: pass = random-date chance under 5% and crossing length within a factor 1.5', data_kind='real', source='searches/TTS-0320')
for tic in ('13344668', '155947147', '42812945'):
    v = N[tic]; ch = v['chance_random_date_this_close']; lengths = v['predicted_central_t14_h']; seen = v['tess_dip']['t14_h']
    if v['our_fit']['e_hit_bound']:
        run.add(int(tic), 'orbit.dip_time', 'unmeasured', reason='orbit fit hits eccentricity limit 0.98; no conjunction time'); run.add(int(tic), 'orbit.dip_length', 'unmeasured', reason='same fit'); continue
    run.add(int(tic), 'orbit.dip_time', 'pass' if ch < 0.05 else 'fail', value=round(v['nearest_offset_d'], 2), threshold='random-date chance < 0.05', reason=f'chance {ch:.3f}')
    ok = any(seen / 1.5 <= L <= seen * 1.5 for L in lengths.values())
    run.add(int(tic), 'orbit.dip_length', 'pass' if ok else 'fail', value=round(seen, 2), threshold='predicted central length within x1.5', reason=f"predicted A {lengths['A']:.1f} h, B {lengths['B']:.1f} h")
run.flush(); print(run.run_id)

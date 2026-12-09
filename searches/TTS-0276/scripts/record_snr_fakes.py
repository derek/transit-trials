"""Verdict rows (data_kind='injected') for the noise-sized fakes of tools/snr_fakes.py, run on periodic_gates_v11.
  TT_MODEL=<id> python3 record_snr_fakes.py ../data/snr_fakes.jsonl"""
import sys, os, json, subprocess
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
import transit
R = [json.loads(l) for l in open(sys.argv[1])]
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
run = vd.Run(sample='nasa-leftovers-tts0276', code_version=f"transit-trials@{sha} diplo=={transit.__version__} model={os.environ['TT_MODEL']}",
             threshold_version='periodic_gates_v11', data_kind='injected', source='searches/TTS-0276')
for r in R:
    sid = f"snrfake P={r['P']:.4f}d Rp={r['rp_re']:.2f}Re"
    if 'error' in r or 'skipped' in r:
        run.add(r['tic'], 'search.injection_recovery', 'unmeasured', reason=str(r.get('error') or r.get('skipped'))[:200], signal_id=sid); continue
    ok = r.get('passed')
    run.add(r['tic'], 'search.injection_recovery', 'pass' if ok else 'fail', value=float(r.get('sde') or 0.0),
            threshold='SDE>cutoff and all cheap v11 gates',
            reason=('found; passed gates' if ok else ('found; failed ' + ','.join(r.get('fails', []))) if r.get('found') else 'not found above cutoff'), signal_id=sid)
print(run.flush())

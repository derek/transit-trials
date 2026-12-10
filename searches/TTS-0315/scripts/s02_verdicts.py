"""Verdicts rows for TTS-0315 from data/pix_<tic>.json. TRICERATOPS skipped (RUNBOOK rule 5): unmeasured."""
import json, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
run = vd.Run(sample='q0032-pixel-recheck-2026-12-10', threshold_version='deep_tests_v17',
             code_version='searches/TTS-0315/scripts;diplo=0.20.1;model=claude-sonnet-5-5', source='searches/TTS-0315')
for tic in (331695337, 431909928, 125604205):
    d = json.load(open(f'data/pix_{tic}.json')); h = d['host']; sid = 'P=%.4fd' % d['eph']['P']
    run.add(tic, 'pixel.host', h['outcome'], value=h['value'] if isinstance(h['value'], (int, float)) else None,
            threshold='deep_tests_v17', signal_id=sid, reason=str(h['reason'])[:200])
    run.add(tic, 'fpp.triceratops', 'unmeasured', signal_id=sid, reason='skipped in hourly run (RUNBOOK rule 5); queued in Q-0107')
run.flush()

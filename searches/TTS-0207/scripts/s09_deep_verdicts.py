"""Verdict rows for the expensive tests on TIC 331695337 that finished (first deep_periodic pass, data/deep_331695337.jsonl.first)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows127-142-deep', threshold_version='deep_tests_v9',
             code_version='searches/TTS-0207/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0207')
for line in open('data/deep_331695337.jsonl.first'):
    r = json.loads(line)
    for c in r.get('checks', []):
        if c['outcome'] in ('pass', 'fail', 'unmeasured'):
            v = c.get('value'); v = v if isinstance(v, (int, float)) else None
            run.add(331695337, c['test'], c['outcome'], value=v, threshold=str(c.get('cut', ''))[:200], reason=str(c.get('reason', ''))[:200], signal_id='P=1.7864d')
run.flush(); print('ok')

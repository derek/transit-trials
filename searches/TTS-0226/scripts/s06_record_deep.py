"""Verdicts rows for the deep tests on TIC 390108346 (data/deep_390108346.jsonl; deep_tests_v14 without TRICERATOPS)."""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
R = [json.loads(l) for l in open('data/deep_390108346.jsonl')]; done = R[-1]
run = vd.Run(sample='tts0226-gaia-few-dip-deep-390108346', code_version=os.environ['CODE_VERSION'], threshold_version='deep_tests_v14 (DIPLO 0.11.1)',
             source='searches/TTS-0226/README.md')
sid = f"P={done['P']:.5f}d"; known = set(vd.tests().name)
for st in R[:-1]:
    for c in st['checks']:
        if c['test'] not in known: continue
        v = c['value'] if isinstance(c['value'], (int, float)) else None
        run.add(390108346, c['test'], c['outcome'] if c['outcome'] in ('pass', 'fail', 'unmeasured', 'info') else 'info', value=v, reason=str(c.get('reason', ''))[:400], signal_id=sid)
run.add(390108346, 'fpp.triceratops', 'unmeasured', reason='not run: hourly/thread runs skip TRICERATOPS (runbook rule 5); signal already ruled out by LEO-Vetter', signal_id=sid)
print(len(run.rows), run.flush()); json.dump(run.run_id, open('data/deep_verdict_run.json', 'w'))

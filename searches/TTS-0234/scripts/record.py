"""Verdict row + provenance for TTS-0234 (Q-0022). Measures only; no gate or cutoff changed."""
import os, sys
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
run = vd.Run(sample='Q-0022-TIC178534327', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='periodic_gates_v11 (DIPLO 0.13.0)', source='searches/TTS-0234/README.md')
run.add(178534327, 'vet.oot_chi2', 'fail', signal_id='P5.5849 (TTS-0149)',
        reason='Re-judged on DIPLO 0.13.0 periodic_gates_v11: out-of-transit chi2 6.90 vs limit 3; red-noise version 4.62 vs 3 so the leftover-size rescue does not apply. Old TTS-0149 row (unmeasured, held for re-check) stays as the record')
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0234', inputs=['searches/TTS-0149/data/search.jsonl.gz', 'searches/TTS-0234/data/triage_v11.json'],
                 calibration=['calibration/periodic_gates_v11.yaml'] if os.path.exists('calibration/periodic_gates_v11.yaml') else [],
                 extra=dict(sample='Q-0022-TIC178534327', unmeasured=0, diplo='0.13.0'), model='claude-sonnet-5-5')

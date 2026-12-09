"""TTS-0270 (Q-0016): verdicts row and provenance. Measures only."""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
c = json.load(open('searches/TTS-0270/data/controls_exs.json'))
run = vd.Run(sample='Q-0016-trinity-direct-fit', code_version='diplo 0.17.0 (hunt) / bh_gb5 + TTS-0168 timing orbit / claude-sonnet-5-5',
             threshold_version='no cutoff: measurement run (README of TTS-0270)', source='searches/TTS-0270/README.md')
run.add(167304040, 'gaia.companion', 'info', value=round(c['real_abs_k'], 3), threshold='',
        reason='direct fit of the timing orbit to 68 DR4 passes: |k|=%.3f (bootstrap %.3f-%.3f); sign of k not resolved; %d of %d random-phase decoys fit as well' % (
            c['real_abs_k'], c['boot_abs_k'][0], c['boot_abs_k'][2], c['decoy_ge_real'], c['decoy_n']))
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0270', inputs=['searches/TTS-0270/data/trinity_pass.npz', 'searches/TTS-0270/data/controls_exs.json'], calibration=[],
                 extra=dict(sample='Q-0016-trinity-direct-fit', diplo='0.17.0'), model='claude-sonnet-5-5')

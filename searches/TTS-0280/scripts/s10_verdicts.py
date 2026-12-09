"""Verdict rows for the H-0198 pixel re-run on TIC 210523180 (data/deep_210523180_rerun.json)."""
import sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
run = vd.Run(sample='h0198-tic210523180-pixel-rerun', threshold_version='deep_tests_v9',
             code_version='searches/TTS-0280/scripts/s09_deep.py;diplo=0.17.2 (a58856ff);model=claude-sonnet-5-5', source='searches/TTS-0280')
sid = 'P=4.2739d'
run.add(210523180, 'pixel.host', 'unmeasured', threshold='target best host; control on target',
        reason='target is the best host (others dchi2 93-741 worse) but the planted control was not recovered on target, so unmeasured', signal_id=sid)
run.add(210523180, 'pixel.aperture_growth', 'unmeasured', reason='cannot tell on-target from 1.0 px away (score 0.83 +- 0.24)', signal_id=sid)
run.add(210523180, 'stellar.density_match', 'fail', value=4.2466, threshold='within 3 sigma', reason='same as TTS-0198: fit rho 0.79 vs star rho 2.49', signal_id=sid)
run.add(210523180, 'vet.leo', 'pass', value=21.07, threshold='no FA/FP flag', reason='FA=False FP=False', signal_id=sid)
run.add(210523180, 'fpp.triceratops', 'unmeasured', reason='about 70 min and 14 GB: not run in an hourly run; queued', signal_id=sid)
run.add(210523180, 'verdict', 'fail', signal_id=sid, reason='stays an unconfirmed signal: pixel host unmeasured, depth gap only partly explained by contamination (corrected TESS 66-70% of Gaia)')
run.flush(); print('ok')

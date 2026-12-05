"""Verdict rows for the deep tests on TIC 210523180 (data/deep_210523180.json); TRICERATOPS unmeasured (time box)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
d = json.load(open('data/deep_210523180.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows31-46-deep', threshold_version='deep_tests_v9',
             code_version='searches/TTS-0198/scripts/s09_deep.py;diplo=0.6.0;model=claude-opus-5-5', source='searches/TTS-0198')
sid = 'P=4.2739d'
ROWS = [('stellar.density_match', 'fail', 4.2466, 'best shared density within 3 sigma', 'fit rho 0.79 vs star rho 2.49 (star radius 0.91 from G, dust ignored; Gaia FLAME 1.62)'),
        ('shape.radius_ratio', 'pass', 14.77, 'min dchi2(k>=0.3) > 9', 'large body ruled out'),
        ('pixel.host', 'unmeasured', None, 'target best host', 'Gaia cone failed: ESA 503, Heidelberg 400'),
        ('pixel.centroid', 'unmeasured', None, '', 'Gaia cone failed: ESA 503, Heidelberg 400'),
        ('vet.leo', 'pass', 21.07, 'no FA/FP flag', 'FA=False FP=False')]
for t, o, v, cut, why in ROWS:
    if o in ('pass', 'fail', 'unmeasured'):
        run.add(210523180, t, o, value=v if o != 'unmeasured' else None, threshold=cut, reason=str(why)[:200], signal_id=sid)
run.add(210523180, 'fpp.triceratops', 'unmeasured', reason='about 70 min, did not fit the hourly time box; queued', signal_id=sid)
run.add(210523180, 'verdict', 'fail', signal_id=sid, reason='unconfirmed signal: fails G1_oot, G3_size and stellar.density_match (star radius 0.91 vs Gaia FLAME 1.62 flagged); pixel host and TRICERATOPS unmeasured')
run.flush(); print('ok')

"""Verdicts row for Jitter (TIC 167208380), hunch H-0182 tilt test. Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0219' python3 s05_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
r = json.load(open(D + 'tilt_test.json'))
TIC, DR3 = 167208380, 5283302527088185344
sig = 'TTC-0004 third star, 907-d timing orbit'
run = vd.Run(sample='tts0219-jitter-tilt-hunch-h0182', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: hunch H-0182 HELD UP IF (hunts/hunches/H-0182.md); reading fixed in scripts/s06_tiltdiff.py before the run',
             source='searches/TTS-0219/README.md')
bi, mi, di = r['boot_incl'], r['model_incl'], r['diff_incl']
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value=f"tilt {r['real']['incl']:.2f} deg vs timing model {mi[2]:.2f}: difference {di[2]:.1f} deg (95% {di[0]:.1f} to {di[4]:.1f})",
        gaia_dr3=DR3, signal_id=sig,
        reason=(f"Gaia DR4 epoch positions (69 passes, data of TTS-0183) refit from scratch, 300 fresh pass resamplings: tilt 95% {bi[0]:.2f}-{bi[4]:.2f} deg; "
                f"timing-model posterior (2000 samples) {mi[0]:.2f}-{mi[4]:.2f}; fit minus model {di[2]:.2f} deg, 95% {di[0]:.2f} to {di[4]:.2f}, "
                f"{r['frac_diff_le_0']*100:.1f}% of pairs at or below zero; period and loop ranges overlap. Hunch H-0182 held up; "
                f"the model's own sensitivity fits move its tilt by up to 3 deg (times only: 109.9), so this is not evidence of biased timing tilts. Tier unchanged"))
print(len(run.rows), 'rows ->', run.flush())

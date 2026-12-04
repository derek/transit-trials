"""Verdicts rows for Trinity (TIC 167304040) from ../data/results.json.
Usage: CODE_VERSION='<sha> claude-sonnet-5-5 searches/TTS-0168' python3 s04_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
r = json.load(open(D + 'results.json'))
TIC, DR4 = 167304040, 5280249737354083200
sig = 'TTC-0005 third star, 15.9-yr timing orbit (TTS-0029)'
run = vd.Run(sample='tts0168-trinity-dr4-acceleration', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: one-star consistency check; decoy-orbit control set in this run',
             source='searches/TTS-0168/README.md')
run.add(TIC, 'gaia.dr4_nss', 'info', value='nss_acceleration_astro JerkColour, significance 11.0', gaia_dr3=DR4, signal_id=sig,
        reason='DR4 nss_acceleration_astro JerkColour solution (significance 11.0), acceleration (E, N) = '
               '(-0.0875 +- 0.0084, -0.0280 +- 0.0069) mas/yr^2, its change (-0.084 +- 0.016, +0.002 +- 0.016) mas/yr^3 '
               '(cases/TTC-0005/gaia_dr4/t_nss_acceleration_astro.csv)')
b = r['fine_grid_best']; dc = r['decoys']
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value=round(b['chi2'], 2), threshold='chi2 for 1 degree of freedom; decoys as the control',
        gaia_dr3=DR4, signal_id=sig,
        reason=(f"4 Gaia numbers vs the timing orbit's sky motion (3 free: tilt, node angle, light balance): chi2 {b['chi2']:.1f} "
                f"for 1 dof; biggest pull the change of the acceleration eastward, {r['pulls'][2]:.1f} sigma. Decoy orbits (random "
                f"phase): {dc['n_as_good']}/{dc['n']} fit as well (95% {dc['wilson95'][0]:.2f}-{dc['wilson95'][1]:.2f}). Consistent in size "
                f"and direction, not a strong test; no tier change. Tier stays as is (when in doubt, downgrade)"))
run.add(TIC, 'gaia.dr4_epoch_fit', 'unmeasured', gaia_dr3=DR4, signal_id=sig,
        reason='DR4 individual positions (EPOCH_ASTROMETRY, 86 passes, 10 CCD readings each) downloaded but not fitted: '
               'their data model (CCD-level values) not worked out inside the time box; queued as a follow-up')
print(len(run.rows), 'rows ->', run.flush())

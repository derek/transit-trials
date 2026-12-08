"""Verdicts rows for curiosity C-0011 (TIC 53417999)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
G = json.load(open('data/gaia_orbit_check.json'))
run = vd.Run(sample='curiosity-C-0011', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0245/scripts;diplo=0.13.0;model=claude-sonnet-5-5', source='searches/TTS-0245')
sid = 'P=14.6553d'; tic = 53417999
run.add(tic, 'vet.secondary', 'fail', value=0.461, threshold='no second eclipse', signal_id=sid,
        reason='second eclipse 0.66-0.77% deep at 0.461 of the orbit on 2 TESS-SPOC sectors (6, 33); primary 4.5-5% (TTS-0216 data, re-measured here from the same light curves)')
run.add(tic, 'gaia.companion', 'fail', value=round(G['companion_mass_msun'], 2), threshold='companion below 0.08 Msun (not a star)', signal_id=sid,
        reason=f"Gaia DR4 AstroSpectroSB1 orbit (K1 {G['K1_kms']:.1f} km/s, e {G['e']:.3f}, incl {G['incl_deg']:.0f} deg) gives mass function {G['mass_function_msun']:.3f} Msun: companion about {G['companion_mass_msun']:.2f} Msun for an assumed 1.8 Msun host")
run.add(tic, 'verdict', 'fail', signal_id=sid,
        reason='ruled out as a planet: eclipsing pair with a roughly 0.65 Msun companion, eclipses on a known Gaia DR4 spectroscopic orbit; curiosity C-0011 explained, pulsator identity unmeasured')
run.flush(); print('rows written', run.run_id)

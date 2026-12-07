"""Verdicts rows for TIC 244352837 (curiosity C-0008 follow-up). Measures only; the planet verdict (ruled out in TTS-0196) is unchanged."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
T = json.load(open('data/timing.json')); Q = json.load(open('data/sector81_qlp.json'))
run = vd.Run(sample='curiosity-C-0008', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0221/scripts;diplo=0.11.0;model=claude-opus-5-5', source='searches/TTS-0221')
sid = 'P=4.2053d'
run.add(244352837, 'novelty.known_object', 'fail', value=4.205175, signal_id=sid,
        reason='Gaia DR3 nss_two_body_orbit SB1 (VizieR I/357/tbosb1, Harvard copy): P 4.20518 +- 0.00008 d, K1 57.1 km/s, e 0.035; SIMBAD (Harvard) type SB*. Same period as the eclipses (TESS %.6f, %.1f sigma apart). Eclipses on no list checked (VSX, Gaia DR3 vari/veb, ASAS-SN, ZTF, ATLAS, Prsa via TTS-0196)' % (T['P'], T['gaia_vs_tess_sigma']))
run.add(244352837, 'etv.amplitude_vs_null', 'info', value=round(T['quad_sigma'], 2), threshold='curvature < 3 sigma and sector-shuffle p >= 0.01', signal_id=sid,
        reason='%d SPOC eclipses (S14-55, %.0f d): rms O-C %.2f min, curvature %.1f sigma, sector-shuffle p %.2f (2000 shuffles); QLP S81 eclipses %.2f +- %.2f min off the S14-55 line (%d eclipses)' %
               (T['n_eclipses'], T['baseline_days'], T['rms_oc_min'], T['quad_sigma'], T['sector_shuffle_p'], Q['mean_oc_min'], Q['mean_oc_err_min'], Q['n_eclipses']))
run.add(244352837, 'verdict', 'fail', signal_id=sid,
        reason='curiosity C-0008 already known: the eclipsing pair is the Gaia DR3 spectroscopic binary at the same period; rhythm steady over 5 years. Planet verdict unchanged (ruled out, TTS-0196)')
run.flush(); print('ok', run.run_id)

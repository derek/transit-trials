"""One verdicts row per test for TIC 92025383 (curiosity C-0005 follow-up)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
F = json.load(open('data/fold_by_sector.json'))['49']; X = json.load(open('data/pixels.json'))
run = vd.Run(sample='curiosity-C-0005', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0210/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0210')
sid = f"P={F['P2']:.5f}d"
run.add(92025383, 'vet.secondary', 'fail', value=round(F['diff_sigma'], 1), threshold='odd/even minima differ < 3 sigma', signal_id=sid,
        reason=f"sector 49: minima {F['primary_ppm']:.0f} vs {F['secondary_ppm']:.0f} ppm at phase 0 and 0.5 (5.1 sigma): eclipsing pair at twice the 0.1867 d wave period")
run.add(92025383, 'pixel.host', 'pass', value=round(X['49']['offset_diff_vs_target_px'], 2), threshold='difference-image centroid within 1 px of target', signal_id=sid,
        reason=f"TESScut difference image peaks on the target pixel in S23 ({X['23']['peak_sigma']:.0f} sigma) and S49 ({X['49']['peak_sigma']:.0f} sigma), centroid 0.16 px (3 arcsec) from target; no dimming at the G 9 neighbour 131 arcsec away")
run.add(92025383, 'verdict', 'fail', signal_id=sid,
        reason='curiosity C-0005 explained: eclipsing pair of two similar stars at 0.37346 d (not a pulsator: every peak is a harmonic of 2.678 c/d), within ~3 arcsec of the target; shallow 1% eclipses with flat maxima suggest a fainter pair diluted by the G star. Unlisted in VSX, Gaia DR3 variability/EB, ZTF, ASAS-SN, TESS EB lists (VizieR Harvard); SIMBAD unmeasured (all copies down)')
run.flush(); print('ok')

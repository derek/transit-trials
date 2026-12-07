"""Verdicts rows for TIC 110107016 (curiosity C-0007 follow-up) and the neighbour that makes the wave."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
X = json.load(open('data/pixels.json')); O = json.load(open('data/odd_even.json'))
run = vd.Run(sample='curiosity-C-0007', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0217/scripts;diplo=0.9.0;model=claude-opus-5-5', source='searches/TTS-0217')
sid = 'P=7.0608d'
off = max(X[s]['eclipse']['offset_vs_target_px'] for s in X)
run.add(110107016, 'pixel.host', 'pass', value=round(off, 3), threshold='eclipse-map centroid within 1 px of target', signal_id=sid,
        reason='TESScut S61/S88 per-pixel fit of the eclipse shape peaks on the target pixel (%.0f / %.0f sigma), centroid %.2f / %.2f px from target; a G 16.9 star 4.9" away cannot be separated' %
               (X['61']['eclipse']['peak_sigma'], X['88']['eclipse']['peak_sigma'], X['61']['eclipse']['offset_vs_target_px'], X['88']['eclipse']['offset_vs_target_px']))
nr = O['neighbour_light_removed']; ai = O['as_is']
run.add(110107016, 'vet.odd_even', 'pass', value=round(nr['diff_sigma'], 2), threshold='primary vs secondary depth difference < 3 sigma', signal_id='P=3.5304d',
        reason='after fitting out the neighbour eclipsing pair TIC 110106902 light (1.6946 d): %.0f +- %.0f vs %.0f +- %.0f ppm (%.1f sigma); same window on the curve as it is: %.1f sigma (TTS-0194 found 6.7). The TTS-0194 odd/even failure came from the neighbour.' %
               (nr['primary']['depth_ppm'], nr['primary']['err_ppm'], nr['secondary']['depth_ppm'], nr['secondary']['err_ppm'], nr['diff_sigma'], ai['diff_sigma']))
run.add(110107016, 'gaia.rv_scatter', 'info', value=209.6, signal_id='P=3.5304d',
        reason='Gaia DR3 rv_amplitude_robust 209.6 km/s over 24 transits (rv_chisq_pvalue 0, renormalised gof 29); a planet moves its star by under 1 km/s, but 12 of 24 transits were deblended (crowded field), so recorded as information, not a fail')
wave_off = [X[s]['wave']['nearest_neighbours_to_centroid'][0] for s in X]
run.add(110107016, 'gaia.eb_neighbour', 'fail', value=109.2, signal_id='P=1.6946d',
        reason='the 1.69-d wave in the QLP curve is light from TIC 110106902 (Gaia DR3 5614868921409417984, G 11.64, 109" away): per-pixel wave map peaks there (%.0f / %.0f sigma, centroid %.2f / %.2f px from it); listed as an eclipsing pair at 1.6946 d by ASAS-SN (EA, 0.43 mag), Gaia DR3 eclipsing binaries, VSX and SIMBAD' %
               (X['61']['wave']['peak_sigma'], X['88']['wave']['peak_sigma'], wave_off[0]['dist_px'], wave_off[1]['dist_px']))
run.add(110107016, 'verdict', 'fail', signal_id=sid,
        reason='curiosity C-0007 explained: eclipses (7.0608 d, or 3.5304 d with equal dips) are on the target pixel; the 1.69-d wave is the known eclipsing pair TIC 110106902 109" away. Planet verdict unchanged (not a candidate) but its basis changed: odd/even no longer fails once the neighbour is removed; Gaia RV swing and ~1.9 Jupiter-radius size remain; re-vet queued as hunch H-0217')
run.flush(); print('ok', run.run_id)

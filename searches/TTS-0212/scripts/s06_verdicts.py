"""One verdicts row per test for TIC 194923900 (curiosity C-0006 / hunch H-0193 follow-up)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
H = json.load(open('data/harmonics.json')); X = json.load(open('data/pixels.json'))
run = vd.Run(sample='curiosity-C-0006', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0212/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0212')
sid = 'P=1.0170d'
h3 = [H[s]['h3_amp'] / H[s]['err']['h3_amp'] for s in ('13', '91', '92')]
run.add(194923900, 'vet.secondary', 'fail', value=round(min(h3), 1), threshold='halves of the 1.017 d cycle equal (3rd harmonic < 3 sigma)', signal_id=sid,
        reason='two unequal minima per 1.017 d cycle in sectors 13, 91, 92: 3rd-harmonic amplitude %s ppm (%s sigma); deeper minimum pointed, shallower flat-bottomed' %
               ('/'.join(str(round(H[s]['h3_amp'] * 1e6)) for s in ('13', '91', '92')), '/'.join(f'{v:.1f}' for v in h3)))
run.add(194923900, 'pixel.host', 'pass', value=round(max(X[s]['offset_centroid_vs_target_px'] for s in X), 2), threshold='amplitude-map centroid within 1 px of target', signal_id=sid,
        reason='TESScut S91/S92 per-pixel amplitude map peaks on the target pixel (%.0f / %.0f sigma), centroid 0.09 / 0.12 px from target; nearest G<16 neighbour 0.61 px away' %
               (X['91']['amp_peak_sigma'], X['92']['amp_peak_sigma']))
run.add(194923900, 'verdict', 'fail', signal_id=sid,
        reason='curiosity C-0006 explained: contact-type eclipsing pair, P=1.0170 d (Gaia period), continuous 15-18% light change, two unequal minima; on the target. Unlisted in VSX, Gaia DR3 variability/EB/compact companions, ASAS-SN, ZTF, TESS EB lists (VizieR Harvard); SIMBAD unmeasured (all copies down)')
run.flush(); print('ok')

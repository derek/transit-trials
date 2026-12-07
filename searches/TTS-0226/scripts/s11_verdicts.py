"""Verdicts rows for TIC 372850612 (curiosity C-0009 follow-up). Measures only; no DIPLO gate or cutoff used or changed."""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = 'searches/TTS-0226/data/'
O = json.load(open(D + 'gaia_dr4_orbit.json'))['rows'][0]; S = json.load(open(D + 'shape.json')); C = json.load(open(D + 'phasecurve.json'))
K = json.load(open(D + 'known.json'))
run = vd.Run(sample='curiosity-C-0009', threshold_version='none (curiosity follow-up, measures only)',
             code_version='searches/TTS-0226/scripts;diplo=0.11.1;model=claude-opus-5-5', source='searches/TTS-0226')
sid = 'P=2.6130d'
run.add(372850612, 'novelty.known_object', 'fail', value=round(float(O['period']), 6), signal_id=sid,
        reason='Gaia DR4 nss_two_body_orbit SB2 (Heidelberg TAP): P %.6f +- %.6f d, K1 %.1f, K2 %.1f km/s, e %.3f +- %.3f; TESS dips every %.6f d = half that period (2x = %.6f d). On no variable-star list (VSX, Gaia DR3 vari, ASAS-SN, ZTF, ATLAS, Prsa+2022; VizieR Harvard); NASA TESS-SPOC FFI TCE at %.5f d (MAST)' %
        (float(O['period']), float(O['period_error']), float(O['semi_amplitude_primary']), float(O['semi_amplitude_secondary']), float(O['eccentricity']), float(O['eccentricity_error']), S['P'], 2*S['P'], 1.3064783))
run.add(372850612, 'vet.odd_even', 'info', value=round(S['odd_even']['odd_ppm'] - S['odd_even']['even_ppm'], 0), signal_id=sid,
        reason='at 2x the TESS period the two dips are equal: %.0f vs %.0f ppm (+-%.0f/%.0f): twin eclipses of near-equal stars (Gaia K1/K2 = %.3f)' %
        (S['odd_even']['odd_ppm'], S['odd_even']['even_ppm'], S['odd_even']['odd_err'], S['odd_even']['even_err'], float(O['semi_amplitude_primary'])/float(O['semi_amplitude_secondary'])))
run.add(372850612, 'stellar.ellipsoidal', 'info', value=round(C['real']['cos1']['ppm'], 0), signal_id=sid,
        reason='smooth wave with minima at both eclipses: %.0f +- %.0f ppm (decoy period: %.0f +- %.0f ppm)' %
        (C['real']['cos1']['ppm'], C['real']['cos1']['err_sectors_ppm'], C['decoy']['cos1']['ppm'], C['decoy']['cos1']['err_sectors_ppm']))
if os.path.exists(D + 'pixels.json'):
    import re
    X = json.load(open(D + 'pixels.json'))
    def parse(c):   # pixels.json stores each Check as its text form
        if isinstance(c, dict): return c
        g = lambda k: (re.search(k + r"=('?)([^,']*)\1", c) or [None, None, None])[2]
        return dict(outcome=g('outcome'), value=float(g('value')), cut=g('cut'), reason=g('reason'))
    h = parse(X['host']); X['centroid'] = parse(X['centroid'])
    run.add(372850612, 'pixel.host', str(h.get('outcome', 'unmeasured')).lower(), value=h.get('value'), threshold=h.get('cut'), signal_id=sid,
            reason=('DIPLO 0.11.1 pixels.run, deep_tests_v14: ' + str(h.get('reason', '')))[:500])
    run.add(372850612, 'pixel.centroid', 'info', value=X['centroid'].get('value'), signal_id=sid, reason=str(X['centroid'].get('reason', ''))[:300])
else:
    run.add(372850612, 'pixel.host', 'unmeasured', signal_id=sid, reason='DIPLO pixel test did not finish inside the run time box')
run.add(372850612, 'known.ffi_tce', 'info', value=1.3064783, signal_id=sid,
        reason='TESS-SPOC FFI TCE s0056-s0069: P 1.30648 d, MES 695.9, 115 transits, 28,226 ppm (and a weak MES 8.0, 403 ppm one at 1.30664 d); never a TOI (MAST, fetched 2026-12-07T05:41Z)')
run.add(372850612, 'verdict', 'fail', signal_id=sid,
        reason='curiosity C-0009 already known: a pair of near-twin stars (Gaia DR4 SB2 at 2.61294 d) that eclipse each other twice per orbit, 2.6%% each; not a pulsation or spots. Planet verdict unchanged (no planet signal at Gaia\'s 4.928 d, TTS-0196)')
run.flush(); print('ok', run.run_id)

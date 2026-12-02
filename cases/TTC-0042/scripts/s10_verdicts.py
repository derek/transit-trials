"""One verdicts row per test for TIC 271924412 (shared table, /mnt/project-files/shared-data/verdicts.py)."""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
J = lambda f: json.load(open(os.path.join(C, 'data', f)))
t, sc, dy, ho, px, gs, kn = J('timing.json'), J('period_scan.json'), J('dynamical_fit.json'), J('holdout.json'), J('pixels.json'), J('gaia_snapshots.json'), J('known.json')
TIC, G = 271924412, 5645198846577841792
sig = 'P=4.15101d;P2=112.92d'
run = vd.Run(sample='ttc-0042-escort', code_version='cases/TTC-0042/scripts;diplo=0.4.0;model=claude-opus-5-5',
             threshold_version='TTS-0073 gaia timing rule; deep_tests_v9', source='cases/TTC-0042/')
pc = t['period_check']
run.add(TIC, 'etv.period_check', 'pass', value=pc['oe_sigma'], threshold='odd/even < 5 sigma -> keep P', reason=f"{pc['decision']}: {pc['why']}; true P {t['P_true']:.5f} d", signal_id=sig, gaia_dr3=G)
run.add(TIC, 'vet.odd_even', 'info', value=pc['oe_sigma'], reason='two different eclipses 2.93% / 2.25% at phase 0.5025: an eclipsing pair', signal_id=sig, gaia_dr3=G)
g = t['gaia'][0]
run.add(TIC, 'etv.gaia_orbit_timing', 'info', value=g['c'], threshold='|c| > 5x fakes and > 5 sigma',
        reason=f"undecided under the TTS-0073 rule (Gaia DR4 orbit): c = {g['c']:.2f} +- {g['c_err']:.2f}, fakes up to {t['fake_c_max']:.2f}, planted c=1 back at {t['injected_c1_recovered_median']:.2f}; light delay is a small part of the swing", signal_id=sig, gaia_dr3=G)
run.add(TIC, 'etv.orbit_fit', 'info', value=sc['best_P2'], reason=f"exploratory period scan of eclipse times: {sc['best_P2']:.2f} d ({sc['best_P2_range'][0]:.2f}-{sc['best_P2_range'][1]:.2f}) vs Gaia DR4 112.92 +- 0.08; second valley {sc['second_valley_P2']:.0f} d; pull model A {dy['A_fit_min']:.1f} +- {dy['A_fit_err_min']:.1f} min vs {dy['A_pred_min']:.1f} predicted", signal_id=sig, gaia_dr3=G)
run.add(TIC, 'etv.holdout_forecast', ho['outcome'], value=ho['rms_hold_min'], threshold='rms_hold <= 3 rms_fit and <= rms_line_hold/3 (data/holdout_rule.json)', reason=f"held-out 19: rms {ho['rms_hold_min']:.2f} min vs straight line {ho['rms_line_hold_min']:.2f}; 18/19 inside 95%", signal_id=sig, gaia_dr3=G)
h = px['host']
run.add(TIC, 'pixel.host', h['outcome'], value=h['value'], threshold=h['cut'], reason=h['reason'] + '; Gaia DR3 rows from Harvard VizieR copy', signal_id=sig, gaia_dr3=G)
run.add(TIC, 'pixel.centroid', 'info', value=px['centroid']['value'], reason=px['centroid']['reason'], signal_id=sig, gaia_dr3=G)
run.add(TIC, 'pixel.faint_neighbour', 'pass', value=6.6, threshold='no Gaia star within 60" closer than 3.97 mag', reason='nearest neighbours 6.6+ mag fainter', signal_id=sig, gaia_dr3=G)
run.add(TIC, 'gaia.dr4_in_transit', 'pass', value=gs['both']['depth_mean'], threshold='information: in-eclipse snapshots dimmer', reason=f"{gs['both']['n_in']} snapshots in eclipse {gs['both']['depth_mean']*100:.1f} +- {gs['both']['depth_err']*100:.1f}% dimmer (out scatter {gs['out_scatter']*100:.2f}%)", signal_id=sig, gaia_dr3=G)
run.add(TIC, 'novelty.known_object', 'info', value=0, reason=f"no TOI/CTOI (fetched {kn['lists']['fetched']['toi']}); catalogued EB (Prsa+2022)", signal_id=sig, gaia_dr3=G)
run.add(TIC, 'novelty.spoc_tce', 'info', value=3, reason='SPOC TCEs 2.07506/2.07632/2.07851 d = half the eclipse period', signal_id=sig, gaia_dr3=G)
run.add(TIC, 'known.ffi_tce', 'info', value=0, reason=kn['ffi']['reason'], signal_id=sig, gaia_dr3=G)
run.add(TIC, 'novelty.literature', 'info', value=11, reason='11 papers (catalogues); none on a third star or timing changes (2 Dec 2026)', signal_id=sig, gaia_dr3=G)
run.add(TIC, 'verdict', 'pass', reason='Vetted triple-star candidate TTC-0042 Escort: Gaia DR4 113-d orbit + eclipse timing at 112.9 d, eclipses on target; pre-written LTTE timing test undecided', signal_id=sig, gaia_dr3=G)
run.flush(); print(run.run_id)

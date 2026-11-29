"""Verdict rows for the three case pages made from TTS-0074 (TTC-0032 to TTC-0034), 29 Nov 2026.
Also marks the sweep's 'verdict' and 'etv.ltte_fit' rows for these three stars as superseded:
NLTT 51361's orbit was wrong (230 -> 322 days) and HD 22220 and NLTT 51361 were called new."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
D = __file__.rsplit('/scripts/', 1)[0] + '/data'
F = json.load(open(f'{D}/final_fit.json')); H = json.load(open(f'{D}/holdout.json')); L = json.load(open(f'{D}/light_check.json'))['stars']
R = json.load(open(f'{D}/rv_check.json')); S = json.load(open(f'{D}/period_scan.json'))
SWEEP = '2026-11-29_etv-sweep-2026-11-29_14f830'
run = vd.Run(sample='ttc-0032-0034-cases', code_version='TTS-0074/scripts@2026-11-29 (period_scan, final_fit, holdout, light_check, rv_check);model=claude-opus-5-5',
             threshold_version='holdout rule: orbit rms < 0.5x fixed schedule (set before run)', source='searches/TTS-0074/; cases/TTC-0032..0034')
for t in ('470124714', '418292424', '427240420'):
    f, h, l, s = F[t], H[t], L[t], S[t]
    run.add(int(t), 'etv.ltte_fit', 'info', value=f['chi2r_scaled_from'],
            reason=f"P2 {f['P2']:.1f} d ({f['P2_lo']:.1f}-{f['P2_hi']:.1f}), A {f['A_min']:.2f}+-{f['A_err']:.2f} min, e {f['e']:.3f}+-{f['e_err']:.3f}, m3min {f['m3min']:.2f} for m12 {f['m12']}; 160-period scan next valley {s['second_valley']['P']:.0f} d (chi2r {s['second_valley']['chi2r']:.1f})")
    run.add(int(t), 'etv.holdout_forecast', h['outcome'], value=float(max(abs(x) for x in h['late_group_residuals_orbit'])), threshold='orbit rms < 0.5x fixed-schedule rms on later sector averages (set before run)',
            reason=f"fit before BTJD {h['cut_btjd']:.0f} ({h['n_early']} eclipses): P {h['early_P2']:.0f} d; later {h['n_late']} eclipses: rms {h['rms_orbit_min']:.2f} vs fixed {h['rms_fixed_schedule_min']:.2f} min")
    run.add(int(t), 'star.third_light', 'info', value=l['delta_chi2_two_minus_three'],
            reason=f"chi2 two stars {l['two_stars']['chi2']:.2f}, three stars {l['three_stars']['chi2']:.2f}; third star share of RP light {l['three_star_ranges']['third_share_RP']}; main-sequence table")
run.add(427240420, 'rv.tertiary_orbit', 'pass', value=R['k'], threshold='k > 0 and chi2 acceptable (5 dof)',
        reason=f"Irwin+2018 tertiary speeds vs TESS timing orbit: chi2 {R['chi2']:.2f} (constant {R['chi2_constant_speed']:.1f}), k {R['k']:.2f}+-{R['k_err']:.2f}, m3 {R['m3_from_k']:.2f} Msun")
run.add(470124714, 'novelty.literature', 'pass', reason='No triple or timing study found (scripted look-up + names by hand, 29 Nov 2026).')
run.add(418292424, 'novelty.literature', 'info', reason='Known spectroscopic triple: Oblak+2007 (2007IAUS..240..125O). Missed at first: look-up searched "V* CU Cam" verbatim. Our timing orbit (1348 d) not found published.')
run.add(427240420, 'novelty.literature', 'info', reason='Known triple-lined system: Irwin+2018 (2018AJ....156..140I), third star "distant". Our 322-d timing orbit not found published.')
run.add(470124714, 'verdict', 'pass', reason='Vetted (TTC-0032 Chorus): third star on a 764-d orbit; every test passed incl. hold-out and pixels; pair not weighed.')
run.add(418292424, 'verdict', 'info', reason='Known triple (Oblak+2007); first timing orbit 1348+-4 d, e 0.52 (TTC-0033 Glare, Vetted as a triple). Not a new find.')
run.add(427240420, 'verdict', 'info', reason='Known triple (Irwin+2018); first timing orbit 322+-1 d, e 0.33, matches the tertiary speeds (TTC-0034 Huddle, Vetted as a triple). Not a new find; the sweep row giving 230 d was wrong.')
run.flush(); print(run.run_id)
for t in (418292424, 427240420, 470124714):
    for test in ('verdict', 'etv.ltte_fit'):
        vd.supersede(f'Replaced by run {run.run_id} (case pages TTC-0032..0034): orbit re-fitted after a wider period scan; literature corrected for HD 22220 and NLTT 51361.',
                     run_id=SWEEP, test=test, by='TTS-0074 case follow-up', star=t)
print('superseded')

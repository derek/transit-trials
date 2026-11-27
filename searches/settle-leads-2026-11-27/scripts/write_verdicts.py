"""One verdicts-table row per star and test for the settle-leads run (run once; rows are never edited, only superseded).
Numbers are read from data/ in this folder."""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
C = json.load(open(f'{H}/pixel/cal_summary.json')); S = json.load(open(f'{H}/tic167304040/summary.json'))
L = json.load(open(f'{H}/tic167304040/luminosity_check.json')); E = json.load(open(f'{H}/tic167304040/ebfit_167304040_v2.json'))
CV = 'searches/settle-leads-2026-11-27/scripts;model=claude-fable-5-2 (some turns served by claude-opus-5-5)'
TV = 'case rules (toi-revet PROCESS_NOTES host fit v3) + calibrated two-host pixel comparison (this folder PROCESS_NOTES.md)'
run = vd.Run('settle-leads', code_version=CV, threshold_version=TV, source='transit-trial searches/settle-leads-2026-11-27')
def cal(k): c = C[k]; return f"real {c['real']}; fakes on target {c['target_mean']}+-{c['target_sd']} (n={len(c['fakes_on_target'])}); fakes on neighbour {c['nbr_mean']}+-{c['nbr_sd']} (n={len(c['fakes_on_neighbour'])})"
b = S['best']
rows = [
 (177037840, 'P=11.24323d', 'pixel.host', 'pass', C['7900.01']['real_from_nbr_sd'], 'real dip > 3 sd from fakes on the neighbour and < 3 sd from fakes on the target', 'calibrated two-host test, 33 sectors, G 20.0 star 19": ' + cal('7900.01')),
 (177037840, 'P=11.24323d', 'archival.ground_survey', 'unmeasured', None, None, 'NSC DR2 (DECam): 5 exposures of the 19" neighbour, closest 6.2 h from mid-dip'),
 (177037840, 'P=11.24323d', 'verdict', 'pass', None, None, 'Survives every desk test: the one unexcluded neighbour (G 20.0, 19") is now excluded by the calibrated pixel test; FPP 0.058-0.066, not validated; needs imaging'),
 (237926599, 'P=11.18274d', 'pixel.host', 'unmeasured', C['7879.01']['real_from_nbr_sd'], 'real dip > 3 sd from fakes on the neighbour', 'calibrated two-host test, 24 sectors, G 17.3 star 8.0": ' + cal('7879.01') + '; leans to the target but short of 3 sd'),
 (237926599, 'P=11.18274d', 'archival.ground_survey', 'unmeasured', None, None, 'NSC DR2 (DECam): 27 exposures of the 8" neighbour 2014-2018, closest 2.2 h from mid-dip, none inside'),
 (237926599, 'P=11.18274d', 'verdict', 'info', None, None, 'Not settled: 8" neighbour disfavoured at 2.8 sd, not excluded; FPP 0.54-0.60 is mostly a companion star on the target, which needs spectra or imaging'),
 (238334463, 'P=6.16823d', 'pixel.host', 'pass', 5.4, 'controls pass', 'all 8 usable sectors (no new sectors exist): unchanged'),
 (238334463, 'P=6.16823d', 'novelty.ephem_match', 'unmeasured', None, None, 'ASASSN-V J080212.26-491616.5 (P 6.1701 d, 238" = 11 px away, Tmag 13.9): our TESScut photometry of it has 3-40% scatter, cannot test; too far and faint to add light to the target aperture'),
 (238334463, 'P=6.16823d', 'verdict', 'info', None, None, 'Not settled: on target, 17-18 Re near-grazing; only radial velocities can separate a planet from a small star'),
 (25154148, 'P=27.48393d', 'pixel.host', 'unmeasured', C['7673.01']['real_from_nbr_sd'], 'fakes on target and on neighbour separable', 'calibrated two-host test, 23 sectors, G 16.9 star 14": ' + cal('7673.01') + '; the two fake sets overlap, so the pixels have no power here (sector 66 still dominates the real fit)'),
 (25154148, 'P=27.48393d', 'verdict', 'info', None, None, 'Not settled: pixels cannot place this dip even with all sectors; dip length still argues for the giant target; 4.1 sigma secondary hint unexplained'),
 (4206066, 'P=3.182785d', 'pixel.host', 'fail', C['7930.02']['real_from_target_sd'], 'real dip < 3 sd from fakes on the target', 'host fit v3 + calibrated test, 4 sectors, G 18.7 star 11": ' + cal('7930.02') + '; real dip resembles the neighbour fakes although that star is too faint to cause it'),
 (4206066, 'P=3.182785d', 'holdout.new_sectors', 'unmeasured', None, None, 'second half of Sector 110 not yet in TESScut (fetched 2026-11-27); no pipeline light curve'),
 (4206066, 'P=3.182785d', 'verdict', 'info', None, None, 'Not settled: real and on schedule, but the pixel pull to an impossible host is unexplained, search score below the null, FPP 0.025-0.030'),
 (4206066, 'P=11.13274d', 'pixel.host', 'unmeasured', C['7930.01']['real_from_nbr_sd'], 'real dip > 3 sd from fakes on the neighbour', 'host fit v3: target best, next star worse by dchi2 16.6; calibrated test: ' + cal('7930.01')),
 (167304040, 'P=5.81913d', 'archival.ground_survey', 'pass', 2062, 'eclipses detected in the archive', 'ASAS-3 V 2000-2009 (999 points): eclipses detected (dchi2 2062), timed in 8 season bins to 5-28 min'),
 (167304040, 'P=5.81913d', 'etv.amplitude_vs_null', 'pass', S['cubic_chi2'], f"third-body chi2 {b['chi2']:.1f} (41 dof) far below smooth-drift chi2", f"26-year timing: light-travel-time orbit chi2 {b['chi2']:.1f}; cubic polynomial {S['cubic_chi2']:.0f}; quadratic {S['quadratic_chi2']:.0f} (48 points)"),
 (167304040, 'P=5.81913d', 'etv.injection_recovery', 'pass', S['inj']['P2_yr_sd'], 'period recovered within 10%', f"10 fake orbits at the real epochs: period {S['inj']['P2_range'][0]:.1f}-{S['inj']['P2_range'][1]:.1f} yr (true {b['P2_yr']:.1f}), size sd {S['inj']['A_sd']:.1f} min; jackknife of ASAS bins {S['jack']['P2_range'][0]:.1f}-{S['jack']['P2_range'][1]:.1f} yr; TESS-only best fit predicts the ASAS points unseen (chi2 13.1 for 8)"),
 (167304040, 'P=5.81913d', 'stellar.luminosity_match', 'pass', E['L3'][0], 'extra light from eclipse fit and from Gaia brightness agree, and are > 0', f"eclipse fit wants third light {E['L3'][0]:.2f} of the pair (zero is worse by dchi2 {E['L3_zero']['dchi2_vs_free']:.0f}); Gaia brightness needs {L['rows'][3]['extra_light_fraction_of_pair_from_gaia']:.2f}-{L['rows'][0]['extra_light_fraction_of_pair_from_gaia']:.2f} extra for pair mass 2.4-3.0 Msun"),
 (167304040, 'P=5.81913d', 'verdict', 'pass', None, None, f"Third star, orbit measured: {b['P2_yr']:.1f} yr, e {b['e']:.2f}, timing swing +-{b['A_min']:.1f} min, minimum mass about 1.2 Msun; supported by extra light in the eclipses and in Gaia's brightness. Supersedes the 2026-11-26 'lead' verdict."),
]
for t, sig, test, out, val, thr, why in rows: run.add(t, test, out, value=val, threshold=thr, reason=why, signal_id=sig)
print(run.flush())

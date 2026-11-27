"""Verdicts rows for the 27 Nov spectrum check of TIC 167304040 (run once). Numbers read from this folder."""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f'{H}/spectro.json')); I = json.load(open(f'{H}/third_line_injection.json'))
D = f'{H}/../../../searches/settle-leads-2026-11-27/data/tic167304040/'
E = json.load(open(D + 'ebfit_167304040_v2.json')); T = json.load(open(D + 'summary.json'))
r = {(x['source'], x['dsep']): x for x in S['rows']}; b = r[('primary_at_nu=pi/2-w', 0)]; lo = r[('primary_at_nu=pi/2-w', -3)]; hi = r[('primary_at_nu=pi/2-w', 3)]; g = r[('gaia_sb2_K1+K2', -3)]
CV = 'cases/TIC167304040/spectrum;model=claude-fable-5-2'
run = vd.Run('settle-leads-spectrum', code_version=CV, threshold_version='case rules (no cutoff; cases/TIC167304040/spectrum)', source='transit-trial cases/TIC167304040/spectrum')
sig = 'P=5.81913d'
slow = [x for x in I['injections'] if x['sigma'] == 3.0 and x['v'] == 22.0 and x['amp'] >= 0.15]; fast = [x for x in I['injections'] if x['sigma'] == 30.0]
rows = [
 ('spectrum.double_lined', 'info', S['sep_kms'], None, f"GALAH DR3 170115004701185 (2017-01-15, phase {S['phase']:.3f}): two line systems {S['sep_kms']:.1f}+-{S['sep_band_scatter']:.1f} km/s apart in all 4 bands; K1+K2 {b['Ksum']:.0f} km/s (Gaia SB2 amplitudes sum to {g['Ksum']:.0f}); pair mass {b['M12']:.2f} Msun ({lo['M12']:.2f}-{hi['M12']:.2f} for +-3 km/s)"),
 ('spectrum.third_lines', 'unmeasured', None, None, f"no consistent third line system; planted sharp-lined star midway at >=15% line strength found in {min(x['bands_recovered'] for x in slow)}/4 bands, planted fast rotator (sigma 30 km/s) found in at most {max(x['bands_recovered'] for x in fast)}/4: only a slow rotator is excluded"),
 ('stellar.luminosity_match', 'info', E['L3'][0], None, f"both need extra light but differ: eclipse fit third light {E['L3'][0]:.2f} of the pair (zero worse by dchi2 {E['L3_zero']['dchi2_vs_free']:.0f}); Gaia brightness needs {b['extra_light_fraction_of_pair_from_gaia']:.2f} ({hi['extra_light_fraction_of_pair_from_gaia']:.2f}-{lo['extra_light_fraction_of_pair_from_gaia']:.2f}) for the spectroscopic pair mass {b['M12']:.2f} ({hi['M12']:.2f}-{lo['M12']:.2f}) Msun"),
 ('verdict', 'pass', None, None, f"Third star, orbit measured: {T['best']['P2_yr']:.1f} yr, e {T['best']['e']:.2f}, swing +-{T['best']['A_min']:.1f} min. Minimum mass corrected to about {b['m3_min']:.1f} Msun ({lo['m3_min']:.1f}-{hi['m3_min']:.1f}): the pair weighs {b['M12']:.1f} Msun from its spectrum, not the 2.4-2.8 assumed earlier. Third star's lines not found (test blind to fast rotators)."),
]
for test, out, val, thr, why in rows: run.add(167304040, test, out, value=val, threshold=thr, reason=why, signal_id=sig)
print(run.flush())
print(vd.supersede('pair mass 2.4-3.0 Msun was assumed; the GALAH spectrum gives 1.9 (1.6-2.4), so the Gaia extra-light range changes; see run settle-leads-spectrum', run_id='2026-11-27_settle-leads_ea08d3', test='stellar.luminosity_match', by='settle-leads-spectrum'))

"""Gaia B6: rule + summary on b6_compare.csv and dr4_ap_xp.csv. Info only.
Flag rule (adapted from calibration/star_params_v1.yaml gaia_radius, frozen for DR3): flag when the case's star size and
DR4 FLAME differ by more than 10% AND by more than 3x DR4's own half-range (our own error is not in old.csv, so this
uses DR4's error alone and flags more readily than the DR3 rule would). Reliability notes are measured facts:
FLAME gives no mass, or GSP-Phot temperature differs from the temperature the case used by more than 400 K."""
import pandas as pd, numpy as np, json
c = pd.read_csv('b6_compare.csv', dtype={'dr4_source_id': str})
a = pd.read_csv('dr4_ap_xp.csv', dtype={'source_id': str})
m = c.drop(columns=['mass_flame', 'teff_gspphot']).merge(a[['source_id', 'teff_gspphot', 'logg_gspphot', 'mass_flame', 'flags_flame',
        'libname_gspphot', 'lum_flame']], left_on='dr4_source_id', right_on='source_id', how='left')
TEFF_CASE = {'TTC-0007': 2960, 'TTC-0008': 4010}   # from the case star files named in old.csv (Ember stellar.json; Duet TTS-0010 star.json TIC Teff)
m['teff_case'] = m.number.map(TEFF_CASE)
sig = (m.rstar_dr4_hi - m.rstar_dr4_lo) / 2
m['frac_diff'] = m.ratio - 1
m['nsig_dr4'] = (m.rstar_dr4 - m.rstar_case).abs() / sig
m['flag'] = np.where(m.rstar_case.isna(), None, (m.frac_diff.abs() > 0.10) & (m.nsig_dr4 > 3))
note = []
for _, r in m.iterrows():
    n = []
    if pd.isna(r.mass_flame): n.append('FLAME gives no mass (outside its model grid)')
    if pd.notna(r.teff_case) and abs(r.teff_gspphot - r.teff_case) > 400: n.append(f'DR4 temperature {r.teff_gspphot:.0f} K vs {r.teff_case:.0f} K used by the case')
    note.append('; '.join(n))
m['dr4_caution'] = note
m.to_csv('b6_result.csv', index=False)
s = m[m.rstar_case.notna()]
out = dict(cases=len(m), dr4_radius=int(m.rstar_dr4.notna().sum()), with_case_radius=len(s),
           median_ratio=float(s.ratio.median()), ratio_16_84=[float(s.ratio.quantile(.16)), float(s.ratio.quantile(.84))],
           within_5pct=int((s.frac_diff.abs() <= 0.05).sum()), within_10pct=int((s.frac_diff.abs() <= 0.10).sum()),
           flagged=s[s.flag == True][['number', 'code_name', 'rstar_case', 'rstar_dr4', 'ratio', 'rp_case_re', 'rp_dr4_re', 'dr4_caution']].round(3).to_dict('records'))
json.dump(out, open('b6_summary.json', 'w'), indent=1); print(json.dumps(out, indent=1))
pd.set_option('display.width', 250)
print(s[['number','code_name','verdict','rstar_case','rstar_dr4','rstar_dr4_lo','rstar_dr4_hi','ratio','nsig_dr4','flag','rp_case_re','rp_dr4_re','teff_gspphot','dr4_caution']].round(3).to_string())

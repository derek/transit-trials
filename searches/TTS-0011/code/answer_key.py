"""Answer key: TOIs with settled TFOPWG dispositions, with false-positive subtype parsed from ExoFOP comments.
Split: 50/50 by TIC (sha256 hash), so one star's TOIs never straddle dev and holdout."""
import sys, re, hashlib; sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc, pandas as pd, numpy as np
t = lc.toi_table(); fetched = t.attrs.get('fetched_utc')
k = t[t['TFOPWG Disposition'].isin(['CP', 'KP', 'FP', 'FA'])].copy()
def subtype(row):
    d = row['TFOPWG Disposition']
    if d in ('CP', 'KP'): return 'planet'
    if d == 'FA': return 'false_alarm'
    c = str(row['Comments']).lower()
    if re.search(r'\bneb\b|\bbeb\b|\bnpc\b|signal on|off[- ]target|nearby eb|centroid offset|offset (on|to|towards)|actual source', c): return 'off_target'
    if re.search(r'\bseb[12]?\b|\bsb[12]\b|\beb\b|eclipsing binary|stellar companion|\bdeb\b|brown dwarf', c): return 'on_target_or_eb'
    return 'fp_unspecified'
k['label'] = np.where(k['TFOPWG Disposition'].isin(['CP', 'KP']), 1, 0)
k['subtype'] = k.apply(subtype, axis=1)
# was the FP decided by follow-up (ground photometry / spectra) rather than TESS data? heuristic from comments
c = k['Comments'].fillna('').str.lower()
k['followup_decided'] = c.str.contains(r'tfop|sg1|sg2|retired as|\bsb1\b|\bsb2\b|rv')
k['split'] = [('dev' if int(hashlib.sha256(str(int(x)).encode()).hexdigest(), 16) % 2 == 0 else 'holdout') for x in k['TIC ID']]
k['t0_btjd'] = k['Epoch (BJD)'] - 2457000.0
k = k.rename(columns={'TIC ID': 'tic', 'Period (days)': 'P', 'Duration (hours)': 'dur_h', 'Depth (ppm)': 'depth_ppm_toi',
                      'Stellar Radius (R_Sun)': 'Rs', 'Stellar Mass (M_Sun)': 'Ms', 'TESS Mag': 'Tmag', 'Planet SNR': 'snr_toi', 'Period (days) err': 'P_err', 'Epoch (BJD) err': 't0_err'})
cols = ['TOI', 'tic', 'TFOPWG Disposition', 'label', 'subtype', 'followup_decided', 'split', 'P', 'P_err', 't0_btjd', 't0_err', 'dur_h', 'depth_ppm_toi',
        'Rs', 'Ms', 'Tmag', 'snr_toi', 'Stellar Eff Temp (K)', 'Sectors', 'Source', 'Comments']
k[cols].to_csv(sys.argv[1], index=False)
print('TOI list fetched_utc', fetched)
print(k.groupby(['split', 'subtype']).size().unstack(0))

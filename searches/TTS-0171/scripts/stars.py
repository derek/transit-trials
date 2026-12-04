"""Build data/stars.csv: the star list for TTS-0171 (inputs only, no light curves)."""
import sys, gzip, json, math
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '/home/user/transit-trials/tools')
import numpy as np, pandas as pd, lccache as lc
import hashlib
def dev_half(tic):   # identical to tools/scorecard.py dev_half (copied: importing scorecard needs the whole toolkit)
    return int(hashlib.sha256(str(int(tic)).encode()).hexdigest(), 16) % 2 == 0
ROOT = '/home/user/transit-trials/'
# Case stars with a period and depth in case.yaml (read by hand 4 Dec 2026). (case, tic, P d, depth ppm, T14 h or None, note)
CASES = [
 ('TTC-0001', 53820968, 4.992027, 40000, None, 'eclipsing binary, "about 4%"'),
 ('TTC-0003', 64143368, 6.620050, 369000, None, 'eclipsing binary, 0.5 mag deblended'),
 ('TTC-0007', 38699429, 11.718161, 29000, 1.43, ''),
 ('TTC-0008', 4206066, 3.182785, 457, None, ''),
 ('TTC-0009', 25154148, 27.484, 1442, 14.1, ''),
 ('TTC-0010', 45636452, 26.656, 7668, None, ''),
 ('TTC-0011', 177037840, 11.2432, 437, None, ''),
 ('TTC-0012', 193980106, 131.0, 6780, None, 'single dip; period is an estimate'),
 ('TTC-0013', 235057120, 13.1743, 585, None, ''),
 ('TTC-0014', 237926599, 11.1827, 1546, None, ''),
 ('TTC-0015', 238334463, 6.1682, 2556, None, ''),
 ('TTC-0016', 278139343, 6.2016, 1476, 1.9, ''),
 ('TTC-0017', 279475441, 2.68122, 603, 1.8, ''),
 ('TTC-0018', 307036187, 2.8405, 957, None, ''),
 ('TTC-0021', 384482338, 3.6727, 3421, None, ''),
 ('TTC-0022', 402710280, 36.340, 1938, None, ''),
 ('TTC-0023', 93622019, 2.12390, 10760, 2.9, ''),
 ('TTC-0024', 445886244, 1.47422, 13780, 2.2, ''),
 ('TTC-0025', 289623211, 2.30312, 520, 0.97, ''),
 ('TTC-0036', 358943696, 13.5627, 13922, None, ''),
 ('TTC-0037', 190721237, 12.92671, 3700, None, ''),
 ('TTC-0038', 310231275, 0.8295, 201, None, 'dip period = half the 1.659 d brightness cycle'),
 ('TTC-0039', 270341214, 29.75378, 3030, None, ''),
 ('TTC-0040', 138588540, 29.8719, 570, None, ''),
 ('TTC-0041', 150299840, 19.47231, 4350, None, ''),
]
rows = [dict(group='case', label=c, tic=t, P=P, depth_ppm=d, T14_h=T, note=n) for c, t, P, d, T, n in CASES]
for x in (json.loads(l) for l in gzip.open(ROOT + 'searches/TTS-0055/data/answer_key_small.jsonl.gz', 'rt')):
    if not dev_half(x['tic']): continue            # the locked half is skipped before anything else is read
    rad = (x.get('star') or {}).get('rad')
    if x.get('toi_rp') and rad: d = (x['toi_rp'] * 0.009168 / rad) ** 2 * 1e6; src = 'toi_rp'
    elif x['V'].get('depth'): d = x['V']['depth'] * 1e6; src = 'own'
    else: d = np.nan; src = 'none'
    rows.append(dict(group='key_' + x['group'], label='TOI-' + str(x['toi']), tic=x['tic'], P=x['P'], depth_ppm=d, T14_h=x['dur_h'], note='depth from ' + src))
S = pd.DataFrame(rows)
T = lc.tic_info(sorted(set(S.tic)))
T['tic'] = T['_tic'].astype(int)
S = S.merge(T[['tic', 'ra', 'dec', 'Tmag', 'rad', 'mass', 'Teff']], on='tic', how='left')
rho = S['mass'] / S['rad'] ** 3
comp = 13.0 * (S.P / 365.25) ** (1 / 3) / rho ** (1 / 3)      # central-transit hours
m = S.T14_h.isna()
S.loc[m, 'T14_h'] = comp[m]; S.loc[m, 'note'] += ' T14 computed'
S.to_csv(ROOT + 'searches/TTS-0171/data/stars.csv', index=False)
print(S.groupby('group').size(), S.isna().sum().to_dict())

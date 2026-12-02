"""Expected flashes using each star's own DR4 inclination and its error (TTS-0153). A flash needs the orbit within
asin(R*/a) of exactly edge-on; p_lined_up = chance of that under Normal(inclination, inclination_error).
Expected detections = sum p_lined_up * chance a flash falls in the TESS data * fake-flash recovery rate at the
star's predicted size (interpolated from numbers.json fakes). Writes data/lineup.csv and prints the sums.
Run from the repo: python3 searches/TTS-0153/scripts/s06_lineup.py"""
import os, json, numpy as np, pandas as pd
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__))
S = pd.read_csv(os.path.join(HERE, '../data/sample.csv')).set_index('tic')
R = [json.loads(l) for l in open(os.path.join(HERE, '../data/search.jsonl')) if 'error' not in l]
F = json.load(open(os.path.join(HERE, '../numbers.json')))['fakes']
amps = [0.0005, 0.001, 0.003, 0.01]; rates = [F[k]['found'] / F[k]['planted'] for k in ('0.05%', '0.1%', '0.3%', '1%')]
rows = []
for r in R:
    s = S.loc[r['tic']]; th = np.degrees(np.arcsin(min(1, r['rad'] / r['a_rsun']))); sig = max(s.inclination_error, 1e-3)
    p = norm.cdf((90 + th - s.inclination) / sig) - norm.cdf((90 - th - s.inclination) / sig)
    rows.append(dict(tic=r['tic'], p_lined_up=p, cover=min(1, r['n_sectors'] * 25 / s.period), amp=r['amp_pred'], th=th,
                     inc=s.inclination, sig=sig, nsig=abs(s.inclination - 90) / sig))
D = pd.DataFrame(rows); D['rate'] = np.interp(np.log10(D.amp), np.log10(amps), rates)
D.to_csv(os.path.join(HERE, '../data/lineup.csv'), index=False)
print(json.dumps({'sum_p_lined_up': D.p_lined_up.sum(), 'expected_flashes_in_data': (D.p_lined_up * D.cover).sum(),
                  'expected_detections': (D.p_lined_up * D.cover * D.rate).sum()}, indent=1))

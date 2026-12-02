"""Expected number of transits this slice could have caught: for each measured star, chance that the companion
transits given DR4's tilt and its error (true tilt ~ normal(inclination, inclination_error); transit if within
R*/a of edge-on, R*/a = TTS-0042's p_transit), times the chance one conjunction falls in the QLP data
(sectors x 25 d / P, capped at 1). Same estimate without DR4 (random tilt: p = R*/a) for comparison. Adds to numbers.json."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import norm
OUT = sys.argv[1]
S = pd.read_csv(f'{OUT}/sample_all_solutions.csv'); S = S.sort_values('solution_type').drop_duplicates('tic')  # 'Orbital' before 'OrbitalAlternative'
cov = pd.read_csv(sys.argv[2]).set_index('tic')
R = {json.loads(l)['tic']: json.loads(l) for l in open(f'{OUT}/search.jsonl')}
e_dr4 = e_rand = 0.0; top = []
for r in S.itertuples():
    x = R.get(r.tic)
    if not x or 'error' in x: continue
    P = r.P if r.P == r.P else r.P_dr3
    cover = min(1.0, x['n_sectors'] * 25 / P)
    th = np.degrees(cov.loc[r.tic, 'p_transit'])
    if r.inc == r.inc and r.inc_err == r.inc_err and r.inc_err > 0:
        i = r.inc if r.inc <= 90 else 180 - r.inc
        p = norm.cdf(90 + th, i, r.inc_err) - norm.cdf(90 - th, i, r.inc_err)
        p += norm.cdf(90 + th, 180 - i, r.inc_err) - norm.cdf(90 - th, 180 - i, r.inc_err)
        p = min(p, 1.0)
    else:
        p = cov.loc[r.tic, 'p_transit']
    e_dr4 += p * cover; e_rand += cov.loc[r.tic, 'p_transit'] * cover
    top.append((round(p * cover, 4), int(r.tic), round(r.inc, 2) if r.inc == r.inc else None, round(r.inc_err, 2) if r.inc_err == r.inc_err else None, round(cover, 2)))
N = json.load(open(f'{OUT}/numbers.json'))
N['expected_transits_seen'] = {'with_dr4_tilts': round(e_dr4, 3), 'random_tilts': round(e_rand, 3),
                               'top5_star_p_times_cover': sorted(top, reverse=True)[:5]}
json.dump(N, open(f'{OUT}/numbers.json', 'w'), indent=1); print(N['expected_transits_seen'])

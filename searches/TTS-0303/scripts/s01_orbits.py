"""Step 1 and 4 of PLAN.md: match pair stars (and matched unpaired controls for the slow sample) to gaiadr4.nss_two_body_orbit at ESA.
Usage: s01_orbits.py <repo root> <slow star list parquet (TTS-0299 s01 output)>  -> ../data/orbits_{fast,slow,control}.csv, ../data/controls.csv, ../data/match_log.json"""
import sys, json, time, io
import numpy as np, pandas as pd, requests
ROOT, SLOW = sys.argv[1], sys.argv[2]
URL = 'https://gea.esac.esa.int/tap-server/tap'
COLS = ('source_id, solution_type, subtype, period, period_error, eccentricity, eccentricity_error, significance, gof, flags, mass_function, '
        'semi_amplitude_primary, center_of_mass_velocity, inclination, a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, parallax')
def q(sql):
    for att in range(6):
        try:
            r = requests.post(URL + '/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql), timeout=170)
            if r.status_code == 200 and r.text.startswith('source_id'):
                return pd.read_csv(io.StringIO(r.text))
            print('retry', r.status_code, r.text[:200].replace('\n', ' '), flush=True)
        except Exception as e:
            print('retry exc', e, flush=True)
        time.sleep(15)
    raise RuntimeError('query failed')
def match(ids, tag):
    import os
    if os.path.exists(f'../data/orbits_{tag}.csv'):
        d = pd.read_csv(f'../data/orbits_{tag}.csv'); return len(set(int(i) for i in ids)), len(d), d.source_id.nunique()
    ids = sorted(set(int(i) for i in ids)); out = []
    for k in range(0, len(ids), 800):
        out.append(q(f'SELECT {COLS} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({",".join(map(str, ids[k:k+800]))})'))
        if k % 16000 == 0: print(tag, k, len(ids), sum(len(o) for o in out), flush=True)
    d = pd.concat(out); d.to_csv(f'../data/orbits_{tag}.csv', index=False); return len(ids), len(d), d.source_id.nunique()
log = {'archive': URL, 'table': 'gaiadr4.nss_two_body_orbit', 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
fast = pd.read_csv(f'{ROOT}/searches/TTS-0286/data/dr4_pairs.csv'); slow = pd.read_csv(f'{ROOT}/searches/TTS-0299/data/dr4_pairs.csv')
# controls: slow star list, stars in no pair, nearest in G within 10% parallax, no reuse
st = pd.read_parquet(SLOW, columns=['source_id', 'parallax', 'phot_g_mean_mag']).dropna()
pid = np.unique(np.r_[slow.id1.values, slow.id2.values])
tgt = st[st.source_id.isin(pid)]; pool = st[~st.source_id.isin(pid)].sort_values('phot_g_mean_mag').reset_index(drop=True)
g = pool.phot_g_mean_mag.values; plx = pool.parallax.values; used = np.zeros(len(pool), bool); rows = []
rng = np.random.default_rng(303)
tsh = tgt.sample(frac=1, random_state=303)
for sid, p, m in zip(tsh.source_id.astype('int64').tolist(), tsh.parallax.tolist(), tsh.phot_g_mean_mag.tolist()):   # ids kept as integers (float64 loses digits above 2^53)
    i = np.searchsorted(g, m); best = -1
    for w in range(0, 4000):                       # walk outwards in G until a free star within 10% parallax
        for j in (i - w - 1, i + w):
            if 0 <= j < len(pool) and not used[j] and abs(plx[j] / p - 1) < 0.1: best = j; break
        if best >= 0: break
    if best >= 0: used[best] = True; rows.append((int(sid), int(pool.source_id.values[best]), m, g[best], p, plx[best]))
ctl = pd.DataFrame(rows, columns=['pair_star', 'control', 'g', 'g_control', 'plx', 'plx_control']); ctl.to_csv('../data/controls.csv', index=False)
log['slow_pair_stars_in_star_list'] = int(len(tgt)); log['controls'] = int(len(ctl)); log['median_abs_dG'] = float(np.median(abs(ctl.g - ctl.g_control)))
print(log, flush=True)
log['fast'] = match(np.r_[fast.id1.values, fast.id2.values], 'fast')
log['slow'] = match(pid, 'slow')
log['control'] = match(ctl.control.values, 'control')
json.dump(log, open('../data/match_log.json', 'w'), indent=1); print(log)

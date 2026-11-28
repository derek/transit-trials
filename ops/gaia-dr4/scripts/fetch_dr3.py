"""Fetch DR3 bulk epoch-photometry files that contain the DR3 transit candidates,
keep only (a) the candidates and (b) a random 400 other sources per file (for
injection tests / null baseline). Output: one compact .npz per file in data/dr3lc/.
Usage: python -I fetch_dr3.py <files_list> <cand_csv> <outdir>"""
import sys, re, gzip, io, os, json, urllib.request, random, numpy as np, pandas as pd
flist, cand, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
c = pd.read_csv(cand); ids = set(int(x) for x in c.source_id)
hp = {int(s): (int(s) >> 35) >> 8 for s in ids}
rng = []
for l in open(flist):
    if 'EpochPhotometry_' not in l: continue
    k = l.split()[0]; m = re.search(r'_(\d+)-(\d+)', k); rng.append((int(m.group(1)), int(m.group(2)), k))
need = sorted({k for a, b, k in rng for s, h in hp.items() if a <= h <= b})
ARR = ['g_transit_time','g_transit_flux','g_transit_flux_error','g_transit_n_obs','variability_flag_g_reject','photometry_flag_noisy_data']
def parr(s):
    s = s.replace('"', '').replace('[', '').replace(']', '').strip()
    M = {'True': 1.0, 'False': 0.0, 'true': 1.0, 'false': 0.0, '': np.nan, 'null': np.nan, 'NaN': np.nan, 'nan': np.nan}
    return np.array([M[x.strip()] if x.strip() in M else float(x) for x in s.split(',')]) if s else np.array([])
random.seed(1)
for k in need:
    fn = os.path.join(out, os.path.basename(k).replace('.csv.gz', '.npz'))
    if os.path.exists(fn): continue
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen('https://cdn.gea.esac.esa.int/' + k, timeout=600).read(); break
        except Exception as e:
            print('retry', k, e, flush=True)
    else:
        print('FAILED', k, flush=True); continue
    df = pd.read_csv(io.BytesIO(raw), compression='gzip', comment='#', usecols=['source_id'] + ARR)
    keep = df.source_id.isin(ids)
    others = df.index[~keep].tolist(); sel = set(random.sample(others, min(400, len(others))))
    df = df[keep | df.index.isin(sel)]
    d = {'source_id': df.source_id.values, 'is_cand': df.source_id.isin(ids).values}
    for col in ARR:
        d[col] = np.array([parr(str(v)) for v in df[col].values], dtype=object)
    np.savez_compressed(fn, **d, allow_pickle=True)
    print('ok', k, len(df), int(d['is_cand'].sum()), flush=True)

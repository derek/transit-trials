"""Fetch Gaia DR4 per-visit radial velocities (bulk Spectroscopy/RvsEpochParametersSingle, HTTP range reads) for the stars of the
Swarm catalogue plus the two original systems. Writes data/rv/<id>.csv. A star with no rows is recorded as 'no rows' (unmeasured)."""
import json, subprocess, sys, os, csv
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
SIZES = sys.argv[1]; OUT = 'searches/TTS-0287/data/rv'
import glob
ids = sorted({p['n_id'] for fn in glob.glob('searches/TTS-0287/data/neigh_*.json') for p in json.load(open(fn))['pairs']} | {p['m_id'] for fn in glob.glob('searches/TTS-0287/data/neigh_*.json') for p in json.load(open(fn))['pairs']})
print(len(ids), 'stars')
def one(sid):
    csvp = f'{OUT}/{sid}.csv'
    if os.path.exists(csvp): return sid, 'cached'
    tmp = f'/tmp/w59/{sid}.parquet'
    for attempt in range(3):
        r = subprocess.run([sys.executable, 'searches/TTS-0287/scripts/s01_gaia_bulk.py', 'Spectroscopy/RvsEpochParametersSingle', sid, SIZES, tmp], capture_output=True, text=True)
        if r.returncode == 0: break
        if r.returncode == 2: open(f'{OUT}/{sid}.norows', 'w').write('no rows'); return sid, 'no rows'
    else:
        return sid, 'ERROR ' + r.stderr[-200:]
    t = pq.read_table(tmp, columns=['source_id', 'transit_id', 'rv_validity_flag', 'rv_assumed_sb2', 'radial_velocity', 'radial_velocity_error', 'radial_velocity_status', 'obs_time_rv', 'outlier_status', 'rv_outlier_probability', 'grvs_mag', 'expected_sig_to_noise']).to_pylist()
    with open(csvp, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(t[0])); w.writeheader(); [w.writerow({k: str(v) for k, v in row.items()}) for row in t]
    os.remove(tmp); return sid, len(t)
with ThreadPoolExecutor(5) as ex:
    for sid, res in ex.map(one, ids): print(sid, res, flush=True)

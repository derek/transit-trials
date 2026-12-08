"""Fetch Gaia DR4 per-visit radial velocities (bulk Spectroscopy/RvsEpochParametersSingle, HTTP range reads) for the 100 stars of the
Swarm catalogue plus the two original systems. Writes data/rv/<id>.csv. A star with no rows is recorded as 'no rows' (unmeasured)."""
import json, subprocess, sys, os, csv
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
SIZES = sys.argv[1]; OUT = 'searches/TTS-0259/data/rv'
cat = json.load(open('searches/TTS-0258/data/swarm_catalog.json'))
ids = sorted({g[k] for g in cat for k in ('star_a', 'star_b')} | {'5448465052078103040', '5448465052078627584'})
print(len(ids), 'stars')
def one(sid):
    csvp = f'{OUT}/{sid}.csv'
    if os.path.exists(csvp): return sid, 'cached'
    tmp = f'/tmp/w59/{sid}.parquet'
    for attempt in range(3):
        r = subprocess.run([sys.executable, 'searches/TTS-0259/scripts/s01_gaia_bulk.py', 'Spectroscopy/RvsEpochParametersSingle', sid, SIZES, tmp], capture_output=True, text=True)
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

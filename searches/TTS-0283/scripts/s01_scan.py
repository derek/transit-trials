"""TTS-0283 s01: per-visit scan angle for the 100 Swarm stars, from Gaia DR4 epoch astrometry (ESA bulk files, Golden_sample/EpochAstrometryGoldenSample,
HTTP range reads). Writes data/scan/<id>.csv (transit_id, time in days, scan position angle) or <id>.norows. Also data/positions.json (ESA TAP).
Usage (repo root): s01_scan.py SIZES_TXT   (SIZES_TXT = that table's _data_file_sizes.txt)"""
import sys, json, csv, os
from concurrent.futures import ThreadPoolExecutor
D = 'searches/TTS-0283'; sys.path.insert(0, D + '/scripts'); import rr
from common import tap, f
TABLE = 'Golden_sample/EpochAstrometryGoldenSample'; B12 = '0123456789AB'
sizes = [l.split('\t')[0][2:] for l in open(sys.argv[1]) if 'parquet' in l]
cat = json.load(open('searches/TTS-0258/data/swarm_catalog.json'))
ids = sorted({str(g[k]) for g in cat for k in ('star_a', 'star_b')})
def one(s):
    out = f'{D}/data/scan/{s}.csv'
    if os.path.exists(out) or os.path.exists(out[:-4] + '.norows'): return s, 'cached'
    sid = int(s); hp = sid >> 35; name = B12[hp >> 24] + ''.join(str((hp >> 2 * (12 - k)) & 3) for k in range(1, 13))
    hit = None
    for fn in [x for x in sizes if name.startswith(x.split('region=')[1].split('/')[0])]:
        t, _, n, _, _ = rr.rows(TABLE + '/' + fn, [sid])
        if t is not None and t.num_rows: hit = t; break
    if hit is None: open(out[:-4] + '.norows', 'w').write('no rows'); return s, 'no rows'
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['transit_id', 'time_d', 'scan_pos_angle_deg'])
        for r in hit.select(['transit_id', 'obs_time_tcb', 'scan_pos_angle']).to_pylist():
            if r['scan_pos_angle']: w.writerow([r['transit_id'], round(r['obs_time_tcb'][0] / 86400e9, 5), round(r['scan_pos_angle'][0], 3)])
    return s, hit.num_rows
with ThreadPoolExecutor(8) as ex:
    for s, res in ex.map(one, ids): print(s, res, flush=True)
pos = {}
for i in range(0, len(ids), 50):
    rows, _ = tap(f"SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids[i:i+50])})")
    pos.update({str(r['source_id']): [f(r['ra']), f(r['dec'])] for r in rows})
json.dump(pos, open(D + '/data/positions.json', 'w'), indent=1); print(len(pos), 'positions')

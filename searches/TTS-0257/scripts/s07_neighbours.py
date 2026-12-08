"""TTS-0257 s07: blend check. Every Gaia DR4 source within 8 arcsec of each star, and the bright neighbour A->B geometry. Usage: python3 s07_neighbours.py"""
import sys, json, math
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import common
out = {}
pos = {r['source_id']: (float(r['ra']), float(r['dec'])) for r in json.load(open('data/rows.json'))['gaia_source']}
for name, sid in (('A', '1114978698362637312'), ('B', '1114978702659123328')):
    ra, dec = pos[sid]
    rows, src = common.tap(f"SELECT source_id, phot_g_mean_mag, ruwe, parallax, 3600*DISTANCE(POINT(ra,dec), POINT({ra},{dec})) AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec), CIRCLE({ra},{dec}, 8/3600.))")
    out[name] = dict(source=src, rows=[{k: r[k] for k in ('source_id', 'phot_g_mean_mag', 'ruwe', 'parallax', 'sep')} for r in sorted(rows, key=lambda r: float(r['sep']))])
    print(name, src, json.dumps(out[name]['rows'], indent=0))
json.dump(out, open('data/neighbours.json', 'w'), indent=1)

"""Which star in the TESS images dims? DIPLO transit.pixels.run (difference images, host fit over every Gaia star in the
radius, control injection), frozen deep_tests_v9, at the top real peak from data/gates_v10.json (adapted from
searches/TTS-0174/scripts/s04.py). Usage: s10_pixel.py TIC. Writes data/pix_TIC.json."""
import sys, json, yaml, time
sys.path.insert(0, 'scripts')
from transit import data, pixels, paths
from transit.outcome import jsonable
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v9.yaml')))
tic = int(sys.argv[1])
row = [x for x in json.load(open('data/gates_v10.json')) if x['tic'] == tic and not x['invert']][0]
p = row['peak']; eph = dict(kind='periodic', P=p['P'], t0=p['t0'], dur=p['dur'])
st = data.star(tic); t1 = time.time()
host, cen, det = pixels.run(tic, eph, float(p['depth']), st, cal)
print(tic, 'P', p['P'], 'depth', p['depth'], 'secs', round(time.time() - t1))
for c in (host, cen): print('CHECK', c.test, c.outcome, str(c.value)[:60], '|', str(c.reason)[:300])
json.dump(jsonable(dict(tic=tic, eph=eph, depth=p['depth'], host=host.__dict__, centroid=cen.__dict__, details=det)), open(f'data/pix_{tic}.json', 'w'), indent=1, default=str)

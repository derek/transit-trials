"""s10_pixel.py, but with the TESScut sectors the light curve used (data/tesscut_sectors.json) passed in explicitly:
on TTS-0207's TIC 331695337 pixels.run's own cutout fetch gave 'no sector with in-transit cutout data'. Same frozen
deep_tests_v9 settings. Usage: s10b_pixel_sectors.py TIC"""
import sys, json, yaml, time
sys.path.insert(0, 'scripts')
from transit import data, pixels, paths
from transit.outcome import jsonable
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v9.yaml')))
tic = int(sys.argv[1]); secs = json.load(open('data/tesscut_sectors.json'))[str(tic)]
cuts = data.lc.tesscut(tic, sectors=secs, size=cal['pixels']['cutout_size'])
print('cutouts', sorted(cuts))
row = [x for x in json.load(open('data/gates_v10.json')) if x['tic'] == tic and not x['invert']][0]
p = row['peak']; eph = dict(kind='periodic', P=p['P'], t0=p['t0'], dur=p['dur'])
st = data.star(tic); t1 = time.time()
host, cen, det = pixels.run(tic, eph, float(p['depth']), st, cal, cutouts=cuts)
print(tic, 'P', p['P'], 't0', p['t0'], 'dur', p['dur'], 'secs', round(time.time() - t1))
for c in (host, cen): print('CHECK', c.test, c.outcome, str(c.value)[:60], '|', str(c.reason)[:400])
json.dump(jsonable(dict(tic=tic, eph=eph, depth=p['depth'], host=host.__dict__, centroid=cen.__dict__, details=det)), open(f'data/pix_{tic}.json', 'w'), indent=1, default=str)

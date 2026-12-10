"""DIPLO's own pixel test (pixels.run, newest deep_tests file) on the three Q-0032 stars, TESScut sectors passed in
explicitly (as TTS-0207 s10b). Usage: s01_pixels.py TIC [cal_name]"""
import sys, json, yaml, time
from transit import data, pixels, paths
from transit.outcome import jsonable
tic = int(sys.argv[1]); calname = sys.argv[2] if len(sys.argv) > 2 else 'deep_tests_v10.yaml'
cal = yaml.safe_load(open(paths.cal_path(calname)))
secs = json.load(open('data/tesscut_sectors.json'))[str(tic)]
cuts = data.lc.tesscut(tic, sectors=secs, size=cal['pixels']['cutout_size'])
print('cutouts', sorted(cuts))
row = [x for x in json.load(open('data/gates_v10.json')) if x['tic'] == tic and not x['invert']][0]
p = row['peak']; eph = dict(kind='periodic', P=p['P'], t0=p['t0'], dur=p['dur'])
st = data.star(tic); t1 = time.time()
host, cen, det = pixels.run(tic, eph, float(p['depth']), st, cal, cutouts=cuts)
print(tic, 'secs', round(time.time() - t1))
for c in (host, cen): print('CHECK', c.test, c.outcome, str(c.value)[:60], '|', str(c.reason)[:500])
json.dump(jsonable(dict(tic=tic, calfile=calname, eph=eph, depth=p['depth'], host=host.__dict__, centroid=cen.__dict__, details=det)), open(f'data/pix_{tic}.json', 'w'), indent=1, default=str)

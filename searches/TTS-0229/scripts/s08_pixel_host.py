"""Which star in the TESS images dims at the time of the single dip? DIPLO's pixel test (transit.pixels.run: difference
images, host fit over every Gaia star within the radius, control injection), newest frozen deep_tests file, unchanged.
   python s08_pixel_host.py TIC TC DUR_DAYS DEPTH   -> pixel_<TIC>.json   (run in the work folder)"""
import sys, json, yaml, glob, os, time
from transit import data, pixels, paths
from transit.outcome import jsonable
name = sorted(os.path.basename(p) for p in glob.glob(os.path.join(paths.CAL_DIR, 'deep_tests_v*.yaml')))
name = max(name, key=lambda n: int(n.split('_v')[1].split('.')[0]))
cal = yaml.safe_load(open(paths.cal_path(name)))
tic, tc, dur, depth = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
st = data.star(tic); t1 = time.time()
host, cen, det = pixels.run(tic, dict(kind='single', tc=tc, dur=dur), depth, st, cal)
print(tic, name, 'secs', round(time.time() - t1))
for c in (host, cen):
    print('CHECK', c.test, c.outcome, str(c.value)[:80], '|', str(c.reason)[:400])
json.dump(jsonable(dict(tic=tic, cal=name, tc=tc, dur_d=dur, depth=depth, star_gaia=st.get('gaia'), host=host.__dict__, centroid=cen.__dict__, details=det)),
          open(f'pixel_{tic}.json', 'w'), indent=1, default=str)

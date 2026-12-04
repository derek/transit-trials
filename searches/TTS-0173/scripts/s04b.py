"""B23 step 4: which star in the TESS images dims? transit.pixels.run (difference images, host fit over every Gaia star within
the radius, control injection) for the leads that passed the step-3 rule."""
import sys, json, yaml, numpy as np, time
import transit, lccache
lccache.GAIA_TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'   # Heidelberg copy refused DR3 queries on 4 Dec: same release from ESA
from transit import data, pixels, paths
from transit.outcome import jsonable
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v8.yaml')))
T3 = {json.loads(l)['tic']: json.loads(l) for l in open('out/step3_233.jsonl')}
tic = int(sys.argv[1]); o = T3[tic]; r = o['real']
ev = o['events']; sd = o['sd']
sig = [(e, d) for e, d, m in ev if d > 3 * sd / m ** .5]
P, t0 = r['P'], r['t0']
par = {0: [d for e, d in sig if e % 2 == 0], 1: [d for e, d in sig if e % 2 == 1]}
if min(len(par[0]), len(par[1])) == 0 or abs(np.mean(par[0] or [0]) - np.mean(par[1] or [0])) > 0.5 * max(np.mean(par[0] or [0]), np.mean(par[1] or [0])):
    k = 0 if np.mean(par[0] or [0]) > np.mean(par[1] or [0]) else 1      # only every other dip is deep: use the deep parity
    t0 = t0 + k * P; P = 2 * P; depth = float(np.mean(par[k]))
else:
    depth = float(np.mean([d for e, d in sig]))
t0 -= P * np.floor((t0 - 1800) / P)  # keep t0 near the start
st = data.star(tic)
t1 = time.time()
host, cen, pd_ = pixels.run(tic, dict(kind='periodic', P=P, t0=t0, dur=r['dur']), depth, st, cal)
print(tic, 'P', P, 'depth', depth, 'dur_h', r['dur'] * 24, 'secs', round(time.time() - t1))
for c in (host, cen):
    print('CHECK', c.test, c.outcome, str(c.value)[:60], '|', str(c.reason)[:300])
json.dump(jsonable(dict(tic=tic, P=P, t0=t0, depth=depth, dur_h=r['dur'] * 24, host=host.__dict__, centroid=cen.__dict__, details=pd_)), open(f'out/pix_{tic}.json', 'w'), indent=1, default=str)

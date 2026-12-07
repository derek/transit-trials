"""C-0009: is the 1.3065-day dip on TIC 372850612 itself? DIPLO's pixel test (transit.pixels.run: difference images,
host fit over every Gaia star nearby, planted control dip) with the newest shipped deep_tests cutoffs. Writes data/pixels.json."""
import json, sys, gates
from transit import data, pixels
from transit.outcome import jsonable
V = sys.argv[1] if len(sys.argv) > 1 else None
cal = gates.load('deep_tests', int(V)) if V else None
sh = json.load(open('searches/TTS-0227/data/shape.json'))
st = data.star(372850612)
eph = dict(kind='periodic', P=sh['P'], t0=sh['T0_btjd'], dur=sh['duration_hours_3sigma']/24)
host, cen, det = pixels.run(372850612, eph, sh['depth_sector_median_ppm']*1e-6, st, cal)
out = dict(cal=f'deep_tests_v{V}', eph=eph, host=jsonable(host), centroid=jsonable(cen), details=jsonable(det))
json.dump(out, open('searches/TTS-0227/data/pixels.json', 'w'), indent=1, default=str)
print(host); print(cen)

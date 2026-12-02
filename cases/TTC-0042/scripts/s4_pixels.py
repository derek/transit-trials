"""Which star dims? The toolkit's pixel test (transit.pixels.run, unchanged; frozen calibration deep_tests_v9),
run at half the eclipse period so both eclipses (phase 0 and 0.5025) are in the 'in eclipse' set, as in
searches/TTS-0073/scripts/s03_pixels.py. Ephemeris: a straight line through the timed main eclipses
(data/sign_check/271924412.npz); the eclipses move by up to +-13 minutes, well inside the 4.8-hour window.
It places the lost light on one Gaia star within 60"; it cannot separate the bright star from its own
unresolved companion (same position).
Gaia DR3 rows: Gaia's own archives (ESA, Heidelberg) were refusing connections on DR4 release week, so the
target row and the cones come from the Harvard VizieR copy of the same table (I/355/gaiadr3, 170" round the star,
data/gaia_dr3_cone170.csv), passed in through lccache's two look-ups; nothing else is changed.
    -> data/pixels.json
"""
import os, sys, json, warnings
warnings.filterwarnings('ignore')
import numpy as np, yaml
from dataclasses import asdict
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ROOT = os.path.abspath(os.path.join(C, '../..'))
from transit import pixels, data
from transit.outcome import jsonable
cal = yaml.safe_load(open(os.path.join(ROOT, 'calibration/deep_tests_v9.yaml')))
z = np.load(os.path.join(C, 'data/sign_check/271924412.npz'))
c = np.polyfit(z['main_k'], z['main_T'], 1)
r = json.load(open(os.path.join(C, 'data/timing.json')))
P = float(c[0]); t0 = float(c[1])
eph = dict(kind='periodic', P=P / 2, t0=t0, dur=r['dur_h'] / 24)
depth = float(np.mean([r['primary_depth'], r['secondary_depth']]))
import pandas as pd
lc = data.lc
G = pd.read_csv(os.path.join(C, 'data/gaia_dr3_cone170.csv'), dtype={'source_id': 'int64'})
# a text column, as in Gaia's own answer, keeps pandas from turning the 19-digit ids into floats row by row
G['designation'] = 'Gaia DR3 ' + G.source_id.astype(str)
lc.gaia_cone = lambda tic=None, ra=None, dec=None, radius_arcsec=60: G[G.sep_arcsec <= radius_arcsec].to_dict('records')
lc.gaia_for_tic = lambda tic: G.to_dict('records')[0]
st = data.star(271924412)
assert st['gaia'] and int(st['gaia']['source_id']) == 5645198846577841792, st.get('gaia_error')
host, cen, det = pixels.run(271924412, eph, depth, st, cal)
out = dict(tic=271924412, eph=eph, depth=depth, calibration='deep_tests_v9', host=jsonable(asdict(host)),
           centroid=jsonable(asdict(cen)), details=jsonable(det))
json.dump(out, open(os.path.join(C, 'data/pixels.json'), 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:4000])

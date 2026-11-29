"""Which star dims? The toolkit's pixel test (tools/transit/pixels.run, unchanged) with the frozen deep_tests_v6
cutoffs, at the search period (so every dip, main and second eclipse, is in the 'in eclipse' set).

    python3 s03_pixels.py <TIC>      -> data/pixels/<TIC>.json

What it can and cannot tell: it places the lost light on one Gaia star within 60" (TESS pixels are 21").
It separates "the eclipses are on the Gaia star with the orbit" from "a neighbour in the pixels". It cannot
separate the Gaia star from its own unresolved companion (same position); that is the timing test's job.
Control: a fake dip of the same depth planted on the target at other times must come back on the target,
or the test is unmeasured."""
import os, sys, json, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
warnings.filterwarnings('ignore')
import yaml, pandas as pd
from transit import pixels, data
from transit.outcome import jsonable
from dataclasses import asdict
from s02_timing import vet_row

cal = yaml.safe_load(open(os.path.join(ROOT, 'calibration/deep_tests_v6.yaml')))
D = os.path.join(HERE, '..', 'data')

if __name__ == '__main__':
    tic = int(sys.argv[1])
    lead = pd.read_csv(os.path.join(D, 'leads.csv')).set_index('tic').loc[tic]
    V = vet_row(tic, lead.P)
    st = data.star(tic)
    eph = dict(kind='periodic', P=V['P'], t0=V['t0'], dur=V['dur_h'] / 24)
    host, cen, det = pixels.run(tic, eph, max(V['depth'], 1e-6), st, cal)
    out = dict(tic=tic, eph=eph, depth=V['depth'], calibration='deep_tests_v6',
               host=jsonable(asdict(host)),
               centroid=jsonable(asdict(cen)), details=jsonable(det))
    os.makedirs(os.path.join(D, 'pixels'), exist_ok=True)
    json.dump(out, open(os.path.join(D, 'pixels', f'{tic}.json'), 'w'), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str)[:3000])

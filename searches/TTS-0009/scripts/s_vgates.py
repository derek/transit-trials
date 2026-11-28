# Apply the validated Gaia gates of transit-trial tools/vetting_gates.py (calibration v1) to one target.
import sys, json, urllib.parse, urllib.request, io, pandas as pd
sys.path.insert(0, '/home/user/transit-trial/tools'); import vetting_gates as vg
from common import *
tic = int(sys.argv[1]); tg = target(tic); st = load(tic, 'star.json'); cal = vg.load(1)
b = load(tic, 'basic.json'); src = 'tess-spoc' if isinstance(b.get('tess-spoc'), dict) else 'qlp'; dep = b[src]['all']['depth_ppm'] * 1e-6
out = dict(calibration=cal['_path'].split('transit-trial/')[-1])
try:
    ebs = vg.query_eb_neighbours(st['gaia']['ra'], st['gaia']['dec'], cal)
    o, v, d = vg.gaia_eb_neighbour(tg['P'], dep, st['inputs']['G'], ebs, cal); out['eb_neighbour'] = dict(outcome=o, n=v, hits=d, n_gaia_ebs_within_120=len(ebs))
except Exception as e: out['eb_neighbour'] = dict(outcome='unmeasured', reason=repr(e))
sid = int(st['inputs']['gaia_dr3'])
q = f"SELECT source_id, rv_method_used, radial_velocity, radial_velocity_error, rv_nb_transits, rv_chisq_pvalue, rv_renormalised_gof FROM gaiadr3.gaia_source WHERE source_id={sid}"
try:
    txt = urllib.request.urlopen(vg.TAP, urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}).encode(), timeout=120).read().decode()
    row = pd.read_csv(io.StringIO(txt)).to_dict('records'); row = row[0] if row else None
    out['gaia_row'] = row
    for k, fn in [('rv_epoch_scatter', vg.gaia_rv_scatter), ('rv_katz', vg.gaia_rv_katz)]:
        o, v, d = fn(row, cal); out[k] = dict(outcome=o, value=v, detail=d)
except Exception as e: out['rv_epoch_scatter'] = dict(outcome='unmeasured', reason=repr(e))
save(tic, 'vgates.json', out); print(tic, {k: (v.get('outcome'), v.get('value', v.get('n'))) for k, v in out.items() if isinstance(v, dict) and 'outcome' in v})

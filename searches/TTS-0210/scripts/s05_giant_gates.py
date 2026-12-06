"""DIPLO's own frozen gates on Oasis with the neighbours' light taken out.

TTS-0207 ran DIPLO on the 3x3-pixel TESScut light curve, where about 84% of the light is two brighter neighbours. So
the dip looked 7x shallower than it is, and DIPLO sent it down its small-planet route (periodic_gates, size < 8 Earth
radii). Here the same light curve (TTS-0207's, same aperture and background) has each sector's neighbour light removed:
flux - (1 - share) x sector median, with Oasis's share of the box from s04's image fit (data/locate.json). That makes
the dip its full size on Oasis, and DIPLO's size estimate routes it to giant_gates (8-22.4 Earth radii), unchanged.
Search exactly as TTS-0207 (periodic.search 0.4-15 d, mask from periodic_gates_v8, real and upside down), then
pipeline.triage_star with giant_gates_v2, the frozen giant list (also run with periodic_gates_v10 for the record).
Nothing is tuned; the share is measured, not chosen."""
import json, sys
import numpy as np
sys.path.insert(0, 'scripts')
import gates
import tic_vizier; tic_vizier.patch()
from transit import data, periodic, pipeline
from transit.outcome import jsonable

TIC = 331695337
LC = '/mnt/project-files/hourly-searches/outputs/TTS-0207/tesscut_lc/331695337.npz'
share = {int(k): v['oasis_share_of_box'] for k, v in json.load(open('data/locate.json')).items()}
z = np.load(LC)
f = z['flux'].astype(float).copy()
used = {}
for s in np.unique(z['sector']):
    m = z['sector'] == s
    sh = share.get(int(s), float(np.median(list(share.values()))))
    med = np.nanmedian(f[m])
    f[m] = f[m] - (1 - sh) * med
    used[int(s)] = round(sh, 3)
np.savez_compressed('data/oasis_neighbours_removed.npz', time=z['time'], flux=f, quality=z['quality'], sector=z['sector'],
                    bkg=z['bkg'], cx=z['cx'], cy=z['cy'])


def load(tic=TIC):
    class B(dict): meta = {}
    err = np.full(len(f), np.nanstd(np.diff(f[np.isfinite(f)])) / np.sqrt(2))
    b = B(time=z['time'], sector=z['sector'], pdcsap_flux=f, pdcsap_flux_err=err, quality=z['quality'],
          sap_bkg=z['bkg'], mom_centr1=z['cx'], mom_centr2=z['cy'])
    return data.from_bundle(b)


MASK = dict(gates.load('periodic_gates', 8)['gates'][0]['cut_by']['cuts'])
L = load(); st = data.star(TIC, gaia=False)
recs = {}
for mode, inv in (('real', False), ('inverted', True)):
    r = periodic.search(L, st, invert=inv, pmin=0.4, pmax=15.0, mask_above=MASK)
    r.update(tic=TIC, mode=mode, source='tesscut, neighbours removed')
    recs[mode] = r
    print(mode, [(round(p['P'], 4), round(p.get('sde', 0), 1)) for p in r['peaks'][:3]], flush=True)
_orig = pipeline.data.load
pipeline.data.load = lambda tic, *a, **k: load(tic)
out = dict(share_used=used, star=jsonable(st), runs={})
for fam, ver in (('giant_gates', 2), ('periodic_gates', 10)):
    cal = gates.load(fam, ver)
    for mode, inv in (('real', False), ('inverted', True)):
        rec = dict(recs[mode]); rec['peaks'] = rec['peaks'][:3]
        try:
            rows = pipeline.triage_star(rec, cal, invert=inv)
        except Exception as e:
            rows = [dict(tic=TIC, invert=inv, verdict='UNMEASURED', error=f'{type(e).__name__}: {e}'[:300])]
        out['runs'][f'{fam}_v{ver}_{mode}'] = jsonable(rows)
        for r in rows:
            p = r.get('peak', {})
            print(f'{fam}_v{ver}', mode, round(p.get('P', 0), 4), round(p.get('sde', 0), 1), r.get('verdict'),
                  {k: r.get(k) for k in ('rp_re', 'depth', 'snr', 'dur_ratio', 'oe_sig_scatter', 'sec_sig') if k in r},
                  [o for o in r.get('outcomes', []) if str(o[1]).lower() not in ('pass', 'true')][:8], r.get('error', ''), flush=True)
json.dump(out, open('data/gates_neighbours_removed.json', 'w'), indent=1, default=str)

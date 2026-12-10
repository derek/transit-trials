"""TTS-0284 step 10: is each of the 179 further pairs already on WDS, Tokovinin MSC, El-Badry+2021 or SB9 (VizieR Harvard), or in SIMBAD?
Positions of both stars from Gaia DR4 (ESA TAP); each list is asked around star A and star B (15 arcsec) and around the midpoint (half the separation + 15 arcsec).
Positive controls first; a list that fails its control is 'unmeasured'. Run from the TTS-0284 step 10 folder."""
import json, sys, os, collections
sys.path.insert(0, 'scripts'); import pa_lib as P
from common import tap, f
from concurrent.futures import ThreadPoolExecutor
cat = json.load(open('../TTS-0284/data/pairs_for_prior_art.json'))
ids = sorted({str(x[k]) for x in cat for k in ('star_a', 'star_b')})
pos = {}
for i in range(0, len(ids), 50):
    rows, _ = tap(f"SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids[i:i+50])})")
    pos.update({str(r['source_id']): (f(r['ra']), f(r['dec'])) for r in rows})
ctrl = {}
for k, (ra, dec, what) in {'WDS': (319.7475, 26.5521, 'WDS 21179+2630'), 'MSC': (113.6494, 31.8883, 'Castor'), 'SB9': (113.6494, 31.8883, 'Castor')}.items():
    got, src = P.vizier(P.CATS[k], ra, dec, rad=60); ctrl[k] = dict(target=what, ok=bool(got), source=src)
got, src = P.vizier(P.CATS['ElBadry'], 180.0, 0.0, rad=1800); ctrl['ElBadry'] = dict(target='first rows', ok=bool(got), source=src)
s, ssrc = P.simbad(113.6494, 31.8883, 60); ctrl['SIMBAD'] = dict(target='Castor', ok=bool(s), source=ssrc); print(ctrl)
def one(x):
    a, b = pos.get(str(x['star_a'])), pos.get(str(x['star_b']))
    if not a or not b: return dict(id=x['id'], error='position missing')
    mid = ((a[0]+b[0])/2, (a[1]+b[1])/2); sep = float(x.get('pair_numbers', {}).get('sep_arcsec') or 60) if isinstance(x.get('pair_numbers'), dict) else 60
    spots = [('A', a, 15), ('B', b, 15), ('mid', mid, sep/2+15)]
    rec = dict(id=x['id'], lists={}, tables={}, simbad=[])
    for k, c in P.CATS.items():
        if not ctrl[k]['ok']: rec['lists'][k] = 'unmeasured'; continue
        res = []
        for w, (ra, dec), rad in spots:
            g, _ = P.vizier(c, ra, dec, rad=rad)
            if g is None: res = None; break
            if g: rec['tables'].setdefault(k, {})[w] = g
        rec['lists'][k] = 'unmeasured' if res is None else ('listed' if k in rec['tables'] else 'not listed')
    for w, (ra, dec), rad in spots:
        sm, _ = P.simbad(ra, dec, rad)
        for o in (sm or []): rec['simbad'].append(dict(where=w, name=o['main_id'].strip('"'), type=o['otype'].strip('"')))
    return rec
with ThreadPoolExecutor(5) as ex: out = list(ex.map(one, cat))
json.dump(dict(controls=ctrl, results=out), open('data/prior_art.json', 'w'), indent=1)
for k in P.CATS: print(k, collections.Counter(r['lists'].get(k) for r in out))
print('listed anywhere:', [(r['id'], [k for k,v in r['lists'].items() if v=='listed']) for r in out if 'listed' in r['lists'].values()])

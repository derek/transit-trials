"""TTS-0257 s09: is the pair on a published list? WDS, Tokovinin MSC, El-Badry+2021, SB9 (VizieR Harvard; Strasbourg 404) and SIMBAD (Harvard),
around each star (15 arcsec) and the pair's midpoint (20 arcsec; the stars are 15 arcsec apart). Positive controls first (same as TTS-0251)."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pa_lib as P
rows = {r['source_id']: r for r in json.load(open('data/rows.json'))['gaia_source']}
a, b = rows['1114978698362637312'], rows['1114978702659123328']
pos = {'A': (float(a['ra']), float(a['dec'])), 'B': (float(b['ra']), float(b['dec']))}
pos['mid'] = ((pos['A'][0]+pos['B'][0])/2, (pos['A'][1]+pos['B'][1])/2)
ctrl = {}
for k, (ra, dec, what) in {'WDS': (319.7475, 26.5521, 'WDS 21179+2630'), 'MSC': (113.6494, 31.8883, 'Castor'), 'SB9': (113.6494, 31.8883, 'Castor')}.items():
    got, src = P.vizier(P.CATS[k], ra, dec, rad=60); ctrl[k] = dict(target=what, ok=bool(got), source=src)
got, src = P.vizier(P.CATS['ElBadry'], 180.0, 0.0, rad=1800); ctrl['ElBadry'] = dict(target='first rows of the list', ok=bool(got), source=src)
s, ssrc = P.simbad(113.6494, 31.8883, 60); ctrl['SIMBAD'] = dict(target='Castor', ok=bool(s), source=ssrc); print(ctrl)
out = {}
for where, (ra, dec) in pos.items():
    rad = 20 if where == 'mid' else 15; out[where] = {}
    for k, cat in P.CATS.items():
        got, src = P.vizier(cat, ra, dec, rad=rad) if ctrl[k]['ok'] else (None, 'control failed')
        out[where][k] = dict(result='unmeasured' if got is None else ('listed' if got else 'not listed'), tables=got, source=src)
    sm, ssrc = P.simbad(ra, dec, rad); out[where]['SIMBAD'] = dict(result='unmeasured' if sm is None else ('object' if sm else 'nothing'), objects=[dict(name=x['main_id'].strip('"'), type=x['otype'].strip('"')) for x in (sm or [])], source=ssrc)
    print(where, json.dumps({k: (v['result'], v.get('tables') or v.get('objects')) for k, v in out[where].items()}))
json.dump(dict(controls=ctrl, positions=pos, results=out), open('data/prior_art.json', 'w'), indent=1)

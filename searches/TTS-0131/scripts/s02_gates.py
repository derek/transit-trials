"""Frozen single-dip gates (calibration/single_transit_gates_v4.yaml) on every event with SES > 7 of TIC 233683153,
real dips and upside-down bumps alike. The common-mode check (other stars dipping at once) and the asteroid look-up
are not run (cheapest gates first: no event passes the rest), so they stay *unmeasured*. SES cutoffs from
sgates.ses_cutoffs for a 16-star search (the TTS-0128 slice the dip came from) and this star's own null.
   python3 searches/TTS-0131/scripts/s02_gates.py   -> data/gated.json"""
import os, json
from transit import sgates, known
from transit.outcome import jsonable
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(HERE, 'data', 'star.json')))
CAL = sgates.load(4); st = R['star']; kn = R['known']
rows = []
for x in R['metrics']:
    e = x['event']
    knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
    ch = sgates.evaluate(x['m'], e, st, None, knd, None, CAL)
    other = [c for c in ch if c.test not in ('A1', 'SES', 'C4') and c.extra.get('test') != 'single.common_mode']
    rows.append(dict(sign=x['sign'], event=e, checks=[c.as_dict() for c in ch],
                     fails=[c.test for c in ch if c.outcome == 'fail'],
                     unmeasured=[c.test for c in ch if c.outcome == 'unmeasured'],
                     passes_other=all(c.outcome == 'pass' for c in other)))
null = {'short': [], 'long': []}
g = next(g for g in CAL['gates'] if g['id'] == 'SES')
for r in rows:
    if r['sign'] == -1 and r['passes_other']:
        null[sgates.duration_class(g, r['event'][1])].append(r['event'][3])
cuts = sgates.ses_cutoffs(CAL, 16, null)
for r, x in zip(rows, R['metrics']):          # second pass, identical for both signs: SES gate with this search's cutoffs
    e = x['event']
    knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
    ch = sgates.evaluate(x['m'], e, st, None, knd, None, CAL, ses_cuts=cuts)
    r.update(checks=[c.as_dict() for c in ch], fails=[c.test for c in ch if c.outcome == 'fail'],
             unmeasured=[c.test for c in ch if c.outcome == 'unmeasured'])
json.dump(jsonable(dict(cal=CAL['_path'], ses_cutoffs=cuts, own_null=null, rows=rows)),
          open(os.path.join(HERE, 'data', 'gated.json'), 'w'), indent=1)
for r in rows:
    print('real' if r['sign'] == 1 else 'null', [round(v, 3) for v in r['event'][:4]], r['event'][4], 'FAIL', r['fails'], 'UNM', r['unmeasured'])
print('cuts', cuts, 'null', null)

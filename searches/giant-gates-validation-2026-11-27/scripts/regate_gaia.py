"""Re-judge every signal of the Gaia DR3 candidate check (searches/gaia-transit-candidates-2026-11-27) with
giant_gates_v1, real and upside-down, using the measurements already made there (no new photometry).
Same rules as that search's analyse.py: one light curve per star, cutoff = frozen G0_stat (its own null held it),
signals are taken strongest search score first and a signal re-using a kept one's dips is skipped
(pipeline.duplicate_of), and a row the triage marked as re-using a different signal's dips (dup_of) is skipped;
a row marked dup_of its own period is the same signal found by the other search score and is kept.  python3 scripts/regate_gaia.py -> data/gaia_regate.json"""
import sys, os, json, glob
sys.path.insert(0, '/home/user/transit-trial/tools')
import gates
from transit import known, pipeline
GI = gates.load('giant_gates', 1)
G = '/home/user/transit-trial/searches/gaia-transit-candidates-2026-11-27'
RUNS = ['run_spoc', 'run_qlp', 'run_qlp_det_flux', 'run_tesscut']
src = {}
for run in RUNS:
    for f in glob.glob(f'{G}/data/{run}/search_[0-9]*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if 'error' not in r and r['tic'] not in src: src[r['tic']] = run
out = dict(real=[], inverted=[])
kn = {}
for run in RUNS:
    for kind, fn in (('real', 'triage.jsonl'), ('inverted', 'triage_inv.jsonl')):
        rows = [json.loads(l) for l in open(f'{G}/data/{run}/{fn}')]
        rows = sorted([r for r in rows if 'vet' in r and src.get(r['tic']) == run], key=lambda r: -r['peak']['sde'])
        kept = {}
        for r in rows:
            d = r.get('dup_of')
            if d and abs(d / r['vet']['P'] - 1) > 0.003:      # re-uses a different, stronger signal's dips (triage)
                continue
            if pipeline.duplicate_of(r['vet'], kept.get(r['tic'], [])) is not None:
                continue
            kept.setdefault(r['tic'], []).append(r['vet'])
            if kind == 'real' and r['tic'] not in kn:
                kn[r['tic']] = known.for_star(r['tic'])
            k = kn.get(r['tic']) if kind == 'real' else dict(known_periods=[], tce_periods=[])
            V = dict(r['vet'], sde=r['peak']['sde'], search_mode=r['peak']['mode'])
            res = gates.evaluate(V, r['star'], k['tce_periods'], k['known_periods'], GI)
            out[kind].append(dict(tic=r['tic'], P=round(V['P'], 5), sde=round(V['sde'], 1), verdict=res.verdict,
                                  fails=[g for g, o, _, _ in res.outcomes if o == 'fail'],
                                  unmeasured=[g for g, o, _, _ in res.outcomes if o == 'unmeasured'],
                                  rp_re=next((v for g, o, v, _ in res.outcomes if g == 'G3_size'), None)))
summ = {k: dict(signals=len(v), passed=[x for x in v if x['verdict'] == 'PASS']) for k, v in out.items()}
json.dump(dict(summary=summ, **out), open('data/gaia_regate.json', 'w'), indent=1, default=float)
for k, v in summ.items():
    print(k, v['signals'], 'passed:', [(x['tic'], x['P'], x['sde'], round(x['rp_re'], 1)) for x in v['passed']])
from collections import Counter
print('real first fails', Counter(x['fails'][0] if x['fails'] else 'unmeasured:' + ','.join(x['unmeasured']) for x in out['real'] if x['verdict'] != 'PASS').most_common())

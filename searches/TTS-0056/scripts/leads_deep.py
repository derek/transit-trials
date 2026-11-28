"""Deep tests for the two run-1 leads that the current toolkit finds again (docs/METHOD_AUDIT.md finding 10):
TIC 167088080 (0.97995 d) and TIC 289623211 (2.30312 d). Search, cheap gates (periodic_gates_v6), then every deep
test of deep_tests_v6 including the recorded-only held-out check and 20 TRICERATOPS runs. Verdict rows are written
to the shared table; a lead is only called a survivor here, never more (AGENTS.md tier ladder).
   TT_MODEL=<model id> python3 scripts/leads_deep.py  ->  data/leads_deep.json"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates
from transit import data, periodic, pipeline, record
from transit.outcome import jsonable
LEADS = [(167088080, 0.97995), (289623211, 2.30312)]
CAL = gates.load('periodic_gates', 6); DCAL = gates.load('deep_tests', 6)

out = []
rec = record.Recorder(sample='run1-leads-deep-2026-11-27', threshold_version='periodic_gates_v6;deep_tests_v6',
                      model=os.environ['TT_MODEL'])
for tic, P in LEADS:
    t0 = time.time(); e = dict(tic=tic, P_lead=P)
    try:
        L = data.load(tic); st = data.star(tic)
        res = periodic.search(L, st)
        cands = pipeline.candidate_rows(pipeline.triage_star(dict(tic=tic, peaks=res['peaks']), CAL))
        hit = [r for r in cands if abs(r['vet']['P'] / P - 1) < 0.003]
        if not hit:
            e['overall'] = ('unmeasured', 'signal not found at the lead period'); rec.unmeasured(tic, 'verdict', e['overall'][1])
        else:
            r = hit[0]; V = r['vet']; sid = f"P={V['P']:.5f}d"
            e.update(vet=V, cheap=r['verdict'], n_modes=r['n_modes'])
            g = gates.evaluate(V, st, [], [], CAL); rec.periodic(tic, sid, g)
            if r['verdict'] != 'PASS':
                e['overall'] = ('fail', r['verdict'])
            else:
                ch, det = pipeline.deep_periodic(tic, V, DCAL, run_triceratops='survivors', L=L, st=st)
                rec.checks(tic, sid, ch)
                e['checks'] = [dict(test=c.test, outcome=c.outcome, value=c.value, reason=c.reason, extra=c.extra) for c in ch]
                e['detail'] = det; e['overall'] = pipeline.overall(ch, DCAL)
            rec.verdict(tic, sid, 'info' if e['overall'][0] == 'pass' else e['overall'][0],
                        f"run-1 lead, deep tests: {e['overall'][0]} ({e['overall'][1]}); stays a lead until reviewed")
    except Exception as ex:
        e['error'] = f'{type(ex).__name__}: {ex}'[:400]; rec.unmeasured(tic, 'verdict', e['error'])
    e['seconds'] = round(time.time() - t0); out.append(e)
    json.dump(jsonable(out), open(os.path.join(HERE, '..', 'data', 'leads_deep.json'), 'w'), indent=1, default=str)
    print(tic, e.get('overall'), e.get('error'), e['seconds'], 's', flush=True)
rec.flush()

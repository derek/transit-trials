"""Write the re-vet results to the shared verdicts table (one run per data kind), mark the old flatness rows
superseded, and record the upside-down signal that now passes every gate as a null survivor."""
import sys, json, pandas as pd
TT = '/home/user/transit-trials'
sys.path.insert(0, TT + '/tools')
from transit import record
from gates import Result
MODEL = 'claude-opus-5-5'
SRC = 'searches/TTS-0088'
SKIP = {'G0b_known', 'G0b_tce'}      # catalogue checks were not re-run here (they passed when each search ran)
recs = {}
def rec(kind, legacy):
    k = (kind, legacy)
    if k not in recs:
        recs[k] = record.Recorder(sample='revet-flatness-v7' + ('-legacy' if legacy else ''),
                                  threshold_version='periodic_gates_v7 (each search\'s own score cutoff; catalogue checks not re-run)'
                                  + ('; legacy run 2/3 scores not comparable, G0_stat information only' if legacy else ''),
                                  model=MODEL, data_kind=kind, source=SRC)
    return recs[k]
n = 0
for fn, legacy in [('remeasured.jsonl', False), ('legacy_out.jsonl', True)]:
    for l in open(fn):
        r = json.loads(l); kind = 'inverted' if r['invert'] else 'real'; R = rec(kind, legacy)
        tic = r['tic']
        if 'error' in r:
            P = float(r['key'].split('#')[-1]); sid = f'P={P:.5f}d'
            R.unmeasured(tic, 'vet.oot_chi2', f"re-vet: {r['error'][:120]} (QLP-only star; the toolkit reads TESS-SPOC only)", signal_id=sid)
            R.verdict(tic, sid, 'unmeasured', 're-vet with periodic_gates_v7 not measured: no TESS-SPOC light curve'); n += 1; continue
        V = r['vet']; sid = f"P={V['P']:.5f}d"
        oc = [tuple(o) for o in r['outcomes'] if o[0] not in SKIP]
        if legacy:
            oc = [(g, 'info' if g == 'G0_stat' else o, v, c) for g, o, v, c in oc]
        R.periodic(tic, sid, Result('x', oc))
        bad = [g for g, o, _, _ in oc if o not in ('pass', 'info')]
        if not bad and r['invert']:
            R.null_survivor(tic, sid, sde=V.get('sde'), mode=V.get('search_mode') or '')
        elif not bad:
            R.verdict(tic, sid, 'info', 'passes every re-measured gate: lead for full vetting')
        else:
            R.verdict(tic, sid, 'fail', f"re-vet with periodic_gates_v7 and current cleaning (TTS-0088): fails {', '.join(bad)}")
        n += 1
for R in recs.values(): print(R.run.run_id); R.flush()
print(n, 'signals recorded')
# supersede the old flatness rows of the re-vetted signals (per run and star)
O = pd.read_csv('oot_signals.csv')
O = O[(O.oot == 'fail') & O.others_fail.isna() & O.others_unm.isna() & ~O.source.fillna('').str.contains('heartbeat|TTS-0057|vetting-tests')]
vd = recs[('real', False)].vd
pairs = sorted(set(zip(O.run_id, O.tic)))
for run_id, tic in pairs:
    vd.supersede('flatness gate G1_oot replaced (periodic_gates_v7, PR #250); signal re-measured and judged again in run(s) '
                 + ', '.join(R.run.run_id for R in recs.values()) + ' (searches/TTS-0088)',
                 run_id=run_id, test='vet.oot_chi2', by='claude-opus-5-5 (TTS-0088)', star=int(tic))
print(len(pairs), 'run/star flatness rows marked superseded')

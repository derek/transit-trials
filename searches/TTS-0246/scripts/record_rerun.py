"""TTS-0246: verdict rows for the re-run of old flatness-only (G1_oot) discards on DIPLO 0.15.0 / periodic_gates_v11.
TTS-0246 (re-run of TTS-0088 revet-flatness-v7 slice 3 (stars 41-60 in file order); copied from TTS-0222). One row per old signal and periodic gate, measured at the old period on the new search (strongest vetted peak within 1%
of the old period, or 1/2, 2x), plus a verdict row. Same Recorder as analyse.py; screened/null rows come from analyse.py --record.
  TT_MODEL=<id> python3 scripts/record_rerun.py   (run from the search folder; writes data/old_vs_new.csv)"""
import json, os, sys
import pandas as pd
from transit import record
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as VD
T = [json.loads(l) for l in open('work/run/triage.jsonl')]
old = pd.read_csv('data/old_signals.csv')
rec = record.Recorder('rerun-g1oot-revet-flatness-v7-s4', 'periodic_gates_v11 (cutoffs from pipeline.null_cutoffs on this sample)',
                      os.environ['TT_MODEL'], data_kind='real', source='searches/TTS-0246', vd=VD)
out = []
# TTS-0246: no neighbour-light case in this slice (TTS-0218 had one; kept the hook).
NEIGHBOUR = {}
LISTED = {410153553: 'already listed: TOI 136.01 and NASA confirmed planet of LHS 3844, tools/prefilter.py data/prefilter.csv',
          467119250: 'already listed: NASA confirmed planets of G 192-15, tools/prefilter.py data/prefilter.csv'}
for _, o in old.iterrows():
    P = float(o.signal_id[2:-1]); best = None
    for r in T:
        if r['tic'] != o.tic or 'vet' not in r: continue
        for f in (1, 0.5, 2):
            if abs(r['vet']['P'] / (P * f) - 1) < 0.01 and (best is None or r['vet']['sde'] > best['vet']['sde']): best = r
    row = dict(tic=o.tic, old_search=o.search, old_signal=o.signal_id, old_gates=o.threshold_version.split(' ')[0],
               old_oot_chi2=round(o.value, 2), old_verdict='fail (only G1_oot)')
    sid = o.signal_id
    if o.tic in LISTED:  # TTS-0246: pre-filter found the star on a published list; not searched again (runbook section 2)
        rec.verdict(o.tic, sid, 'unmeasured', LISTED[o.tic])
        row.update(new_verdict='not searched: ' + LISTED[o.tic]); out.append(row); continue
    if best is None:
        rec.verdict(o.tic, sid, 'unmeasured', 'old period not among the vetted peaks of the DIPLO 0.15.0 re-run (not found again, or found but not vetted)')
        row.update(new_verdict='unmeasured'); out.append(row); continue
    v = best['vet']; bad = [g[0] for g in best['outcomes'] if g[1] != 'pass']
    for gid, oc, val, c in best['outcomes']:
        t = record.PERIODIC_TEST.get(gid)
        if t is None: continue
        val = val if isinstance(val, (int, float)) else None
        if oc == 'pass' and val is None and c not in (None, '', 'DISABLED'): oc = 'info'
        rec.run.add(o.tic, t, oc, value=val, threshold=str(c), signal_id=sid)
    oot = next(g for g in best['outcomes'] if g[0] == 'G1_oot')
    if o.tic in NEIGHBOUR:
        rec.run.add(o.tic, 'pixel.host', 'fail', value=98.7, threshold='SPOC dicco_msky 98.7+-2.5 arcsec; EB at 99.4 arcsec', signal_id=sid)
        rec.verdict(o.tic, sid, NEIGHBOUR[o.tic][0], f"re-run on DIPLO 0.15.0 / periodic_gates_v11: cheap tests pass except G0b_tce; {NEIGHBOUR[o.tic][1]}")
        bad = bad + ['neighbour EB (SPOC centroid)']
    else:
        if not bad:  # passed every cheap test: a pass of the cheap gates only (deep tests ruled it out, data/deep_TIC.jsonl)
            rec.verdict(o.tic, sid, 'pass', 're-run on DIPLO 0.15.0 / periodic_gates_v11: passed every cheap gate; deep tests (shape) then ruled it out')
        else:
            rec.verdict(o.tic, sid, 'fail' if any(g[1] == 'fail' for g in best['outcomes']) else 'unmeasured',
                        f"re-run on DIPLO 0.15.0 / periodic_gates_v11: fails {', '.join(bad)}")
    row.update(new_P=round(v['P'], 5), new_sde=round(v['sde'], 1), new_mode=v['search_mode'], new_depth_ppm=round(v.get('depth', 0) * 1e6),
               new_oot_chi2=round(oot[2], 2), new_fails=' '.join(bad), new_verdict='fail' if bad else 'pass cheap tests; ruled out by deep tests (shape)')
    out.append(row)
pd.DataFrame(out).to_csv('data/old_vs_new.csv', index=False)
print(rec.flush())
print(pd.DataFrame(out).to_string())

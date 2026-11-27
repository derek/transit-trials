"""Verdict rows for the 24 fake heartbeats (search.injection_recovery). TT_MODEL=<id> python3 record_inject.py injections.jsonl"""
import sys, os, json, subprocess
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sha = subprocess.run(['git', '-C', '/home/user/transit-trial', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
NA = ('G3_size', 'G4_dur', 'G0b_known', 'G0b_tce')
run = vd.Run(sample='heartbeat-af-south-cvz', threshold_version='periodic_gates_v6 minus G3_size/G4_dur/G0b',
             code_version=f"transit-trial@{sha} model={os.environ['TT_MODEL']}", data_kind='injected', source='searches/heartbeat-stars-2026-11-27')
for l in open(sys.argv[1]):
    r = json.loads(l)
    sid = f"fake heartbeat P={r['P']:.3f}d amp={r['amp']*1e6:.0f}ppm e={r['e']:.2f}"
    if 'error' in r:
        run.add(r['tic'], 'search.injection_recovery', 'unmeasured', reason=r['error'][:200], signal_id=sid); continue
    if not r['found']:
        run.add(r['tic'], 'search.injection_recovery', 'fail', value=0.0, threshold='found at P, 2P or P/2', reason='not found', signal_id=sid); continue
    ok = all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0') and o[0] not in NA)
    run.add(r['tic'], 'search.injection_recovery', 'pass' if ok else 'fail', value=float(r['sde']), threshold='found and passes gates',
            reason='found; passes gates' if ok else f"found (SDE {r['sde']:.0f}) but fails {r['first_fail']}", signal_id=sid)
print(run.flush())

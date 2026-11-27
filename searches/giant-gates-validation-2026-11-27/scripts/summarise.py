"""numbers.json for the giant-gate validation, from the raw files only.
   TT_MODEL=<id> python3 scripts/summarise.py [--record]"""
import json, os, sys
from collections import Counter
sys.path.insert(0, '/home/user/transit-trial/tools')
rows = [json.loads(l) for l in open('data/answer_key.jsonl')]
ok = [r for r in rows if 'error' not in r]
g = lambda grp, k, v: sum(1 for r in ok if r['group'] == grp and r[k] == v)
R = json.load(open('data/gaia_regate.json'))
nums = dict(
    answer_key=dict(source='data/answer_key.jsonl', planets=sum(r['group'] == 'planet' for r in ok), fps=sum(r['group'] == 'fp' for r in ok),
                    skipped_no_light_curve=len(rows) - len(ok),
                    giant_v1_planets_kept=g('planet', 'giant', 'pass'), giant_v1_fps_caught=g('fp', 'giant', 'fail'),
                    giant_v1_planets_unmeasured=g('planet', 'giant', 'unmeasured'), giant_v1_fps_unmeasured=g('fp', 'giant', 'unmeasured'),
                    v6_planets_kept=g('planet', 'v6', 'pass'), v6_fps_caught=g('fp', 'v6', 'fail'),
                    planet_first_fail=dict(Counter(r['first_fail_giant'] for r in ok if r['group'] == 'planet' and r['giant'] != 'pass')),
                    fp_first_fail=dict(Counter(r['first_fail_giant'] for r in ok if r['group'] == 'fp' and r['giant'] != 'pass')),
                    fps_passing=[dict(toi=r['toi'], tic=r['tic'], comment=r['comment']) for r in ok if r['group'] == 'fp' and r['giant'] == 'pass']),
    gaia_regate=dict(source='data/gaia_regate.json', real_signals=R['summary']['real']['signals'], real_passed=R['summary']['real']['passed'],
                     null_signals=R['summary']['inverted']['signals'], null_passed=len(R['summary']['inverted']['passed'])))
json.dump(nums, open('numbers.json', 'w'), indent=1)
print(json.dumps({k: {a: b for a, b in v.items() if a not in ('fps_passing',)} for k, v in nums.items()}, indent=1))
if '--record' in sys.argv:
    from transit import record
    rec = record.Recorder('gaia-dr3-transit-candidates-giant-regate', 'giant_gates_v1', os.environ['TT_MODEL'], data_kind='real',
                          source='searches/giant-gates-validation-2026-11-27')
    for x in R['real']:
        if x['verdict'] == 'PASS':
            rec.verdict(x['tic'], f"P={x['P']:.5f}d", 'pass', 'passed every giant_gates_v1 cheap gate (8-22.4 Re); deep tests in searches/gaia-transit-candidates-2026-11-27/data/deep_info')
    print(rec.flush())

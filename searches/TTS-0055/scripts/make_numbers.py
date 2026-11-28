"""Numbers quoted in ../README.md, recomputed from the stored measurements (never typed in by hand).
   python3 scripts/make_numbers.py  ->  numbers.json, provenance.json"""
import sys, os, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates, provenance
import scorecard as sc

cal = gates.load('periodic_gates', 6)
dev = sc.small_answer_key(cal)
first = collections.Counter(); slipped = []; jumped = collections.Counter(); n = collections.Counter()
for r in sc._jsonl(sc.SMALL_KEY):
    n[r['group']] += 1
    if not sc.dev_half(r['tic']):
        continue
    if r.get('alias_jump'):
        jumped[r['group']] += 1; continue
    o = [(g, x) for g, x, _, _ in gates.evaluate(r['V'], r['star'], [], [], cal).outcomes
         if g not in sc.KNOWN_GATES + ('G0_stat',)]
    bad = [g for g, x in o if x != 'pass']
    if r['group'] == 'planet' and bad:
        first[f'{bad[0]} ({dict(o)[bad[0]]})'] += 1
    if r['group'] == 'fp' and not any(x == 'fail' for _, x in o):
        slipped.append(dict(toi=r['toi'], tic=r['tic'], comment=r['comment']))
nulls, n_null = sc.replay_pooled_null(cal)
out = dict(gate_file='periodic_gates_v6', answer_key_rows=dict(n), development_half=dev,
           planets_kept_range=sc.wilson(dev['kept'], dev['n_planets']),
           fps_caught_range=sc.wilson(dev['caught'], dev['n_fps']),
           measurement_left_toi_period=dict(jumped), first_failure_of_lost_planets=dict(first.most_common()),
           false_positives_not_caught=slipped,
           pooled_null=dict(false_alarms=nulls, vetted_upside_down_signals=n_null, searches=sc.POOLED_NULL),
           summary=json.load(open(os.path.join(HERE, '..', 'data', 'answer_key_small_summary.json'))))
json.dump(out, open(os.path.join(HERE, '..', 'numbers.json'), 'w'), indent=1, default=str)
os.chdir(ROOT)                                            # so provenance.json holds paths inside the repository
provenance.write(os.path.relpath(os.path.join(HERE, '..'), ROOT), inputs=[os.path.relpath(sc.SMALL_KEY, ROOT)],
                 calibration=['calibration/periodic_gates_v6.yaml'],
                 model=os.environ.get('TT_MODEL'), extra=dict(sample='TTS-0055'))
print(json.dumps({k: v for k, v in out.items() if k != 'false_positives_not_caught'}, indent=1, default=str))

#!/usr/bin/env python3
"""Deep-tier false-positive line (docs/DEEP_FP_LINE.md, design 5 Dec 2026).

Takes the settled false positives of the small answer key (development half only) that pass every cheap gate, runs
the deep tests on each at its TOI period as a real survivor would be, and counts how many the deep tests catch.

  python3 tools/deep_fp_line.py list                          # the stars in scope
  python3 tools/deep_fp_line.py run --shard K N --out DIR     # run shard K of N (resumable, one JSON per star)
  python3 tools/deep_fp_line.py score DIR [DIR ...]           # merge shard folders and print the line

Order: the cheap deep tests first (TRICERATOPS off); TRICERATOPS only on stars that no kill test ruled out, and only
while time remains (--budget-min), the rest are recorded as 'unmeasured', never as caught or passed.
Buckets: caught (a kill test failed), let_through_validated (every kill test passed and FPP validates),
let_through_unvalidated (kill tests passed, FPP does not validate), unmeasured (a kill test could not be measured
and none failed, or TRICERATOPS did not run). Unmeasured is never a pass and never caught.
Nothing goes to the verdicts table. Needs the same install as scorecard.py --deep."""
import argparse, glob, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scorecard as sc          # noqa: E402
import gates                    # noqa: E402


def in_scope():
    """Development-half settled false positives with a measurement at the TOI period that pass every cheap gate."""
    cal = sc.current_periodic_cal()
    out = []
    for r in sc._jsonl(sc.SMALL_KEY):
        if 'V' not in r or r['group'] != 'fp' or not sc.dev_half(r['tic']) or r.get('alias_jump'):
            continue
        o = [x for g, x, _, _ in gates.evaluate(r['V'], r['star'], [], [], cal).outcomes if g not in sc.KNOWN_GATES + ('G0_stat',)]
        if not any(x == 'fail' for x in o):
            out.append(r)
    return sorted(out, key=lambda r: int(r['tic']))


def classify(checks, dcal):
    """caught / let_through_validated / let_through_unvalidated / unmeasured from deep-test checks."""
    from transit import pipeline
    kill = set(dcal['kill_tests'])
    by = {c.test: c for c in checks}
    k = [by[t] for t in kill if t in by]
    if any(c.outcome == 'fail' for c in k):
        return 'caught', '; '.join(c.test for c in k if c.outcome == 'fail')
    if any(c.outcome == 'unmeasured' for c in k) or len(k) < len(kill):
        return 'unmeasured', 'not measured: ' + ', '.join(sorted(kill - {c.test for c in k if c.outcome != 'unmeasured'}))
    fpp = by.get('fpp.triceratops')
    if fpp is None or fpp.outcome == 'unmeasured':
        return 'unmeasured', 'TRICERATOPS not measured'
    return ('let_through_validated', 'FPP validates') if fpp.outcome == 'pass' else ('let_through_unvalidated', f'FPP {fpp.value}')


def run(shard, out, budget_min):
    import yaml
    from transit import pipeline, config, paths
    os.makedirs(out, exist_ok=True)
    k, n = shard
    mine = [r for i, r in enumerate(in_scope()) if i % n == k]
    with open(paths.cal_path(config.load('full').deep_cutoffs)) as fh:
        dcal = yaml.safe_load(fh)
    t_start = time.time()
    pending = []
    for r in mine:                                               # phase 1: cheap deep tests, TRICERATOPS off
        path = os.path.join(out, f"{r['tic']}.json")
        if os.path.exists(path):
            continue
        try:
            checks, det = pipeline.deep_periodic(int(r['tic']), r['V'], dcal, run_triceratops=False)
            cls, why = classify(checks, dcal)
            rec = dict(tic=r['tic'], toi=r['toi'], phase=1, cls=cls, why=why,
                       checks=[dict(test=c.test, outcome=c.outcome, value=c.value if isinstance(c.value, (int, float, str, type(None))) else str(c.value)) for c in checks])
        except Exception as e:                                   # an outage or crash is unmeasured, never a pass
            rec = dict(tic=r['tic'], toi=r['toi'], phase=1, cls='unmeasured', why='error: ' + repr(e)[:200], checks=[])
        json.dump(rec, open(path, 'w'))
    for r in mine:                                               # phase 2: TRICERATOPS on stars no kill test stopped
        path = os.path.join(out, f"{r['tic']}.json")
        rec = json.load(open(path))
        if rec['phase'] == 2 or rec['cls'] in ('caught',) or rec['why'].startswith('error'):
            continue
        if time.time() - t_start > budget_min * 60:
            rec.update(cls='unmeasured', why='TRICERATOPS skipped: time budget used up', phase=2)
        else:
            try:
                checks, det = pipeline.deep_periodic(int(r['tic']), r['V'], dcal, run_triceratops=True)
                cls, why = classify(checks, dcal)
                rec.update(phase=2, cls=cls, why=why)
            except Exception as e:
                rec.update(phase=2, cls='unmeasured', why='error: ' + repr(e)[:200])
        json.dump(rec, open(path, 'w'))


def score(dirs):
    recs = {}
    for d in dirs:
        for p in glob.glob(os.path.join(d, '*.json')):
            r = json.load(open(p)); recs[r['tic']] = r
    n_scope = len(in_scope())
    cnt = {k: sum(r['cls'] == k for r in recs.values())
           for k in ('caught', 'let_through_validated', 'let_through_unvalidated', 'unmeasured')}
    cnt['not_run'] = n_scope - len(recs)
    lo, hi = sc.wilson(cnt['caught'], n_scope)
    print(f"deep_small_fps_caught {cnt['caught']} of {n_scope} (95% range {100 * lo:.0f}-{100 * hi:.0f}%)")
    print(json.dumps(cnt))
    for t, r in sorted(recs.items()):
        print(f"| {t} | {r['toi']} | {r['cls']} | {r['why']} |")
    return cnt


def main(argv=None):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list')
    r = sub.add_parser('run'); r.add_argument('--shard', nargs=2, type=int, default=[0, 1]); r.add_argument('--out', required=True)
    r.add_argument('--budget-min', type=float, default=300.0)
    s = sub.add_parser('score'); s.add_argument('dirs', nargs='+')
    a = ap.parse_args(argv)
    if a.cmd == 'list':
        for r in in_scope():
            print(r['tic'], r['toi'], r['P'])
    elif a.cmd == 'run':
        run(tuple(a.shard), a.out, a.budget_min)
    else:
        score(a.dirs)


if __name__ == '__main__':
    main()

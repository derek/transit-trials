"""Fresh blind set B (TTS-0199): calls for the exposure-time fix, both lines in ONE environment (DIPLO 0.10.0).
Before = deep_tests_v12 (quick@7: sectors 14-26 taken as 10 minutes); after = deep_tests_v13 (quick@8: 30 minutes).
Cheap gates are identical for both (periodic_gates_v10, giant gates v2 (the newest shipped) by size, G0_stat/G0b_known/G0b_tce/G1_mirror left out,
TOI period given); a star that fails or cannot be measured there gets the same call for both and no deep run. Every
other star gets pipeline.deep_periodic (no TRICERATOPS) twice, once per cutoff file, from the same loaded data.
Calls: kept = deep tests pass; ruled_out = any kill/rule-out test fails; not_settled = anything unmeasured or a crash.
    python run_grade.py OUTDIR SHARD NSHARDS
Follow-up (plan mark 4): GRADE_IDS=FB2-002,... GRADE_TRICERATOPS=1 runs TRICERATOPS too (repeated runs, as the deep cutoff file says).
Reads only sample.csv (no labels, no strata). Never opens the sealed key.
"""
import csv, json, math, os, sys, time
SKIP = ('G0_stat', 'G0b_known', 'G0b_tce', 'G1_mirror')
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.environ.get('GRADE_SAMPLE') or os.path.join(HERE, '..', '..', 'data', 'sample.csv')
LINES = {'before': 'deep_tests_v12.yaml', 'after': 'deep_tests_v13.yaml'}


def cheap_call(V, st):
    import gates
    P = gates.load('periodic_gates', 10); G = gates.load('giant_gates', 2)
    g = gates.evaluate(V, st, [], [], P)
    lo, hi = next(x['cut'] for x in G['gates'] if x['id'] == 'G3_size')
    rp = next((v for gid, o, v, _ in g.outcomes if gid == 'G3_size'), None)
    if isinstance(rp, (int, float)) and math.isfinite(rp) and lo <= rp <= hi:
        g = gates.evaluate(V, st, [], [], G)
    oc = [o for o in g.outcomes if o[0] not in SKIP]
    first = next((o for o in oc if o[1] != 'pass'), None)
    if any(o[1] == 'fail' for o in oc):
        return 'ruled_out', next(o[0] for o in oc if o[1] == 'fail')
    if first is not None:
        return 'not_settled', first[0]
    return 'kept', ''


def one(s):
    import yaml
    from transit import cli, data, periodic, pipeline, vet
    out = dict(blind_id=s['blind_id'])
    try:
        tic = int(s['tic'])
        L = data.load(tic); st = data.star(tic)
        prepped = periodic.prep(L, star=st)
        mirror = periodic.prep(L, invert=True, star=st)
        V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'), prepped=prepped, mirror=mirror)
        c, why = cheap_call(V, st)
        out['n_sectors_14_26'] = int(sum(1 for x in set(int(q) for q in L['s']) if 14 <= x <= 26))
        if c != 'kept':
            for k in LINES:
                out[k] = dict(call=c, first_failed_gate=why, holdout='not_run', tests={})
            return out
        for k, fn in LINES.items():
            try:
                with open(cli.cal_path(fn)) as fh:
                    dcal = yaml.safe_load(fh)
                checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=bool(os.environ.get('GRADE_TRICERATOPS')), L=L, st=st)
                verdict, reason = pipeline.overall(checks, dcal)
                tests = {x.test: x.outcome for x in checks}
                ho = next((x.outcome for x in checks if 'holdout' in x.test), None)
                call = dict(call={'pass': 'kept', 'fail': 'ruled_out', 'unmeasured': 'not_settled'}[verdict],
                            first_failed_gate='' if verdict == 'pass' else reason[:200])
                call['holdout'] = {'pass': 'pass', 'fail': 'fail', 'unmeasured': 'not_measured'}.get(ho, 'not_run')
                call['tests'] = tests
                tri = next((x for x in checks if x.test == 'fpp.triceratops'), None)
                if tri is not None:
                    call['triceratops'] = dict(outcome=tri.outcome, fpp=tri.value, reason=(tri.reason or '')[:200],
                                               exposure_seconds=((tri.extra or {}).get('inputs') or {}).get('exposure_seconds'))
                out[k] = call
            except Exception as e:
                out[k] = dict(call='not_settled', first_failed_gate=f'unmeasured: {type(e).__name__}: {e}'[:200], holdout='not_run', tests={})
    except Exception as e:
        err = f'unmeasured: {type(e).__name__}: {e}'[:200]
        for k in LINES:
            out[k] = dict(call='not_settled', first_failed_gate=err, holdout='not_run', tests={})
    return out


if __name__ == '__main__':
    od, shard, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(od, exist_ok=True)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
    import shard_plan   # stars dealt by expected cost, not position (tools/shard_plan.py)
    S = shard_plan.pick(list(csv.DictReader(open(SAMPLE))), shard, n)
    if os.environ.get('GRADE_IDS'):                     # the TRICERATOPS follow-up: only these blind ids (plan mark 4)
        keep = set(os.environ['GRADE_IDS'].split(','))
        S = [r for r in csv.DictReader(open(SAMPLE)) if r['blind_id'] in keep][shard::n]
    rows = []
    for s in S:
        t0 = time.time()
        r = one(s); r['seconds'] = round(time.time() - t0, 1); rows.append(r)
        print(time.strftime('%H:%M:%S'), s['blind_id'], r['before']['call'], r['after']['call'], r['seconds'], flush=True)
        json.dump(rows, open(os.path.join(od, f'raw_{shard}.json'), 'w'))
    print('done', len(rows))

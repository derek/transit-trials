"""Fresh blind set C (TTS-0209), given mode: calls for DIPLO's Silhouette change (a shape test that cannot tell),
plan plans/plan_silhouette_given.md.

One environment (DIPLO from the Silhouette branch). Each star is measured ONCE: the TOI period and duration go to
vet.measure (mode given), the quick gates run (giant-sized signals by giant_gates_v2, as in sets A and B), and a star
that passes them gets the deep tests once, under the AFTER config's cutoff file. The two lines then differ in one
thing only, how a shape test that cannot tell is read:
  before: the shape check as the BEFORE config's cutoff file reads the same shape fit (fit.shape_check), every
          other check identical;
  after:  the checks as the AFTER config made them (fit.shape_settle applied inside pipeline.deep_periodic).
The runner refuses to write a star whose two cutoff files differ in anything but the shape rule (declared in the plan).
    python run_grade.py OUTDIR SHARD NSHARDS
Reads only sample.csv (no labels, no strata). Never opens the sealed key.
"""
import csv, json, math, os, sys, time, traceback

BEFORE = os.environ.get('GRADE_BEFORE', 'quick@9')
AFTER = os.environ.get('GRADE_AFTER', 'quick@10')
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.environ.get('GRADE_SAMPLE') or os.path.join(HERE, '..', '..', 'data', 'sample.csv')
GIVEN_SKIP = ('G0_stat', 'G0b_known', 'G0b_tce', 'G1_mirror')
CALL = {'pass': 'kept', 'fail': 'ruled_out', 'unmeasured': 'not_settled'}
DOC_KEYS = {'version', 'status', 'motivated_by', 'evidence', 'note_on_numbering'}


def cals():
    import yaml
    from transit import cli, config as C
    b, a = C.load(BEFORE), C.load(AFTER)
    if b.periodic_cutoffs != a.periodic_cutoffs:
        sys.exit('the two configs must share their quick-gate file: this grade changes only the shape rule')
    db, da = (yaml.safe_load(open(cli.cal_path(c.deep_cutoffs))) for c in (b, a))
    diff = {k for k in set(db) | set(da) if db.get(k) != da.get(k) and k not in DOC_KEYS and not k.startswith('changes_')}
    if diff != {'shape'} or {k: v for k, v in da['shape'].items() if k != 'cannot_tell'} != db['shape']:
        sys.exit(f'the two deep cutoff files must differ only in shape.cannot_tell; they differ in {sorted(diff)}')
    return a, db, da


def cheap_ok(outcomes):
    oc = [o for o in outcomes if o[0] not in GIVEN_SKIP]
    fail = next((o[0] for o in oc if o[1] == 'fail'), None)
    if fail:
        return 'ruled_out', fail
    other = next((o[0] for o in oc if o[1] != 'pass'), None)
    return ('not_settled', other) if other else ('kept', '')


def one(s, cfg, db, da):
    import gates
    from transit import data, fit, periodic, pipeline, vet
    tic = int(s['tic'])
    L = data.load(tic); st = data.star(tic)
    src = L.get('source', 'tess-spoc')
    cal = gates.load(*cfg.periodic_cutoffs)
    G = gates.load('giant_gates', 2)
    prepped = periodic.prep(L, star=st)
    mirror = periodic.prep(L, invert=True, star=st)
    V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'), prepped=prepped, mirror=mirror)
    g = gates.evaluate(V, st, [], [], cal)
    lo, hi = next(x['cut'] for x in G['gates'] if x['id'] == 'G3_size')
    rp = next((v for gid, o, v, _ in g.outcomes if gid == 'G3_size'), None)
    if isinstance(rp, (int, float)) and math.isfinite(rp) and lo <= rp <= hi:
        g = gates.evaluate(V, st, [], [], G)
    c, why = cheap_ok(g.outcomes)
    if c != 'kept':
        same = dict(call=c, first_failed_gate=why, holdout='not_run', shape='not_run')
        return dict(before=same, after=dict(same), lc_source=src)
    checks, det = pipeline.deep_periodic(tic, V, da, run_triceratops=False, L=L, st=st)
    old_shape = fit.shape_check(det.get('shape'), db)
    before = [old_shape if x.test == 'shape.radius_ratio' else x for x in checks]
    new_shape = next(x for x in checks if x.test == 'shape.radius_ratio')
    out = {}
    for line, cc, dcal, sh in (('before', before, db, old_shape), ('after', checks, da, new_shape)):
        verdict, reason = pipeline.overall(cc, dcal)
        ho = next((x.outcome for x in cc if 'holdout' in x.test), None)
        out[line] = dict(call=CALL[verdict], first_failed_gate='' if verdict == 'pass' else str(reason)[:200],
                         holdout={'pass': 'pass', 'fail': 'fail', 'unmeasured': 'not_measured'}.get(ho, 'not_run'),
                         shape=sh.outcome, tests={x.test: x.outcome for x in cc})
    ex = new_shape.extra if isinstance(new_shape.extra, dict) else {}
    out['after']['shape_cannot_tell'] = bool(ex.get('cannot_tell'))
    out['after']['second_star_possible_why'] = list(ex.get('possible_host_why') or [])
    out['lc_source'] = src
    return out


def unmeasured(e):
    u = dict(call='not_settled', first_failed_gate=f'unmeasured: {type(e).__name__}: {e}'[:200], holdout='not_run', shape='not_run')
    return dict(before=u, after=dict(u), lc_source='none')


if __name__ == '__main__':
    od, shard, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(od, exist_ok=True)
    cfg, db, da = cals()
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
    import shard_plan   # stars dealt by expected cost, not position (tools/shard_plan.py)
    S = shard_plan.pick(list(csv.DictReader(open(SAMPLE))), shard, n)
    rows = []
    for s in S:
        t0 = time.time()
        try:
            r = one(s, cfg, db, da)
        except Exception as e:                       # a crash, an outage, a star with no light curve: never a pass
            r = unmeasured(e); r['tb'] = traceback.format_exc()[-600:]
        r['blind_id'] = s['blind_id']; r['seconds'] = round(time.time() - t0, 1); rows.append(r)
        print(time.strftime('%H:%M:%S'), s['blind_id'], r['before']['call'], r['after']['call'], r['seconds'], flush=True)
        json.dump(rows, open(os.path.join(od, f'raw_{shard}.json'), 'w'), default=str)
    print('done', len(rows))

"""Fresh blind set D (TTS-0228): calls for DIPLO release Peel (each weaker signal tested with the stronger ones taken
out), plan plans/plan_peel_multi.md. Both lines in ONE environment (DIPLO from the Peel branch): before = config BEFORE
(one search pass, every signal tested with the others left in), after = config AFTER (the same cutoffs plus the
periodic file's `peel` block).

Modes: search (headline) and given (secondary). Peel acts in the search, so each line runs its OWN search, real and
upside down (the periodic cutoff file sets the search's switches when it is loaded). Calls: kept / ruled_out /
not_settled, as the plan says.
    python run_grade.py OUTDIR SHARD NSHARDS
Reads only sample.csv (no labels, no groups, no strata). Never opens the sealed key.
"""
import csv, json, os, sys, time, traceback

BEFORE = os.environ['GRADE_BEFORE']
AFTER = os.environ['GRADE_AFTER']
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.environ.get('GRADE_SAMPLE') or os.path.join(HERE, '..', '..', 'data', 'sample.csv')
TOL = 0.01
NOVELTY = ('G0b_known', 'G0b_tce')
GIVEN_SKIP = NOVELTY + ('G0_stat', 'G1_mirror')    # a handed-over period has no search score to compare upside down
NO_LISTS = dict(tce_periods=[], known_periods=[])
RANK = {'kept': 0, 'ruled_out': 1, 'not_settled': 2}


def lists(ref):
    """(config, periodic list, giant list or None, deep cutoffs) for a config reference, as cli.run loads them.
    Loading the periodic list LAST sets the search's switches (cleaning, mirror, peel) for this line."""
    import gates, yaml
    from transit import cli, config as C
    cfg = C.load(ref)
    giant = gates.load(*cfg.giant_cutoffs) if getattr(cfg, 'giant_cutoffs', None) else None
    cal = gates.load(*cfg.periodic_cutoffs)
    return cfg, cal, giant, yaml.safe_load(open(cli.cal_path(cfg.deep_cutoffs)))


def cheap_ok(outcomes, skip):
    oc = [o for o in outcomes if o[0] not in skip]
    fail = next((o[0] for o in oc if o[1] == 'fail'), None)
    if fail:
        return 'ruled_out', fail
    other = next((o[0] for o in oc if o[1] != 'pass'), None)
    return ('not_settled', other) if other else ('kept', '')


_DEEP = {}


def deep_call(tic, V, dcal, L, st):
    """Deep tests (no TRICERATOPS) for one measured signal. The same record (the removed signals included) on both
    lines is run once (plan shortcut)."""
    from transit import pipeline
    key = json.dumps([tic, V['P'], V['t0'], V['dur_h'], V.get('depth'), V.get('masked')], default=float)
    if key not in _DEEP:
        checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=False, L=L, st=st)
        verdict, reason = pipeline.overall(checks, dcal)
        _DEEP[key] = dict(call={'pass': 'kept', 'fail': 'ruled_out', 'unmeasured': 'not_settled'}[verdict],
                          first_failed_gate='' if verdict == 'pass' else str(reason)[:200],
                          tests={x.test: x.outcome for x in checks})
    return dict(_DEEP[key])


def tag_of(P, P0):
    return ('' if abs(P / P0 - 1) < TOL else 'period_x2' if abs(P / (2 * P0) - 1) < TOL
            else 'period_half' if abs(P / (0.5 * P0) - 1) < TOL else None)


def search_mode(tic, s, ref, L, st):
    from transit import cli, pipeline, periodic
    cfg, cal, giant, dcal = lists(ref)
    P0 = float(s['P'])
    t = periodic.prep(L, star=st)[0]
    if P0 > periodic.max_period(t) * (1 + TOL):
        return dict(call='not_settled', first_failed_gate='outside_search_range'), None
    t0 = time.time()
    rec = pipeline.search_star(tic); inv = pipeline.search_star(tic, invert=True)
    secs = round(time.time() - t0, 1)
    if 'error' in rec or 'error' in inv:
        return dict(call='not_settled', first_failed_gate=f"unmeasured: search {rec.get('error') or inv.get('error')}"[:200]), None
    kw = dict(giant=giant) if giant is not None else {}
    rows = pipeline.triage_star(rec, cal, sde_floor=cli.SDE_FLOOR, kn=NO_LISTS, **kw)
    inv_rows = pipeline.triage_star(inv, cal, invert=True, sde_floor=cli.SDE_FLOOR, **kw)
    cuts, null_pass = pipeline.null_cutoffs([inv_rows], cal)
    best, notes, others = None, [], 0
    for r in pipeline.candidate_rows(rows):
        V = r['vet']; P = V['P']
        tag = tag_of(P, P0)
        above = (V.get('sde') or 0) > cuts.get(V.get('search_mode'), 1e9)
        c, why = cheap_ok(r.get('outcomes', []), NOVELTY + ('G0_stat',))
        if c == 'kept' and not above:
            c, why = 'ruled_out', 'G0_stat'
        if tag is None:
            if c == 'kept':
                others += 1
                notes.append(f'other signal P={P:.4f} sde={V.get("sde") or 0:.1f}')
            continue
        res = dict(call=c, first_failed_gate=why, P=P, sde=V.get('sde'), search_pass=V.get('search_iter'),
                   removed_first=[m[0] for m in V.get('masked') or []],
                   quick={o[0]: o[1] for o in r.get('outcomes', [])})
        if c == 'kept':
            res.update(deep_call(tic, V, dcal, L, st))
        if res['call'] == 'kept' and tag:
            res['first_failed_gate'] = tag
        key = (tag != '', RANK[res['call']])
        if best is None or key < best[0]:
            best = (key, res)
    out = best[1] if best else dict(call='ruled_out', first_failed_gate='missed_period')
    out.update(notes='; '.join(notes)[:300], other_signals_kept=others, cuts=cuts, null_passers=len(null_pass),
               taken_out=[m[0] for m in rec.get('peeled') or []], taken_out_upside_down=[m[0] for m in inv.get('peeled') or []],
               search_seconds=secs)
    return out, rec


def given_mode(tic, s, ref, L, st, rec):
    """The TOI period handed to the vetting step. On the after line the signals this line's own search took out are
    removed first (periodic.stronger_removed: never the TOI's own signal, and only those taken out before it)."""
    import gates
    from transit import periodic, vet
    cfg, cal, giant, dcal = lists(ref)
    prepped = periodic.prep(L, star=st)
    mirror = periodic.prep(L, invert=True, star=st)
    peak = dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given')
    if rec is not None and rec.get('peeled') and s.get('t0_btjd'):
        peak['masked'] = periodic.stronger_removed(dict(peak, t0=float(s['t0_btjd'])), rec['peeled'], prepped[0],
                                                   float((cal.get('peel') or {}).get('same_period', 0.01)))
    V = vet.measure(L, st, peak, prepped=prepped, mirror=mirror)
    if hasattr(gates, 'route') and giant is not None:
        g, _ = gates.route(V, st, [], [], cal, giant)
    else:
        g = gates.evaluate(V, st, [], [], cal)
    c, why = cheap_ok(g.outcomes, GIVEN_SKIP)
    res = dict(call=c, first_failed_gate=why, removed_first=[m[0] for m in V.get('masked') or []],
               quick={o[0]: o[1] for o in g.outcomes})
    if c == 'kept':
        res.update(deep_call(tic, V, dcal, L, st))
    return res


def unmeasured(e):
    return dict(call='not_settled', first_failed_gate=f'unmeasured: {type(e).__name__}: {e}'[:200])


def one(s):
    from transit import data
    tic = int(s['tic'])
    out = dict(blind_id=s['blind_id'])
    _DEEP.clear()
    try:
        L = data.load(tic); st = data.star(tic)
    except Exception as e:
        u = unmeasured(e)
        for line in ('before', 'after'):
            out[line] = dict(search=dict(u), given=dict(u), lc_source='none')
        return out
    for line, ref in (('before', BEFORE), ('after', AFTER)):
        o = dict(lc_source=L.get('source', 'tess-spoc'))
        rec = None
        try:
            o['search'], rec = search_mode(tic, s, ref, L, st)
        except Exception as e:
            o['search'] = unmeasured(e); o['search']['tb'] = traceback.format_exc()[-600:]
        try:
            o['given'] = given_mode(tic, s, ref, L, st, rec)
        except Exception as e:
            o['given'] = unmeasured(e); o['given']['tb'] = traceback.format_exc()[-600:]
        out[line] = o
    return out


if __name__ == '__main__':
    od, shard, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(od, exist_ok=True)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
    import shard_plan   # stars dealt by expected cost, not position (tools/shard_plan.py)
    S = shard_plan.pick(list(csv.DictReader(open(SAMPLE))), shard, n)
    rows = []
    for s in S:
        t0 = time.time()
        try:
            r = one(s)
        except Exception as e:
            u = unmeasured(e)
            r = dict(blind_id=s['blind_id'], before=dict(search=u, given=u, lc_source='none'),
                     after=dict(search=u, given=u, lc_source='none'))
        r['seconds'] = round(time.time() - t0, 1); rows.append(r)
        print(time.strftime('%H:%M:%S'), s['blind_id'], r['before']['search']['call'], r['after']['search']['call'],
              r['before']['given']['call'], r['after']['given']['call'], r['seconds'], flush=True)
        json.dump(rows, open(os.path.join(od, f'raw_{shard}.json'), 'w'), default=str)
    print('done', len(rows))

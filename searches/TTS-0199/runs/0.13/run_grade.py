"""Fresh blind set B (TTS-0199): calls for release Cadence (2-minute and QLP light curves), plan plans/plan_0.13.md.
Both lines in ONE environment (DIPLO from the Cadence branch): before = config BEFORE (TESS-SPOC only, pixel-built
curve when NASA has none), after = config AFTER (the same plus lightcurve_sources_v1).

Modes: search (headline) and given (secondary). Where both lines load bit-identical arrays the star is run once and
the result is written for both (declared in the plan). Calls: kept / ruled_out / not_settled, as the plan says.
    python run_grade.py OUTDIR SHARD NSHARDS
Reads only sample.csv (no labels, no strata). Never opens the sealed key.
"""
import csv, json, math, os, sys, time, traceback

import numpy as np

BEFORE = os.environ.get('GRADE_BEFORE', 'quick@10')
AFTER = os.environ.get('GRADE_AFTER', 'quick@11')
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.environ.get('GRADE_SAMPLE') or os.path.join(HERE, '..', '..', 'data', 'sample.csv')
TOL = 0.01
GIVEN_SKIP = ('G0_stat', 'G0b_known', 'G0b_tce', 'G1_mirror')
NOVELTY = ('G0b_known', 'G0b_tce')
NO_LISTS = dict(tce_periods=[], known_periods=[])


_PLANS = {}


def plan_for(ref):
    """(config, data.plan) for a config reference, as cli.run sets it up. One plan object per config for the whole
    run, so a light curve built from the images is built once per star (data._BUILT is keyed by the settings)."""
    if ref not in _PLANS:
        _PLANS[ref] = _make_plan(ref)
    return _PLANS[ref]


def _make_plan(ref):
    from transit import config as C, data
    cfg = C.load(ref)
    return cfg, data.plan.for_config(cfg)


def lc_source(L):
    if L.get('lc_source'):
        return '+'.join(sorted(set(L['lc_source'].values()), key=['tess-spoc', 'spoc2min', 'qlp'].index))
    return L.get('source', 'tess-spoc')


def cheap_ok(outcomes, skip):
    oc = [o for o in outcomes if o[0] not in skip]
    fail = next((o[0] for o in oc if o[1] == 'fail'), None)
    if fail:
        return 'ruled_out', fail
    other = next((o[0] for o in oc if o[1] != 'pass'), None)
    return ('not_settled', other) if other else ('kept', '')


def deep_call(tic, V, dcal, L, st):
    from transit import pipeline
    checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=False, L=L, st=st)
    verdict, reason = pipeline.overall(checks, dcal)
    ho = next((x.outcome for x in checks if 'holdout' in x.test), None)
    return dict(call={'pass': 'kept', 'fail': 'ruled_out', 'unmeasured': 'not_settled'}[verdict],
                first_failed_gate='' if verdict == 'pass' else str(reason)[:200],
                holdout={'pass': 'pass', 'fail': 'fail', 'unmeasured': 'not_measured'}.get(ho, 'not_run'),
                tests={x.test: x.outcome for x in checks})


def search_mode(tic, s, cfg, L, st):
    import gates, yaml
    from transit import cli, pipeline, periodic
    cal = gates.load(*cfg.periodic_cutoffs)
    dcal = yaml.safe_load(open(cli.cal_path(cfg.deep_cutoffs)))
    P0 = float(s['P'])
    t = periodic.prep(L, star=st)[0]
    if P0 > periodic.max_period(t) * (1 + TOL):
        return dict(call='not_settled', first_failed_gate='outside_search_range', holdout='not_run')
    rec = pipeline.search_star(tic)
    inv = pipeline.search_star(tic, invert=True)
    if 'error' in rec or 'error' in inv:
        return dict(call='not_settled', first_failed_gate=f"unmeasured: search {rec.get('error') or inv.get('error')}"[:200], holdout='not_run')
    rows = pipeline.triage_star(rec, cal, sde_floor=cli.SDE_FLOOR, kn=NO_LISTS)
    inv_rows = pipeline.triage_star(inv, cal, invert=True, sde_floor=cli.SDE_FLOOR)
    cuts, _ = pipeline.null_cutoffs([inv_rows], cal)
    cands = pipeline.candidate_rows(rows)
    best, notes = None, []
    rank = {'kept': 0, 'ruled_out': 1, 'not_settled': 2}
    for r in cands:
        V = r['vet']; P = V['P']
        tag = ('' if abs(P / P0 - 1) < TOL else 'period_x2' if abs(P / (2 * P0) - 1) < TOL
               else 'period_half' if abs(P / (0.5 * P0) - 1) < TOL else None)
        above = (V.get('sde') or 0) > cuts.get(V.get('search_mode'), 1e9)
        c, why = cheap_ok(r.get('outcomes', []), NOVELTY + ('G0_stat',))
        if c == 'kept' and not above:
            c, why = 'ruled_out', 'G0_stat'
        if tag is None:
            if c == 'kept':
                notes.append(f'other signal P={P:.4f} sde={V.get("sde") or 0:.1f}')
            continue
        res = dict(call=c, first_failed_gate=why, holdout='not_run', P=P, sde=V.get('sde'))
        if c == 'kept':
            res.update(deep_call(tic, V, dcal, L, st), P=P, sde=V.get('sde'))
        if res['call'] == 'kept' and tag:
            res['first_failed_gate'] = tag
        key = (tag != '', rank[res['call']])
        if best is None or key < best[0]:
            best = (key, res)
    if best is None:
        return dict(call='ruled_out', first_failed_gate='missed_period', holdout='not_run', notes='; '.join(notes)[:300])
    best[1]['notes'] = '; '.join(notes)[:300]
    return best[1]


def given_mode(tic, s, cfg, L, st):
    import gates, yaml
    from transit import cli, periodic, vet
    cal = gates.load(*cfg.periodic_cutoffs)
    G = gates.load('giant_gates', 2)
    dcal = yaml.safe_load(open(cli.cal_path(cfg.deep_cutoffs)))
    prepped = periodic.prep(L, star=st)
    mirror = periodic.prep(L, invert=True, star=st)
    V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'), prepped=prepped, mirror=mirror)
    g = gates.evaluate(V, st, [], [], cal)
    lo, hi = next(x['cut'] for x in G['gates'] if x['id'] == 'G3_size')
    rp = next((v for gid, o, v, _ in g.outcomes if gid == 'G3_size'), None)
    if isinstance(rp, (int, float)) and math.isfinite(rp) and lo <= rp <= hi:
        g = gates.evaluate(V, st, [], [], G)
    c, why = cheap_ok(g.outcomes, GIVEN_SKIP)
    if c != 'kept':
        return dict(call=c, first_failed_gate=why, holdout='not_run')
    return deep_call(tic, V, dcal, L, st)


def unmeasured(e):
    return dict(call='not_settled', first_failed_gate=f'unmeasured: {type(e).__name__}: {e}'[:200], holdout='not_run')


def run_line(tic, s, ref):
    from transit import data
    cfg, p = plan_for(ref)
    out = {}
    with p:
        try:
            L = data.load(tic); st = data.star(tic)
        except Exception as e:
            return None, dict(search=unmeasured(e), given=unmeasured(e), lc_source='none', lc_sectors={})
        info = dict(lc_source=lc_source(L), lc_sectors={str(k): v for k, v in (L.get('lc_source') or {}).items()})
        for mode, fn in (('search', search_mode), ('given', given_mode)):
            try:
                out[mode] = fn(tic, s, cfg, L, st)
            except Exception as e:
                out[mode] = unmeasured(e); out[mode]['tb'] = traceback.format_exc()[-600:]
    out.update(info)
    return L, out


def same_arrays(A, B):
    from transit import data
    if A is None or B is None:
        return False
    return all(np.array_equal(np.asarray(A[k]), np.asarray(B[k]), equal_nan=True) for k in data.KEYS)


def one(s):
    from transit import data
    tic = int(s['tic'])
    out = dict(blind_id=s['blind_id'])
    _, p_before = plan_for(BEFORE)
    _, p_after = plan_for(AFTER)
    try:
        with p_before:
            Lb = data.load(tic)
        with p_after:
            La = data.load(tic)
        identical = same_arrays(Lb, La)
    except Exception:
        identical = False
    out['identical_input'] = identical
    _, after = run_line(tic, s, AFTER)
    out['after'] = after
    if identical:
        out['before'] = dict(after)
    else:
        _, out['before'] = run_line(tic, s, BEFORE)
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
            r = dict(blind_id=s['blind_id'], identical_input=False,
                     before=dict(search=u, given=u, lc_source='none'), after=dict(search=u, given=u, lc_source='none'))
        r['seconds'] = round(time.time() - t0, 1); rows.append(r)
        print(time.strftime('%H:%M:%S'), s['blind_id'], r['before']['search']['call'], r['after']['search']['call'],
              r['after'].get('lc_source'), r['identical_input'], r['seconds'], flush=True)
        json.dump(rows, open(os.path.join(od, f'raw_{shard}.json'), 'w'), default=str)
    print('done', len(rows))

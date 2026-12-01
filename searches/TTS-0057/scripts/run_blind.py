"""Run the frozen pipeline on the blind sample. Reads data/sample.csv only; never opens the answer key.

    export TT_METHOD_DIR=/home/user/method    # git worktree of the frozen commit (run_tonight.sh makes it)
    export TT_MODEL=<model id>                # docs/MODELS.md
    python3 run_blind.py all                  # every star not done yet, one child process per star
    python3 run_blind.py one BT-07            # one star (what each child runs)
    python3 run_blind.py record               # verdict rows for all 40, after the run, before unblinding
    python3 run_blind.py progress             # how many are done (a count, nothing else)

Each star's result is written atomically to RUN/stars/<blind_id>.json before the next star starts.
"""
import json, os, subprocess, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
SAMPLE = os.environ.get('TT_BLIND_SAMPLE', os.path.join(FOLDER, 'data', 'sample.csv'))   # override only for smoke tests
RUN = os.environ.get('TT_BLIND_RUN', '/mnt/project-files/blind-test/TTS-0057/run')
FROZEN = os.environ.get('TT_METHOD_COMMIT', '98dc7a9')   # pre-registered run; the 29 Nov re-score (RESCORE.md) uses bb6319a
PGATES = int(os.environ.get('TT_PERIODIC_GATES', 6))    # periodic_gates version (prereg: 6)
DEEP_FILE = os.environ.get('TT_DEEP_TESTS', 'deep_tests_v5')
METHOD = os.environ.get('TT_METHOD_DIR')
STAR_TIMEOUT_S = int(os.environ.get('TT_STAR_TIMEOUT_S', 4 * 3600))
SKIP_GATES = ('G0_stat', 'G0b_known', 'G0b_tce')      # prereg: detection and "already known" gates left out
PERIOD_TOL = 0.003


def _sample():
    import csv
    return [dict(blind_id=r['blind_id'], tic=int(r['tic']), P=float(r['P']), t0=float(r['t0_btjd']),
                 dur_h=float(r['dur_h']), depth_ppm=float(r['depth_ppm']) if r['depth_ppm'] else None)
            for r in csv.DictReader(open(SAMPLE))]


def _method_imports():
    if not METHOD or not os.path.isdir(os.path.join(METHOD, 'tools')):
        sys.exit('set TT_METHOD_DIR to a checkout of the frozen commit')
    sha = subprocess.run(['git', 'rev-parse', '--short=7', 'HEAD'], cwd=METHOD, capture_output=True, text=True).stdout.strip()
    if sha != FROZEN:
        sys.exit(f'method checkout is at {sha}, not the frozen {FROZEN}')
    sys.path.insert(0, os.path.join(METHOD, 'tools'))
    return sha


def _write(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(obj, fh, indent=1, default=str)
        fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)


def classify(cheap, deep_checks, cal_deep, overall):
    """Final call (prereg). cheap: [(gate, outcome, value, cut)] without SKIP_GATES; deep_checks: Check dicts or None."""
    if any(o == 'fail' for _, o, _, _ in cheap):
        return 'ruled_out', 'cheap gate: ' + ', '.join(g for g, o, _, _ in cheap if o == 'fail')
    if deep_checks is None:
        return 'not_settled', 'deep tests did not run'
    if overall[0] == 'fail':
        return 'ruled_out', overall[1]
    cheap_unm = [g for g, o, _, _ in cheap if o != 'pass']
    if cheap_unm or overall[0] == 'unmeasured':
        return 'not_settled', 'unmeasured: ' + ', '.join(cheap_unm + ([overall[1]] if overall[0] == 'unmeasured' else []))
    tri = [c for c in deep_checks if c['test'] == 'fpp.triceratops']
    fpp = tri[0]['value'] if tri and tri[0]['outcome'] in ('pass', 'info') else None
    if fpp is not None and fpp < cal_deep['triceratops']['validate_below']:
        return 'strong', f'FPP {fpp:.3g}'
    return 'vetted', 'FPP ' + (f'{fpp:.3g}' if fpp is not None else 'not measured')


def one(bid):
    sha = _method_imports()
    import numpy as np, yaml
    import gates
    from transit import data, periodic, vet, pipeline
    from transit.outcome import jsonable
    s = next(x for x in _sample() if x['blind_id'] == bid)
    tic = s['tic']
    out = dict(blind_id=bid, tic=tic, method_commit=sha, started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    secs = out['seconds'] = {}
    c = time.time()
    PCAL = gates.load('periodic_gates', PGATES)
    DCAL = yaml.safe_load(open(os.path.join(METHOD, 'calibration', DEEP_FILE + '.yaml')))
    out['calibration'] = dict(periodic=f'periodic_gates_v{PGATES}', giant='giant_gates_v1', deep=DEEP_FILE)
    try:
        L = data.load(tic); st = data.star(tic)
    except data.Unavailable as e:
        out.update(call='not_settled', why=f'unmeasured: data unavailable ({e})', error=str(e))
        return out
    secs['data'] = round(time.time() - c, 1); c = time.time()
    # secondary (information only): does the ordinary blind search find the catalogue period?
    try:
        mask = dict(PCAL['gates'][0]['cut_by']['cuts'])
        res = periodic.search(L, st, mask_above=mask)
        hits = [p for p in res['peaks'] if any(abs(p['P'] / (s['P'] * k) - 1) < PERIOD_TOL for k in (1, 2, 0.5))]
        cut = lambda p: mask.get(p.get('mode'), np.inf)
        out['search'] = dict(found=bool(hits), found_above_cutoff=any(p['sde'] > cut(p) for p in hits),
                             best_match=jsonable(max(hits, key=lambda p: p['sde'])) if hits else None,
                             n_peaks=len(res['peaks']))
    except Exception as e:
        out['search'] = dict(error=f'{type(e).__name__}: {e}'[:300])
    secs['search'] = round(time.time() - c, 1); c = time.time()
    # the judged signal: the catalogue period as the starting point of vet.measure
    prepped = periodic.prep(L, star=st)
    V = vet.measure(L, st, dict(P=s['P'], dur=s['dur_h'] / 24, mode='given'), prepped=prepped)
    out['vet'] = jsonable(V)
    t = prepped[0]
    ph = ((V['t0'] - s['t0']) / s['P'] + 0.5) % 1 - 0.5 if np.isfinite(V.get('t0', np.nan)) else np.nan
    out['matches_catalogue'] = dict(period_ratio=V['P'] / s['P'], phase_offset_h=ph * s['P'] * 24)
    g6 = gates.evaluate(V, st, [], [], PCAL)
    # giant_gates_v1 (current since 27 Nov) judges giant-sized signals instead of periodic_gates_v6, by size
    # (8-22.4 Earth radii, from G3_size's value), never both. Not named in the prereg: see prereg/DEVIATIONS.md.
    GCAL = gates.load('giant_gates', 1)
    lo, hi = next(x['cut'] for x in GCAL['gates'] if x['id'] == 'G3_size')
    rp = next((v for gid, o, v, _ in g6.outcomes if gid == 'G3_size'), None)
    giant = isinstance(rp, (int, float)) and np.isfinite(rp) and lo <= rp <= hi
    g = gates.evaluate(V, st, [], [], GCAL) if giant else g6
    out['gate_set'] = 'giant_gates_v1' if giant else f'periodic_gates_v{PGATES}'
    out['rp_re'] = rp
    cheap = [tuple(o) for o in g.outcomes if o[0] not in SKIP_GATES]
    cheap6 = [tuple(o) for o in g6.outcomes if o[0] not in SKIP_GATES]
    out['cheap'] = [list(map(jsonable, o)) for o in g.outcomes]
    out['cheap_v6_only'] = [list(map(jsonable, o)) for o in g6.outcomes]
    secs['vet_cheap'] = round(time.time() - c, 1); c = time.time()
    deep = None; overall = None
    if not any(o == 'fail' for _, o, _, _ in cheap):
        tri = 'survivors'
        if os.environ.get('TT_SMOKE'):                     # smoke tests only: never on the real run folder
            if RUN.startswith('/mnt/project-files/blind-test/'):
                sys.exit('TT_SMOKE is for smoke tests; set TT_BLIND_RUN to a scratch folder')
            tri = False
        ch, det = pipeline.deep_periodic(tic, V, DCAL, run_triceratops=tri, L=L, st=st)
        deep = [x.as_dict() for x in ch]
        overall = list(pipeline.overall(ch, DCAL))
        out.update(deep=deep, deep_details=jsonable(det), deep_overall=overall)
        # also reported: the Gaia rule-out tests switched off (they leave the kill set, so cannot fail it)
        out['deep_overall_without_gaia_ruleout'] = list(pipeline.overall(ch, dict(DCAL, rule_out_tests={})))
    secs['deep'] = round(time.time() - c, 1)
    out['call'], out['why'] = classify(cheap, deep, DCAL, overall)
    if deep is not None:
        o2 = out['deep_overall_without_gaia_ruleout']
        out['call_without_gaia_ruleout'] = classify(cheap, deep, DCAL, o2)[0]
    else:
        out['call_without_gaia_ruleout'] = out['call']
    # as literally pre-registered (periodic_gates_v6 for every size): a giant fails G3_size there
    out['call_v6_only'] = classify(cheap6, deep, DCAL, overall)[0] if any(o == 'fail' for _, o, _, _ in cheap6) or deep is not None \
        else 'not_settled'
    return out


def child(bid):
    path = os.path.join(RUN, 'stars', f'{bid}.json')
    try:
        out = one(bid)
    except Exception as e:
        out = dict(blind_id=bid, call='not_settled', why=f'unmeasured: crashed ({type(e).__name__}: {e})'[:400],
                   error=traceback.format_exc()[-1500:])
    out['finished_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    _write(path, out)


def run_all():
    os.makedirs(os.path.join(RUN, 'stars'), exist_ok=True)
    S = _sample()
    for attempt in (1, 2):                    # prereg: a crashed star is retried once at the end
        for s in S:
            path = os.path.join(RUN, 'stars', f"{s['blind_id']}.json")
            if os.path.exists(path):
                prev = json.load(open(path))
                if attempt == 1 or 'crashed' not in str(prev.get('why')) or prev.get('retried'):
                    continue
            t0 = time.time()
            try:
                p = subprocess.run([sys.executable, __file__, 'one', s['blind_id']], timeout=STAR_TIMEOUT_S)
                rc = p.returncode
            except subprocess.TimeoutExpired:
                rc = 'timeout'
            if rc != 0 or not os.path.exists(path):
                _write(path, dict(blind_id=s['blind_id'], tic=s['tic'], call='not_settled',
                                  why=f'unmeasured: crashed (child exit {rc}, e.g. out of memory or time limit)',
                                  finished_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())))
            if attempt == 2:
                d = json.load(open(path)); d['retried'] = True; _write(path, d)
            print(f"{time.strftime('%H:%M:%S')} {s['blind_id']} done in {time.time() - t0:.0f}s; {progress()} of {len(S)}", flush=True)


def progress():
    d = os.path.join(RUN, 'stars')
    return len([f for f in os.listdir(d) if f.endswith('.json')]) if os.path.isdir(d) else 0


def record():
    """Verdict rows for every star (no labels), sample blind-test-TTS-0057, data_kind control."""
    _method_imports()
    from transit import record as rec_
    from transit.outcome import Check
    model = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL (docs/MODELS.md)')
    S = _sample()
    R = rec_.Recorder(sample=os.environ.get('TT_RECORD_SAMPLE', 'blind-test-TTS-0057'), threshold_version=f'periodic_gates_v{PGATES}+{DEEP_FILE}', model=model,
                      data_kind='control', source='searches/TTS-0057')
    for s in S:
        d = json.load(open(os.path.join(RUN, 'stars', f"{s['blind_id']}.json")))
        sid = f"P={d['vet']['P']:.5f}d" if d.get('vet') else f"P={s['P']:.5f}d"
        for gid, o, v, cut in d.get('cheap') or []:
            test = rec_.PERIODIC_TEST.get(gid)
            if test and gid not in SKIP_GATES:
                v = v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
                o = 'info' if (o == 'pass' and v is None) else o
                R.run.add(s['tic'], test, o, value=v, threshold=str(cut), signal_id=sid)
        R.checks(s['tic'], sid, [Check(c['test'], c['outcome'], c['value'], c['cut'], c['reason'], extra=c.get('extra') or {})
                                 for c in d.get('deep') or []])
        o = {'ruled_out': 'fail', 'not_settled': 'unmeasured'}.get(d['call'], 'pass')
        R.verdict(s['tic'], sid, o, f"blind test call: {d['call']} ({d['why']})"[:300])
    R.run.flush()
    print('recorded', len(S), 'stars')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'progress'
    if cmd == 'one':
        child(sys.argv[2])
    elif cmd == 'all':
        run_all()
    elif cmd == 'record':
        record()
    else:
        print(progress(), 'of', len(_sample()), 'stars done')

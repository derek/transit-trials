"""Known-answer run: the whole toolkit chain on the four reference stars, as a new search would run it.

  python3 known_answers.py OUTDIR [--record]

Must re-find TIC 38699429 (periodic, 11.72 d) and TIC 193980106 (single dip, sector 83), and reject
TIC 278139343 (background EB 23" away) and TIC 353875121 (background EB 25" away).
Writes a case folder per star (REPORT.md, results.json) and, with --record, verdict rows
(sample 'toolkit-validation-2026-11-26').
"""
import json, os, sys, time
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates  # noqa
from transit import data, periodic, vet, known, single, sgates, asteroid, pipeline, record, report  # noqa
from transit.outcome import Check, jsonable  # noqa

# The exact model id goes to the shared verdicts table (code_version, docs/MODELS.md); set it in the
# environment so it is not written into files in the repo.
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL to the model id doing this run (docs/MODELS.md)')
MODEL_NOTE = 'exact model id recorded in the shared verdicts table for this run'
try:
    PCAL = gates.load('periodic_gates', 4)
    MASK = {m: c for m, c in PCAL['gates'][0]['cut_by']['cuts'].items()}
except FileNotFoundError:          # single-dip stars can run before the periodic null is finished
    PCAL, MASK = None, None
SCAL = sgates.load(2)
DCAL = yaml.safe_load(open(os.path.join(ROOT, 'calibration/deep_tests_v2.yaml')))
TIMES = {}
# 'survives' = found at the right period and no kill test fails (a test the light curve is too noisy for
# may be unmeasured). TIC 38699429's shape test needs the paper's own PSF photometry to reach a pass; on
# the standard light curve it is honestly unmeasured, which still blocks an automatic pass.
EXPECT = {38699429: ('periodic', 'survives', 11.7182), 278139343: ('periodic', 'fail', 6.2018),
          353875121: ('periodic', 'fail', 32.306), 193980106: ('single', 'pass', 3575.83)}


def periodic_chain(tic, out, rec):
    c0 = time.time()
    L = data.load(tic); st = data.star(tic); kn = known.for_star(tic)
    TIMES[tic] = dict(data=round(time.time() - c0, 1)); c0 = time.time()
    res = periodic.search(L, st, mask_above=MASK)
    TIMES[tic]['search'] = round(time.time() - c0, 1); c0 = time.time()
    prepped = periodic.prep(L, star=st)
    rows = []
    for p in res['peaks']:
        if p['sde'] <= min(MASK.values()):
            continue
        V = vet.measure(L, st, p, prepped=prepped)
        g = gates.evaluate(V, st, kn['tce_periods'], kn['known_periods'], PCAL)
        rows.append((V, g, p))
    rows.sort(key=lambda r: -(r[2]['sde'] / MASK[r[2]['mode']]))
    TIMES[tic]['vet_and_cheap_gates'] = round(time.time() - c0, 1)
    TIMES[tic]['n_peaks_vetted'] = len(rows)
    rep, kept = [], []
    for V, g, p in rows:
        sid = f"P={V['P']:.5f}d"
        entry = dict(peak=p, vet=V, cheap=g.verdict, outcomes=g.outcomes)
        dup = pipeline.duplicate_of(V, kept)
        if dup is not None:                   # same signal found twice (e.g. by both scores): test it once
            entry['overall'] = ('duplicate', f'same signal as P={dup:.5f} d')
            rep.append(entry)
            continue
        kept.append(V)
        cheap_checks = [Check(record.PERIODIC_TEST.get(gid, gid), o, v if isinstance(v, (int, float)) else None, str(c))
                        for gid, o, v, c in g.outcomes]
        if rec:
            rec.periodic(tic, sid, g)
        novelty_only = not g.passed and all(o == 'pass' for gid, o, _, _ in g.outcomes if not gid.startswith('G0b'))
        force = novelty_only and EXPECT[tic][1] == 'fail' and abs(V['P'] / EXPECT[tic][2] - 1) < 0.003
        if not g.passed and not force:
            entry['overall'] = ('fail' if any(o == 'fail' for _, o, _, _ in g.outcomes) else 'unmeasured', g.verdict)
        else:
            # known false positives are already NASA TCEs, so the novelty gate stops them first; run the deep
            # tests anyway, so the known answer checks that the deep tests reject them on their own
            entry['forced_past_novelty_gate'] = bool(force)
            ch, det = pipeline.deep_periodic(tic, V, DCAL, run_triceratops=True, L=L, st=st)
            entry['deep'] = [c.as_dict() for c in ch]; entry['details'] = det
            entry['overall'] = pipeline.overall(ch, DCAL)
            TIMES[tic].setdefault('deep', []).append(det.get('seconds'))
            if rec:
                rec.checks(tic, sid, ch)
            cheap_checks += ch
        if rec:
            rec.verdict(tic, sid, entry['overall'][0], entry['overall'][1])
        rep.append(entry)
        if g.passed or abs(V['P'] / EXPECT[tic][2] - 1) < 0.003:
            t, f, sd, _ = prepped
            ph = (((t - V['t0']) / V['P'] + 0.5) % 1 - 0.5) * V['P'] * 24
            m = np.abs(ph) < 6 * V['dur_h']
            c1 = time.time()
            report.write_case(os.path.join(out, f'TIC{tic}', sid.replace('=', '_')), tic,
                              dict(title=f"signal every {V['P']:.4f} days", code_version=record.git_version(),
                                   plain=f"The search found a dip of about {V['depth'] * 1e6:.0f} ppm every {V['P']:.4f} days "
                                         f"({V['ntr']} dips seen). Overall: {entry['overall'][0]} ({entry['overall'][1]}).",
                                   numbers=[('Period (days)', V['P'], 'results.json: vet.P'),
                                            ('Depth (ppm)', V['depth'] * 1e6, 'results.json: vet.depth'),
                                            ('Search SDE', p['sde'], 'results.json: peak.sde')]),
                              cheap_checks, kn['fetched'], lc_fold=(ph[m], f[m]), model=MODEL_NOTE,
                              extra=dict(vet=V, peak=p, overall=entry['overall']))
            TIMES[tic]['report'] = round(time.time() - c1, 1)
    return rep


def single_chain(tic, out, rec):
    c0 = time.time()
    L = data.load(tic); st = data.star(tic); kn = known.for_star(tic)
    TIMES[tic] = dict(data=round(time.time() - c0, 1)); c0 = time.time()
    import pandas as pd
    D = [json.loads(l) for l in __import__('gzip').open(os.path.join(ROOT, 'cases/TIC193980106/data/events.jsonl.gz'))]
    cams = {int(d['tic']): {int(s): c for s, c in d['cam'].items()} for d in D}
    table = single.camera_events({int(d['tic']): [tuple(e) for k in ('dip', 'inv') for e in d[k]] for d in D}, cams)
    rep = []
    evs = single.search(L, 1, thr=5.0)
    TIMES[tic]['search'] = round(time.time() - c0, 1)
    for e in evs:
        if e[3] < 15:
            continue
        m = single.metrics(L, e[0], e[1], 1)
        cm = single.common_mode_p(table, tic, e[0], e[4], cams.get(tic, {}).get(e[4]))
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ast = asteroid.near(st['ra'], st['dec'], m.get('tc', e[0])) if m.get('ok') else None
        ch = sgates.evaluate(m, e, st, cm, knd, ast, SCAL)
        sid = f"t={e[0]:.3f}"
        entry = dict(event=e, metrics=m, cheap=[c.as_dict() for c in ch])
        allc = list(ch)
        if all(c.outcome == 'pass' for c in ch):
            TIMES[tic]['cheap_gates_incl_skybot'] = round(time.time() - c0, 1)
            dch, det = pipeline.deep_single(tic, m, e, DCAL, L=L, st=st)
            TIMES[tic].setdefault('deep', []).append(det.get('seconds'))
            entry['deep'] = [c.as_dict() for c in dch]; entry['details'] = det
            entry['overall'] = pipeline.overall(dch, DCAL)
            allc += dch
        else:
            bad = next(c for c in ch if c.outcome != 'pass')
            entry['overall'] = (bad.outcome, f'{bad.test} {bad.reason}'.strip())
        if rec:
            rec.checks(tic, sid, allc)
            rec.verdict(tic, sid, entry['overall'][0], entry['overall'][1])
        rep.append(entry)
        if entry['overall'][0] != 'fail' or abs(e[0] - EXPECT[tic][2]) < 1:
            x = (L['t'] - m.get('tc', e[0])) * 24; w = np.abs(x) < 4 * e[1]
            report.write_case(os.path.join(out, f'TIC{tic}', sid.replace('=', '_')), tic,
                              dict(title=f'single dip at BTJD {e[0]:.2f}', code_version=record.git_version(),
                                   plain=f"One dip of about {(m.get('depth') or 0) * 1e6:.0f} ppm lasting about {e[1]:.0f} h "
                                         f"(SES {e[3]:.1f}). Overall: {entry['overall'][0]} ({entry['overall'][1]}).",
                                   numbers=[('Time (BTJD)', m.get('tc'), 'results.json: metrics.tc'),
                                            ('Depth (ppm)', (m.get('depth') or 0) * 1e6, 'results.json: metrics.depth'),
                                            ('SES', e[3], 'results.json: event[3]')]),
                              allc, kn['fetched'], lc_fold=(x[w], L['f'][w]), model=MODEL_NOTE,
                              extra=dict(metrics=m, event=e, overall=entry['overall']))
    return rep


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    tics = [int(x) for x in sys.argv[2:] if x.isdigit()] or list(EXPECT)
    rec_p = record.Recorder('toolkit-validation-2026-11-26', 'periodic_gates_v4;deep_tests_v2', MODEL) if '--record' in sys.argv else None
    rec_s = record.Recorder('toolkit-validation-2026-11-26', 'single_transit_gates_v2;deep_tests_v2', MODEL) if '--record' in sys.argv else None
    summary = {}
    for tic in tics:
        t0 = time.time()
        kind, want, key = EXPECT[tic]
        rep = periodic_chain(tic, out, rec_p) if kind == 'periodic' else single_chain(tic, out, rec_s)
        json.dump(jsonable(rep), open(os.path.join(out, f'TIC{tic}.json'), 'w'), indent=1, default=str)
        if kind == 'periodic':
            hit = [r for r in rep if abs(r['vet']['P'] / key - 1) < 0.003 and r['overall'][0] != 'duplicate']
        else:
            hit = [r for r in rep if abs(r['event'][0] - key) < 1]
        got = hit[0]['overall'][0] if hit else 'not found'
        others = [r['overall'] for r in rep if r not in hit and r['overall'][0] == 'pass']
        summary[tic] = dict(expected=want, got=got, reason=hit[0]['overall'][1] if hit else '', ok=(got == want or (want == 'survives' and got in ('pass', 'unmeasured'))),
                            other_signals_passing=others, seconds=round(time.time() - t0))
        print(tic, summary[tic], flush=True)
    for r in (rec_p, rec_s):
        if r:
            r.flush()
    json.dump(jsonable(summary), open(os.path.join(out, 'summary.json'), 'w'), indent=1)
    json.dump(jsonable(TIMES), open(os.path.join(out, 'timing.json'), 'w'), indent=1)
    print(json.dumps(jsonable(TIMES)))

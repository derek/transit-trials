"""Re-check signals that were rejected only by a gate later found too strict (docs/METHOD_AUDIT.md finding 7).

Which signals: every real signal in the shared verdicts table whose final verdict was the single-event gate
(cut 0.3 before periodic_gates_v5, which rejected every 3-transit signal by arithmetic) or the flatness gate
G1_oot (measured without bridging the transits before PR #44). Old runs only: samples judged with gates older
than periodic_gates_v5.
What is done: each star is searched again with the shared toolkit and every peak is vetted and judged with the
current gates (pipeline.triage_star, periodic_gates_v6), then pipeline.candidate_rows picks the signals. A signal
"comes back" if a candidate row matches the old period at a ratio n/m <= 3.
   python3 scripts/revet_overstrict.py list     -> data/overstrict_signals.csv   (from the verdicts table)
   python3 scripts/revet_overstrict.py run      -> data/revet.jsonl.gz, data/revet_summary.json
   python3 scripts/revet_overstrict.py record   -> one screened row per star and one verdict row per signal judged
                                                   today, in the shared verdicts table (needs TT_MODEL)"""
import sys, os, json, gzip, time, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd
DATA = os.path.join(HERE, '..', 'data')
LIST = os.path.join(DATA, 'overstrict_signals.csv')


def make_list():
    import verdicts as vd
    df = vd.table()
    v = df[(df.test == 'verdict') & (df.data_kind == 'real') & (df.outcome == 'fail')]
    old = ~v.threshold_version.fillna('').str.contains(r'periodic_gates_v[5-9]')
    r = v.reason.fillna('')
    m = old & (r.str.contains('single event') | r.str.contains('out-of-transit')) & v['sample'].isin(
        ['K-dwarfs', 'gdwarfs-south-cvz', 'mdwarfs-north-cvz-faint', 'usp-kmdwarfs-nearest500', 'planets-run2-mdwarfs-10-19sec'])
    out = v[m][['tic', 'sample', 'signal_id', 'reason', 'threshold_version', 'run_id']].copy()
    out['P'] = out.signal_id.str.extract(r'P=([\d.]+)d')[0].astype(float)
    out['gate'] = r[m].map(lambda x: 'single_event' if 'single event' in x else 'flatness')
    out = out.dropna(subset=['P', 'tic']); out['tic'] = out.tic.astype(int)
    out.to_csv(LIST, index=False)
    print(len(out), 'signals on', out.tic.nunique(), 'stars'); print(out.groupby(['sample', 'gate']).size())


def one(tic):
    import gates
    from transit import data, periodic, pipeline
    from transit.outcome import jsonable
    cal = gates.load('periodic_gates', 6)
    try:
        L = data.load(tic); st = data.star(tic)
        res = periodic.search(L, st)
        rows = pipeline.triage_star(dict(tic=tic, peaks=res['peaks']), cal)
        c = pipeline.candidate_rows(rows)
        return jsonable(dict(tic=tic, n_sectors=int(len(set(L['s']))),
                             signals=[dict(P=r['vet']['P'], sde=r['vet'].get('sde'), mode=r['vet'].get('search_mode'),
                                           snr=r['vet'].get('snr'), ntr=r['vet'].get('ntr'), verdict=r['verdict'],
                                           max_ev_frac=r['vet'].get('max_ev_frac'), oot_chi2=r['vet'].get('oot_chi2'),
                                           n_modes=r['n_modes']) for r in c]))
    except Exception as e:
        return dict(tic=tic, error=f'{type(e).__name__}: {e}'[:300])


def run():
    from multiprocessing import Pool
    sig = pd.read_csv(LIST)
    tics = sorted(int(t) for t in sig.tic.unique()); t0 = time.time(); res = {}
    path = os.path.join(DATA, 'revet.jsonl')              # plain text so a killed run can be picked up again
    if os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue                                  # a line cut off by a machine reset
            if 'error' not in r:
                res[r['tic']] = r
    with Pool(4) as p, open(path, 'a') as fh:
        for r in p.imap_unordered(one, [t for t in tics if t not in res], chunksize=1):
            res[r['tic']] = r; fh.write('\n' + json.dumps(r) + '\n'); fh.flush()
    with gzip.open(path + '.gz', 'wt') as fh:
        fh.writelines(json.dumps(res[t]) + '\n' for t in tics)
    os.remove(path)
    back = []; unmeasured = 0
    for _, s in sig.iterrows():
        r = res[s.tic]
        if 'error' in r:
            unmeasured += 1; continue
        hits = [x for x in r['signals'] if any(abs(x['P'] * m / (s.P * n) - 1) < 0.003 for n in (1, 2, 3) for m in (1, 2, 3))]
        back.append(dict(tic=int(s.tic), sample=s['sample'], gate=s.gate, P_old=float(s.P), found=bool(hits),
                         passes=any(x['verdict'] == 'PASS' for x in hits),
                         now=[(round(x['P'], 5), x['verdict'], x['sde']) for x in hits][:3]))
    summ = dict(signals=int(len(sig)), stars=len(tics), unmeasured_signals=unmeasured, found_again=sum(b['found'] for b in back),
                pass_now=sum(b['passes'] for b in back), passing=[b for b in back if b['passes']],
                by_gate={g: dict(n=sum(b['gate'] == g for b in back), found=sum(b['found'] for b in back if b['gate'] == g),
                                 passes=sum(b['passes'] for b in back if b['gate'] == g)) for g in ('single_event', 'flatness')},
                seconds=round(time.time() - t0), gates='periodic_gates_v6')
    json.dump(summ, open(os.path.join(DATA, 'revet_summary.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != 'passing'})); print('passing now:', summ['passing'])


def record_rows():
    from transit import record
    rec = record.Recorder(sample='audit-revet-overstrict-2026-11-28', threshold_version='periodic_gates_v6',
                          model=os.environ['TT_MODEL'], source='searches/TTS-0056/data/revet.jsonl.gz')
    n = 0
    for line in gzip.open(os.path.join(DATA, 'revet.jsonl.gz'), 'rt'):
        r = json.loads(line)
        if 'error' in r:
            rec.unmeasured(r['tic'], 'verdict', r['error']); continue
        sde = [x['sde'] for x in r['signals'] if x.get('sde') is not None]
        rec.screened(r['tic'], len(r['signals']), max(sde) if sde else None)
        for x in r['signals']:
            rec.verdict(r['tic'], f"P={x['P']:.5f}d", 'pass' if x['verdict'] == 'PASS' else 'fail', x['verdict']); n += 1
    print(n, 'verdict rows;', rec.flush())


if __name__ == '__main__':
    {'list': make_list, 'run': run, 'record': record_rows}[sys.argv[1]]()

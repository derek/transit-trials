"""Fresh blind set A (TTS-0195) cheap-gate calls for DIPLO 0.8.0 (periodic v10 / giant v2) and 0.9.0 (periodic v11 /
giant v2). The 0.8 runner (runs/0.8.0/run_fbsa.py) with one change: 0.9 changes the cleaning, so each star gets TWO
vet records, one per release's cleaning (set by gates.load from that release's periodic file), same data cache, same
code commit. Judged signal = the TOI period and duration given to vet.measure (mode 'given'), exactly as the 0.8 run.
G0_stat, G0b_known, G0b_tce left out. Giant-sized signals (G3_size 8-22.4 Re) judged by the giant gates.
Calls: kept = every cheap gate passes; ruled_out = any fails; not_settled = anything unmeasured or a crash.
    python run_fbsa.py OUTDIR [procs]
"""
import csv, json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, '/home/user/diplo/tools')
SKIP = ('G0_stat', 'G0b_known', 'G0b_tce')
REL = {'0.8.0': (('periodic_gates', 10), ('giant_gates', 2)), '0.9.0': (('periodic_gates', 11), ('giant_gates', 2))}


def call(V, st, pg, gg):
    import gates, math
    P = gates.load(*pg); G = gates.load(*gg)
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
    import gates
    from transit import data, periodic, vet
    from transit.outcome import jsonable
    out = dict(blind_id=s['blind_id'])
    try:
        L = data.load(int(s['tic'])); st = data.star(int(s['tic']))
        for r, (pg, gg) in REL.items():
            gates.load(*pg)                     # sets this release's cleaning switches in the environment
            prepped = periodic.prep(L, star=st)
            mirror = periodic.prep(L, invert=True, star=st)
            V = vet.measure(L, st, dict(P=float(s['P']), dur=float(s['dur_h']) / 24, mode='given'),
                            prepped=prepped, mirror=mirror)
            out[r + '_cleaning'] = prepped[3].get('cleaning')
            out[r + '_vet'] = jsonable(V)
            out[r] = call(V, st, pg, gg)
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {e}'[:300]
        for r in REL:
            out.setdefault(r, ('not_settled', 'unmeasured: ' + out['error'][:80]))
    return out


if __name__ == '__main__':
    od = sys.argv[1]; procs = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    os.makedirs(od, exist_ok=True)
    S = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample.csv'))))
    with Pool(procs) as p:
        rows = p.map(one, S, chunksize=1)
    json.dump(rows, open(os.path.join(od, 'raw.json'), 'w'))
    for r in REL:
        with open(os.path.join(od, f'calls_{r}.csv'), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['blind_id', 'call', 'first_failed_gate'])
            for x in rows:
                w.writerow([x['blind_id'], x[r][0], x[r][1]])
    print(time.strftime('%H:%M:%S'), 'done', len(rows))

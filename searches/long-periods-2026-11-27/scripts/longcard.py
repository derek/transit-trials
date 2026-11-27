"""Run only the long-period parts of the deep scorecard against the code tree given. usage: longcard.py ROOT out.json [what]"""
import sys, json, csv
root, out = sys.argv[1], sys.argv[2]
what = sys.argv[3] if len(sys.argv) > 3 else 'both'
sys.path.insert(0, root + '/tools')
import scorecard as sc
from multiprocessing import Pool
null = [int(r['tic']) for r in csv.DictReader(open(sc.NULL500))][:100]
jobs, kinds = [], []
if what in ('both', 'inject'):
    li = sc.long_injections(null[::-1], 40)
    jobs += [(tic, False, inj) for tic, inj in li]; kinds += [('inj', inj) for tic, inj in li]
if what in ('both', 'toi'):
    lt = sc._tois(sc.LONG_TOIS)
    jobs += [(t['tic'], False, None) for t in lt]; kinds += [('toi', t) for t in lt]
if __name__ == '__main__':
    with Pool(4) as p:
        res = p.map(sc._deep_search_triage, jobs, chunksize=1)
    rows = []
    for (k, x), r in zip(kinds, res):
        P = x[0] if k == 'inj' else x['P']
        hits = [s for s in r.get('signals', []) if sc._match(s['P'], P)]
        rows.append(dict(kind=k, truth=x, tic=r['tic'], error=r.get('error'), found=bool(hits), ok=any(s['ok'] for s in hits), signals=r.get('signals')))
    json.dump(rows, open(out, 'w'), indent=1, default=str)
    for k in ('inj', 'toi'):
        R = [r for r in rows if r['kind'] == k]
        print(k, 'n', len(R), 'errors', sum(bool(r['error']) for r in R), 'found', sum(r['found'] for r in R), 'pass', sum(r['ok'] for r in R))

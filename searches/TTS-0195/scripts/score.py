"""Score a release on fresh blind set A. The only code that opens the sealed answer key.

    python3 score.py --release 0.8.0 --results calls_0.8.0.csv [--before calls_0.7.1.csv] --plan plan_0.8.0.md

`calls_*.csv` has columns: blind_id, call (kept | ruled_out | not_settled), first_failed_gate (may be empty).
kept = Vetted or Strong candidate; ruled_out = any test failed; not_settled = anything unmeasured. Not settled counts
as neither kept nor caught, so it never helps a score.

Refuses to run if: the key's hash is not the one in prereg/HASHES.txt; a star has no call or a call is not one of the
three words; the plan file's hash is not the one written in GRADING.md's registry (prereg/GRADING_PLANS.csv) before the
run; or this release has already been graded (one grade per release).
Prints totals by stratum with Wilson ranges, and for a paired run the counts that flipped. It never prints which star
flipped: per-star lines go to the project folder (graded/<release>/per_star.csv), to be opened after the last planned
release has been graded.
"""
import argparse, csv, hashlib, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
KEY = '/mnt/project-files/blind-test/FBS-A/sealed/answer_key.json'
OUT = '/mnt/project-files/blind-test/FBS-A/graded'
CALLS = ('kept', 'ruled_out', 'not_settled')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    a = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - a) / d), min(1.0, (c + a) / d))


def sign_test(b, c):
    """Exact two-sided p for b gained vs c lost among b + c flipped stars."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def read_calls(path, ids):
    rows = {r['blind_id']: r for r in csv.DictReader(open(path))}
    missing = sorted(set(ids) - set(rows))
    if missing:
        sys.exit(f'{path}: no call for {len(missing)} stars (e.g. {missing[:3]}): unmeasured stars must be written as not_settled')
    bad = [r['blind_id'] for r in rows.values() if r['call'] not in CALLS]
    if bad:
        sys.exit(f'{path}: call must be one of {CALLS}; bad rows e.g. {bad[:3]}')
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--release', required=True)
    ap.add_argument('--results', required=True)
    ap.add_argument('--before', help='calls of the release before it (paired comparison)')
    ap.add_argument('--plan', required=True, help='the pass marks, written and registered before the run')
    a = ap.parse_args()

    hashes = dict(l.split()[::-1] for l in open(os.path.join(FOLDER, 'prereg', 'HASHES.txt')) if l.strip() and not l.startswith('#'))
    if sha(KEY) != hashes.get('answer_key.json'):
        sys.exit('the answer key does not match its registered hash: refusing to score')
    plans = list(csv.DictReader(open(os.path.join(FOLDER, 'prereg', 'GRADING_PLANS.csv'))))
    if not any(p['release'] == a.release and p['plan_sha256'] == sha(a.plan) for p in plans):
        sys.exit('this plan file is not registered for this release in prereg/GRADING_PLANS.csv (register it before the run)')
    done = os.path.join(OUT, a.release)
    if os.path.exists(os.path.join(done, 'totals.json')):
        sys.exit(f'{a.release} has already been graded on this set; one grade per release')

    key = json.load(open(KEY))
    stars = key['stars']
    ids = [s['blind_id'] for s in stars]
    now = read_calls(a.results, ids)
    old = read_calls(a.before, ids) if a.before else None

    def tally(calls):
        out = {}
        for grp in ('all', 'big_star', 'long_transit', 'restless', 'ordinary'):
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and (grp == 'all' or s['stratum'] == grp)]
                n = len(sel)
                kept = sum(calls[s['blind_id']]['call'] == 'kept' for s in sel)
                caught = sum(calls[s['blind_id']]['call'] == 'ruled_out' for s in sel)
                ns = n - kept - caught
                out[f'{grp}/{lab}'] = dict(n=n, kept=kept, ruled_out=caught, not_settled=ns, kept_range=[round(x, 3) for x in wilson(kept, n)])
        return out

    totals = dict(release=a.release, results_sha256=sha(a.results), plan_sha256=sha(a.plan), now=tally(now))
    if old:
        totals['before'] = tally(old)
        flips = {}
        for grp in ('all', 'big_star', 'long_transit', 'restless', 'ordinary'):
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and (grp == 'all' or s['stratum'] == grp)]
                gained = sum(old[s['blind_id']]['call'] != 'kept' and now[s['blind_id']]['call'] == 'kept' for s in sel)
                lost = sum(old[s['blind_id']]['call'] == 'kept' and now[s['blind_id']]['call'] != 'kept' for s in sel)
                flips[f'{grp}/{lab}'] = dict(newly_kept=gained, no_longer_kept=lost, sign_test_p=round(sign_test(gained, lost), 4))
        totals['flipped_counts'] = flips
    os.makedirs(done, exist_ok=True)
    json.dump(totals, open(os.path.join(done, 'totals.json'), 'w'), indent=1)
    with open(os.path.join(done, 'per_star.csv'), 'w', newline='') as fh:     # project folder only; open after the last release
        w = csv.writer(fh)
        w.writerow(['blind_id', 'tic', 'toi', 'label', 'stratum', 'call', 'first_failed_gate'])
        for s in stars:
            w.writerow([s['blind_id'], s['tic'], s['toi'], s['label'], s['stratum'], now[s['blind_id']]['call'],
                        now[s['blind_id']].get('first_failed_gate', '')])
    print(json.dumps({k: v for k, v in totals.items() if k != 'before'}, indent=1))


if __name__ == '__main__':
    main()

"""Score the restless-star release (planned as 0.9; any number, see DEVIATIONS.md) on fresh blind set C. The only code that opens the sealed answer key.

    python3 score.py --release 0.10.0 --mode search --results calls.csv --before calls_before.csv --plan plan_0.10.0.md

`calls*.csv` columns: blind_id, call (kept | ruled_out | not_settled), first_failed_gate (may be empty), and, where the
plan asks for them, holdout (pass | fail | not_measured | not_run) and lc_source (which light curves were read).
kept = Vetted or Strong candidate (or, for a cheap-gate grade the plan names, every cheap gate passed); ruled_out = any
test failed; not_settled = anything unmeasured, a crash, an outage or a timeout. Not settled never helps a score.
--mode is `given` (the TOI period handed to the vetting step) or `search` (DIPLO searched the star itself; kept means a
kept signal at the TOI period, see GRADING.md). Each release is graded once per mode.

Refuses to run if: the key's hash is not the one in prereg/HASHES.txt; a star has no call or a call is not one of the
three words; the plan's hash is not registered for this release in prereg/GRADING_PLANS.csv before the run; or the
set is retired or has used its ten grades in this mode (reusable grading since 7 Dec 2026: DEVIATIONS.md,
docs/BLIND_TESTS.md; every run of this script counts as one grade). Prints totals with Wilson ranges by stratum and by
data tag, and for a paired run the counts that flipped. It never prints which star flipped: per-star lines go to the
sealed folder (sealed/per_star/), which nobody opens until the set is retired (tools/blind_budget.py retire).
"""
import argparse, csv, hashlib, json, math, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import blind_budget

ROOT = '/mnt/project-files/blind-test/FBS-C'
FOLDER = os.path.dirname(HERE)
KEY = '/mnt/project-files/blind-test/FBS-C/sealed/answer_key.json'
OUT = '/mnt/project-files/blind-test/FBS-C/graded'
CALLS = ('kept', 'ruled_out', 'not_settled')
MODES = ('given', 'search')
# Optional calls column `tier`, for kept stars: the label-blind TRICERATOPS check of GRADING.md. Empty counts as
# not_measured, which is never a pass.
TIERS = ('strong_candidate', 'vetted', 'not_measured')
RESTLESS = ('restless', 'restless_dev')
# The registered plan names the change it grades in a line that starts with this (DEVIATIONS.md: first the
# restless-star small dips, then Silhouette in given mode; since 7 Dec 2026 any change, within the grade budget).
MARKER = 'Change graded: '

# Groups: the strata, both restless strata together, and tags that cut across them. Fresh and development-half
# planets are always reported apart (prereg); 'restless_all' is the pooled line the size section is written for.
GROUPS = {
    'all': lambda s: True,
    'restless': lambda s: s['stratum'] == 'restless',
    'restless_dev': lambda s: s['stratum'] == 'restless_dev',
    'restless_all': lambda s: s['stratum'] in RESTLESS,
    'quiet': lambda s: s['stratum'] == 'quiet',
    'restless_all:one_toi_on_star': lambda s: s['stratum'] in RESTLESS and s['n_toi_on_star'] == 1,
    'restless_all:several_tois_on_star': lambda s: s['stratum'] in RESTLESS and s['n_toi_on_star'] > 1,
    'restless_all:not_big_not_long': lambda s: s['stratum'] in RESTLESS and not s['big_star'] and not s['long_transit'],
    'restless_all:depth_under_1000ppm': lambda s: s['stratum'] in RESTLESS and (s['depth_ppm'] or 0) < 1000,
    'tag:big_star': lambda s: s['big_star'],
    'tag:long_transit': lambda s: s['long_transit'],
}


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
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n)


def read_calls(path, ids):
    rows = {r['blind_id']: r for r in csv.DictReader(open(path))}
    missing = sorted(set(ids) - set(rows))
    if missing:
        sys.exit(f'{path}: no call for {len(missing)} stars (e.g. {missing[:3]}): unmeasured stars must be written as not_settled')
    bad = [r['blind_id'] for r in rows.values() if r['call'] not in CALLS]
    if bad:
        sys.exit(f'{path}: call must be one of {CALLS}; bad rows e.g. {bad[:3]}')
    bad = [r['blind_id'] for r in rows.values() if (r.get('tier') or '') not in ('',) + TIERS]
    if bad:
        sys.exit(f'{path}: tier must be empty or one of {TIERS}; bad rows e.g. {bad[:3]}')
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--release', required=True, help='the release that ships the restless-star change (any number)')
    ap.add_argument('--mode', required=True, choices=MODES)
    ap.add_argument('--results', required=True)
    ap.add_argument('--before', help='calls of the release before it, same mode (paired comparison)')
    ap.add_argument('--plan', required=True, help='the pass marks, written and registered before the run')
    a = ap.parse_args()

    # The set grades the restless-star small-dip change, whatever release number it ships under (DEVIATIONS.md,
    # 6 Dec 2026: the dust fix took 0.9.0). The registered plan must say so in this exact line.
    plan_text = open(a.plan).read()
    if not any(MARKER in l and l.split(MARKER, 1)[1].strip(' `*') for l in plan_text.splitlines()):
        sys.exit(f'the plan must name the change it grades in a line containing "{MARKER}<the change>"')
    hashes = dict(l.split()[::-1] for l in open(os.path.join(FOLDER, 'prereg', 'HASHES.txt')) if l.strip() and not l.startswith('#'))
    if sha(KEY) != hashes.get('answer_key.json'):
        sys.exit('the answer key does not match its registered hash: refusing to score')
    plans = list(csv.DictReader(open(os.path.join(FOLDER, 'prereg', 'GRADING_PLANS.csv'))))
    if not any(p['release'] == a.release and p['plan_sha256'] == sha(a.plan) for p in plans):
        sys.exit('this plan file is not registered for this release in prereg/GRADING_PLANS.csv (register it before the run)')
    grade_no, done, per_star = blind_budget.admit(ROOT, a.release, a.mode)

    stars = json.load(open(KEY))['stars']
    ids = [s['blind_id'] for s in stars]
    now = read_calls(a.results, ids)
    old = read_calls(a.before, ids) if a.before else None

    def tally(calls):
        out = {}
        for g, f in GROUPS.items():
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and f(s)]
                n = len(sel)
                kept = sum(calls[s['blind_id']]['call'] == 'kept' for s in sel)
                caught = sum(calls[s['blind_id']]['call'] == 'ruled_out' for s in sel)
                ho = Counter(calls[s['blind_id']].get('holdout') or 'not_recorded' for s in sel)
                out[f'{g}/{lab}'] = dict(n=n, kept=kept, ruled_out=caught, not_settled=n - kept - caught,
                                         kept_range=[round(x, 3) for x in wilson(kept, n)], holdout=dict(ho))
                if any('tier' in calls[s['blind_id']] for s in sel):     # sealed TRICERATOPS check (GRADING.md)
                    out[f'{g}/{lab}']['kept_tiers'] = dict(Counter((calls[s['blind_id']].get('tier') or 'not_measured')
                                                                   for s in sel if calls[s['blind_id']]['call'] == 'kept'))
        return out

    totals = dict(release=a.release, mode=a.mode, grade_number=grade_no, grade_budget=blind_budget.BUDGET, results_sha256=sha(a.results), plan_sha256=sha(a.plan), now=tally(now))
    if old:
        totals['before_sha256'] = sha(a.before)
        totals['before'] = tally(old)
        flips = {}
        for g, f in GROUPS.items():
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and f(s)]
                gained = sum(old[s['blind_id']]['call'] != 'kept' and now[s['blind_id']]['call'] == 'kept' for s in sel)
                lost = sum(old[s['blind_id']]['call'] == 'kept' and now[s['blind_id']]['call'] != 'kept' for s in sel)
                flips[f'{g}/{lab}'] = dict(newly_kept=gained, no_longer_kept=lost, sign_test_p=round(sign_test(gained, lost), 4))
        totals['flipped_counts'] = flips
    os.makedirs(done, exist_ok=True)
    json.dump(totals, open(os.path.join(done, 'totals.json'), 'w'), indent=1)
    os.makedirs(os.path.dirname(per_star), exist_ok=True)
    with open(per_star, 'w', newline='') as fh:     # sealed folder: nobody opens it until the set is retired
        w = csv.writer(fh)
        w.writerow(['blind_id', 'tic', 'toi', 'label', 'stratum', 'source', 'call', 'first_failed_gate', 'holdout', 'lc_source'])
        for s in stars:
            r = now[s['blind_id']]
            w.writerow([s['blind_id'], s['tic'], s['toi'], s['label'], s['stratum'], s['source'], r['call'],
                        r.get('first_failed_gate', ''), r.get('holdout', ''), r.get('lc_source', '')])
    print(json.dumps({k: v for k, v in totals.items() if k != 'before'}, indent=1))


if __name__ == '__main__':
    main()

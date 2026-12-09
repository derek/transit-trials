"""Score a DIPLO release on fresh blind set F (Kepler), one group at a time. The only code that opens the sealed key.
Copied from set E's (searches/TTS-0231/scripts/score.py) on 9 Dec 2026, as GRADING.md asks; tested on made-up keys only
(tests/test_blind_set_f.py), never on the sealed one.

    python3 score.py --release calendar --mode search --groups small --results calls.csv --before calls_before.csv \
        --plan plans/plan_calendar_small.md

`calls*.csv` columns: blind_id, call (kept | ruled_out | not_settled), first_failed_gate (may be empty),
other_signals_kept (an integer), and optionally tier. The plan says what `kept` means for its run (GRADING.md).
Not settled never helps a score. --mode is `given` (the Kepler period handed to the vetting step) or `search`.

Groups (prereg/PREREGISTRATION.md): `small` = strata small and mid, `giant` = giant and oversize, `multi` = multi.
Reusable grading from the start: ten grades per group and mode (tools/blind_budget.py), per-star results sealed.
The plan must contain the line `Groups graded: <group>`. A run must give a call for every star in the set.

Refuses to run if: the key's hash is not the one in prereg/HASHES.txt; a star has no call or a call is not one of the
three words; the plan's hash is not registered for this release in prereg/GRADING_PLANS.csv before the run; or the
group is retired or has used its ten grades in this mode. Prints totals with Wilson ranges by stratum and by the Kepler
team's false-positive reason, and for a paired run the counts that flipped, never which star flipped.
"""
import argparse, csv, hashlib, json, math, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(FOLDER, '..', '..', 'tools'))
import blind_budget

ROOT = '/mnt/project-files/blind-test/FBS-F'
KEY = '/mnt/project-files/blind-test/FBS-F/sealed/answer_key.json'
CALLS = ('kept', 'ruled_out', 'not_settled')
MODES = ('given', 'search')
# Optional calls column `tier`, for kept stars: the label-blind TRICERATOPS check of GRADING.md. Empty counts as
# not_measured, which is never a pass.
TIERS = ('strong_candidate', 'vetted', 'not_measured')
GROUP_STRATA = {'giant': ('giant', 'oversize'), 'small': ('small', 'mid'), 'multi': ('multi',)}


def base(s):
    return s['stratum']


def radius(s):
    try:
        return float(s.get('koi_prad'))
    except (TypeError, ValueError):
        return float('nan')


# Groups of the report. The false-positive reason is the Kepler team's own flag (eclipse, centroid, not transit-like).
GROUPS = {
    'group': lambda s: True,
    'small': lambda s: base(s) == 'small',
    'mid': lambda s: base(s) == 'mid',
    'giant': lambda s: base(s) == 'giant',
    'oversize': lambda s: base(s) == 'oversize',
    'multi': lambda s: base(s) == 'multi',
    'fp:eclipse': lambda s: s.get('fp_reason') == 'eclipse',
    'fp:centroid': lambda s: s.get('fp_reason') == 'centroid',
    'fp:not_transit_like': lambda s: s.get('fp_reason') == 'not_transit_like',
    'size:under_4': lambda s: radius(s) < 4,
    'size:4_to_8': lambda s: 4 <= radius(s) < 8,
    'size:8_plus': lambda s: radius(s) >= 8,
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
    ap.add_argument('--release', required=True)
    ap.add_argument('--groups', required=True, choices=sorted(GROUP_STRATA))
    ap.add_argument('--mode', required=True, choices=MODES)
    ap.add_argument('--results', required=True)
    ap.add_argument('--before', help='calls of the release before it, same mode (paired comparison)')
    ap.add_argument('--plan', required=True, help='the pass marks, written and registered before the run')
    a = ap.parse_args()

    if f'Groups graded: {a.groups}' not in open(a.plan).read():
        sys.exit(f'the plan must contain the line "Groups graded: {a.groups}"')
    hashes = dict(l.split()[::-1] for l in open(os.path.join(FOLDER, 'prereg', 'HASHES.txt')) if l.strip() and not l.startswith('#'))
    if sha(KEY) != hashes.get('answer_key.json'):
        sys.exit('the answer key does not match its registered hash: refusing to score')
    plans = list(csv.DictReader(open(os.path.join(FOLDER, 'prereg', 'GRADING_PLANS.csv'))))
    if not any(p['release'] == a.release and p['plan_sha256'] == sha(a.plan) for p in plans):
        sys.exit('this plan file is not registered for this release in prereg/GRADING_PLANS.csv (register it before the run)')
    grade_no, done, per_star = blind_budget.admit(ROOT, a.release, f'{a.groups}-{a.mode}')

    every = [dict(v, blind_id=k) for k, v in json.load(open(KEY)).items()]
    ids = [s['blind_id'] for s in every]
    now = read_calls(a.results, ids)
    old = read_calls(a.before, ids) if a.before else None
    stars = [s for s in every if base(s) in GROUP_STRATA[a.groups]]

    def tally(calls):
        out = {}
        for g, f in GROUPS.items():
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and f(s)]
                n = len(sel)
                kept = sum(calls[s['blind_id']]['call'] == 'kept' for s in sel)
                caught = sum(calls[s['blind_id']]['call'] == 'ruled_out' for s in sel)
                ho = Counter(calls[s['blind_id']].get('first_failed_gate') or 'none' for s in sel)
                if not n:
                    continue
                row = dict(n=n, kept=kept, ruled_out=caught, not_settled=n - kept - caught,
                           kept_range=[round(x, 3) for x in wilson(kept, n)], first_failed=dict(ho))
                if any('tier' in calls[s['blind_id']] for s in sel):     # sealed TRICERATOPS check (GRADING.md)
                    row['kept_tiers'] = dict(Counter((calls[s['blind_id']].get('tier') or 'not_measured') for s in sel
                                                     if calls[s['blind_id']]['call'] == 'kept'))
                if a.groups == 'multi':
                    row['other_signals_kept'] = sum(int(calls[s['blind_id']].get('other_signals_kept') or 0) for s in sel)
                    row['other_signals_listed'] = sum(int(s.get('koi_count') or 1) - 1 for s in sel)
                out[f'{g}/{lab}'] = row
        return out

    totals = dict(release=a.release, groups=a.groups, mode=a.mode, grade_number=grade_no, grade_budget=blind_budget.BUDGET, results_sha256=sha(a.results), plan_sha256=sha(a.plan), now=tally(now))
    if old:
        totals['before_sha256'] = sha(a.before)
        totals['before'] = tally(old)
        flips = {}
        for g, f in GROUPS.items():
            for lab in ('planet', 'false_positive'):
                sel = [s for s in stars if s['label'] == lab and f(s)]
                gained = sum(old[s['blind_id']]['call'] != 'kept' and now[s['blind_id']]['call'] == 'kept' for s in sel)
                lost = sum(old[s['blind_id']]['call'] == 'kept' and now[s['blind_id']]['call'] != 'kept' for s in sel)
                if not sel:
                    continue
                flips[f'{g}/{lab}'] = dict(newly_kept=gained, no_longer_kept=lost, sign_test_p=round(sign_test(gained, lost), 4))
        totals['flipped_counts'] = flips
    os.makedirs(done, exist_ok=True)
    json.dump(totals, open(os.path.join(done, 'totals.json'), 'w'), indent=1)
    os.makedirs(os.path.dirname(per_star), exist_ok=True)
    with open(per_star, 'w', newline='') as fh:     # sealed folder: nobody opens it until the group is retired
        w = csv.writer(fh)
        w.writerow(['blind_id', 'kepid', 'koi', 'label', 'stratum', 'fp_reason', 'call', 'first_failed_gate', 'other_signals_kept', 'tier'])
        for s in stars:
            r = now[s['blind_id']]
            w.writerow([s['blind_id'], s['kepid'], s.get('kepoi_name'), s['label'], s['stratum'], s.get('fp_reason') or '', r['call'],
                        r.get('first_failed_gate', ''), r.get('other_signals_kept', ''), r.get('tier', '')])
    print(json.dumps({k: v for k, v in totals.items() if k != 'before'}, indent=1))


if __name__ == '__main__':
    main()

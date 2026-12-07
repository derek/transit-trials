"""Score a DIPLO release on fresh blind set E, one group of strata at a time. The only code that opens the sealed key.

    python3 score.py --release 0.12.0 --mode search --groups giant --results calls.csv --before calls_before.csv \
        --plan plan_0.12.0.md

`calls*.csv` columns: blind_id, call (kept | ruled_out | not_settled), first_failed_gate (may be empty), and, for the
multi group, other_signals_kept (how many of the star's other listed signals DIPLO also kept, an integer).
kept = Vetted or Strong candidate (or, for a cheap-gate grade the plan names, every cheap gate passed); ruled_out = any
test failed; not_settled = anything unmeasured, a crash, an outage or a timeout. Not settled never helps a score.
--mode is `given` (the TOI period handed to the vetting step) or `search` (DIPLO searched the star itself; kept means a
kept signal at the TOI period, see GRADING.md).

Groups (prereg/PREREGISTRATION.md): `giant` = every star in strata giant and oversize, `small` = strata small and
mid, `multi` = stratum multi, each with its _light and _dev variants. Since 7 Dec 2026 grading is reusable (DEVIATIONS.md,
docs/BLIND_TESTS.md): each group has ten grades per mode, every run of this script counts as one, and the per-star
results are sealed. The plan must contain the line `Groups graded: <group>`. A run must give a call for every star in the set (the other
group's calls are recorded but not scored).

Refuses to run if: the key's hash is not the one in prereg/HASHES.txt; a star has no call or a call is not one of the
three words; the plan's hash is not registered for this release in prereg/GRADING_PLANS.csv before the run; or the
group is retired or has used its ten grades in this mode. Prints totals with Wilson ranges by stratum and tag, and for
a paired run the counts that flipped. It never prints which star flipped: per-star lines go to the sealed folder
(sealed/per_star/), which nobody opens until the group is retired (tools/blind_budget.py retire).
"""
import argparse, csv, hashlib, json, math, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(FOLDER, '..', '..', 'tools'))
import blind_budget

ROOT = '/mnt/project-files/blind-test/FBS-E'
KEY = '/mnt/project-files/blind-test/FBS-E/sealed/answer_key.json'
OUT = '/mnt/project-files/blind-test/FBS-E/graded'
CALLS = ('kept', 'ruled_out', 'not_settled')
MODES = ('given', 'search')
# Optional calls column `tier`, for kept stars: the label-blind TRICERATOPS check of GRADING.md. Empty counts as
# not_measured, which is never a pass.
TIERS = ('strong_candidate', 'vetted', 'not_measured')
GROUP_STRATA = {'giant': ('giant', 'oversize'), 'small': ('small', 'mid'), 'multi': ('multi',)}


def base(s):
    return s['stratum'].replace('_dev', '').replace('_light', '')


# Groups of the report. Fresh and development-half planets are always reported apart (prereg).
GROUPS = {
    'group': lambda s: True,
    'fresh': lambda s: s['source'] == 'fresh',                  # never named anywhere before this set
    'light': lambda s: s['source'] == 'light',                  # lightly touched (tools/blind_use.py), not development half
    'dev_half': lambda s: s['source'] == 'dev_half',
    'small': lambda s: base(s) == 'small',
    'mid': lambda s: base(s) == 'mid',
    'giant': lambda s: base(s) == 'giant',
    'oversize': lambda s: base(s) == 'oversize',
    'multi': lambda s: base(s) == 'multi',
    'tag:lightly_touched': lambda s: s['lightly_touched'],      # also true for development-half stars that were lightly touched
    'size:small': lambda s: s['size_group'] == 'small',
    'size:mid': lambda s: s['size_group'] == 'mid',
    'size:giant': lambda s: s['size_group'] == 'giant',
    'size:giant_or_oversize': lambda s: s['size_group'] in ('giant', 'oversize'),
    'tag:deepest_on_star': lambda s: s['deepest_on_star'],
    'tag:weaker_signal': lambda s: not s['deepest_on_star'],
    'tag:several_signals_on_star': lambda s: s['n_signals_on_star'] > 1,
    'tag:ffi_2plus': lambda s: s['n_ffi'] >= 2,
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

    every = json.load(open(KEY))['stars']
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
                    row['other_signals_listed'] = sum(len(s['other_signals']) for s in sel)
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
        w.writerow(['blind_id', 'tic', 'toi', 'label', 'stratum', 'source', 'call', 'first_failed_gate', 'other_signals_kept'])
        for s in stars:
            r = now[s['blind_id']]
            w.writerow([s['blind_id'], s['tic'], s['toi'], s['label'], s['stratum'], s['source'], r['call'],
                        r.get('first_failed_gate', ''), r.get('other_signals_kept', '')])
    print(json.dumps({k: v for k, v in totals.items() if k != 'before'}, indent=1))


if __name__ == '__main__':
    main()

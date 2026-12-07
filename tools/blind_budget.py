"""Reusable grading of a sealed blind set (docs/BLIND_TESTS.md, "Reusable grading", Derek, 7 Dec 2026).

A sealed set used to be spent by one grade, because people then read which stars failed. Under reusable grading
nobody reads per-star results while the set is active, so the same stars can grade several releases:

  - each group of a set gets BUDGET grades per mode; every scoring run counts, a failed or repeated one too;
  - per-star results go to the set's sealed folder (sealed/per_star/), never to the graded folder people read;
  - a group is retired when its budget is used, when anyone opens its per-star results, or when the wear check
    fails; a retired group is never graded again, and only then may its stars be studied.

Used by the scoring scripts of the sealed sets (searches/TTS-0209, searches/TTS-0228 and later sets).

    python3 tools/blind_budget.py status /mnt/project-files/blind-test/FBS-D
    python3 tools/blind_budget.py retire /mnt/project-files/blind-test/FBS-D single-search "per-star results opened"
"""
import json, os, shutil, sys, time

BUDGET = 10


def _graded(root):
    return os.path.join(root, 'graded')


def _sealed(root):
    return os.path.join(root, 'sealed', 'per_star')


def _retired_file(root):
    return os.path.join(_graded(root), 'RETIRED.json')


def grades(root, slot):
    """Names of the grades already run on this slot (`<group>-<mode>`, or `<mode>` for a set with no groups), oldest
    first. A grade is a folder of the graded folder named `<release>-<slot>` or `<release>-<slot>-gN` with a totals.json."""
    g = _graded(root)
    out = []
    for d in sorted(os.listdir(g)) if os.path.isdir(g) else []:
        stem = d.rsplit('-g', 1)[0] if d.rsplit('-g', 1)[-1].isdigit() else d
        if stem.endswith('-' + slot) and os.path.exists(os.path.join(g, d, 'totals.json')):
            out.append(d)
    return sorted(out, key=lambda d: os.path.getmtime(os.path.join(g, d, 'totals.json')))


def retired(root):
    f = _retired_file(root)
    return json.load(open(f)) if os.path.exists(f) else {}


def seal_stray(root):
    """Move any per_star.csv left in the graded folder (written by the scoring scripts before 7 Dec 2026) into the
    sealed folder, unread. Returns how many were moved."""
    g, n = _graded(root), 0
    for d in sorted(os.listdir(g)) if os.path.isdir(g) else []:
        p = os.path.join(g, d, 'per_star.csv')
        if os.path.exists(p):
            os.makedirs(_sealed(root), exist_ok=True)
            shutil.move(p, os.path.join(_sealed(root), d + '.csv'))
            n += 1
    return n


def admit(root, release, slot, budget=BUDGET):
    """Check that this slot may be graded once more. Returns (grade number, folder for totals.json, path for the
    sealed per-star file). Stops the run if the slot is retired or its budget is used."""
    seal_stray(root)
    why = retired(root).get(slot)
    if why:
        sys.exit(f'{slot} is retired ({why["why"]}, {why["utc"]}): it cannot be graded again')
    used = grades(root, slot)
    if len(used) >= budget:
        sys.exit(f'{slot} has used its {budget} grades ({", ".join(used)}): retire it and grade on a newer set')
    k = len(used) + 1
    name = f'{release}-{slot}' if not os.path.exists(os.path.join(_graded(root), f'{release}-{slot}')) else f'{release}-{slot}-g{k}'
    return k, os.path.join(_graded(root), name), os.path.join(_sealed(root), name + '.csv')


def retire(root, slot, why):
    """Retire a slot for good and say why. Only after this may its per-star results be read."""
    r = retired(root)
    if slot in r:
        sys.exit(f'{slot} is already retired ({r[slot]["why"]})')
    os.makedirs(_graded(root), exist_ok=True)
    r[slot] = dict(why=why, utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), grades=grades(root, slot))
    json.dump(r, open(_retired_file(root), 'w'), indent=1)
    return r[slot]


def status(root, budget=BUDGET):
    g = _graded(root)
    slots = set()
    for d in sorted(os.listdir(g)) if os.path.isdir(g) else []:
        if os.path.exists(os.path.join(g, d, 'totals.json')):
            t = json.load(open(os.path.join(g, d, 'totals.json')))
            slots.add('-'.join(x for x in (t.get('groups'), t.get('mode')) if x))
    r = retired(root)
    return {s: dict(used=len(grades(root, s)), budget=budget, retired=r.get(s, {}).get('why')) for s in sorted(slots | set(r))}


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'status':
        print(json.dumps(status(sys.argv[2]), indent=1))
    elif len(sys.argv) == 5 and sys.argv[1] == 'retire':
        print(json.dumps(retire(*sys.argv[2:5]), indent=1))
    else:
        sys.exit(__doc__)

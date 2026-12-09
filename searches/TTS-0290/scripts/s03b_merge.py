"""TTS-0284 step 3b: put the cheap pair tests and the grade into the catalogue (swarm_catalog.json, written by s02_catalog.py).
Grade rule = the one TTS-0258 used for its 50 groups (re-derived from its table on 9 Dec 2026, reproduces all 50): any failed test -> 'Doubtful: <tests>';
no failed test, at least 4 solid bodies and separation, same_distance and bound_sideways all passed -> 'Holds in the cheap tests'; everything else 'Not settled'.
Written before the results were read. A missing value is 'unmeasured', never a pass."""
import json, csv, collections
N = 'searches/TTS-0290/data'
cat = json.load(open(f'{N}/swarm_catalog.json')); PT = json.load(open(f'{N}/pair_tests.json'))
for g in cat:
    r = PT.get(g['star_a'] + '+' + g['star_b']) or PT.get(g['star_b'] + '+' + g['star_a'])
    g['pair_tests'] = r['tests']; g['pair_numbers'] = r.get('numbers', {})
    t = g['pair_tests']; fails = [k for k, v in t.items() if v == 'fail']
    g['grade'] = ('Doubtful: ' + ', '.join(fails)) if fails else ('Holds in the cheap tests' if g['stars_solid'] >= 4 and all(t[k] == 'pass' for k in ('separation', 'same_distance', 'bound_sideways')) else 'Not settled')
json.dump(cat, open(f'{N}/swarm_catalog.json', 'w'), indent=1)
with open(f'{N}/swarm_catalog.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['id', 'gaia_dr4_star_a', 'gaia_dr4_star_b', 'stars_solid', 'stars_possible', 'refit_measured_of_2', 'sep_arcsec', 'dist_pc', 'grade'])
    for g in cat:
        n = g['pair_numbers']; w.writerow([g['id'], g['star_a'], g['star_b'], g['stars_solid'], g['stars_possible'], g['refit_measured'], n.get('sep_arcsec'), n.get('dist_pc'), g['grade']])
print(collections.Counter(g['grade'].split(':')[0] for g in cat))

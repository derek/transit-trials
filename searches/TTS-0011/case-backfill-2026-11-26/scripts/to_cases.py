"""Add this run's results to each case's case.yaml (tests list), skipping tests the case already shows."""
import json, os, re, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
D = json.load(open(os.path.join(HERE, '..', 'data', 'results.json')))
SRC = 'searches/TTS-0011/case-backfill-2026-11-26/data/results.json'


def sentence(k, r, s):
    o, v = r['outcome'], r['value']
    if k == 'gaia_eb_neighbour':
        if o == 'unmeasured':
            return 'Not measured: ' + r['detail']
        n = r.get('n_gaia_ebs_within_120')
        return (f"Gaia lists {n} eclipsing binar{'y' if n == 1 else 'ies'} within 2 arcminutes; "
                f"{'none' if o == 'pass' else int(v)} at this period and bright enough to make the dip.")
    if k == 'gaia_rv_scatter':
        if o == 'unmeasured':
            return 'Not measured: the star is too faint for Gaia to have published a speed scatter (rv_method_used is not 1).'
        return (f"Gaia's measured speed scatters by {v:.1f} km/s; the cutoff is 8.4 km/s"
                + (", so the star is being swung by another star, not a planet." if o == 'fail' else ', small enough for a planet.'))
    if k == 'rotation':
        if o == 'unmeasured':
            return 'Not measured: ' + r['detail'].replace('not measured: ', '') + '.'
        V = s['vet']
        return (f"The star's strongest brightness cycle is {V['rotP']:.2f} days, not the {V['P']:.3f}-day period, "
                f"twice it or half of it." if o == 'pass' else f"The period matches the star's own {V['rotP']:.2f}-day brightness cycle.")
    if k == 'seasons':
        if o == 'unmeasured':
            return 'Not measured: ' + r['detail'].replace('not measured: ', '') + '.'
        ss = s['vet']['season_snr']
        return (f"Seen in all {len(ss)} observing seasons (signal-to-noise {', '.join(f'{x:.1f}' for x in ss)}; each must be above 2)."
                if o == 'pass' else f"Weak or missing in a season (signal-to-noise {', '.join(f'{x:.1f}' for x in ss)}).")


changed = []
for tic, s in D['stars'].items():
    p = os.path.join(ROOT, 'cases', f'TIC{tic}', 'case.yaml')
    c = yaml.safe_load(open(p))
    have = {t['test'] for t in c['tests']}
    lines = []
    for k, r in s['tests'].items():
        if k in have:
            continue
        txt = sentence(k, r, s) + f' (source: {SRC})'
        lines.append('  - {test: %s, outcome: %s, result: %s}\n' % (k, r['outcome'], json.dumps(txt, ensure_ascii=False)))
    if not lines:
        continue
    L = open(p).readlines()
    i = next(n for n, l in enumerate(L) if l.startswith('tests:'))
    j = next((n for n in range(i + 1, len(L)) if re.match(r'^[a-z_]+:', L[n])), len(L))
    L[j:j] = lines
    open(p, 'w').writelines(L)
    yaml.safe_load(open(p))  # still valid
    changed.append((tic, [l.split(',')[0].split(': ')[1] for l in lines]))
print(changed)

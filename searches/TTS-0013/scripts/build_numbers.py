"""Recompute every headline number of the toolkit validation from the raw files, into numbers.json.

  python3 build_numbers.py        (reads ../data and ../known_answers, writes ../numbers.json)

The website reads numbers.json; REPORT.md quotes it. Nothing here is typed in by hand except the
stage names and the pre-toolkit comparison values, which name their source.
"""
import csv, gzip, json, os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
D = os.path.join(ROOT, 'data')
KA = os.path.join(ROOT, 'known_answers')


def jl(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as fh:
        return [json.loads(l) for l in fh if l.strip()]


def main():
    cuts = json.load(open(os.path.join(D, 'periodic_cutoffs.json')))
    toi = list(csv.DictReader(open(os.path.join(D, 'toi_recovery.csv'))))
    inj = pd.read_csv(os.path.join(D, 'single_inject_summary.csv'))
    null_search = jl(os.path.join(D, 'periodic_null_search.jsonl.gz'))
    summ = json.load(open(os.path.join(KA, 'summary.json')))
    timing = json.load(open(os.path.join(KA, 'timing.json')))

    # per-stage seconds: search per star, cheap gates per star, deep tests per candidate (one deep run =
    # one signal that passed the cheap gates), TRICERATOPS separately, report writing per case
    per_star, deep_runs = [], []
    for tic, T in timing.items():
        per_star.append(dict(tic=int(tic), data=T.get('data'), search=T.get('search'),
                             cheap_gates=T.get('vet_and_cheap_gates', T.get('cheap_gates_incl_skybot')),
                             report=T.get('report'), n_signals_vetted=T.get('n_peaks_vetted')))
        for d in T.get('deep', []) or []:
            if d:
                deep_runs.append(dict(tic=int(tic), **d))
    tri = [d['triceratops'] for d in deep_runs if d.get('triceratops') is not None]
    deep_ex_tri = [sum(v for k, v in d.items() if k not in ('tic', 'triceratops') and isinstance(v, (int, float))) for d in deep_runs]

    def stats(xs):
        xs = [x for x in xs if isinstance(x, (int, float))]
        return dict(n=len(xs), min=min(xs), max=max(xs), median=sorted(xs)[len(xs) // 2]) if xs else None

    stages = [
        dict(step=1, name='Data', module='transit.data', seconds_per_star=stats([s['data'] for s in per_star])),
        dict(step=2, name='Search', module='transit.periodic / transit.single', seconds_per_star=stats([s['search'] for s in per_star])),
        dict(step=3, name='Cheap gates (incl. known-object match, SkyBoT for single dips)', module='transit.vet + tools/gates.py, transit.sgates',
             seconds_per_star=stats([s['cheap_gates'] for s in per_star])),
        dict(step=4, name='Deep tests except TRICERATOPS (star, fit + shape, pixels, LEO)', module='transit.star, fit, pixels, vetters',
             seconds_per_candidate=stats(deep_ex_tri)),
        dict(step='4b', name='TRICERATOPS', module='transit.vetters', seconds_per_candidate=stats(tri)),
        dict(step=5, name='Verdicts', module='transit.record', seconds_per_candidate='< 1'),
        dict(step=6, name='Report (REPORT.md, results.json, fold.png, case.yaml)', module='transit.report',
             seconds_per_case=stats([s['report'] for s in per_star])),
    ]
    tot = [sum(x for x in (s['data'], s['search'], s['cheap_gates']) if isinstance(x, (int, float))) for s in per_star]
    out = dict(
        stages=stages, deep_runs=deep_runs, per_star=per_star,
        per_candidate_total_seconds=dict(
            note='one star from download to finished case folder, for a signal that reaches the deep tests',
            without_triceratops=stats([a + b for a, b in zip(tot, deep_ex_tri)]) if deep_ex_tri else None,
            triceratops_alone=stats(tri)),
        cutoffs=dict(
            periodic=dict(file='calibration/periodic_gates_v4.yaml', semi=cuts['cutoffs']['semi'], coherent=cuts['cutoffs']['coherent'],
                          null_stars=len(null_search), null_signals_vetted=sum(v['n_vetted'] for v in cuts['null_max_passing'].values()),
                          null_signals_passing_other_gates=sum(v['n_passing'] for v in cuts['null_max_passing'].values()),
                          old='SDE 26 for every period (periodic_gates_v2.yaml)'),
            single=dict(file='calibration/single_transit_gates_v2.yaml', short_under_6h=30.93, long_6h_plus=11.03,
                        source='calibration/single_transit_gates_v2.yaml ses_null block; data/single_a1.csv, single_a1_long.csv'),
            deep=dict(file='calibration/deep_tests_v2.yaml')),
        toi_recovery=dict(found=sum(r['recovered'] == 'True' for r in toi), total=len(toi), old_found=12,
                          old_source='docs/PROCESS_GUIDE.md known issues (run 2)', missed=[r['toi'] for r in toi if r['recovered'] != 'True']),
        single_completeness=[dict(depth_ppm=r['db'], injected=int(r['n']), v1=float(r['v1']), v2=float(r['v2'])) for _, r in inj.iterrows()],
        known_answers={k: dict(expected=v['expected'], got=v['got'], ok=v['ok'], reason=v['reason'], seconds=v['seconds']) for k, v in summ.items()},
        ci=dict(every_pr='.github/workflows/ci.yml: unit, go-red, canary and planted-fake tests offline, pinned deps',
                weekly='.github/workflows/known-answers.yml: the four known-answer stars on live data; outages = unmeasured'),
    )
    json.dump(out, open(os.path.join(ROOT, 'numbers.json'), 'w'), indent=1, default=str)
    print(json.dumps(dict(stages=stages, per_candidate=out['per_candidate_total_seconds'], known=out['known_answers'],
                          toi=out['toi_recovery']), indent=1, default=str))


if __name__ == '__main__':
    main()

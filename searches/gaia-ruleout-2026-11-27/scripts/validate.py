"""Score the Gaia rule-out tests of calibration/deep_tests_v4.yaml on the settled-TOI answer key.

Uses the answer key and Gaia DR3 rows of searches/vetting-tests-2026-11-26 (project folder
discovery-vetting-tests/data/: answer_key.csv with the dev/held-out split by star, gaia.jsonl.gz with each TOI host's
Gaia DR3 row). New here: Gaia DR3 orbit and acceleration solutions (nss_two_body_orbit, nss_acceleration_astro) for the
169 hosts with non_single_star > 0, through lccache.gaia_table (batched, cached), matched to the TOI period with
gaia_flags_v1's ratios and tolerance (transit.gaia_checks._period_match, the same code the toolkit runs).

    python3 searches/gaia-ruleout-2026-11-27/scripts/validate.py [--record]
"""
import gzip, importlib.util, json, os, sys

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import vetting_gates as vg  # noqa: E402
from transit.gaia_checks import _period_match, companion_min_mass_mjup, load  # noqa: E402
import yaml  # noqa: E402

DATA = '/mnt/project-files/discovery-vetting-tests/data'
MODEL = 'claude-opus-5-5'


def lccache():
    spec = importlib.util.spec_from_file_location('lc_snapshot', os.path.join(ROOT, 'tools', 'lccache.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def main():
    cal = load(1)['flags']['nss_orbit']
    lim = yaml.safe_load(open(os.path.join(ROOT, 'calibration', 'deep_tests_v4.yaml')))['rule_out_min_companion_mjup']
    vcal = vg.load(1)
    ak = pd.read_csv(os.path.join(DATA, 'answer_key.csv'))
    g = {r['tic']: r for r in (json.loads(l) for l in gzip.open(os.path.join(DATA, 'gaia.jsonl.gz')))}
    row = lambda t: g.get(int(t)) or {}
    ids = sorted({str(int(row(t)['source_id'])) for t in ak.tic
                  if row(t).get('source_id') is not None and (row(t).get('non_single_star') or 0) > 0})
    lc = lccache()
    orb, acc = lc.gaia_table(ids, 'nss_two_body_orbit'), lc.gaia_table(ids, 'nss_acceleration_astro')
    out = []
    for _, r in ak.iterrows():
        gr = row(r.tic)
        nss = gr.get('non_single_star')
        sols = []
        if gr.get('source_id') is not None and (nss or 0) > 0:
            k = str(int(gr['source_id'])); sols = list(orb.get(k) or []) + list(acc.get(k) or [])
        m = [o for o in sols if _period_match(r.P, o.get('period') if o.get('period') is not None else float('nan'),
                                             cal['period_match_ratios'], cal['period_match_tolerance'],
                                             o.get('period_error'))]
        mm = [x for x in (companion_min_mass_mjup(o, r.Ms) for o in m) if x == x]
        out.append(dict(toi=r.TOI, tic=int(r.tic), label=int(r.label), split=r.split, has_gaia=bool(gr.get('source_id')),
                        non_single_star=nss, n_solutions=len(sols), period_match=bool(m), P=r.P,
                        gaia_period=m[0].get('period') if m else None, solution=m[0].get('nss_solution_type') if m else None,
                        min_mass_mjup=max(mm) if mm else None, ruled_out=bool(mm and max(mm) > lim),
                        rv_scatter=vg.gaia_rv_scatter(gr, vcal)[0]))
    o = pd.DataFrame(out)
    o.to_csv(os.path.join(HERE, 'data', 'nss_period_match.csv'), index=False)
    lines = ['# Numbers (recomputed by scripts/validate.py from data/nss_period_match.csv)', '']
    for split in ('dev', 'holdout'):
        s = o[o.split == split]
        pl, fp = s[s.label == 1], s[s.label == 0]
        lines.append(f"- {split}: orbit at the transit period: {int(pl.period_match.sum())}/{len(pl)} planets, "
                     f"{int(fp.period_match.sum())}/{len(fp)} false positives. Ruled out (companion above {lim} Jupiter "
                     f"masses): planets lost {int(pl.ruled_out.sum())}/{len(pl)}, false positives caught "
                     f"{int(fp.ruled_out.sum())}/{len(fp)}, of which not already failed by the RV-scatter test: "
                     f"{int((fp.ruled_out & (fp.rv_scatter != 'fail')).sum())}")
    lines.append(f"- hosts with a Gaia orbit or acceleration solution looked up: {len(ids)}")
    lines.append('')
    lines.append('Matches:')
    lines.append('')
    cols = ['toi', 'tic', 'label', 'split', 'P', 'gaia_period', 'solution', 'min_mass_mjup', 'ruled_out']
    lines += ['| ' + ' | '.join(cols) + ' |', '|' + ' --- |' * len(cols)]
    lines += ['| ' + ' | '.join(f'{v:.6g}' if isinstance(v, float) else str(v) for v in r) + ' |'
              for r in o[o.period_match][cols].itertuples(index=False)]
    open(os.path.join(HERE, 'numbers.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:5]))
    if '--record' in sys.argv:
        import verdicts as vd
        run = vd.Run(sample='gaia-ruleout-2026-11-27', threshold_version='gaia_flags_v1;deep_tests_v4',
                     code_version=f'searches/gaia-ruleout-2026-11-27/scripts/validate.py;model={MODEL}', data_kind='control')
        def why(r):
            if not r['period_match']:
                return f"non_single_star={r['non_single_star']}, {r['n_solutions']} solution(s), none at the period"
            m = r['min_mass_mjup']
            mass = 'mass unknown' if m is None else f'min mass {m:.3g} Mjup'
            return f"Gaia {r['solution']} at {r['gaia_period']:.5g} d vs TOI {r['P']:.5g} d, companion {mass}"
        for r in out:
            sid = f"TOI-{r['toi']}"
            if not r['has_gaia']:
                run.add(r['tic'], 'gaia.companion', 'unmeasured', reason='no Gaia DR3 row', signal_id=sid)
            else:
                mmj = r['min_mass_mjup']
                run.add(r['tic'], 'gaia.companion', 'fail' if r['ruled_out'] else 'pass',
                        value=float(mmj) if mmj is not None and mmj == mmj and mmj != float('inf') else 0.0,
                        threshold=f'no Gaia DR3 orbit at the transit period with a companion above {lim} Mjup',
                        reason=why(r),
                        signal_id=sid)
        run.flush()
        print('recorded', len(out), 'rows')


if __name__ == '__main__':
    main()

"""Write each case's REPORT.md from its case.yaml, adding for every test whether a false positive would also pass it.
usage: python3 searches/toi-revet-batch-2026-11-26/make_reports.py   (from the repo root)"""
import yaml, os
TICS = [307036187, 45636452, 384482338, 235057120, 177037840, 237926599, 238334463, 25154148]
FP = {  # would a false positive (blended or bound eclipsing binary) also pass this test?
    'known': 'n/a',
    'second_pipeline': 'yes: a binary\'s eclipse shows in every pipeline',
    'holdout': 'yes: a binary keeps time too',
    'odd_even': 'yes, if the two stars are alike or it is diluted',
    'secondary': 'yes, if diluted or the companion is dark',
    'density': 'often: a diluted eclipse on a similar star fits too',
    'pixels': 'no for a neighbour more than ~10" away; yes for one closer than the test can resolve',
    'faint_neighbour': 'no for the stars it covers; unresolved stars are not covered',
    'companion': 'no for the host masses tested; an unseen star outside that range would',
    'ellipsoidal': 'no for a star orbiting the target itself; yes for a blend',
    'second_vetter': 'yes: most blends pass light-curve vetters',
    'fpp': 'n/a: it weighs every scenario',
    'asteroid': 'n/a',
}
for t in TICS:
    d = f'cases/TIC{t}'; c = yaml.safe_load(open(f'{d}/case.yaml'))
    L = [f"# {c['name']} ({c['id']}): re-vetting an undecided NASA candidate", '',
         "*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, "
         "as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). "
         "Nothing has been submitted anywhere.*", '',
         f"**{c['status_line']}**", '', c['headline'], '', c['summary'].strip(), '',
         f"![summary figure]({c['figures'][0]['src']})", '', f"*{c['figures'][0]['caption']}*", '',
         '## Key numbers', '', '| | Value | From |', '|---|---|---|']
    L += [f"| {f['label']} | {f['value']} | [{f['source']}]({f['source']}) |" for f in c['facts']]
    L += ['', '## The tests', '', 'The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? '
          'Where the answer is yes, passing is no evidence against it.', '',
          '| Test | Result | What we found | Would a false positive also pass? |', '|---|---|---|---|']
    L += [f"| {x['test']} | {x['outcome']} | {x['result']} | {FP.get(x['test'], '')} |" for x in c['tests']]
    for k, title in [('caveats', 'Caveats'), ('next_steps', 'What would settle it'), ]:
        if c.get(k): L += ['', f'## {title}', ''] + [f'- {s}' for s in c[k]]
    if c.get('lesson'): L += ['', '## Lesson for the process', '', c['lesson']]
    L += ['', '## Files', '', '- `numbers.md`: every number above, recomputed from the raw output named next to it.',
          '- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.', '']
    open(f'{d}/REPORT.md', 'w').write('\n'.join(L))
    print('wrote', d)

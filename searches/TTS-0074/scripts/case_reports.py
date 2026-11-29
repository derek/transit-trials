"""Write REPORT.md for TTC-0032 to TTC-0034 from their case.yaml (29 Nov 2026)."""
import yaml
HERE = __file__.rsplit('/scripts/', 1)[0]; REPO = HERE.rsplit('/searches/', 1)[0]
TIER = {'survives': 'Vetted', 'lead': 'Unconfirmed signal'}
for case in ('TTC-0032', 'TTC-0033', 'TTC-0034'):
    c = yaml.safe_load(open(f'{REPO}/cases/{case}/case.yaml'))
    L = [f"# {case} {c['code_name']}: {c['name']}" + (f" ({c['id']})" if c['id'] != c['name'] else ''), '',
         f"**Result ({TIER[c['verdict']]}): {c['status_line']}**", '', c['summary'].strip(), '']
    if c.get('origin') == 'external':
        L += ['## Found by others', ''] + [f"- [{s['label']}]({s['url']}): {s['claim']}" for s in c['sources']] + ['']
    L += ['## What was measured (29 Nov 2026, search [TTS-0074](../../searches/TTS-0074/README.md))', '', '| | |', '|---|---|']
    L += [f"| {f['label']} | {f['value']}" + (f" ({f['note']})" if f.get('note') else '') + ' |' for f in c['facts']]
    L += ['', f"![Eclipse timing]({c['figures'][0]['src']})", '', '## Tests']
    L += [f"- **{t['test']}**" + (f" ({t['label']}, {t['outcome']})" if t.get('label') else f" ({t['outcome']})") + f": {t['result']}" for t in c['tests']]
    L += ['', '## Caveats'] + [f'- {x}' for x in c['caveats']]
    L += ['', '## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)']
    L += [f"- **{p['id']}** ({p['when']}): {p['claim']} *How checked:* {p['how']}" for p in c['predictions']]
    L += ['', '## Records',
          '- Verdicts table run `2026-11-29_ttc-0032-0034-cases_7c3c58` (see `searches/TTS-0074/scripts/record_case_verdicts.py`).',
          '- Numbers: `searches/TTS-0074/data/final_fit.json`, `holdout.json`, `light_check.json`, `dr4_forecast.json`, `period_scan.json`'
          + (', `rv_check.json`' if case == 'TTC-0034' else '') + '. Scripts: `searches/TTS-0074/scripts/` (`period_scan.py`, `final_fit.py`, `holdout.py`, `light_check.py`, `dr4_forecast.py`, `case_figs.py`' + (', `rv_check.py`' if case == 'TTC-0034' else '') + ').',
          '- Literature look-up: `literature/literature_lookup.json`.', '- Nothing has been sent outside the project.', '']
    open(f'{REPO}/cases/{case}/REPORT.md', 'w').write('\n'.join(L))
    print(case, len(L))

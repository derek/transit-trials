"""Writes cases/TTC-0029..0031/REPORT.md from each case.yaml plus the raw numbers in data/ (run from the repo root)."""
import json, yaml, pandas as pd
S = json.load(open('searches/TTS-0073/data/survivors.json'))
loo = json.load(open('searches/TTS-0073/data/leave_one_out.json'))
R = {int(r['tic']): r for r in pd.read_csv('searches/TTS-0073/data/results.csv').to_dict('records')}
TIER = {'survives': 'Vetted', 'lead': 'Unconfirmed signal'}
for folder, tic in (('TTC-0029', 54041318), ('TTC-0030', 324115214), ('TTC-0031', 399694500)):
    c = yaml.safe_load(open(f'cases/{folder}/case.yaml')); s = S[str(tic)]; r = R[tic]; l = loo[str(tic)]
    g = [x for x in s['gaia_dr3'] if x['nss_solution_type'] == s['used_solution']][0]
    sep = s['c_by_eclipse']
    txt = f"""# {folder} {c['code_name']}: TIC {tic}

**Result ({TIER[c['verdict']]}): {c['status_line']}**

{c['summary'].strip()}

## What was measured (29 Nov 2026, search [TTS-0073](../../searches/TTS-0073/README.md))

| | |
|---|---|
| Eclipse period | {s['P_true']:.6f} days (search period {r['search_P']:.6f} d; period check: {r['period_decision']}) |
| Eclipse depths | {100*s['depth_main']:.2f}% and {100*(s['depth_second'] or 0):.2f}% (second eclipse at phase {s['second_phase']:.3f}) |
| Eclipses timed | {s['n_eclipses']} in {s['sectors_timed']} TESS sectors (sectors {str(r['sectors_tesscut']).replace(';', ', ')} from our own photometry of TESS cut-outs) |
| Gaia DR3 orbit used | {s['used_solution']}: {g['period']:.1f} ± {g['period_error']:.1f} days, eccentricity {g['eccentricity']:.2f} |
| Delay Gaia's orbit predicts | {s['predicted_swing_ptp_min']:.1f} minutes from earliest to latest, if the eclipsing pair is the star Gaia sees |
| Fitted size c | {s['c']:+.2f} ± {s['c_err']:.2f} (deeper eclipses {sep['main']['c']:+.2f} ± {sep['main']['c_err']:.2f}, shallower {sep['second']['c']:+.2f} ± {sep['second']['c_err']:.2f}) |
| Noise ceiling | largest of 12 fakes {r['fake_c_max']:.2f}: the real size is {abs(s['c'])/r['fake_c_max']:.0f} times larger (rule 5) |
| Planted delay of size 1 | recovered at {r['injected_c1']:.2f} |
| Leave one season out | sizes {l['c_min']:+.2f} to {l['c_max']:+.2f} over {l['seasons']} seasons |
| Timing scatter | {s['rms_line_min']:.1f} minutes around a constant schedule, {s['rms_gaia_min']:.1f} minutes after the Gaia delay |
| Pixel test | {r['pixel']}: {r['pixel_why']} ({int(r['pixel_sectors'])} sectors; frozen deep_tests_v6) |

How the test works, in plain words: Gaia measured the star going round a partner and so knows when the
star is on the near and the far side of that orbit. If the eclipsing pair is part of that orbit, its
eclipses must come a little late on the far side and a little early on the near side, because the light
has further to travel. We fix the orbit's period, shape and timing to Gaia's numbers and let only the
size of the delay (c) float. c = 0 would mean the eclipses ignore Gaia's orbit; a size near 1 means the
eclipses ride on it. The sign of c would say whether the pair is the star Gaia sees (+) or its partner
(-), but our check of that sign on four published triples was mixed, so no reading here depends on it.

![Eclipse timing](figures/oc_{tic}.png)

## Tests
""" + '\n'.join(f"- **{t['test']}** ({t['outcome']}): {t['result']}" for t in c['tests']) + """

## Caveats
""" + '\n'.join(f'- {x}' for x in c['caveats']) + """

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
""" + '\n'.join(f"- **{p['id']}** ({p['when']}): {p['claim']} *How checked:* {p['how']}" for p in c['predictions']) + f"""

## Records
- Verdicts table run `2026-11-29_gaia-dark-partner-triples-followup_ee1174` (tests `pixel.host`, `novelty.literature`,
  `etv.period_check`, `etv.gaia_orbit_timing`, `etv.injection_recovery`, `verdict`).
- Numbers: `searches/TTS-0073/data/survivors.json`, `results.csv`, `timing/{tic}.json` (every eclipse time in `timing/{tic}.npz`),
  `pixels/{tic}.json`, `leave_one_out.json`. Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
"""
    open(f'cases/{folder}/REPORT.md', 'w').write(txt)
    print(folder, c['verdict'])

"""H-0173 test, step 2: are the stars that fail only the upside-down condition known eclipsing pairs?
Lists (each by position, Gaia J2016 positions moved to J2000; mirror recorded; a list that does not answer = UNMEASURED):
 TESS Ten Thousand vetted EBs (Kostov+2025 table3) + SuperWASP false-positive list: tools/gaia_edgeon/helpers.known_eb_lists
 VSX (VizieR B/vsx/vsx, 10" cone; any type starting with E counts as an eclipsing pair)
 Gaia DR3 eclipsing-binary table (VizieR I/358/veb, 2" cone around the J2016 position)"""
import sys, json, pandas as pd
sys.path.insert(0, '/home/user/transit-trials/tools/gaia_edgeon')
import helpers as H
R = '/home/user/transit-trials/searches/'
d = pd.read_csv('data/all_chance_rows.csv'); d = d[d.fails_only_updown]
SAMPLE = {'TTS-0165': 'TTS-0152', 'TTS-0169': 'TTS-0169', 'TTS-0170': 'TTS-0170', 'TTS-0172': 'TTS-0172', 'TTS-0173': 'TTS-0173'}
out = []
for _, r in d.iterrows():
    s = pd.read_csv(R + SAMPLE[r.source] + '/data/sample.csv'); s = s[s.tic == r.tic].iloc[0]
    o = dict(slice=r.slice, source=r.source, tic=int(r.tic), gaia_dr4=int(s.source_id), gaia_P=s.period, solution=s.solution_type)
    o.update(H.known_eb_lists(r.tic, s.ra, s.dec, s.pmra, s.pmdec))
    ra2, de2 = H.j2000(s.ra, s.dec, s.pmra, s.pmdec)
    try:
        rows, m = H.query('B/vsx/vsx', {'-c': f'{ra2:.6f} {de2:+.6f}', '-c.rs': 10}); o['vsx_source'] = m
        o['vsx'] = '; '.join(f"{x.get('Name')} type {x.get('Type')} P={x.get('Period')}" for x in rows)
        o['vsx_eclipsing'] = any((x.get('Type') or '').startswith('E') for x in rows)
    except H.Unmeasured as e: o['vsx'] = 'UNMEASURED ' + str(e)[:150]; o['vsx_eclipsing'] = None
    try:
        rows, m = H.query('I/358/veb', {'-c': f'{s.ra:.6f} {s.dec:+.6f}', '-c.rs': 2}); o['dr3eb_source'] = m
        o['dr3_eb'] = '; '.join(f"DR3 {x.get('Source')} P={1/float(x['Freq']) if x.get('Freq') else '?'} d" for x in rows)
    except H.Unmeasured as e: o['dr3_eb'] = 'UNMEASURED ' + str(e)[:150]
    print(o, flush=True); out.append(o)
pd.DataFrame(out).to_csv('data/lists.csv', index=False)

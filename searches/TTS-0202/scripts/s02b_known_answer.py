"""Known-answer check for s02: TIC 407586428 (SuperWASP EB, TTS-0173) and TIC 247402658 (VSX row, TTS-0173) must be found;
Algol (VSX EA) and the Gaia DR3 EB table's first rows near a known DR3 EB position must answer too."""
import sys, pandas as pd
sys.path.insert(0, '/home/user/transit-trials/tools/gaia_edgeon'); import helpers as H
s = pd.read_csv('/home/user/transit-trials/searches/TTS-0173/data/sample.csv')
for t in (407586428, 247402658):
    x = s[s.tic == t].iloc[0]; ra2, de2 = H.j2000(x.ra, x.dec, x.pmra, x.pmdec)
    print(t, H.known_eb_lists(t, x.ra, x.dec, x.pmra, x.pmdec))
    print(t, 'VSX', H.query('B/vsx/vsx', {'-c': f'{ra2:.6f} {de2:+.6f}', '-c.rs': 10}))
print('Algol VSX', H.query('B/vsx/vsx', {'-c': '47.042209 +40.955648', '-c.rs': 10}))
rows, m = H.query('I/358/veb', {'-out.max': 1}); print('DR3 EB first row', rows[:1], m)
if rows:
    k = [c for c in rows[0] if c.upper().startswith('RA')]; print(k)

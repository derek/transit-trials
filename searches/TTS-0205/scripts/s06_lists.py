"""NASA lists (TOI, CTOI, SPOC TCE at ratios n/m <= 10; TESS-SPOC FFI report via known.ffi_check, MAST answered on 6 Dec 07:50Z) and known eclipsing-pair lists
(TESS Ten Thousand, SuperWASP via helpers; VSX by 8 arcsec cone, VizieR Harvard first) for the stars that dip."""
import sys, json, pandas as pd
sys.path.insert(0, 'scripts')
import helpers as H
from transit import known
pass

s = pd.read_csv('data/sample.csv').set_index('tic')
SIG = {388560514: 2.75558, 373806689: 2.5533, 131498839: 3.86937, 452932652: 1.37044, 358463507: 2.71348, 400123783: 2.45525, 121931822: 3.93949, 120592592: 3.41962, 72182758: 3.4992}
out = {}
for tic, P in SIG.items():
    r = s.loc[tic]; o = {}
    try:
        kn = known.for_star(tic); o['known_periods'] = kn.get('known_periods'); o['tce_periods'] = kn.get('tce_periods')
        o['fetched_utc'] = kn.get('fetched_utc')
    except Exception as e: o['known'] = 'UNMEASURED ' + str(e)[:150]
    try: o['ffi'] = known.ffi_check(tic, P) if hasattr(known, 'ffi_check') else 'no ffi_check'
    except Exception as e: o['ffi'] = 'UNMEASURED ' + str(e)[:150]
    try: o['eb_lists'] = H.known_eb_lists(tic, r.ra, r.dec, 0, 0)
    except Exception as e: o['eb_lists'] = 'UNMEASURED ' + str(e)[:150]
    try:
        rows, m = H.query('B/vsx/vsx', {'-c': f'{r.ra:.6f} {r.dec:+.6f}', '-c.rs': 8}); o['vsx'] = (m, rows[:3])
    except Exception as e: o['vsx'] = 'UNMEASURED ' + str(e)[:150]
    out[tic] = o; print(tic, json.dumps(o, default=str)[:900], flush=True)
json.dump(out, open('data/lists.json', 'w'), indent=1, default=str)

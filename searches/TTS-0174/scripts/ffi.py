"""NASA's second list: TESS-SPOC full-frame detection reports at MAST (known.ffi_check) for each lead, at the TESS
orbit period. Writes ffi_check.csv."""
import pandas as pd
from transit import known
O = pd.read_csv('stars.csv'); L = O[O.cls.str.startswith('uncat')]
rows = []
for r in L.itertuples():
    try:
        c = known.ffi_check(int(r.tic), P=r.P_orbit_tess)
        rows.append(dict(tic=r.tic, P=r.P_orbit_tess, flag=c.extra.get('flag'), n_match=c.value, verdict=getattr(c, 'verdict', None), reason=c.reason))
    except Exception as e:
        rows.append(dict(tic=r.tic, P=r.P_orbit_tess, flag='UNMEASURED', reason=f'{type(e).__name__}: {e}'[:200]))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv('ffi_check.csv', index=False)

"""NASA's second list: TESS-SPOC full-frame detection reports at MAST (known.ffi_check) for every star with an
uncatalogued repeating eclipse (and its 2x period when odd and even dips differ). Writes data/ffi_check.csv."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pandas as pd
from transit import known
D = os.path.join(HERE, '..', 'data')
S = pd.read_csv(os.path.join(D, 'stars.csv'))
lead = S[S.cls == 'uncatalogued repeating eclipse (lead)']
rows = []
for r in lead.itertuples():
    c = known.ffi_check(int(r.tic), P=r.P)
    rows.append(dict(tic=r.tic, P=r.P, flag=c.extra.get('flag'), n_match=c.value, reason=c.reason))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(os.path.join(D, 'ffi_check.csv'), index=False)

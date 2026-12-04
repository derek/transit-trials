"""Fold the NASA full-frame (TESS-SPOC FFI) report check into the classes, write data/stars.csv, numbers.json."""
import json, pandas as pd
O = pd.read_csv('stars.csv'); F = pd.read_csv('ffi_check.csv')
for r in F.itertuples():
    i = O.index[O.tic == r.tic][0]
    O.loc[i, 'ffi'] = str(r.reason)[:200]
    if r.flag is True or str(r.flag) == 'True':
        O.loc[i, 'cls'] = 'known to NASA (TOI/TCE)'; O.loc[i, 'why'] = "NASA TESS-SPOC full-frame report at this period (never a TOI/CTOI)"
    elif str(r.flag) == 'UNMEASURED':
        O.loc[i, 'why'] = 'NASA full-frame report check unmeasured'
O.to_csv('stars.csv', index=False)
num = json.load(open('numbers.json')); num['classes'] = O.cls.value_counts().to_dict()
num['ffi_checked'] = len(F); num['ffi_fetched_utc'] = '2026-12-04T21:52:56Z'
json.dump(num, open('numbers.json', 'w'), indent=1, default=str); print(num['classes'])

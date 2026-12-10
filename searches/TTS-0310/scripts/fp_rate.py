"""Does a Gaia-tilt mismatch go with a TFOPWG false-positive label? All 413 TTS-0269 stars (one TOI per star as in TTS-0269)."""
import pandas as pd, math, json
P = pd.read_csv('../TTS-0269/data/tilt_pairs.csv')
toi = pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-08.csv')[['TOI','TFOPWG Disposition']]
P = P[P.disp.isin(['PC','CP','KP'])].merge(toi, on='TOI', how='left')
print(len(P), P['TFOPWG Disposition'].value_counts(dropna=False).to_dict())
def wil(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/2/n)/d; h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return round(p,3), round(c-h,3), round(c+h,3)
res = {}
for name, g in [('mismatch', P[P.mismatch]), ('aligned', P[~P.mismatch]), ('mismatch_tilt_err<=2_and_45+', P[P.mismatch & (P.inclination_error<=2) & (P.tilt>=45)])]:
    n = len(g); k = int((g['TFOPWG Disposition']=='FP').sum()); a = int((g['TFOPWG Disposition']=='APC').sum())
    res[name] = dict(n=n, FP=k, FP_rate_wilson=wil(k,n), APC=a)
    print(name, res[name])
json.dump(res, open('data/fp_rate.json','w'), indent=1)

"""Score the upside-down Gaia check (rule: data/RULE_WRITTEN_FIRST.md) from data/null_check.csv."""
import json, numpy as np, pandas as pd
def ci(k, n, z=1.959964):
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return [round(c-h, 3), round(c+h, 3)]
O = pd.read_csv('data/null_check.csv'); O['beats'] = O.real_snr_gaia_eph > O.null_best_snr; O['few'] = O.n_dips <= 3
res = {}
for few in (True, False):
    for td in (False, True):
        g = O[(O.few == few) & (O.tess_dips == td)]; k, n = int(g.beats.sum()), len(g)
        res[f"{'3 dips' if few else '4+ dips'}, {'TESS dip' if td else 'no TESS dip'}"] = dict(k=k, n=n, share=round(k/n, 3) if n else None,
            ci95=ci(k, n) if n else None, median_real_snr=round(float(g.real_snr_gaia_eph.median()), 2) if n else None,
            median_null_best=round(float(g.null_best_snr.median()), 2) if n else None)
a = res['3 dips, no TESS dip']; b = res['4+ dips, TESS dip']
res['reading'] = ('mostly noise' if (a['share'] < 0.5*b['share'] and a['ci95'][1] < b['ci95'][0]) else
                  'as strong as real ones' if b['ci95'][0] <= a['share'] <= b['ci95'][1] else 'inconclusive')
json.dump(res, open('data/null_result.json', 'w'), indent=1); print(json.dumps(res, indent=1))

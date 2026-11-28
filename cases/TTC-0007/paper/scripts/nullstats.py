# Summarise the search null and extrapolate the noise maximum to the full 4,028-star survey (Gumbel fit).
import numpy as np, json, glob
from scipy.stats import gumbel_r
N=[json.loads(l) for f in glob.glob('../data/null_search*.jsonl') for l in open(f)]
seen={}; [seen.setdefault(r['tic'],r) for r in N if 'inv_sde' in r]; R=list(seen.values())
inv=np.array([r['inv_sde'] for r in R]); fwd=np.array([r['sde'] for r in R])
quiet=inv[inv<20]   # stars whose inverted search found real variability (sinusoids flip too) are excluded from the fit
loc,sc=gumbel_r.fit(quiet)
Nsurvey=4028; exp_max=gumbel_r.ppf(1-1/Nsurvey,loc,sc); p999=gumbel_r.ppf(1-0.001/Nsurvey,loc,sc)
out=dict(n=len(inv),n_quiet=len(quiet),median=float(np.median(inv)),max_all=float(inv.max()),max_quiet=float(quiet.max()),
  n_above_9=int((inv>9).sum()),frac_above_9=float((inv>9).mean()),n_above_9_quiet=int((quiet>9).sum()),
  gumbel_loc=float(loc),gumbel_scale=float(sc),expected_max_4028=float(exp_max),sde_for_0p1pct_survey_FAP=float(p999),
  expected_noise_stars_above_9_in_survey=float(Nsurvey*gumbel_r.sf(9,loc,sc)),
  forward_median=float(np.median(fwd)),frac_forward_above_9=float((fwd>9).mean()))
for k,v in out.items(): print(k,v)
json.dump(out,open('../data/null_stats.json','w'),indent=1)

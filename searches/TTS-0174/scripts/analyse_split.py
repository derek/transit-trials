"""One rule for real and upside-down runs: a peak 'matches' a target period T if its search score is above the frozen
periodic_gates_v8 cut for its mode and P/T or P/(T/2) is within tol = max(3 sigma_T/T, 1%) of 1 (eclipse period = orbit
period, or half of it when both eclipses look alike). Targets: Gaia's period (the test) and 20 decoy periods per star
drawn from 10-30 d away from any n/m<=4 ratio of Gaia's period (the chance rate). Writes matches.csv, numbers.json."""
import json, numpy as np, pandas as pd
import gates
CAL = gates.load('periodic_gates', 8); CUT = dict(CAL['gates'][0]['cut_by']['cuts'])
S = pd.read_csv('sample.csv').set_index('tic')
rec = {}
for l in open('search.jsonl'):
    d = json.loads(l); rec[(d['tic'], bool(d.get('invert')))] = d
rng = np.random.default_rng(2152)
def near_ratio(x, T):
    return any(abs(x * m / (T * n) - 1) < 0.03 for n in range(1, 5) for m in range(1, 5))
def hits(peaks, T, sig):
    tol = max(3 * sig / T, 0.01); out = []
    for p in peaks:
        if p['sde'] <= CUT.get(p['mode'], np.inf): continue
        for k, f in (('P', 1.0), ('P/2', 0.5)):
            if abs(p['P'] / (T * f) - 1) < tol: out.append(dict(p, which=k, rel=p['P'] / (T * f) - 1))
    return out
import json as J
SRC={int(k):v for k,v in J.load(open('source.json')).items()}
rows, dec = [], {False: [0, 0], True: [0, 0]}
dsrc={(a,b):[0,0] for a in ('spoc','qlp') for b in (False,True)}
unmeas = []
for tic, r in S.iterrows():
    T, sig = r.period, r.period_error
    decoys = []
    while len(decoys) < 20:
        x = rng.uniform(10, 30)
        if not near_ratio(x, T): decoys.append(x)
    for inv in (False, True):
        d = rec.get((tic, inv))
        if d is None or 'error' in d:
            if not inv: unmeas.append((tic, (d or {}).get('error', 'not run')))
            continue
        h = hits(d['peaks'], T, sig)
        for x in decoys:
            h2=bool(hits(d['peaks'], x, x * 0.003)); dec[inv][0] += 1; dec[inv][1] += h2; dsrc[(SRC[tic],inv)][0]+=1; dsrc[(SRC[tic],inv)][1]+=h2
        for p in h:
            rows.append(dict(tic=tic, invert=inv, gaia_P=T, gaia_P_err=sig, incl=r.inclination, G=r.phot_g_mean_mag,
                             P=p['P'], which=p['which'], rel=p['rel'], sde=p['sde'], mode=p['mode'], depth=p['depth'],
                             dur_h=24 * p['dur'], t0=p['t0']))
M = pd.DataFrame(rows); M.to_csv('/tmp/matches_chk.csv', index=False)
n_meas = len(S) - len(unmeas)
num = dict(stars=len(S), measured=n_meas, unmeasured=len(unmeas), cuts=CUT,
           real_stars_matching=int(M[~M.invert].tic.nunique()) if len(M) else 0,
           null_stars_matching=int(M[M.invert].tic.nunique()) if len(M) else 0,
           decoy_windows_real=dec[False], decoy_windows_inverted=dec[True], unmeasured_list=unmeas)
json.dump(num, open('/tmp/numbers_chk.json', 'w'), indent=1, default=str)
print({str(k):v for k,v in dsrc.items()})
M['src']=M.tic.map(SRC)
print(M.groupby(['src','invert']).tic.nunique().to_dict())
print({k:sum(1 for t,v in SRC.items() if v==k) for k in ('spoc','qlp')})

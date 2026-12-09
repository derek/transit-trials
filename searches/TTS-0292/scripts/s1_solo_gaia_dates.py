"""Q-0055: does Gaia DR4 epoch photometry (a second set of dates) rule out any orbital period for Solo (TIC 193980106, TTC-0012)?
Source: ESA DataLink (EPOCH_PHOTOMETRY, Gaia DR4 2083119714778755840), saved to data/solo_epoch.xml. Rule fixed before looking:
a period is EXCLUDED if at least one Gaia epoch falls inside the 8.8 h dip (central 90%) and the mean flux of those epochs is not
below -depth/2 (-3,400 ppm); periods with no epoch inside the dip are NOT MEASURED. Fakes: the same rule on the real epochs with a
0.68% dip planted at random true periods 118-166 d (recovery = the rule sees the dip)."""
import sys, io, json, numpy as np
from astropy.io.votable import parse
t = parse(io.BytesIO(open('searches/TTS-0292/data/solo_epoch.xml','rb').read())).get_first_table().to_table().to_pandas()
t = t[np.isfinite(t.g_flux)]
bt = t.g_obs_time.values + 2455197.5 - 2457000          # Gaia time (TCB-2455197.5) -> BTJD
f = t.g_flux.values; med = np.median(f); rel = f/med - 1
t0, dur, depth = 3575.8465, 8.8/24, 0.0068
cov = lambda P: np.abs(((bt - t0 + P/2) % P) - P/2) < dur/2*0.9
Ps = np.arange(118.45, 166.10, 0.01); nin = np.array([cov(P).sum() for P in Ps])
ex = [float(P) for P, n in zip(Ps, nin) if n and rel[cov(P)].mean() > -depth/2]
ok = [float(P) for P, n in zip(Ps, nin) if n and rel[cov(P)].mean() <= -depth/2]
rng = np.random.default_rng(1); seen = tested = 0
for P in rng.uniform(118.45, 166.1, 2000):
    c = cov(P)
    if not c.sum(): continue
    tested += 1; fl = rel.copy(); fl[c] -= depth; seen += fl[c].mean() < -depth/2
def ranges(v):
    out=[]; 
    for x in v:
        if out and x-out[-1][1] < 0.0151: out[-1][1]=x
        else: out.append([x,x])
    return [[round(a,2),round(b,2)] for a,b in out]
res = dict(epochs=len(t), btjd_range=[float(bt.min()), float(bt.max())], scatter_ppm=float(1.4826*np.median(abs(rel-np.median(rel)))*1e6),
  grid_periods=len(Ps), not_measured=int((nin==0).sum()), tested=len(ex)+len(ok), excluded=len(ex), still_allowed=len(ok),
  excluded_ranges_d=ranges(ex), fakes_tested=tested, fakes_seen=int(seen))
json.dump(res, open('searches/TTS-0292/data/solo_gaia_dates.json','w'), indent=1); print(json.dumps(res)[:1500])

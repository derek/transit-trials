"""Per release (dr3|dr4): pairs, shifted-sky control and planted fake pairs (see ../PLAN.md)."""
import sys, json, glob
import numpy as np, pandas as pd
sys.path.insert(0, '.')
import finder as F
REL = sys.argv[1]                       # dr3 or dr4
rng = np.random.default_rng(286)

if REL == 'dr3':
    stars = pd.read_parquet('/tmp/fp/dr3/all_dr3.parquet')
else:
    stars = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/tmp/fp/dr4/[hgf]*.csv'))], ignore_index=True)
    stars = stars.drop_duplicates('source_id').reset_index(drop=True)
    stars.to_parquet('/tmp/fp/dr4/all_dr4.parquet')
print(REL, 'rows', len(stars), flush=True)
d = F.prep(stars)
print('after star cuts', len(d), flush=True)
pairs = F.find_pairs(d)
pairs.to_parquet(f'/tmp/fp/{REL}_pairs.parquet')
print('pairs', len(pairs), pairs.groupby('bin').size().to_dict(), flush=True)

# control
ctrl = F.control(d)
cc = np.array([[int((c.bin == b).sum()) for b in range(5)] for c in ctrl])
print('control ordered counts per offset', cc.tolist(), flush=True)

# fakes
inpair = set(pairs.id1) | set(pairs.id2)
par = d[~d.source_id.isin(inpair)].sample(20000, random_state=286).reset_index(drop=True)
n = len(par)
sep = 10 ** rng.uniform(np.log10(F.BINS[0]), np.log10(F.BINS[-1]), n)
dist_pc = 1000 / par.parallax.values
theta = sep / dist_pc                    # arcsec
pa = rng.uniform(0, 2 * np.pi, n)
vorb = 29.8 * np.sqrt(5 / sep)
u = rng.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
dpm = vorb[:, None] * u[:, :2] * par.parallax.values[:, None] / F.K
sc = rng.uniform(0.7, 1.5, n)
ep, ea, ed = par.parallax_error.values * sc, par.pmra_error.values * sc, par.pmdec_error.values * sc
fk = par.copy()
fk['source_id'] = 9_000_000_000_000_000_000 + np.arange(n)
fk['ra'] = (par.ra.values + theta / 3600 * np.sin(pa) / np.cos(np.radians(par.dec.values))) % 360
fk['dec'] = par.dec.values + theta / 3600 * np.cos(pa)
fk['parallax'] = par.parallax.values + rng.normal(size=n) * np.hypot(par.parallax_error.values, ep)
fk['pmra'] = par.pmra.values + dpm[:, 0] + rng.normal(size=n) * np.hypot(par.pmra_error.values, ea)
fk['pmdec'] = par.pmdec.values + dpm[:, 1] + rng.normal(size=n) * np.hypot(par.pmdec_error.values, ed)
fk['parallax_error'], fk['pmra_error'], fk['pmdec_error'] = ep, ea, ed
fk['sep_true'] = sep
fk['parent'] = par.source_id.values
fp = F.prep(fk)                                  # fakes must pass the same star cuts
print('fakes passing star cuts', len(fp), 'of', n, flush=True)
allp = F.find_pairs(pd.concat([d, fp.drop(columns=['sep_true', 'parent'])], ignore_index=True))
got = set(zip(allp.id1, allp.id2)) | set(zip(allp.id2, allp.id1))
fp['bin'] = np.digitize(fp.sep_true, F.BINS[1:-1])
fp['rec'] = [(p, f) in got for p, f in zip(fp.parent, fp.source_id)]
from math import sqrt
def wil(h, n_):
    if n_ == 0: return [None, None]
    p = h / n_; z = 1.96
    return [(p + z*z/2/n_ - z*sqrt(p*(1-p)/n_ + z*z/4/n_/n_)) / (1+z*z/n_), (p + z*z/2/n_ + z*sqrt(p*(1-p)/n_ + z*z/4/n_/n_)) / (1+z*z/n_)]
# split the loss: eligible = the pair passes every pair cut when the fake and its parent are alone
alone = pd.concat([fp.drop(columns=['sep_true', 'parent']), d[d.source_id.isin(set(fp.parent))]], ignore_index=True)
ali = F.find_pairs(alone)
gota = set(zip(ali.id1, ali.id2)) | set(zip(ali.id2, ali.id1))
fp['elig'] = [(p, f) in gota for p, f in zip(fp.parent, fp.source_id)]
rows = []
for b in range(5):
    s = fp[fp.bin == b]; h = int(s.rec.sum())
    e_ = int(s.elig.sum()); he = int((s.rec & s.elig).sum())
    rows.append({'bin': b, 'fakes': len(s), 'recovered': h, 'eligible_alone': e_, 'recovered_of_eligible': he, 'frac_of_eligible': he / max(e_, 1), 'wilson95_of_eligible': wil(he, e_), 'frac': h / max(len(s), 1), 'wilson95': wil(h, len(s))})
    print(rows[-1], flush=True)
json.dump({'control_ordered_counts_per_offset': cc.tolist(), 'fakes_total': n, 'fakes_pass_star_cuts': len(fp),
           'fake_recovery': rows, 'real_pairs_by_bin': pairs.groupby('bin').size().reindex(range(5), fill_value=0).tolist()},
          open(f'../data/{REL}_control_fakes.json', 'w'), indent=1)

"""Give each tier-1 star (TTS-0058 lists) its TIC id and its QLP coverage in the sampled sectors.
TIC: nearest TIC v8.2 star within 2" after moving TIC positions (epoch 2000) to Gaia DR3's epoch 2016
with the TIC proper motion, |GAIAmag - G| < 0.5, no ARTIFACT/DUPLICATE rows, a SPLIT row only when its Gaia id equals the DR3 id. Stars in a cone
that failed stay unmeasured (tic = -2). QLP: TIC id listed in a sector's QLP target list.
usage: match.py TIER1_DIR TIC_DIR QLP_DIR OUT_DIR"""
import sys, glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
T1, TD, QD, OUT = sys.argv[1:5]
def xyz(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)]
cones = []
for f in sorted(glob.glob(f'{TD}/*.parquet')):
    name, ra, dec = f.split('/')[-1][:-8].split('_'); cones.append((name, float(ra), float(dec)))
tic = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'{TD}/*.parquet'))]).drop_duplicates('ID')
tic = tic[~tic.disposition.fillna('').isin(['ARTIFACT', 'DUPLICATE'])]
split = (tic.disposition.fillna('') == 'SPLIT').values
pmr = tic.pmRA.fillna(0).values; pmd = tic.pmDEC.fillna(0).values
dec16 = tic.dec.values + pmd * 16 / 3.6e6
ra16 = tic.ra.values + pmr * 16 / 3.6e6 / np.cos(np.radians(tic.dec.values))
tree = cKDTree(xyz(ra16, dec16))
qlp = {}
for f in sorted(glob.glob(f'{QD}/s*.csv')):
    q = pd.read_csv(f); qlp[int(f[-8:-4])] = q
summary = {}
for patch in ['ncvz', 'scvz']:
    d = pd.read_csv(f'{T1}/tier1_{patch}.csv.gz')
    # covered = within 0.5 deg of a cone that answered
    cc = np.array([(r, de) for n, r, de in cones if n == patch])
    ctree = cKDTree(xyz(cc[:, 0], cc[:, 1])) if len(cc) else None
    dist_c = ctree.query(xyz(d.ra.values, d.dec.values))[0] if ctree else np.full(len(d), 9.)
    covered = dist_c < 2*np.sin(np.radians(0.5)/2)
    nn = tree.query(xyz(d.ra.values, d.dec.values), k=3, distance_upper_bound=2*np.sin(np.radians(2/3600)/2))
    out_tic = np.full(len(d), -2, dtype=np.int64); sep = np.full(len(d), np.nan); amb = np.zeros(len(d), bool)
    dr2same = np.zeros(len(d), bool)
    G = d.phot_g_mean_mag.values
    for i in range(len(d)):
        if not covered[i]: continue
        ok = [(dd, j) for dd, j in zip(nn[0][i], nn[1][i]) if np.isfinite(dd) and abs(tic.GAIAmag.values[j] - G[i]) < 0.5]
        exact = [j for dd, j in ok if str(tic.GAIA.values[j]) == str(d.source_id.values[i])]
        ok = [(dd, j) for dd, j in ok if (not split[j]) or j in exact]   # a SPLIT row only on an exact Gaia id
        if not ok: out_tic[i] = -1; continue
        j = exact[0] if exact else ok[0][1]
        out_tic[i] = int(tic.ID.values[j]); sep[i] = 2*np.degrees(np.arcsin(min(ok, key=lambda x: x[0])[0]/2))*3600
        amb[i] = len(ok) > 1 and not exact; dr2same[i] = bool(exact)
    d['tic_v82'] = out_tic; d['tic_sep_arcsec'] = np.round(sep, 3); d['tic_ambiguous'] = amb
    d['tic_gaia_id_equal'] = dr2same
    secs = sorted(s for s, q in qlp.items() if (q.patch == patch).any())
    have = np.zeros(len(d), int); lst = [[] for _ in range(len(d))]; per_sector = {}
    for s in secs:
        ids = set(qlp[s].tic[qlp[s].patch == patch].astype(np.int64))
        m = np.array([t > 0 and t in ids for t in out_tic]); have += m
        for i in np.where(m)[0]: lst[i].append(s)
        per_sector[s] = {'listed': int(m.sum()), 'listed_G_lt_14': int((m & (G < 14.0)).sum()),
                         'listed_G_14_14.5': int((m & (G >= 14.0) & (G < 14.5)).sum())}
    d['qlp_sampled_sectors'] = [';'.join(map(str, x)) for x in lst]; d['n_qlp_sampled'] = have
    # check: TTS-0058's TESS-SPOC matches must get the same TIC id
    sp = d[(d.tic > 0) & (d.tic_v82 >= -1)]; agree = int((sp.tic == sp.tic_v82).sum())
    gb = pd.cut(d.phot_g_mean_mag, [13.5, 14.0, 14.5, 15.0, 15.5, 16.0, 16.5], right=False)
    meas = d.tic_v82 >= -1
    byg = d[meas].groupby(gb[meas], observed=False).apply(lambda x: {'n': len(x), 'with_tic': int((x.tic_v82 > 0).sum()),
        'qlp_any': int((x.n_qlp_sampled > 0).sum()), 'qlp_all': int((x.n_qlp_sampled == len(secs)).sum())}).to_dict()
    summary[patch] = dict(n=len(d), cone_unmeasured=int((~covered).sum()), with_tic=int((out_tic > 0).sum()),
        no_tic_match=int((out_tic == -1).sum()), ambiguous=int(amb.sum()), gaia_id_equal=int(dr2same.sum()),
        qlp_sampled_sectors=secs, qlp_any=int((have > 0).sum()), qlp_per_sector=per_sector,
        tic_measured_G_lt_14=int(((out_tic >= -1) & (G < 14.0)).sum()), tic_measured_G_14_14p5=int(((out_tic >= -1) & (G >= 14.0) & (G < 14.5)).sum()), spoc_check=f'{agree}/{len(sp)}',
        by_G={str(k): v for k, v in byg.items()})
    d.to_csv(f'{OUT}/tier1_{patch}_tic_qlp.csv.gz', index=False)
json.dump(summary, open(f'{OUT}/match_summary.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))

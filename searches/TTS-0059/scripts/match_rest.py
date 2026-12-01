"""Second pass (1 Dec 2026): give TIC ids (and QLP coverage in the same sampled sectors) to the south-patch stars
that the first pass left unmeasured (tic_v82 = -2) because 7 MAST cones did not answer. Same matching rules as
match.py: nearest TIC v8.2 star within 2" after moving TIC positions to epoch 2016 with the TIC proper motion,
|GAIAmag - G| < 0.5, no ARTIFACT/DUPLICATE rows, a SPLIT row only on an exact Gaia id; an exact Gaia id wins.
Rows already measured are left exactly as they were. A star within 2" of the edge of the cones fetched here could
have its true match just outside them (in a cone fetched on 28 Nov, not saved): those are counted and flagged.
usage: match_rest.py SCVZ_CSV TIC_DIR QLP_DIR SECTORS(comma list) OUT_CSV"""
import sys, glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
CSV, TD, QD, SECS, OUT = sys.argv[1:6]
SECS = [int(s) for s in SECS.split(',')]
def xyz(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)]
chord = lambda deg: 2*np.sin(np.radians(deg)/2)
cones = []
for f in sorted(glob.glob(f'{TD}/*.parquet')):
    name, ra, dec = f.split('/')[-1][:-8].split('_'); cones.append((float(ra), float(dec)))
cc = np.array(cones)
tic = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'{TD}/*.parquet'))]).drop_duplicates('ID')
tic = tic[~tic.disposition.fillna('').isin(['ARTIFACT', 'DUPLICATE'])]
split = (tic.disposition.fillna('') == 'SPLIT').values
pmr = tic.pmRA.fillna(0).values; pmd = tic.pmDEC.fillna(0).values
dec16 = tic.dec.values + pmd * 16 / 3.6e6
ra16 = tic.ra.values + pmr * 16 / 3.6e6 / np.cos(np.radians(tic.dec.values))
tree = cKDTree(xyz(ra16, dec16))
d = pd.read_csv(CSV)
todo = np.where(d.tic_v82.values == -2)[0]
P = xyz(d.ra.values[todo], d.dec.values[todo])
ang = np.degrees(np.arccos(np.clip(P @ xyz(cc[:, 0], cc[:, 1]).T, -1, 1)))
covered = (ang < 0.5).any(1)
# distance inside the deepest covering cone; < 2" means a match could lie just outside every cone fetched here
depth_as = (0.5 - ang.min(1)) * 3600
near_edge = covered & (depth_as < 2.0)
nn = tree.query(P, k=3, distance_upper_bound=chord(2/3600))
G = d.phot_g_mean_mag.values
tv = d.tic_v82.values.copy(); sep = d.tic_sep_arcsec.values.copy()
amb = d.tic_ambiguous.values.copy(); same = d.tic_gaia_id_equal.values.copy()
for k, i in enumerate(todo):
    if not covered[k]: continue
    ok = [(dd, j) for dd, j in zip(nn[0][k], nn[1][k]) if np.isfinite(dd) and abs(tic.GAIAmag.values[j] - G[i]) < 0.5]
    exact = [j for dd, j in ok if str(tic.GAIA.values[j]) == str(d.source_id.values[i])]
    ok = [(dd, j) for dd, j in ok if (not split[j]) or j in exact]
    if not ok: tv[i] = -1; continue
    j = exact[0] if exact else ok[0][1]
    tv[i] = int(tic.ID.values[j]); sep[i] = round(2*np.degrees(np.arcsin(min(ok, key=lambda x: x[0])[0]/2))*3600, 3)
    amb[i] = len(ok) > 1 and not exact; same[i] = bool(exact)
d['tic_v82'] = tv; d['tic_sep_arcsec'] = sep; d['tic_ambiguous'] = amb; d['tic_gaia_id_equal'] = same
# QLP coverage for the newly matched stars, in the same sampled sectors as the first pass (all must be present)
have = sorted(int(f[-8:-4]) for f in glob.glob(f'{QD}/s*.csv'))
qlp_done = all(s in have for s in SECS)
if qlp_done:
    lst = {i: [] for i in todo}
    for s in SECS:
        q = pd.read_csv(f'{QD}/s{s:04d}.csv'); ids = set(q.tic[q.patch == 'scvz'].astype(np.int64))
        for i in todo:
            if tv[i] > 0 and tv[i] in ids: lst[i].append(s)
    d.loc[todo, 'qlp_sampled_sectors'] = [';'.join(map(str, lst[i])) for i in todo]
    d.loc[todo, 'n_qlp_sampled'] = [len(lst[i]) for i in todo]
d.to_csv(OUT, index=False)
r = d.iloc[todo]
print(json.dumps(dict(stars=len(todo), cones=len(cones), tic_rows=len(tic), covered=int(covered.sum()),
    with_tic=int((r.tic_v82 > 0).sum()), no_tic_match=int((r.tic_v82 == -1).sum()), still_unmeasured=int((r.tic_v82 == -2).sum()),
    ambiguous=int(r.tic_ambiguous.sum()), gaia_id_equal=int(r.tic_gaia_id_equal.sum()),
    near_cone_edge=int(near_edge.sum()), near_edge_source_ids=[str(x) for x in d.source_id.values[todo][near_edge]],
    qlp_measured=qlp_done, qlp_any=int((r.n_qlp_sampled > 0).sum()) if qlp_done else None), indent=1))

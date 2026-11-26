"""Apply gates E1-E6 to every event of a run (real / inverted / injected), cheapest first.
Usage: python3 apply_gates.py <mode>   ->  gated_<mode>.csv
SES cutoff (E7) is applied afterwards from the null (see threshold.py)."""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc
import search as S, cbp_gates as G
from multiprocessing import Pool

ROOT = S.ROOT


def cameras(tic):
    src = S.EXTRA.get(tic, {}).get('src', 'spoc2min')
    d = lc.lightcurve(tic, src)
    return {int(s): int(v['CAMERA']) for s, v in d.meta['per_sector'].items()}


def sigs(path):
    B = pd.read_parquet(path)
    X = S.boxes(B)
    tic = int(os.path.basename(path).split('.')[0])
    if X.empty: return tic, {}
    g = X.groupby(['sec', 'h']).sig.first()
    return tic, g.to_dict()


def fold_check(B, tc, h, P, maxcyc=None):
    t = B.t.values; r = B.r.values
    dphi = ((t - tc) / P + 0.5) % 1 - 0.5
    inb = (np.abs(dphi * P) < h / 48.) & (np.abs(t - tc) > h / 48. + 0.1)
    if inb.sum() == 0: return np.nan, np.nan, 0
    cyc = np.round((t[inb] - tc) / P).astype(int)
    if maxcyc is not None:      # only nearby binary cycles: eclipse leftovers that drift in time
        keep = np.abs(cyc) <= maxcyc; cyc = cyc[keep]; inb = np.where(inb)[0][keep]
    m = pd.Series(r[inb]).groupby(cyc).agg(['mean', 'size'])
    m = m[m['size'] >= 0.7 * h * 2]
    if len(m) < 3: return np.nan, np.nan, len(m)
    return float(-m['mean'].mean()), float(m['mean'].std(ddof=1) / np.sqrt(len(m))), len(m)


def main(mode):
    E = pd.read_csv(f'{ROOT}/events_{mode}.csv')
    files = sorted(glob.glob(f'{ROOT}/bins/{mode}/*.parquet'))
    with Pool(4) as p:
        SIG = dict(p.map(sigs, files))
    BINS = {int(os.path.basename(f).split('.')[0]): pd.read_parquet(f) for f in files}
    CAM = {t: cameras(t) for t in BINS}
    meta = pd.read_csv(f'{ROOT}/meta_{mode}.csv').set_index('tic')
    rows = []
    for e in E.itertuples():
        B = BINS[e.tic]; P = meta.loc[e.tic, 'P']
        res = {}
        res['E1_near_gap'] = G.g_near_gap(e.edge_d)
        # E2 common mode: same box in every other star on the same camera
        cam = CAM[e.tic].get(int(e.sec))
        so = []
        for t2, B2 in BINS.items():
            if t2 == e.tic or CAM[t2].get(int(e.sec)) != cam: continue
            w = np.abs(B2.t.values - e.tc) < e.h / 48.
            sg = SIG[t2].get((int(e.sec), int(e.h)))
            if w.sum() < 0.7 * e.h * 2 or not sg: continue
            so.append(-B2.r.values[w].mean() / sg)
        cm_scope = 'camera'
        if len(so) < 10:      # too few stars on this camera: fall back to every sample star in the sector
            cm_scope = 'sector'; so = []
            for t2, B2 in BINS.items():
                if t2 == e.tic or int(e.sec) not in CAM[t2]: continue
                w = np.abs(B2.t.values - e.tc) < e.h / 48.
                sg = SIG[t2].get((int(e.sec), int(e.h)))
                if w.sum() < 0.7 * e.h * 2 or not sg: continue
                so.append(-B2.r.values[w].mean() / sg)
        res['E2_common'] = G.g_common(so)
        fd, fe, nc = fold_check(B, e.tc, e.h, P)
        r3 = G.g_binphase(fd, fe, e.depth)
        fdl, fel, ncl = fold_check(B, e.tc, e.h, P, maxcyc=5)
        r3l = G.g_binphase(fdl, fel, e.depth)
        # fail if either the all-cycle or the nearby-cycle fold shows the dip; unmeasured only if both are
        if 'fail' in (r3[0], r3l[0]): res['E3_binphase'] = ('fail', max(np.nan_to_num(r3[1]), np.nan_to_num(r3l[1])))
        elif 'pass' in (r3[0], r3l[0]): res['E3_binphase'] = ('pass', r3[1] if r3[0] == 'pass' else r3l[1])
        else: res['E3_binphase'] = r3
        w = np.abs(B.t.values - e.tc) < e.h / 48.
        res['E4_sap'] = G.g_sap(-np.nanmean(B.rs.values[w]), -np.nanmean(B.r.values[w]))
        res['E5_bkg'] = G.g_bkg(G.local_z(B, e.tc, e.h, 'bkg'))
        z1 = G.local_z(B, e.tc, e.h, 'c1'); z2 = G.local_z(B, e.tc, e.h, 'c2')
        res['E6_centroid'] = G.g_centroid(np.hypot(z1, z2) if np.isfinite(z1) and np.isfinite(z2) else np.nan)
        row = e._asdict(); row.pop('Index')
        for k, (o, v) in res.items():
            row[k] = o; row[k + '_v'] = v
        row['n_cm'] = len(so); row['cm_scope'] = cm_scope; row['fold_ncyc'] = nc
        row['pre_ses'] = G.overall(o for o, _ in res.values())
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(f'{ROOT}/gated_{mode}.csv', index=False)
    print(mode, len(out), out.pre_ses.value_counts().to_dict())
    for k in [c for c in out.columns if c.startswith('E') and not c.endswith('_v')]:
        print(' ', k, out[k].value_counts().to_dict())


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'real')

"""Share of a periodic signal's total SNR^2 that comes from its single strongest transit (planet-run gate G1:
< 0.3), plus the number of transits with a > 3 sigma dip. single_share.py peaks.csv out.csv [sign]"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '/home/user/work/exo')
import lccache as lc, search_D as SD


def shares(P, sign=1, inj=None):
    out = []
    for tic, grp in P.groupby('tic'):
        LC = lc.lightcurve(int(tic), 'tess-spoc')
        L = {k: np.asarray(LC[k]) for k in ('time', 'quality', 'pdcsap_flux', 'sector')}
        if inj is not None:
            f = L['pdcsap_flux'].astype(float)
            for r in inj[inj.tic == tic].itertuples():
                rng = np.random.default_rng(int(r.seed)); dps = np.clip(rng.normal(r.depth_mean, r.depth_sd, 3000), 0, None)
                f = f * SD.transit_model(L['time'], r.P, r.t0, r.dur, dps, r.tail)
            L['pdcsap_flux'] = f
        ser = SD.sector_series(L, sign)
        T = np.concatenate([s[1] for s in ser]); Y = np.concatenate([s[2] for s in ser])
        SG = np.concatenate([np.full(len(s[1]), s[3]) for s in ser])
        for p in grp.itertuples():
            n = np.round((T - p.t0) / p.P).astype(int); intr = np.abs(T - (p.t0 + n * p.P)) < p.dur / 2
            snr = np.array([Y[intr & (n == k)].sum() / np.sqrt((SG[intr & (n == k)] ** 2).sum()) for k in np.unique(n[intr])])
            pos = np.clip(snr, 0, None)
            tot = snr.sum() ** 2 / len(snr) if len(snr) else np.nan     # total box SNR^2
            out.append({'tic': tic, 'rank': p.rank, 'P': p.P,
                        'single_share': pos.max() ** 2 / tot if len(snr) and tot > 0 else np.nan,
                        'n_3sig': int((snr > 3).sum()), 'n_tr': len(snr),
                        'snr_total': float(np.sqrt(tot)) if len(snr) and tot > 0 else np.nan,
                        'max_single_snr': float(pos.max()) if len(pos) else np.nan})
    return pd.DataFrame(out)


if __name__ == '__main__':
    shares(pd.read_csv(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 1).to_csv(sys.argv[2], index=False)

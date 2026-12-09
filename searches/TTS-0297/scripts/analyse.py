"""TTS-0297 (Q-0110): ZTF r-band look at Gaia 3-dip stars. Rule: data/RULE_WRITTEN_FIRST.md. Run with /opt/dv/bin/python."""
import numpy as np, pandas as pd, os, json
from astropy.timeseries import BoxLeastSquares
H = '/home/user/transit-trials/searches/'
S = pd.read_csv(H+'TTS-0297/data/sample.csv'); V = pd.read_csv(H+'TTS-0225/data/vpt.csv').set_index('source_id')
E = pd.read_parquet(H+'TTS-0225/data/epochs.parquet'); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
rng = np.random.default_rng(297); PER = np.exp(np.linspace(np.log(0.5), np.log(30), 6000))
def load(tic):
    for b in 'rg':  # r band first; g band only when r has under 100 epochs
        f = H+f'TTS-0297/data/ztf/{tic}_{b}.csv'
        d = pd.read_csv(f) if os.path.exists(f) and os.path.getsize(f) > 50 else None
        if d is not None and len(d) >= 100: break
    else: return None
    d = d[d.catflags == 0]
    t = d.hjd.values - 2455197.5; m = d.mag.values; f_ = 10**(-0.4*(m - np.median(m)))
    o = np.argsort(t); t, f_ = t[o], f_[o]
    # remove slow trends: running median over 10 d
    tr = np.array([np.median(f_[np.abs(t - x) < 5]) for x in t]); return t, f_/tr - 1
def clip(t, f):
    s = 1.4826*np.median(np.abs(f - np.median(f))); k = np.abs(f) < 5*s; return t[k], f[k], s
def best(t, f, s):
    b = BoxLeastSquares(t, f, dy=np.full_like(f, s)); r = b.power(PER, [0.04, 0.08, 0.16], objective='snr')
    i = int(np.argmax(r.depth_snr)); return float(r.depth_snr[i]), float(r.period[i]), float(r.transit_time[i]), float(r.duration[i]), float(r.depth[i])
rows = []; null_best = []
for _, s in S.iterrows():
    row = dict(tic=int(s.tic), gaia=s.gaia, G=s.G, gaia_period=s.gaia_period)
    L = load(s.tic)
    if L is None or len(L[0]) < 100: row.update(status='unmeasured', note='no ZTF r-band curve' if L is None else '<100 epochs'); rows.append(row); continue
    t, f, sd = clip(*L); v = V.loc[int(s.source_id)]; gd = v.transit_depth/1e3
    # Gaia depth in flux fraction (ppt); epochs in dip at Gaia's rhythm
    P, T0, du = v.transit_period, v.transit_reference_time, v.transit_duration
    ph = ((t - T0)/P + 0.5) % 1 - 0.5; ind = np.abs(ph*P) < du/2
    nin = int(ind.sum()); row.update(n_epochs=len(t), noise_ppt=sd*1e3, gaia_depth_ppt=gd*1e3, n_in_gaia_dip=nin, baseline_d=float(t.max()-t.min()))
    row['expected_snr_gaia'] = float(gd*np.sqrt(max(nin, 0))/sd)
    if nin >= 1:
        dep = -(f[ind].mean() - f[~ind].mean()); err = sd/np.sqrt(nin); row.update(dip_at_gaia_ppt=dep*1e3, dip_at_gaia_sigma=dep/err)
    if row['expected_snr_gaia'] < 3 or nin < 3: row.update(status='unmeasured', note='survey too coarse or too few in-dip epochs for Gaia depth'); rows.append(row); continue
    sn, p, t0, d, dp = best(t, f, sd); row.update(free_snr=sn, free_P=p, free_T0=t0, free_dur=d, free_depth_ppt=dp*1e3)
    nb = [best(t, rng.permutation(f), sd)[0] for _ in range(10)]; row['null_best_snrs'] = nb; null_best += nb
    # Gaia in-dip readings vs freely found dip
    e = E[E.source_id == int(s.source_id)]; pg = ((e.g_obs_time - T0)/P + 0.5) % 1 - 0.5; gi = e[np.abs(pg*P) < du/2].g_obs_time.values
    pf = ((gi - t0)/p + 0.5) % 1 - 0.5; row['gaia_readings_in_free_dip'] = int((np.abs(pf*p) < d/2).sum()); row['n_gaia_readings'] = len(gi)
    row['status'] = 'measured'; rows.append(row)
cut = float(np.percentile(null_best, 99)); R = pd.DataFrame(rows)
def verdict(r):
    if r.status != 'measured': return 'unmeasured'
    a = (r.dip_at_gaia_sigma >= 3) and (0.5 <= r.dip_at_gaia_ppt/r.gaia_depth_ppt <= 2)
    b = (r.free_snr > cut) and r.n_gaia_readings > 0 and r.gaia_readings_in_free_dip == r.n_gaia_readings
    return 'shows dip' if (a or b) else 'no dip'
R['verdict'] = R.apply(verdict, axis=1); R['rule_a'] = R.apply(lambda r: bool(r.status == 'measured' and r.dip_at_gaia_sigma >= 3 and 0.5 <= r.dip_at_gaia_ppt/r.gaia_depth_ppt <= 2), axis=1)
R.to_csv(H+'TTS-0297/data/ztf_result.csv', index=False); json.dump(dict(cutoff_snr=cut, n_null=len(null_best)), open(H+'TTS-0297/data/ztf_cutoff.json', 'w'))
print('cutoff', cut, len(null_best)); print(R.verdict.value_counts())
print(R[['tic','G','status','n_epochs','noise_ppt','gaia_depth_ppt','n_in_gaia_dip','expected_snr_gaia','dip_at_gaia_sigma','free_snr','free_P','gaia_readings_in_free_dip','n_gaia_readings','verdict']].to_string())

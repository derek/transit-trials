"""Slice 1 of ledger B9: the 271 Gaia DR3 low-mass-companion hosts that TTS-0042 could not measure (no TESS-SPOC
light curve). Match each to Gaia DR4 nss_two_body_orbit (ESA bulk Parquet, all 1,788 files) by source_id, else by
position (DR4 J2017.5 moved back 1.5 yr to J2016.0 with DR4 proper motion, within 1.5"). For each DR4 orbit with
t_periastron, predict the two conjunction times (true anomaly f = 90 - omega and 270 - omega: astrometry alone does
not say which conjunction puts the companion in front) in 2018-2026 and their 1-sigma spread from 300 draws of
P, t_periastron, e, omega within their DR4 errors. Gaia times: JD = t + 2455197.5 (TIMESYS in the file header).
Writes sample.csv (one row per star) and windows.csv (one row per predicted conjunction)."""
import sys, glob, numpy as np, pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
NSS, TTS42, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
cols = ['source_id', 'solution_type', 'significance', 'ra', 'dec', 'pmra', 'pmdec', 'parallax', 'period', 'period_error',
        't_periastron', 't_periastron_error', 'eccentricity', 'eccentricity_error', 'arg_periastron', 'arg_periastron_error',
        'inclination', 'inclination_error', 'semi_major_axis', 'mass_function']
cov = pd.read_csv(f'{TTS42}/coverage.csv'); s3 = pd.read_csv(f'{TTS42}/sample_all.csv')
um = cov[~cov.measured].merge(s3[['source_id', 'ra', 'dec', 'phot_g_mean_mag', 'M1']], on='source_id', how='left')
um = um.drop_duplicates('tic')
with ThreadPoolExecutor(8) as ex:
    d = pd.concat(ex.map(lambda f: pq.read_table(f, columns=cols).to_pandas(), sorted(glob.glob(f'{NSS}/*.parquet'))))
ids = set(um.source_id)
byid = d[d.source_id.isin(ids)]
dec0 = np.radians(d.dec.values)
ra16 = d.ra.values - d.pmra.fillna(0).values * 1.5 / 3.6e6 / np.cos(dec0); de16 = d.dec.values - d.pmdec.fillna(0).values * 1.5 / 3.6e6
rows = []
for r in um.itertuples():
    m = byid[byid.source_id == r.source_id]; how = 'source_id'
    if not len(m):
        sep = np.hypot((ra16 - r.ra) * np.cos(np.radians(r.dec)), de16 - r.dec) * 3600
        k = np.where(sep < 1.5)[0]; m = d.iloc[k]; how = 'position' if len(k) else 'none'
    if not len(m):
        rows.append(dict(tic=r.tic, dr3_source_id=r.source_id, match='none', P_dr3=r.P, Tmag=r.Tmag, dur_h=r.dur_h,
                         depth_1rj=r.depth_1rj, M2_mjup_dr3=r.M2_mjup, inc_dr3=r.inc)); continue
    for x in m.itertuples():
        rows.append(dict(tic=r.tic, dr3_source_id=r.source_id, match=how, dr4_source_id=str(x.source_id), solution_type=x.solution_type,
                         P_dr3=r.P, P=x.period, P_err=x.period_error, tp=x.t_periastron, tp_err=x.t_periastron_error,
                         e=x.eccentricity, e_err=x.eccentricity_error, w=x.arg_periastron, w_err=x.arg_periastron_error,
                         inc=x.inclination, inc_err=x.inclination_error, inc_dr3=r.inc, significance=x.significance,
                         Tmag=r.Tmag, dur_h=r.dur_h, depth_1rj=r.depth_1rj, M2_mjup_dr3=r.M2_mjup))
S = pd.DataFrame(rows)
print(S.match.value_counts()); print(S.solution_type.value_counts())
S.to_csv(f'{OUT}/sample_all_solutions.csv', index=False)

def kepler_t(f, P, e, tp):
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f / 2)); M = E - e * np.sin(E)
    return tp + P * M / (2 * np.pi)
rng = np.random.default_rng(42)
T0, T1 = 2458320.0, 2461100.0   # JD: TESS sector 1 (Jul 2018) to early 2026
W = []
for r in S[S.tp.notna() & S.P.notna()].itertuples():
    tp = r.tp + 2455197.5; e = r.e if r.e == r.e else 0.0; w = r.w if r.w == r.w else 0.0
    n = 300
    Pd = r.P + rng.normal(0, 1, n) * (r.P_err if r.P_err == r.P_err else 0)
    tpd = tp + rng.normal(0, 1, n) * (r.tp_err if r.tp_err == r.tp_err else 0)
    ed = np.clip(e + rng.normal(0, 1, n) * (r.e_err if r.e_err == r.e_err else 0), 0, 0.95)
    wd = w + rng.normal(0, 1, n) * (r.w_err if r.w_err == r.w_err else 0)
    for lab, base in (('A', 90.0), ('B', 270.0)):
        tc0 = kepler_t(np.radians(base - w), r.P, e, tp)
        tcd = kepler_t(np.radians(base - wd), Pd, ed, tpd)
        k0 = int(np.floor((T0 - tc0) / r.P)); 
        for k in range(k0, k0 + int((T1 - T0) / r.P) + 2):
            tc = tc0 + k * r.P
            if T0 <= tc <= T1:
                sd = float(np.std(tcd + k * Pd - tc))
                W.append(dict(tic=r.tic, dr4_source_id=r.dr4_source_id, solution_type=r.solution_type, conj=lab, cycle=k,
                              tc_btjd=tc - 2457000, sigma_d=sd, P=r.P, dur_h=r.dur_h, inc=r.inc, depth_1rj=r.depth_1rj))
W = pd.DataFrame(W); W.to_csv(f'{OUT}/windows.csv', index=False)
print(len(W), 'windows on', W.tic.nunique(), 'stars'); print(W.sigma_d.describe())

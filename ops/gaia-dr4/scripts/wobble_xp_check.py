# X1 red-excess check (wobble/prereg_wobble_v1_xp_check.md). Inputs: DR4 bulk (ap_xp, astrometry), 2MASS PSC via IRSA TAP.
import sys, numpy as np, pandas as pd, requests, time
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/dayone'); import bulk_dr4 as B
leads = list(pd.read_csv('vet_ids.csv').source_id)
ctrl = list(pd.read_csv('wob_out/control_ids.csv').source_id)
rec = pd.read_csv('wob_out/recovery.csv'); known = [int(x) for x in rec[rec.expected.str.startswith('keep') & ~rec.bd.str.startswith('absent')].dr4_id]
ids = leads + ctrl + known
inl = ','.join(map(str, ids))
ap = B.answer(f'SELECT source_id, absmag_ks_gspphot, aks_gspphot FROM gaiadr4.ap_xp WHERE source_id IN ({inl})')
ast = B.answer(f'SELECT source_id, ra, dec, pmra, pmdec, parallax FROM gaiadr4.all_source_astrometry WHERE source_id IN ({inl})')
d = ast.merge(ap, on='source_id', how='left')
out = []
for r in d.itertuples():
    dt = 2000.0 - 2017.5
    ra0 = r.ra + (r.pmra if np.isfinite(r.pmra) else 0) * dt / 3.6e6 / np.cos(np.radians(r.dec)); de0 = r.dec + (r.pmdec if np.isfinite(r.pmdec) else 0) * dt / 3.6e6
    q = (f"SELECT ra, dec, k_m, ph_qual, cc_flg FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra0},{de0},{2/3600}))=1")
    ks = qual = cc = np.nan; sep = np.nan
    for _ in range(3):
        try:
            t = pd.read_csv(pd.io.common.StringIO(requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='csv'), timeout=60).text), dtype={'ph_qual': str, 'cc_flg': str})
            break
        except Exception: time.sleep(3); t = None
    if t is not None and len(t):
        t['sep'] = 3600 * np.hypot((t.ra - ra0) * np.cos(np.radians(de0)), t.dec - de0); t = t.sort_values('sep').iloc[0]
        ks, qual, cc, sep = t.k_m, str(t.ph_qual)[2], str(t.cc_flg)[2], t.sep
    ok = np.isfinite([ks, r.absmag_ks_gspphot, r.aks_gspphot, r.parallax]).all() and qual in ('A', 'B') and cc == '0' and r.parallax > 0
    exc = r.absmag_ks_gspphot - (ks - 5 * np.log10(100 / r.parallax) - r.aks_gspphot) if ok else np.nan
    grp = 'lead' if r.source_id in leads else 'control' if r.source_id in ctrl else 'known'
    out.append(dict(source_id=r.source_id, group=grp, Ks=ks, ks_qual=qual, cc=cc, sep_2mass=sep, absmag_ks_gspphot=r.absmag_ks_gspphot, aks=r.aks_gspphot, parallax=r.parallax, excess=exc))
o = pd.DataFrame(out)
c = o[(o.group == 'control') & o.excess.notna()].excess
n = len(c); cen = float(c.median()); sig = float(1.4826 * (c - cen).abs().median()); cut = max(3 * sig, 0.10)
o['X1'] = np.where(o.excess.isna(), 'unmeasured', np.where(o.excess - cen > cut, 'fail', 'pass'))
kn = o[o.group == 'known']; kfail = int((kn.X1 == 'fail').sum())
valid = n >= 30 and kfail == 0
print(f'reference: {n} control stars, centre {cen:.3f}, sigma {sig:.3f}, cut {cut:.3f} mag; known hosts: {kn.X1.value_counts().to_dict()}; X1 valid: {valid}')
if not valid: o.loc[o.group == 'lead', 'X1'] = 'unmeasured (calibration failed)'
print(o[o.group == 'lead'][['source_id', 'Ks', 'ks_qual', 'excess', 'X1']].to_string())
print(o[o.group == 'known'][['source_id', 'excess', 'X1']].to_string())
o.to_csv('wob_out/xp_check.csv', index=False)

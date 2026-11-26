"""Established tests that need catalogues: SPOC DV metrics (TCE match) and TOI-to-TOI ephemeris matching."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
def spoc_match(key, tce):
    tce = tce[tce.ticid.isin(key.tic)]
    g = {t: d for t, d in tce.groupby('ticid')}
    rows = []
    for _, r in key.iterrows():
        d = g.get(r.tic)
        o = dict(TOI=r.TOI)
        if d is not None:
            rat = d.tce_period / r.P
            m = d[(np.abs(rat - 1) < 0.01) | (np.abs(rat - 2) < 0.02) | (np.abs(rat - 0.5) < 0.005)]
            if len(m):
                m = m.assign(ns=m.sectors.astype(str).str.len()).sort_values(['ns', 'tce_model_snr'], ascending=False).iloc[0]
                o.update(spoc_tce=m.tceid, spoc_P=m.tce_period,
                         spoc_cen_sig=(m.tce_dicco_msky / m.tce_dicco_msky_err) if m.tce_dicco_msky_err > 0 else np.nan,
                         spoc_cen_arcsec=m.tce_dicco_msky,
                         spoc_ghost=(m.tce_hap_stat / m.tce_cap_stat) if (m.tce_cap_stat > 0 and m.tce_hap_stat == m.tce_hap_stat) else np.nan,
                         spoc_oe=m.tce_bin_oedp_stat if m.tce_bin_oedp_stat >= 0 else np.nan,
                         spoc_ws_maxmes=m.tce_ws_maxmes)
        rows.append(o)
    return pd.DataFrame(rows)
def ephem_match(key, toi):
    toi = toi.dropna(subset=['Period (days)', 'Epoch (BJD)', 'RA', 'Dec']).copy()
    toi = toi[toi['Period (days)'] > 0]
    from astropy.coordinates import SkyCoord; import astropy.units as u
    sc = SkyCoord(toi.RA.astype(str).values, toi.Dec.astype(str).values, unit=(u.hourangle, u.deg))
    toi['RA'] = sc.ra.deg; toi['Dec'] = sc.dec.deg
    ra = np.radians(toi.RA.values.astype(float)); de = np.radians(toi.Dec.values.astype(float))
    out = []
    for _, r in key.iterrows():
        me = toi[toi.TOI == r.TOI]
        if not len(me): out.append(dict(TOI=r.TOI)); continue
        a0, d0 = np.radians(float(me.RA.iloc[0])), np.radians(float(me.Dec.iloc[0]))
        sep = np.degrees(np.arccos(np.clip(np.sin(de)*np.sin(d0) + np.cos(de)*np.cos(d0)*np.cos(ra - a0), -1, 1))) * 3600
        c = toi[(sep < 600) & (toi['TIC ID'].values != r.tic)].copy(); c['sep'] = sep[(sep < 600) & (toi['TIC ID'].values != r.tic)]
        hit = None
        for _, q in c.iterrows():
            for k in (1, 2, 0.5):
                if abs(q['Period (days)'] / r.P / k - 1) < 0.001:
                    Pm = min(q['Period (days)'], r.P)
                    dt = ((q['Epoch (BJD)'] - (r.t0_btjd + 2457000)) / Pm + 0.5) % 1 - 0.5
                    if abs(dt * Pm * 24) < 2 * r.dur_h:
                        hit = (q.TOI, q['TIC ID'], round(q.sep, 1), q['TFOPWG Disposition']); break
            if hit: break
        out.append(dict(TOI=r.TOI, ephem_match=hit is not None, ephem_with=str(hit) if hit else ''))
    return pd.DataFrame(out)
if __name__ == '__main__':
    key = pd.read_csv('/tmp/vt/data/answer_key.csv')
    tce = pd.read_pickle('/tmp/vt/data/tce_full.pkl')
    a = spoc_match(key, tce); b = ephem_match(key, lc.toi_table())
    a.merge(b, on='TOI').to_csv('/tmp/vt/data/extra_tests.csv', index=False)
    x = a.merge(b, on='TOI').merge(key[['TOI', 'subtype']], on='TOI')
    print(x.groupby('subtype').agg(n=('TOI', 'size'), spoc=('spoc_tce', lambda s: s.notna().sum()), ephem=('ephem_match', 'sum')))

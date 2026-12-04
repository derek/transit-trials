"""B23 step 2: Gaia DR3 neighbours within 63" (ESA TAP, DR3; Heidelberg ARI copy refused the query on 4 Dec) and the largest
dip each neighbour could cause if it vanished completely; Gaia DR3 eclipsing-binary table within 120"; DR3 NSS orbits within 5"."""
import json, io, numpy as np, pandas as pd, requests
S = pd.read_csv('stars.csv'); S = S[S.tic.isin([360223723,327138531,260356429,450637325,355125919,13340785,115191346,309706522,152964010,247166467,304436833])]
SM = pd.read_csv('sample.csv').set_index('tic')
U = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap(q):
    for i in range(3):
        try:
            r = requests.post(U, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120)
            if r.status_code == 200 and r.text.startswith(('source_id', 'ra', 'sep', 'n')) or (r.status_code == 200 and ',' in r.text[:200]):
                return pd.read_csv(io.StringIO(r.text))
        except Exception as e: err = e
    raise RuntimeError(f'ESA TAP failed: {r.status_code if "r" in dir() else err} {r.text[:100] if "r" in dir() else ""}')
rows = []
for tic in S.tic.astype(int):
    o = dict(tic=tic); sm = SM.loc[tic]
    ra, dec = sm.ra, sm.dec
    try:
        c = tap(f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra:.7f},{dec:.7f}))*3600 AS sep FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.7f},{dec:.7f},{63/3600:.6f}))")
        c = c[np.isfinite(c.phot_g_mean_mag)].sort_values('sep'); fl = 10 ** (-0.4 * c.phot_g_mean_mag); c['share'] = fl / fl.sum()
        t = c.iloc[0]; nb = c.iloc[1:]
        o.update(gaia_dr3_id=int(t.source_id), tgt_sep=float(t.sep), tgt_G=float(t.phot_g_mean_mag), target_share=float(t.share), n_neigh=int(len(nb)),
                 max_nb_share=float(nb.share.max()) if len(nb) else 0.0,
                 nb_closest=f"G={nb.iloc[0].phot_g_mean_mag:.1f} sep={nb.iloc[0].sep:.1f}\"" if len(nb) else '')
        if len(nb):
            b = nb.sort_values('share', ascending=False).iloc[0]; o['nb_brightest'] = f'G={b.phot_g_mean_mag:.1f} sep={b.sep:.1f}" share={b.share:.3f}'
        o['neigh_status'] = 'measured (ESA TAP, Gaia DR3)'
    except Exception as e: o['neigh_status'] = f'UNMEASURED {e}'[:200]
    try:
        e = tap(f"SELECT source_id,frequency,best_class_name,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra:.7f},{dec:.7f}))*3600 AS sep FROM gaiadr3.vari_eclipsing_binary WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.7f},{dec:.7f},{120/3600:.6f}))")
        o['dr3_eb_n'] = int(len(e)); o['dr3_eb'] = ' | '.join(f"{int(a.source_id)} P={1/a.frequency:.5f} sep={a.sep:.0f}\"" for a in e.itertuples())
        o['dr3_eb_status'] = 'measured (ESA TAP)'
    except Exception as ex: o['dr3_eb_status'] = f'UNMEASURED {ex}'[:200]
    try:
        n = tap(f"SELECT source_id,nss_solution_type,period,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra:.7f},{dec:.7f}))*3600 AS sep FROM gaiadr3.nss_two_body_orbit WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.7f},{dec:.7f},{5/3600:.6f}))")
        o['dr3_nss'] = ' | '.join(f"{a.nss_solution_type} P={a.period:.3f}" for a in n.itertuples()); o['dr3_nss_status'] = 'measured (ESA TAP)'
    except Exception as ex: o['dr3_nss_status'] = f'UNMEASURED {ex}'[:200]
    rows.append(o); print(o, flush=True)
pd.DataFrame(rows).to_csv('out/step2.csv', index=False)

"""Gaia DR4 RUWE for each giant TOI: cone 5 arcsec on ESA TAP, pick the source whose G is closest to the TESS mag. python3 -I s03_ruwe.py"""
import pandas as pd, requests, io, time, os
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
o=pd.read_csv(D+'/toi_fp_upload.csv'); o=o[o.rp>8].drop_duplicates('toi')
t=pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-07.csv').drop_duplicates('TOI').set_index('TOI')
o['tmag']=o.toi.map(t['TESS Mag'])
URL='https://gea.esac.esa.int/tap-server/tap/sync'
def one(r):
    q=f"SELECT source_id,phot_g_mean_mag,ruwe,parallax,astrometric_excess_noise FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},0.0014))"
    for k in range(3):
        try:
            x=requests.post(URL,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=60)
            if x.text.startswith('source_id'):
                g=pd.read_csv(io.StringIO(x.text))
                if len(g)==0: return dict(toi=r.toi,status='no source')
                g['d']=(g.phot_g_mean_mag-r.tmag).abs(); b=g.sort_values('d').iloc[0]
                return dict(toi=r.toi,status='ok',n=len(g),source_id=int(b.source_id),G=b.phot_g_mean_mag,ruwe=b.ruwe,parallax=b.parallax,aen=b.astrometric_excess_noise)
        except Exception as e: pass
        time.sleep(2)
    return dict(toi=r.toi,status='failed')
with ThreadPoolExecutor(8) as ex: res=list(ex.map(one,[r for r in o.itertuples()]))
pd.DataFrame(res).to_csv(D+'/toi_fp_ruwe.csv',index=False); print(pd.DataFrame(res).status.value_counts())

import pandas as pd, numpy as np, requests, io, time
s=pd.read_csv('sample286.csv'); c=pd.read_csv('control.csv')
a=pd.DataFrame(dict(tic=s.tic,ra=s.tic_ra,dec=s.tic_dec,grp='sample'))
b=pd.DataFrame(dict(tic=c.ctl_tic,ra=c.ra,dec=c.dec,grp='control'))
U=pd.concat([a,b]).reset_index(drop=True); U.to_csv('stars.csv',index=False)
def post(url,q,retries=3):
    for i in range(retries):
        try:
            d=dict(REQUEST='doQuery',LANG='ADQL',QUERY=q)
            if 'heasarc' not in url: d['FORMAT']='csv'
            r=requests.post(url,data=d,timeout=300)
            if r.status_code==200 and not r.text.startswith('<'): return pd.read_csv(io.StringIO(r.text))
            if r.status_code==200 and 'QUERY_STATUS' in r.text and 'value="OK"' in r.text:
                from astropy.io.votable import parse_single_table
                return parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()
            i0=r.text.find('QUERY_STATUS'); print('bad',r.status_code,r.text[i0:i0+300].replace('\n',' '))
        except Exception as e: print('err',e)
        time.sleep(5)
    raise RuntimeError('failed')
V=[];G=[]
for i in range(0,len(U),25):
    ch=U.iloc[i:i+25]
    cond=' OR '.join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra:.7f},{r.dec:.7f},0.00278))" for r in ch.itertuples())
    V.append(post('https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync',f"SELECT name,ra,dec,variability_type,period FROM aavsovsx WHERE {cond}"))
    cond=' OR '.join(f"1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{r.ra:.7f},{r.dec:.7f},0.00167))" for r in ch.itertuples())
    G.append(post('https://gea.esac.esa.int/tap-server/tap/sync',"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag AS g,g.phot_variable_flag AS vflag,v.best_class_name AS cls,v.best_class_score AS sc FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.vari_classifier_result AS v ON v.source_id=g.source_id WHERE "+cond))
    print(i,len(V[-1]),len(G[-1]),flush=True)
pd.concat(V).drop_duplicates().to_csv('vsx_all.csv',index=False); pd.concat(G).drop_duplicates('source_id').to_csv('gaia_all.csv',index=False)

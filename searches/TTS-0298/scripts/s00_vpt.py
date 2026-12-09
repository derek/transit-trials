"""All rows of gaiadr4.vari_planetary_transit; Heidelberg first, ESA as the other copy."""
import io, requests, pandas as pd
q='SELECT * FROM gaiadr4.vari_planetary_transit'
for url in ('https://gaia.ari.uni-heidelberg.de/tap/sync','https://gea.esac.esa.int/tap-server/tap/sync'):
    try:
        r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=300)
        if r.status_code==200 and r.text.startswith(('source_id','"source_id')):
            V=pd.read_csv(io.StringIO(r.text)); V['tap']=url; V.to_csv('data/vpt.csv',index=False); print(len(V),url); break
        print(url,r.status_code,r.text[:100])
    except Exception as e: print(url,e)

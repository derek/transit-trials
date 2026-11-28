import requests, io, pandas as pd
def tap(url,q):
    r=requests.post(url,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=120); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
G='https://gaia.ari.uni-heidelberg.de/tap/sync'; H='https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync'
ids=(2156889493237407360,2161048258528699776,2151930695794799488)
idl=','.join(map(str,ids))
for t in ['vari_summary','vari_classifier_result','vari_eclipsing_binary','vari_rotation_modulation','nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro','nss_vim_fl','binary_masses','vari_planetary_transit','vari_compact_companion']:
    try:
        d=tap(G,f"select * from gaiadr3.{t} where source_id in ({idl})")
        print('##',t,len(d)); 
        if len(d): print(d.T.dropna().to_string()[:2500])
    except Exception as e: print('##',t,'ERR',repr(e)[:150])
h=tap(H,"select * from tap_schema.tables")
print(h.columns.tolist())
c=h.columns[[('name' in x) for x in h.columns]][0]
m=h[h[c].str.contains('var|ecl|ztf|asas|tess|binar|gcvs',case=False,regex=True)]
print(m[[c]+[x for x in h.columns if 'desc' in x]].to_string()[:3000])

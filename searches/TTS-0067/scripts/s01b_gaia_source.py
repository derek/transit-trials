import pandas as pd, requests, io, sys, concurrent.futures as cf
d=pd.read_csv('edgeon.csv'); ids=d.source_id.tolist()
ch=[ids[i:i+1000] for i in range(0,len(ids),1000)]
def q(c):
    s="SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, ruwe FROM gaiadr3.gaia_source WHERE source_id IN (%s)"%",".join(map(str,c))
    for k in range(3):
        try:
            r=requests.post('https://gaia.ari.uni-heidelberg.de/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=120)
            if r.text.startswith('source_id'): return pd.read_csv(io.StringIO(r.text))
        except Exception as e: print(e,flush=True)
    return None
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(q,ch))
print(sum(r is None for r in res),'failed chunks')
pd.concat([r for r in res if r is not None]).to_csv('gs.csv',index=False)

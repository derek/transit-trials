import sys, json, pandas as pd, concurrent.futures as cf
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
s=pd.read_csv('sample.csv')
def one(r):
    o=dict(TIC=int(r.TIC))
    for name,f in (('vsx',lc.vsx_cone),('gaia_eb',lc.gaia_eb_cone)):
        try:
            d=f(ra=float(r.ra),dec=float(r.dec),radius_arcsec=120)
            o[name]=d.to_dict('records') if hasattr(d,'to_dict') else d
        except Exception as e: o[name+'_err']=repr(e)[:150]
    return o
with cf.ThreadPoolExecutor(12) as ex: res=list(ex.map(one, s.itertuples()))
json.dump(res, open('known_cones.json','w'), default=str)
print(sum('vsx_err' in r for r in res), sum('gaia_eb_err' in r for r in res), sum(len(r.get('vsx') or [])>0 for r in res), sum(len(r.get('gaia_eb') or [])>0 for r in res))

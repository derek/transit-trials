# Re-applies the two local TRICERATOPS 1.1.0 patches (see cases/TIC38699429/scripts/TRICERATOPS_PATCHES.md):
# 1. pytransit >=2.12 removed evaluate_pv -> evaluate(k, ldc, t0, P, a, i, e, w)
# 2. ESA Gaia archive offline (DR4 prep): field-star query goes to the ARI Heidelberg DR3 TAP mirror.
import triceratops, os, re
T=os.path.dirname(triceratops.__file__)
p=os.path.join(T,'likelihoods.py'); s=open(p).read()
s=s.replace("tm.evaluate_pv(pvp=pvp, ldc=ldc)","tm.evaluate(pvp[:,0], ldc, pvp[:,1], pvp[:,2], pvp[:,3], pvp[:,4], pvp[:,5], pvp[:,6])")
s=s.replace("tm_sec.evaluate_pv(pvp=pvp, ldc=ldc)","tm_sec.evaluate(pvp[:,0], ldc, pvp[:,1], pvp[:,2], pvp[:,3], pvp[:,4], pvp[:,5], pvp[:,6])")
open(p,'w').write(s)
p=os.path.join(T,'funcs.py'); s=open(p).read()
old="""        try:
            tbl = Gaia.launch_job(adql, verbose=False).get_results()
            if len(tbl) >= 2000:
                tbl = Gaia.launch_job_async(adql, verbose=False).get_results()
        except Exception:
            tbl = Gaia.launch_job_async(adql, verbose=False).get_results()"""
new="""        import requests, io
        from astropy.table import Table
        _r = requests.post('https://gaia.ari.uni-heidelberg.de/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql), timeout=600)
        _r.raise_for_status()
        tbl = Table.read(_r.text, format='ascii.csv')"""
assert old in s or new in s
s=s.replace(old,new); open(p,'w').write(s)
print('patched', T)

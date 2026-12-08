import urllib.parse, urllib.request, concurrent.futures as cf, os, time
def get(k):
    if os.path.exists(f"qso_{k:02d}.csv"): return k,"have"
    lo=7_000_000_000_000_000_000*k//112; hi=7_000_000_000_000_000_000*(k+1)//112   # 112 thinner slices
    return None
def run(job):
    k,j=job  # coarse slice k split into 4
    lo=7_000_000_000_000_000_000*k//28+(7_000_000_000_000_000_000//28)*j//4; hi=7_000_000_000_000_000_000*k//28+(7_000_000_000_000_000_000//28)*(j+1)//4
    name=f"qsof_{k:02d}_{j}.csv"
    if os.path.exists(name): return job,"have"
    q=(f"SELECT g.parallax,g.parallax_error,g.phot_g_mean_mag AS gmag,g.l,g.b,g.ruwe FROM gaiadr4.gaia_source AS g "
       f"JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE q.source_id>={lo} AND q.source_id<{hi} "
       f"AND q.gaia_crf_source = 'true' AND g.parallax_error<0.15 AND g.ruwe<1.4")
    d=urllib.parse.urlencode(dict(QUERY=q,REQUEST="doQuery",LANG="ADQL",FORMAT="csv")).encode()
    for t in range(2):
        try:
            x=urllib.request.urlopen("https://gea.esac.esa.int/tap-server/tap/sync",d,timeout=170).read().decode()
            if x.startswith("parallax"): open(name,"w").write(x); return job,x.count("\n")-1
        except Exception: pass
    return job,"ERR"
done=[0,1,16,22,23,24,27]
jobs=[(k,j) for k in range(28) if k not in done for j in range(4)]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(run,jobs): print(r,flush=True)

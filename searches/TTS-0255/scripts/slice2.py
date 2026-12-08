import concurrent.futures as cf, urllib.parse, urllib.request
exec(open("slice.py").read().split("N=24")[0])
N=24; MAXID=7_000_000_000_000_000_000
def run(job):
    i,j,K=job
    lo=MAXID*i//N+ (MAXID//N)*j//K; hi=MAXID*i//N+(MAXID//N)*(j+1)//K
    q=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE source_id>={lo} AND source_id<{hi} AND {W}"
    d=urllib.parse.urlencode(dict(QUERY=q,REQUEST="doQuery",LANG="ADQL",FORMAT="csv")).encode()
    for t in range(3):
        try:
            txt=urllib.request.urlopen("https://gea.esac.esa.int/tap-server/tap/sync",d,timeout=280).read().decode()
            if txt.startswith("source_id"):
                open(f"sl_{i:02d}_{j:02d}.csv","w").write(txt); return job,txt.count("\n")-1
        except Exception as e: err=e
    return job,"FAIL"
jobs=[(i,j,8) for i in (13,14,20) for j in range(8)]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(run,jobs): print(r,flush=True)

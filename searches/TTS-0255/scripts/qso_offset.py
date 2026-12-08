"""Quasar parallax offset in Gaia DR4 (quasars have true parallax 0).
Pulls Gaia CRF quasars (qso_candidates.gaia_crf_source = 'true') joined to gaia_source from the ESA archive, in
source_id slices (k of 28). Only 8 of 28 slices answered (timeouts/400s on the rest); rerun to fill the others."""
import urllib.parse, urllib.request, concurrent.futures as cf
def get(k):
    lo=7_000_000_000_000_000_000*k//28; hi=7_000_000_000_000_000_000*(k+1)//28
    q=(f"SELECT g.parallax,g.parallax_error,g.phot_g_mean_mag AS gmag,g.l,g.b,g.ruwe FROM gaiadr4.gaia_source AS g "
       f"JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE q.source_id>={lo} AND q.source_id<{hi} "
       f"AND q.gaia_crf_source = 'true' AND g.parallax_error<0.15 AND g.ruwe<1.4")
    d=urllib.parse.urlencode(dict(QUERY=q,REQUEST="doQuery",LANG="ADQL",FORMAT="csv")).encode()
    x=urllib.request.urlopen("https://gea.esac.esa.int/tap-server/tap/sync",d,timeout=280).read().decode()
    open(f"qso_{k:02d}.csv","w").write(x); return k,x.count("\n")-1
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex: print(list(ex.map(get,range(28))))

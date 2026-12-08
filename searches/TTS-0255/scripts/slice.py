import subprocess, sys, concurrent.futures as cf, csv, io, urllib.parse, urllib.request
COLS="source_id,ra,dec,l,b,parallax,parallax_error,parallax_over_error,pmra,pmdec,pmra_error,pmdec_error,pmra_pmdec_corr,pm,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,rvs_spec_sig_to_noise,rv_expected_sig_to_noise,rv_renormalised_gof,rv_single_outlier_probability,has_systemic_rv,rv_assumed_sb2,grvs_mag,phot_g_mean_mag,fraction_double_lined"
W="radial_velocity IS NOT NULL AND parallax_over_error>5 AND ruwe<1.4 AND radial_velocity_error<10 AND rv_nb_transits>=10 AND rvs_spec_sig_to_noise>15 AND rv_expected_sig_to_noise>5 AND rv_renormalised_gof<4 AND sqrt(power(4.74047*pm/parallax,2)+power(radial_velocity,2))>400"
N=24; MAXID=7_000_000_000_000_000_000
def run(i):
    lo=MAXID*i//N; hi=MAXID*(i+1)//N
    q=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE source_id>={lo} AND source_id<{hi} AND {W}"
    d=urllib.parse.urlencode(dict(QUERY=q,REQUEST="doQuery",LANG="ADQL",FORMAT="csv")).encode()
    for t in range(3):
        try:
            txt=urllib.request.urlopen("https://gea.esac.esa.int/tap-server/tap/sync",d,timeout=280).read().decode()
            if txt.startswith("source_id"): 
                open(f"sl_{i:02d}.csv","w").write(txt); return i,txt.count("\n")-1
        except Exception as e: err=e
    return i,f"FAIL {err if 'err' in dir() else ''}"
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(run,range(N)): print(r,flush=True)

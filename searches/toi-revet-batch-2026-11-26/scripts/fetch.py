import sys,json; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from targets import load
T=load(); tics=[v['tic'] for v in T.values()]
lc.prefetch_lookups(tics)
for src in ['qlp','tess-spoc']:
    for tic,d,err in lc.lightcurves(tics,src,workers=4):
        print(src,tic,'ERR '+str(err)[:100] if err else (len(d.sectors),d.sectors[:3],d.meta.get('fetched_utc')),flush=True)
for k,v in T.items():
    try: g=lc.gaia_for_tic(v['tic']); print(k,v['tic'],{c:g.get(c) for c in ['source_id','phot_g_mean_mag','parallax','ruwe','bp_rp','_match','radial_velocity_error','rv_nb_transits','rv_method_used','teff_gspphot','ag_gspphot','non_single_star']})
    except Exception as e: print(k,'gaia ERR',e)
json.dump({str(k):v for k,v in T.items()},open('targets.json','w'),indent=1)

import sys, pandas as pd, time
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/dayone')
import bulk_dr4 as b
b.DIRS['nss_multiple_orbits']='Non-single_stars/NssMultipleOrbits'
b.DIRS['vari_eclipsing_binary']='Variability/VariEclipsingBinary'
b.SPARSE['Non-single_stars/NssMultipleOrbits']=True
from concurrent.futures import ThreadPoolExecutor
ids=pd.read_csv('dr4_ids.csv').dropna(subset=['gid']).gid.astype('int64').tolist()
COLS={'nss_two_body_orbit':['source_id','solution_type','significance','period','period_error','eccentricity','inclination','semi_major_axis','astrometric_n_obs_al','goodness_of_fit' if False else 'gof'],
 'nss_acceleration_astro':['source_id','solution_type','significance','acceleration_ra','acceleration_dec','acceleration_ra_error','acceleration_dec_error','ruwe'],
 'nss_multiple_orbits':['source_id','solution_type','significance','period','period2','period_error','period2_error','semi_major_axis','semi_major_axis2'],
 'vari_eclipsing_binary':['source_id','frequency','frequency_error','model_type','reduced_chi2','g_num_obs'],
 'all_source_astrometry':['source_id','ruwe','astrometric_excess_noise','parallax','parallax_error']}
def one(args):
    tab,chunk=args
    for t in range(3):
        try:
            return b.read_ranges(b.DIRS[tab],[(i,i) for i in chunk],COLS[tab])
        except Exception as e: err=e
    print('FAIL',tab,repr(err)[:100]); return None
for tab in COLS:
    t0=time.time(); chunks=[(tab,ids[i:i+20]) for i in range(0,len(ids),20)]
    with ThreadPoolExecutor(6) as ex: res=[r for r in ex.map(one,chunks) if r is not None]
    n_fail=len(chunks)-len(res)
    d=pd.concat(res,ignore_index=True) if res else pd.DataFrame(); d.to_csv(f'dr4_{tab}.csv',index=False); print(tab,len(d),'failed chunks',n_fail,round(time.time()-t0),'s',flush=True)

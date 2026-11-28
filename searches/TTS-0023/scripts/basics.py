import sys, json; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
tics=[38699429,235057120,384482338,402710280,193980106,53820968,64143368,300560295]
out={}
for t in tics:
    try:
        ti=lc.tic_info(t)
        d=dict(ti) if not isinstance(ti,dict) else ti
        keep={k:d.get(k) for k in ['ra','dec','Tmag','GAIAmag','Vmag','pmRA','pmDEC','plx','Teff','rad','mass','d','GAIA','contratio'] if k in d}
        try:
            g=lc.gaia_for_tic(t); g=dict(g)
            keep['gaia']={k:g.get(k) for k in ['source_id','phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag','ruwe','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude','astrometric_excess_noise_sig','non_single_star','phot_variable_flag','radial_velocity','radial_velocity_error','rv_nb_transits','parallax','has_epoch_photometry'] if k in g}
        except Exception as e: keep['gaia_err']=repr(e)[:200]
        out[t]=keep
    except Exception as e: out[t]={'err':repr(e)[:200]}
    print(t, json.dumps(out[t],default=str))
json.dump(out,open('basics.json','w'),default=str,indent=1)

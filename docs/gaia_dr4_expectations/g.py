import sys,json;sys.path.insert(0,'/mnt/project-files/shared-data');import lccache as lc
tics={'Graze':53820968,'Stowaway':64143368,'Jitter':167208380,'Trinity':167304040,'Duet':4206066,'Marathon':25154148,'Scorch':177037840,'Solo':193980106,'Pebble':235057120,'Shadow':237926599,'Blaze':238334463,'Coinflip':279475441,'Sway':350132371,'Mask':382068562,'Dusk':384482338,'Outpost':402710280,'Goliath':93622019,'Sprint':445886244}
keys=['source_id','parallax','parallax_error','ruwe','non_single_star','phot_g_mean_mag','phot_g_mean_flux','phot_g_mean_flux_error','phot_g_n_obs','radial_velocity','rv_nb_transits','rv_amplitude_robust','rv_chisq_pvalue','grvs_mag','phot_variable_flag','has_epoch_photometry','_match']
out={}
for n,t in tics.items():
    try:
        r=lc.gaia_for_tic(t); d={k:(r.get(k) if hasattr(r,'get') else r[k]) for k in keys if (k in r)}
        d={k:(v.item() if hasattr(v,'item') else v) for k,v in d.items()}
    except Exception as e: d={'error':repr(e)}
    d['tic']=t; out[n]=d; print(n,d,flush=True)
json.dump(out,open('docs/gaia_dr4_expectations/gaia.json','w'),indent=1,default=str)

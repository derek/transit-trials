import sys, numpy as np, pandas as pd; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
q="""SELECT TOP 4000 g.source_id,g.phot_g_mean_mag,g.phot_g_n_obs,g.phot_g_mean_flux,g.phot_g_mean_flux_error,
e.frequency,e.derived_primary_ecl_depth,e.derived_secondary_ecl_depth,e.derived_primary_ecl_duration,e.derived_secondary_ecl_duration,e.global_ranking
FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON g.source_id=e.source_id
WHERE g.phot_g_mean_mag BETWEEN 11.2 AND 12.4 AND e.global_ranking>0.6 AND g.random_index BETWEEN 0 AND 1811709771"""
eb=lc._tap_csv(lc.GAIA_TAP,q); eb.to_csv('proxy_ebs.csv',index=False)
q2="""SELECT TOP 4000 source_id,phot_g_mean_mag,phot_g_n_obs,phot_g_mean_flux,phot_g_mean_flux_error,phot_variable_flag FROM gaiadr3.gaia_source
WHERE phot_g_mean_mag BETWEEN 11.2 AND 12.4 AND random_index BETWEEN 5000000 AND 9000000 AND b BETWEEN -15 AND -5"""
ct=lc._tap_csv(lc.GAIA_TAP,q2); ct.to_csv('proxy_ctrl.csv',index=False)
for d in (eb,ct): d['proxy']=np.sqrt(d.phot_g_n_obs)*d.phot_g_mean_flux_error/d.phot_g_mean_flux
print(len(eb),len(ct))
ctn=ct[ct.phot_variable_flag!='VARIABLE']
print('control proxy pct 5,50,90,95,99,99.9:',np.percentile(ctn.proxy,[5,50,90,95,99,99.9]).round(4), 'n',len(ctn))
eb['P']=1/eb.frequency
print(eb[['derived_primary_ecl_depth','derived_primary_ecl_duration','P','proxy']].describe().round(4))
sel=eb[(eb.derived_primary_ecl_depth.between(0.35,0.7))&(eb.derived_primary_ecl_duration.between(0.02,0.08))]
print('EBs depth .35-.7 mag, dur .02-.08 phase: n',len(sel),'proxy pct 1,5,25,50:',np.percentile(sel.proxy,[0,1,5,25,50]).round(4))
sel2=eb[(eb.derived_primary_ecl_depth.between(0.03,0.06))&(eb.derived_primary_ecl_duration.between(0.02,0.08))]
print('EBs depth .03-.06: n',len(sel2), np.percentile(sel2.proxy,[5,25,50,75]).round(4) if len(sel2) else '')
print('frac of deep-narrow EBs with proxy<0.0072:', (sel.proxy<0.0072).mean(), ' <0.01:',(sel.proxy<0.01).mean())

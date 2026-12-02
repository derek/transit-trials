import sys, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/scripts')
import wobble_gates as W, wobble_transits as WT
e=pd.read_csv('edge_on_short.csv')
for t in ['all_source_photometry','all_source_astrometry','ap_xp','all_source_rvs']:
    s=pd.read_csv(f'side_{t}.csv').drop_duplicates('source_id'); e=e.merge(s.drop(columns=[c for c in ['ra','dec'] if c in s.columns]),on='source_id',how='left')
nm=pd.read_csv('side_nss_masses.csv').drop_duplicates('source_id')[['source_id','m2','m2_lower','m2_upper','flag','exoplanet_candidate_hrd_proba','lowmass_candidate_hrd_proba']].rename(columns={'m2':'dpac_m2','m2_lower':'dpac_m2_lo','m2_upper':'dpac_m2_hi','flag':'dpac_flag'})
e=e.merge(nm,on='source_id',how='left')
gx=pd.read_parquet('/mnt/project-files/discovery-gaia-dr4/data/GaiaExoplanetCandidates.parquet')
e['in_gaia_list']=e.source_id.isin(gx.source_id)
e=e.merge(gx.drop_duplicates('source_id')[['source_id','gaia_candidate_id','gaia_confirmed_id','origin','comments']],on='source_id',how='left')
e['MG']=e.phot_g_mean_mag+5*np.log10(e.parallax/100)
thr=dict(W.V_GP); thr['n_draws']=thr.get('n_draws',4000)
rows=[]
now=2461377.5-2457000  # 2026-12-02 BTJD approx
for _,r in e.iterrows():
    s=r.to_dict(); ob,_=W.overbright(s['bp_rp'],s['MG']); mp=W.mass_posterior(s,thr)
    wt=WT.windows(s,mp,now) if np.isfinite(mp.get('med',np.nan)) else dict(status='nomass')
    pg=max([wt['conj'][c]['P_geo'] for c in wt.get('conj',{})] or [np.nan])
    nwin=sum(len(wt['conj'][c]['windows']) for c in wt.get('conj',{}))
    wid=[w['btjd_hi']-w['btjd_lo'] for c in wt.get('conj',{}) for w in wt['conj'][c]['windows']]
    rows.append(dict(source_id=r.source_id,sol=r.solution_type,P=r.period,Perr=r.period_error,e=r.eccentricity,sig=r.significance,G=r.phot_g_mean_mag,bp_rp=r.bp_rp,MG=r.MG,ob=ob,ruwe=r.ruwe,m1=mp.get('m1'),m1src=mp.get('m1_src'),m2=mp.get('med'),m2_16=mp.get('p16'),m2_84=mp.get('p84'),inc=r.inc,Pgeo=pg,R=wt.get('R_star'),nwin=nwin,minwid=min(wid) if wid else np.nan,dpac_m2=r.dpac_m2,dpac_flag=r.dpac_flag,exo_p=r.exoplanet_candidate_hrd_proba,gaialist=r.gaia_candidate_id,conf=r.gaia_confirmed_id,cmt=r.comments,ra=r.ra,dec=r.dec,rvamp=r.rv_amplitude_robust,rvp=r.rv_chisq_pvalue,evol=r.evolstage_flame))
o=pd.DataFrame(rows); o.to_csv('scored_short.csv',index=False)
pd.set_option('display.width',300); pd.set_option('display.max_columns',40)
o=o.sort_values('Pgeo',ascending=False)
print(o[(o.m2<80)].drop(columns=['ra','dec']).head(50).to_string(float_format=lambda x:f'{x:.3g}'))

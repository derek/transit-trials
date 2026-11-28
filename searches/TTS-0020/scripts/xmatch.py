import sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
TICS=[233580770,233075746,353873238]
out={}
for t in TICS:
    r={}
    ti=lc.tic_info(t); r['tic']={k:(ti.get(k) if hasattr(ti,'get') else None) for k in ['ra','dec','Tmag','Teff','rad','mass','d','GAIA','plx','contratio','lumclass']}
    try:
        v=lc.vsx_cone(t,radius_arcsec=120); r['vsx']=v.to_dict('records') if len(v) else []
    except Exception as e: r['vsx']=f'ERR {e!r}'
    try:
        g=lc.gaia_for_tic(t); r['gaia']={k:g.get(k) for k in ['source_id','_match','phot_g_mean_mag','bp_rp','parallax','ruwe','phot_variable_flag','non_single_star','radial_velocity','radial_velocity_error','rv_nb_transits','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude']} if g is not None else None
    except Exception as e: r['gaia']=f'ERR {e!r}'
    try:
        c=lc.gaia_cone(t,radius_arcsec=60); r['cone']=c[['source_id','sep_arcsec','phot_g_mean_mag','bp_rp','parallax']].sort_values('sep_arcsec').to_dict('records')
    except Exception as e: r['cone']=f'ERR {e!r}'
    out[t]=r
json.dump(out,open('xmatch_cache.json','w'),indent=1,default=str)
for t,r in out.items():
    print('=====',t); print(r['tic']); print('VSX:',r['vsx']); print('GAIA:',r['gaia'])
    print('CONE:', r['cone'] if isinstance(r['cone'],str) else r['cone'][:6])
toi=lc.toi_table(); ctoi=lc.ctoi_table()
print('TOI fetched',toi.attrs.get('fetched_utc'),'CTOI',ctoi.attrs.get('fetched_utc'))
for t in TICS:
    print(t,'TOI',(toi['TIC ID']==t).sum() if 'TIC ID' in toi else toi.columns[:5].tolist(), 'CTOI', (ctoi.iloc[:,0]==t).sum())
tce=lc.tce_tables(); print(tce.columns.tolist()[:10])
col=[c for c in tce.columns if 'tic' in c.lower()][0]
print(tce[tce[col].isin(TICS)])

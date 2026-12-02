import pandas as pd, numpy as np, sys, json
case, sid = sys.argv[1], sys.argv[2]   # depth per signal = mean expected_depth_ppm of its in-dip windows (written before DR4)
W=pd.read_csv('/mnt/project-files/discovery-gaia-dr4/n6_windows.csv'); W=W[W.case==case]
E=pd.read_csv(f'dl/epoch_photometry_{sid}.csv'); E=E[np.isfinite(E.g_flux)&(E.g_flux>0)]
E['bjd_tdb']=E.g_obs_time+2455197.5-18.6/86400   # Gaia TCB days since J2010 -> TDB (same 18.6 s as the N6 windows)
out={}
for sig, Wd in W.groupby('signal'):
    m=[]
    for _,w in Wd.iterrows():
        dt=np.abs(E.bjd_tdb.values-w.bjd_tdb)*86400; j=np.argmin(dt)
        m.append((w.status, dt[j], E.g_flux.values[j], E.g_flux_error.values[j], w.obs_utc, w.offset_from_mid_h))
    M=pd.DataFrame(m,columns=['status','dt_s','f','e','utc','off_h'])
    matched=M[M.dt_s<60]
    oot=matched[matched.status=='out_of_dip']; ind=matched[matched.status=='in_dip']; uns=matched[matched.status=='unsure']
    med=np.median(oot.f); sc=1.4826*np.median(np.abs(oot.f-med))/med; rms=np.std(oot.f/med)
    res=dict(signal=sig, predicted_looks=len(M), matched=len(matched), match_dt_max_s=float(matched.dt_s.max()),
             out_n=len(oot), out_scatter_frac=float(sc), out_rms_frac=float(rms), median_err_frac=float(np.median(oot.e/oot.f)))
    depth=float(Wd[Wd.status=='in_dip'].expected_depth_ppm.mean())/1e6 if (Wd.status=='in_dip').any() else float('nan')
    if len(ind):
        x=ind.f.values/med; d=1-x.mean(); s=np.sqrt(max(sc,0)**2/len(ind)+sc**2/len(oot))
        res.update(in_n=len(ind), in_depths=[round(1-v,5) for v in x], in_utc=list(ind.utc), in_offset_h=list(ind.off_h),
                   depth_meas=float(d), depth_err=float(s), tess_depth=depth, frac_of_tess=float(d/depth), snr=float(d/s))
        res['N6']='pass' if (d>=2/3*depth and d/s>3) else ('fail' if d+3*s<depth/3 else 'unmeasured')
    else: res['N6']='unmeasured (no in-dip look in DR4)'
    if len(uns): res['unsure_depths']=[round(1-v,5) for v in uns.f.values/med]; res['unsure_offset_h']=list(uns.off_h)
    out[sig]=res
print(json.dumps(out,indent=1))

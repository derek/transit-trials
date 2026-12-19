"""Gaia DR4 epoch photometry (G): scatter, low points, and how many readings could have caught a crossing. Writes data/gaia_phot_summary.json.
Predicted crossings: both conjunctions (A, B) of the from-scratch orbit fit, every turn; the +-window uses the bootstrap 95% range of the conjunction time."""
import json, numpy as np, pyarrow.parquet as pq
sid={155947147:1393703422831117824,13344668:2954369296952014976,42812945:2044341077844180736}
dep={155947147:8.87,13344668:22.0,42812945:12.9}   # TESS dip depth, ppt
out={}
for tic,s in sid.items():
    t=pq.read_table(f'data/gaia_ep_{s}.parquet').to_pandas().sort_values('g_obs_time')
    t=t[(t.g_flux>0)]
    f=t.g_flux.values; med=np.median(f); ppt=(f/med-1)*1e3; tm=t.g_obs_time.values
    mad=1.4826*np.median(np.abs(ppt-np.median(ppt))); err=(t.g_flux_error.values/med*1e3)
    fit=json.load(open(f'data/fit_{tic}.json'))['free_e']; P=fit['P']
    res=dict(n=int(len(t)),span=[float(tm.min()),float(tm.max())],scatter_ppt=float(mad),median_err_ppt=float(np.median(err)),tess_depth_ppt=dep[tic])
    low=np.where(ppt<-3*max(mad,1e-9))[0]
    res['points_below_-3sigma']=[dict(btjd=round(float(tm[i]),2),ppt=round(float(ppt[i]),2)) for i in low]
    res['points_below_half_depth']=[dict(btjd=round(float(tm[i]),2),ppt=round(float(ppt[i]),2)) for i in np.where(ppt<-dep[tic]/2)[0]]
    for nm,key,off in(('A','boot_conjA_offset_d',fit['conj_A_btjd']),('B','boot_conjB_offset_d',fit['conj_B_btjd'])):
        lo,hi=fit[key][0],fit[key][-1]; nearest=lambda x:(x-off+P/2)%P-P/2
        r=nearest(tm); inw=(r>=lo-0.2)&(r<=hi+0.2)     # reading falls inside the 95% window of conjunction `nm`
        # a reading "tightly" tests a crossing if within +-0.3 d of the best-fit conjunction
        tight=np.abs(r)<0.3
        res['conj'+nm]=dict(window_d=[round(lo,1),round(hi,1)],readings_in_95pct_window=int(inw.sum()),readings_within_0p3d=int(tight.sum()),
                               min_ppt_in_window=float(ppt[inw].min()) if inw.any() else None, share_of_orbit_covered=float((hi-lo)/P))
    res['covered_by_readings']=None
    out[tic]=res; print(tic,json.dumps(res))
json.dump(out,open('data/gaia_phot_summary.json','w'),indent=1)

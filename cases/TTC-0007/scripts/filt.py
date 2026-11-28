import pandas as pd,json,numpy as np,sys
V=pd.DataFrame([json.loads(l) for l in open(sys.argv[1])])
V=V[V.get('err').isna()] if 'err' in V else V
V['oe_sig']=np.abs(V.odd-V.even)/np.hypot(V.odd_e,V.even_e)
V['sec_sig']=V.sec05/V.sec05_e
V['rot_match']=[min(abs(r/P*m-1) for m in [1,2,.5]) <0.01 and pw>0.05 for r,P,pw in zip(V.rotP,V.P,V.rotPow)]
V['ss_min']=[min(s) if len(s) else 0 for s in V.season_snr]
V['shape']=V.cen/V.edg
k=(V.oot_chi2<3)&(V.oe_sig<3)&(V.sec_sig<3)&(~V.rot_match)&(V.max_ev_frac<0.3)&(V.ss_min>2)&(V.snr>7)&(V.depth>0)
print(len(V),k.sum())
cols=['tic','P','dur_h','depth_ppm','snr','oe_sig','sec_sig','oot_chi2','max_ev_frac','season_snr','ntr','rotP','shape','cen_shift']
print(V[k].sort_values('snr',ascending=False)[cols].to_string())
V[k].to_csv(sys.argv[2],index=False)

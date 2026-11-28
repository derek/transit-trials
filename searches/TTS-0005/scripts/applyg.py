import pandas as pd,json,sys,gates,numpy as np,oe2
T=pd.read_csv('targets3.csv').set_index('ID')
V=[json.loads(l) for l in open(sys.argv[1])]
rows=[]
for v in V:
    t=v['tic']; Rs=T.loc[t,'rad']; Ms=T.loc[t,'mass']
    res={'tic':t,'P':round(v.get('P',np.nan),5),'depth_ppm':round(v.get('depth_ppm',np.nan)),'snr':round(v.get('snr',np.nan),1),
         'Rp_Re':round(109.1*Rs*np.sqrt(max(v.get('depth',0),0)),2),'dur_h':round(v.get('dur_h',np.nan),2),'ntr':v.get('ntr'),'Tmag':T.loc[t,'Tmag']}
    E=oe2.evdepths(t,v['P'],v['t0'],v['dur_h']/24) if 'P' in v else np.zeros((0,2))
    v['oe_robust']=oe2.oe(E)[2] if len(E) else None
    if v['oe_robust'] is not None and v['oe_robust']!=v['oe_robust']: v['oe_robust']=None
    ev=E[:,1] if len(E) else []
    res['med_over_mean']=round(float(np.median(ev)/np.mean(ev)),2) if len(ev) else None
    fail=''
    for name,fn in [('G1 light curve',lambda:gates.g1_lc(v)),('G1b consistency',lambda:gates.g1b_consistency(ev)),('G2 transit count',lambda:gates.g2_ntr(v)),('G3 size',lambda:gates.g3_size(v,Rs)),
                    ('G4 duration',lambda:gates.g4_dur(v,Rs,Ms)),('G5 centroid',lambda:gates.g5_centroid(v))]:
        ok,why=fn()
        if not ok: fail=f'{name}: {why}'; break
    res['result']=fail or 'PASS'; rows.append(res)
o=pd.DataFrame(rows); o.to_csv(sys.argv[2],index=False); print(o.to_string())

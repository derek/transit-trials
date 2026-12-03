import sys, pandas as pd, time
sys.path.insert(0,'/tmp/work')
import bulk_dr4 as b
d=pd.read_parquet('/mnt/project-files/discovery-gaia-dr4/data/GaiaExoplanetCandidates.parquet')
r=d[d.gaia_candidate_id.str.startswith('Gaia-RVOI')].copy()
ids=','.join(str(x) for x in r.source_id)
t=time.time()
o=b.answer(f'SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})')
print('orbit rows',len(o),time.time()-t)
o.to_csv('dr4_orbits_rvoi.csv',index=False)
r.to_csv('rvoi.csv',index=False)
print(o.columns.tolist())

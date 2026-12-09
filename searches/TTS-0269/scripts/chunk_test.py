import requests,time,math,pandas as pd
h=pd.read_csv('data/toi_hosts.csv').fillna({'pmra':0,'pmdec':0})
h['ra_g']=h.ra_d+h.pmra*17.5/3.6e6/h.dec_d.apply(lambda d:max(math.cos(math.radians(d)),1e-3)); h['dec_g']=h.dec_d+h.pmdec*17.5/3.6e6
c=h.iloc[:40]
cond=' OR '.join("1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))"%(r,d,3/3600) for r,d in zip(c.ra_g,c.dec_g))
q="SELECT source_id,solution_type,ra,dec,inclination FROM gaiadr4.nss_two_body_orbit WHERE "+cond
t=time.time()
r=requests.post('https://gaia.ari.uni-heidelberg.de/tap/sync',data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},timeout=200)
print(r.status_code,time.time()-t,r.text[:300])

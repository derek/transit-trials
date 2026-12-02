import transit.data as d, transit.single as s, transit.sgates as sg, numpy as np, json
L=d.load(138588540); st=d.star(138588540); t=np.asarray(L['t'])
P,T0=29.871853,1703.408327; seen={0:0,1:0,6:4.3/24,24:2.9/24,31:0,55:0}
bl=np.zeros(len(t),bool)
for n,sh in seen.items(): bl|=np.abs(t-(T0+n*P+sh))<0.4
L2=dict(L); L2['f']=np.where(bl,np.nan,np.asarray(L['f'],float))
cal=sg.load(4); out={}
print('star',{k:st.get(k) for k in ('rad','mass')})
for sign in (1,-1):
  ev=s.search(L2,sign=sign,thr=4.0); rows=[]
  for e in sorted(ev,key=lambda e:-e[3]):
    m=s.metrics(L2,e[0],e[1],sign=sign)
    ch=sg.evaluate(m,e,st,None,{'host':None,'tce_epoch':None},None,cal,ses_cuts=None)
    fails=[c.test for c in ch if c.outcome=='fail']; unm=[c.test for c in ch if c.outcome=='unmeasured']
    rows.append(dict(t=e[0],dur_h=e[1],depth_ppm=e[2]*1e6,ses=e[3],sector=e[4],fails=fails,unmeasured=unm,
       vals={k:m.get(k) for k in ('n_badflag','bkg_z','cen_z','asym_z','flare_n','var_ratio','dep_z','edge_d')}))
    print(sign,'t %.2f %dh %.0fppm SES %.1f S%d fails %s'%(e[0],e[1],e[2]*1e6,e[3],e[4],fails))
  out['real' if sign==1 else 'upside_down']=rows
json.dump(out,open('searches/TTS-0157/data/single_dips.json','w'),indent=1,default=float)

import pandas as pd, numpy as np, sys
for tic,P,T0,ph2 in [(64143368,6.620050,2459203.9760,0.5248),(53820968,4.992027,2459202.2610,0.5)]:
    for b in 'gr':
        d=pd.read_csv(f'ztf_{tic}_{b}.csv')
        if not len(d): continue
        print('==',tic,b,'n',len(d),'oids',d.oid.value_counts().to_dict())
        for oid,g in d.groupby('oid'):
            ra,dec=g.ra.median(),g.dec.median()
            good=g[g.catflags==0]
            ph=((g.hjd-T0)/P+0.25)%1-0.25
            med=np.median(g.mag); 
            oot=g[(np.abs(ph)>0.04)&(np.abs(ph-ph2)>0.04)]
            print(f' oid {oid} ra {ra:.5f} dec {dec:.5f} n {len(g)} flag0 {len(good)} medmag {med:.3f} rms_oot {oot.mag.std():.3f} MAD {1.48*np.median(np.abs(oot.mag-np.median(oot.mag))):.3f}')
            for name,c,w in [('primary',0,0.008),('prim-wide',0,0.015),('secondary',ph2,0.008),('sec-wide',ph2,0.015)]:
                m=np.abs(ph-c)<w
                if m.sum(): print(f'   {name}: n={m.sum()} median dmag {np.median(g.mag[m])-np.median(oot.mag):+.3f}  mean {g.mag[m].mean()-oot.mag.mean():+.3f} +- {oot.mag.std()/np.sqrt(m.sum()):.3f}  values {np.round(np.sort(g.mag[m].values-np.median(oot.mag))[-6:],3)}')

import sys; sys.path.insert(0,'/home/user/transit-trial/tools')
from transit import data
lc=data.lc
import numpy as np, csv
T=lc.toi_table()
c=T['TFOPWG Disposition'].fillna(T['TESS Disposition'])
m=(T['Period (days)']>=20)&(T['Period (days)']<=200)&c.isin(['PC','CP','KP'])&(T['Planet SNR']>=12)&(T['Planet SNR']<=60)&(T['Depth (ppm)']<=6000)
S=T[m].sample(n=60, random_state=2026)
rows=[]
for _,r in S.iterrows():
    tic=int(r['TIC ID']); P=float(r['Period (days)']); t0=float(r['Epoch (BJD)'])-2457000; D=float(r['Duration (hours)'])/24
    try:
        L=data.load(tic)
    except Exception as e:
        print(r['TOI'], 'unavail', repr(e)[:80]); continue
    g=data.good(L); t=L['t'][g]
    n=np.round((t-t0)/P); k=np.abs(t-t0-n*P)<D/2
    ntr=0
    for e in np.unique(n[k]):
        if (k&(n==e)).sum()>=3: ntr+=1
    print(r['TOI'], tic, round(P,3), int(r['Depth (ppm)']), round(r['Planet SNR'],1), 'ntr', ntr, 'base', round(t[-1]-t[0]), flush=True)
    rows.append(dict(toi=r['TOI'], tic=tic, period=P, t0=t0, dur_h=D*24, depth_ppm=r['Depth (ppm)'], snr=r['Planet SNR'], disp=c[_], ntr_spoc_ffi=ntr))
w=csv.DictWriter(open('/tmp/claude-0/lp/long_tois_all.csv','w'), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

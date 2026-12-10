import numpy as np, csv
D='/mnt/project-files/dr4-explore/728670102601913728/'
T=[];Dm=[];S=[]
for r in csv.DictReader(open(D+'combined_dimming.csv')): T.append(float(r['mjd']));Dm.append(float(r['dmag_below_baseline']));S.append('GaiaZTF')
c=list(csv.DictReader(open(D+'catalina_csdr2.csv'))); m=np.array([float(x['Mag']) for x in c]); 
for x in c: T.append(float(x['MJD']));Dm.append(float(x['Mag'])-np.median(m));S.append('Catalina')
T=np.array(T);Dm=np.array(Dm)
n=np.round(T);u=np.unique(n);tn=np.array([T[n==x].mean() for x in u]);dn=np.array([np.median(Dm[n==x]) for x in u]);dim=dn>=0.3
print('all nights',len(tn),'span %.1f yr'%((tn.max()-tn.min())/365.25),'dimmed',dim.sum())
P,C,HW=109.15,60000.0,22.0
off=(((tn-C)/P+0.5)%1-0.5)*P
# per-cycle summary: for each cycle with >=1 night inside window and >=1 outside... simpler: per cycle, was any dimmed night seen inside / outside
cyc=np.round((tn-C)/P)
ins=np.abs(off)<=HW
res=[]
for k in np.unique(cyc):
    a=(cyc==k)&ins; b=(cyc==k)&~ins
    res.append((k,a.sum(),dim[a].any() if a.sum() else None,b.sum(),dim[b].any() if b.sum() else None))
wi=[r for r in res if r[1]>0]; wo=[r for r in res if r[3]>0]
print('cycles with data inside the window: %d, of which a dimming was seen: %d (%.0f%%)'%(len(wi),sum(r[2] for r in wi),100*np.mean([r[2] for r in wi])))
print('cycles with data outside the window: %d, of which a dimming was seen: %d (%.0f%%)'%(len(wo),sum(r[4] for r in wo),100*np.mean([r[4] for r in wo])))
print('mean nights sampled per cycle inside %.1f, outside %.1f'%(np.mean([r[1] for r in wi]),np.mean([r[3] for r in wo])))
# single-night-per-cycle version to remove sampling-count bias: pick one random night per cycle-part
rng=np.random.default_rng(0); fi=[];fo=[]
for j in range(2000):
    a=[dim[rng.choice(np.where((cyc==r[0])&ins)[0])] for r in wi]; b=[dim[rng.choice(np.where((cyc==r[0])&~ins)[0])] for r in wo]
    fi.append(np.mean(a)); fo.append(np.mean(b))
print('one random night per cycle: dimmed inside %.0f%% (+-%.0f), outside %.0f%% (+-%.0f); inside>outside in %.1f%% of draws'%(100*np.mean(fi),100*np.std(fi),100*np.mean(fo),100*np.std(fo),100*np.mean(np.array(fi)>np.array(fo))))
# cycle-level permutation: shift window centre randomly (keeps clustering), contrast at 109.15
obs=dim[ins].mean()-dim[~ins].mean(); sh=[]
for c0 in np.linspace(0,P,110,endpoint=False):
    w=np.abs((((tn-c0)/P+0.5)%1-0.5)*P)<=HW; sh.append(dim[w].mean()-dim[~w].mean())
sh=np.array(sh); print('night contrast at chart phase %.2f; over all 110 phase shifts: max %.2f, chart phase rank %d'%(obs,sh.max(),(sh>obs).sum()+1))
# period scan all data with block null: shuffle whole cycles' labels is complex; use scrambled periods as reference
Ps=np.exp(np.linspace(np.log(30),np.log(400),900)); best=[]
for p in Ps:
    b=0
    for c0 in np.linspace(0,p,36,endpoint=False):
        w=np.abs((((tn-c0)/p+0.5)%1-0.5)*p)<=0.2015*p; b=max(b,dim[w].mean()-dim[~w].mean())
    best.append(b)
best=np.array(best); k=np.argsort(best)[::-1][:5]; print('all data scan top:',[(round(Ps[i],1),round(best[i],2)) for i in k],' median over periods %.2f, 99th pct %.2f'%(np.median(best),np.percentile(best,99)))
np.savetxt(D+'all_nights_dimming.csv',np.c_[tn,dn,off],delimiter=',',header='mjd,mag_below_normal,days_from_109.15d_window_centre',fmt='%.3f')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(12,4.5))
ax[0].axvspan(-HW,HW,color='orange',alpha=.2); ax[0].plot(off,dn,'.',ms=5); ax[0].invert_yaxis(); ax[0].set_xlabel('days from centre of the 109.15-day window'); ax[0].set_ylabel('magnitudes fainter than normal'); ax[0].set_title('All nights 2005-2025 (Catalina, Gaia, ZTF) folded on 109.15 d')
ax[1].plot(Ps,best); ax[1].axvline(109.15,color='r',ls=':'); ax[1].set_xscale('log'); ax[1].set_xlabel('trial period (days)'); ax[1].set_ylabel('dimmed-night share: inside minus outside window'); ax[1].set_title('Blind period scan, all data')
plt.tight_layout(); plt.savefig(D+'window_109d_check.png',dpi=85)

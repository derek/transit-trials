# Run from the repository root with the pinned DIPLO installed: python3 searches/TTS-0138/scripts/<name>.py
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import transit.data as d
L=d.load(138588540,'spoc2min'); t=np.asarray(L['t']); f=np.asarray(L['f']); q=np.asarray(L['q']); s=np.asarray(L['s'])
ok=np.isfinite(f)&(q==0)
P=29.871853; T0=1703.408327
scan=json.load(open('searches/TTS-0138/data/timing_scan.json'))
fig,ax=plt.subplots(2,3,figsize=(12,6.5),sharey=True)
for a,n in zip(ax.flat,[0,1,6,24,31,55]):
    tc=T0+n*P; m=ok&(np.abs(t-tc)<1.2)
    x=(t[m]-tc)*24; y=f[m]
    oot=np.abs(x)>4
    c=np.polyfit(x[oot],y[oot],1); y=(y/np.polyval(c,x)-1)*1e6
    a.plot(x,y,',',color='0.75')
    b=np.arange(-28.8,28.81,0.5); idx=np.digitize(x,b)
    bx=[x[idx==i].mean() for i in range(1,len(b)) if (idx==i).sum()>5]; by=[y[idx==i].mean() for i in range(1,len(b)) if (idx==i).sum()>5]
    a.plot(bx,by,'o',ms=3,color='k')
    a.axvspan(-2.35,2.35,color='tab:blue',alpha=0.12,label='expected (NASA schedule)')
    sh=scan[str(n)]['best_shift_h']
    if n in (6,24): a.axvspan(sh-2.35,sh+2.35,color='tab:orange',alpha=0.18,label='best nearby dip')
    a.set_title(f"Sector {int(np.median(s[m]))}: dip {n} on the schedule", fontsize=10)
    a.set_ylim(-2500,1200); a.set_xlim(-28,28); a.axhline(0,color='0.5',lw=0.5)
    a.set_xlabel('hours from the expected time')
ax[0,0].set_ylabel('brightness change (ppm)'); ax[1,0].set_ylabel('brightness change (ppm)')
ax[1,0].legend(loc='lower left',fontsize=8)
ax[1,2].text(0.02,0.04,'Sector 75: many flagged frames\n(scattered light / momentum dumps)',transform=ax[1,2].transAxes,fontsize=8)
fig.suptitle('TOI-1434.01: the six dips TESS caught (2-minute light curve, 30-minute averages in black)')
fig.tight_layout(); fig.savefig('cases/TTC-0040/figures/each_dip.png',dpi=110)

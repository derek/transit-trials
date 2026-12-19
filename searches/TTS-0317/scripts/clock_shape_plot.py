import numpy as np, json, datetime as dt
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='/mnt/project-files/dr4-explore/728670102601913728/'
z=np.load('/tmp/clock_shape.npz'); J=json.load(open(D+'clock_shape.json'))
ink,ink2,grid='#191919','#666666','#e6e6e6'; blue,orange,aqua='#257de0','#f47230','#00b894'
fig,ax=plt.subplots(3,1,figsize=(9,11.5),gridspec_kw=dict(height_ratios=[1,1.1,1.6]))
for a in ax:
    for s in ('top','right'): a.spines[s].set_visible(False)
    a.spines['left'].set_color('#bbbbbb'); a.spines['bottom'].set_color('#bbbbbb'); a.tick_params(colors=ink2,labelsize=9); a.grid(axis='y',color=grid,lw=0.8); a.set_axisbelow(True)
# A: period scan
P,S=z['Ps'],z['S']; lo,hi=J['P_boot_95']
ax[0].axvspan(lo,hi,color='#cce3fd',lw=0,label='95% range (resampling whole cycles)')
ax[0].plot(P,S*100,color=blue,lw=2)
ax[0].axvline(109.15,color=ink2,ls=':',lw=1.2); ax[0].text(109.18,S.max()*100*0.98,'109.15 d\n(your chart)',fontsize=8.5,color=ink2,va='top')
ax[0].annotate('best: %.2f d'%J['P_best'],(J['P_best'],S.max()*100),xytext=(-95,-4),textcoords='offset points',fontsize=10,color=ink,fontweight='bold',arrowprops=dict(arrowstyle='-',color=ink2,lw=0.8))
ax[0].set_xlabel('trial period (days)',color=ink2,fontsize=9.5); ax[0].set_ylabel('extra light lost\ninside the window (%)',color=ink2,fontsize=9.5)
ax[0].set_title('A. How long is the cycle? Scan of trial periods, all 310 nights 2005–2025',loc='left',fontsize=11.5,fontweight='bold',color=ink)
ax[0].legend(frameon=False,fontsize=8.5,loc='lower left')
# B: per-cycle timing
oc=z['oc']; mj=oc[:,1]; yr=np.array([2000+(m-51544.5)/365.25 for m in mj])
ax[1].axhspan(-22,22,color='#efefef',lw=0)
ax[1].axhline(0,color='#bbbbbb',lw=1)
sz=20+12*oc[:,3]
ax[1].scatter(yr,oc[:,2],s=sz,color=orange,edgecolor='white',lw=0.8,zorder=3)
k=oc[:,0]; cf=np.polyfit(k,oc[:,2],1); kk=np.linspace(k.min(),k.max(),50); ax[1].plot(2000+(J['centre_mjd']+kk*J['P_best']-51544.5)/365.25,np.polyval(cf,kk),color=ink2,lw=1.2,ls='--')
ax[1].text(0.01,0.97,'Grey band: the ±22-day window. Dashed: best straight-line trend (consistent with flat: no drift).\nDot size: number of dimmed nights in that cycle.',transform=ax[1].transAxes,fontsize=8.5,color=ink2,va='top')
ax[1].set_ylim(-45,45); ax[1].set_ylabel('fade timing vs. prediction\n(days early − / late +)',color=ink2,fontsize=9.5); ax[1].set_xlabel('year',color=ink2,fontsize=9.5)
ax[1].set_title('B. Does the clock drift? Timing of each cycle\'s fade, %d cycles'%len(oc),loc='left',fontsize=11.5,fontweight='bold',color=ink)
# C: average fade
sh=J['shape']; c=np.array([s['centre_d'] for s in sh]); f=np.array([s['frac'] for s in sh])*100; lo=np.array([s['frac95'][0] for s in sh])*100; hi=np.array([s['frac95'][1] for s in sh])*100
ml=np.array([s['median_loss'] for s in sh])*100; dl=np.array([s['p90_loss'] for s in sh])*100
ax[2].axvspan(-22,22,color='#efefef',lw=0)
ax[2].bar(c,f,width=4.4,color=blue,alpha=0.9,label='share of nights dimmed (bars: 95% range)',zorder=2)
ax[2].errorbar(c,f,yerr=[f-lo,hi-f],fmt='none',ecolor='#0f4a96',elinewidth=1,capsize=2,zorder=3)
ax[2].plot(c,dl,color=orange,lw=2,marker='o',ms=4,label='deep nights: light lost on the deepest 1 in 10',zorder=4)
ax[2].plot(c,ml,color=aqua,lw=2,marker='s',ms=4,label='typical night: median light lost',zorder=4)
ax[2].set_ylim(0,105); ax[2].set_xlim(-56,56); ax[2].set_xlabel('days from the middle of the fade window (one full %.2f-day cycle)'%J['P_best'],color=ink2,fontsize=9.5); ax[2].set_ylabel('percent',color=ink2,fontsize=9.5)
ax[2].legend(frameon=False,fontsize=8.5,loc='upper center',bbox_to_anchor=(0.5,-0.13),ncol=2)
ncy=len(np.unique(z['cyc'])); ax[2].set_title('C. The average fade: %d cycles stacked'%ncy,loc='left',fontsize=11.5,fontweight='bold',color=ink)
fig.suptitle('TIC 165281735 (Gaia DR4 728670102601913728): the 109-day clock and the shape of a fade',x=0.02,ha='left',fontsize=13,fontweight='bold',color=ink,y=0.995)
fig.text(0.02,0.968,'Catalina 2005–2016, Gaia DR4 2014–2019, ZTF 2018–2025; one point per night. "Dimmed" = at least 24% below normal. Unreviewed.',fontsize=8.5,color=ink2)
fig.tight_layout(rect=(0,0,1,0.96)); fig.savefig(D+'clock_and_fade_shape.png',dpi=110,facecolor='white')

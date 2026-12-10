import numpy as np, csv, datetime as dt
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='/mnt/project-files/dr4-explore/728670102601913728/'
pts=[]  # mjd, dmag, survey
for r in csv.DictReader(open(D+'combined_dimming.csv')):
    pts.append((float(r['mjd']),float(r['dmag_below_baseline']),'Gaia' if r['band']=='GaiaG' else 'ZTF'))
c=list(csv.DictReader(open(D+'catalina_csdr2.csv'))); med=np.median([float(x['Mag']) for x in c])
for x in c: pts.append((float(x['MJD']),float(x['Mag'])-med,'Catalina'))
# nightly median per survey
out=[]
for s in ('Catalina','Gaia','ZTF'):
    a=np.array([(t,d) for t,d,ss in pts if ss==s]); n=np.round(a[:,0])
    for u in np.unique(n): out.append((a[n==u,0].mean(),np.median(a[n==u,1]),s))
t=np.array([o[0] for o in out]); br=100*10**(-0.4*np.array([o[1] for o in out])); sv=np.array([o[2] for o in out])
def mjd2date(m): return dt.datetime(1858,11,17)+dt.timedelta(days=float(m))
def date2mjd(d): return (d-dt.datetime(1858,11,17)).total_seconds()/86400
years=list(range(2005,2026)); P,C,HW=109.15,60000.0,22.0
col={'Catalina':'#257de0','Gaia':'#f47230','ZTF':'#00b894'}; mk={'Catalina':'o','Gaia':'s','ZTF':'^'}
ink='#191919'; ink2='#666666'
fig,axs=plt.subplots(len(years),1,figsize=(9,1.05*len(years)+1.6),sharex=True)
for ax,y in zip(axs,years):
    m0=date2mjd(dt.datetime(y,1,1)); m1=date2mjd(dt.datetime(y+1,1,1))
    for k in range(int((m0-C)/P)-1,int((m1-C)/P)+2):
        a,b=C+k*P-HW-m0,C+k*P+HW-m0
        ax.axvspan(max(a,0),min(b,m1-m0),color='#efefef',lw=0) if b>0 and a<m1-m0 else None
    sel=(t>=m0)&(t<m1); nd=0
    for s in col:
        q=sel&(sv==s)
        ax.scatter(t[q]-m0,np.clip(br[q],0,115),s=22,marker=mk[s],color=col[s],edgecolor='white',linewidth=0.6,zorder=3)
    ax.axhline(100,color='#cccccc',lw=0.8,zorder=1)
    n=sel.sum(); nd=(br[sel]<=76).sum()
    ax.set_ylim(-8,118); ax.set_xlim(0,366); ax.set_yticks([0,50,100]); ax.tick_params(axis='y',labelsize=7,colors=ink2,length=0); ax.tick_params(axis='x',length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.text(-0.06,0.5,str(y),transform=ax.transAxes,ha='right',va='center',fontsize=12,fontweight='bold',color=ink)
    ax.text(1.01,0.5,('%d nights\n%d dimmed'%(n,nd)) if n else 'no data',transform=ax.transAxes,ha='left',va='center',fontsize=7.5,color=ink2)
    low=sel&(br<30)
    if low.any():
        i=np.where(low)[0][np.argmin(br[low])]; ax.annotate('%.0f%%'%br[i],(t[i]-m0,max(br[i],0)),xytext=(6,4),textcoords='offset points',fontsize=7.5,color=ink)
ms=[dt.datetime(2001,mm,1).timetuple().tm_yday-1 for mm in range(1,13)]
axs[-1].set_xticks(ms); axs[-1].set_xticklabels(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],fontsize=9,color=ink2)
fig.suptitle('Brightness of TIC 165281735, one strip per year, 2005–2025',x=0.02,ha='left',fontsize=12.5,fontweight='bold',color=ink,y=0.995)
fig.text(0.02,0.982,'Each point is one night, as % of the star\'s normal brightness. Grey bands: predicted 109.15-day fade windows (±22 days).\n"Dimmed" = at least 24% below normal (0.3 mag). The star is close to the Sun in the sky in late summer, so few nights then. Unreviewed.',fontsize=8.5,color=ink2,va='top')
from matplotlib.lines import Line2D
h=[Line2D([],[],marker=mk[s],color=col[s],ls='',ms=6,label=l) for s,l in [('Catalina','Catalina (2005–2016)'),('Gaia','Gaia DR4 (2014–2019)'),('ZTF','ZTF (2018–2025)')]]
fig.legend(handles=h,loc='upper left',bbox_to_anchor=(0.015,0.9705),ncol=3,fontsize=8,frameon=False)
fig.subplots_adjust(left=0.13,right=0.89,top=0.955,bottom=0.02,hspace=0.12)
fig.savefig(D+'year_by_year_dimming.png',dpi=110,facecolor='white')
for y in years:
    m0=date2mjd(dt.datetime(y,1,1)); m1=date2mjd(dt.datetime(y+1,1,1)); sel=(t>=m0)&(t<m1); print(y,sel.sum(),(br[sel]<=76).sum(), '%.0f'%br[sel].min() if sel.any() else '-')

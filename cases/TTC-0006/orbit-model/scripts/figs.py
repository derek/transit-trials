"""Figures for the case page: (1) eclipse timing with the model, (2) eclipse shapes by season with the
model, (3) eclipse depth forecast."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, photodyn as PD, fitlc as F
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT=sys.argv[1] if len(sys.argv)>1 else WORK+'/figs'
import os; os.makedirs(OUT,exist_ok=True)
BLUE,ORANGE,INK,SUB,GRID='#257de0','#f47230','#191919','#666666','#e6e6e6'
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':INK,'xtick.color':SUB,'ytick.color':SUB,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.6,'font.family':'DejaVu Sans'})
m=F.m; N=PD.NAMES; m.u=(0.47,0.19)
best=json.load(open(WORK+'/fit_best.json')); p=[best[n] for n in N]
yr=lambda t:2000+(t+2457000-2451544.5)/365.25
pri=pd.read_csv(WORK+'/events_free.csv'); sec=pd.read_csv(WORK+'/events_sec.csv')
sec=sec[(sec.b<1.97)&(sec.e_tc*1440<6)]
# dense model: every cycle
z=np.load(WORK+'/windows.npz'); P0,T0=float(z['P']),float(z['T0'])
ks=np.arange(-28,240)
class M2(PD.Model):
    def __init__(s,cen): s.cen=cen
to_p=M2(T0+ks*P0).conj(p)[0]; cs=T0+(ks+0.8105)*P0; to_s=M2(cs).conj(p)[0]
SOFF=np.median(sec.tc-(T0+(sec.k+0.8105)*P0))  # constant offset of the secondary from phase 0.8105
fig,ax=plt.subplots(2,1,figsize=(8,6.2),sharex=True)
for a,dat,tm,off,col,name in ((ax[0],pri,to_p,0.0,BLUE,'Deep eclipse (the smaller star passes in front of the larger)'),(ax[1],sec,to_s,0.8105,ORANGE,'Shallow eclipse (the smaller star passes behind)')):
    lin=T0+(dat.k+off)*P0; oc=(dat.tc-lin)*1440; ocm=(tm-(T0+(ks+off)*P0))*1440
    c0=np.median(oc) if off else 0
    a.plot(yr(tm),ocm-c0,color=INK,lw=1.2,zorder=2,label='Three-star gravity model')
    a.errorbar(yr(dat.tc),oc-c0,yerr=dat.e_tc*1440,fmt='o',ms=3.5,color=col,ecolor=col,elinewidth=0.8,mec='white',mew=0.4,zorder=3,label='Measured eclipses')
    a.axhline(0,color='#999999',lw=0.8); a.set_ylabel('Minutes late'); a.set_title(name,loc='left',fontsize=10.5,color=INK)
    
ax[1].legend(frameon=False,fontsize=8.5,loc='upper left',ncol=2); ax[1].set_xlabel('Year'); fig.suptitle('TIC 300560295: both eclipses drift, and they drift differently',x=0.01,ha='left',fontsize=12,color=INK)
fig.tight_layout(); fig.savefig(f'{OUT}/TIC300560295_timing_model.png',dpi=160); plt.close(fig)
# (2) eclipse shapes per season
fl=m.flux(p); seas=[(1300,1700,'2018-19'),(2040,2400,'2020-21'),(2950,3250,'2023'),(3700,4050,'2025-26')]
fig,ax=plt.subplots(2,4,figsize=(10,5),sharex=True,sharey='row')
for r,(ty,col) in enumerate(((0,BLUE),(1,ORANGE))):
    for c,(lo,hi,lab) in enumerate(seas):
        a=ax[r,c]; w=(m.typ[m.w]==ty)&(m.cen[m.w]>lo)&(m.cen[m.w]<hi)
        # align on model mid-times
        tm=m.conj(p)[0]; dt=(m.t[w]-tm[m.w[w]])*24
        b=np.linspace(-3.4,3.4,35); i=np.digitize(dt,b); xc=0.5*(b[1:]+b[:-1])
        yd=np.array([np.mean(m.f[w][i==k]) if (i==k).sum()>3 else np.nan for k in range(1,len(b))])
        ym=np.array([np.mean(fl[w][i==k]) if (i==k).sum()>3 else np.nan for k in range(1,len(b))])
        a.plot(xc,(ym-1)*100,color=INK,lw=1.3,zorder=2); a.plot(xc,(yd-1)*100,'o',ms=3.5,color=col,mec='white',mew=0.4,zorder=3)
        if r==0: a.set_title(lab,fontsize=10,color=INK)
        if r==1: a.set_xlabel('Hours from mid-eclipse')
    ax[r,0].set_ylabel(('Deep' if ty==0 else 'Shallow')+' eclipse\nbrightness change (%)')
fig.suptitle('Both eclipses are getting deeper (dots: TESS, line: model)',x=0.01,ha='left',fontsize=12,color=INK)
fig.tight_layout(); fig.savefig(f'{OUT}/TIC300560295_eclipse_shapes.png',dpi=160); plt.close(fig)
# (3) forecast
try:
    D=pd.read_csv(WORK+'/depth_forecast.csv')
    fig,a=plt.subplots(figsize=(8,3.8))
    a.plot(D.year,D.primary_depth*100,color=BLUE,lw=2); a.plot(D.year,D.secondary_depth*100,color=ORANGE,lw=2)
    a.axvspan(2018.55,2026.0,color='#f0f0f0',zorder=0); a.text(2022.3,a.get_ylim()[1]*0.93,'TESS data',ha='center',color=SUB,fontsize=9)
    j=len(D)-1; a.text(D.year[j]+0.5,D.primary_depth[j]*100,'Deep eclipse',color=INK,va='center',fontsize=9); a.text(D.year[j]+0.5,D.secondary_depth[j]*100,'Shallow eclipse',color=INK,va='center',fontsize=9)
    a.set_xlim(1990,2071); a.set_xlabel('Year'); a.set_ylabel('Eclipse depth (% of total light)'); a.set_title('Model: when the eclipses began and where they are heading',loc='left',fontsize=12,color=INK)
    fig.tight_layout(); fig.savefig(f'{OUT}/TIC300560295_depth_forecast.png',dpi=160); plt.close(fig)
except FileNotFoundError: print('no forecast yet')
# data behind the timing figure
pd.DataFrame(dict(k=pri.k,t_btjd=pri.tc,err_d=pri.e_tc,impact_equal_disc=pri.b,depth=pri.depth,sector=pri.sec)).to_csv(f'{OUT}/../primary_eclipse_times.csv',index=False)
pd.DataFrame(dict(k=sec.k,t_btjd=sec.tc,err_d=sec.e_tc,depth=sec.depth,sector=sec.sec)).to_csv(f'{OUT}/../secondary_eclipse_times.csv',index=False)
pd.DataFrame(dict(k=ks,primary_model_btjd=to_p,secondary_model_btjd=to_s)).to_csv(f'{OUT}/../timing_model_curve.csv',index=False)
print('figures written',P0,T0)

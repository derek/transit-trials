import numpy as np, warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import search
from scipy.ndimage import median_filter
src=open('oos.py').read().split('for key in T:')[0]; exec(src)
OUT='/mnt/project-files/discovery-tess-ebs/vsx-drafts/'
def detr(t,f,P,t0,phs,hw):
    m=np.ones_like(f,bool)
    for p0 in phs:
        ph=((t-t0)/P-p0+0.5)%1-0.5; m&=np.abs(ph)>hw
    n=int(1.0/np.median(np.diff(t)))|1
    base=np.interp(t,t[m],median_filter(f[m],size=n,mode='nearest'))
    return f/base
def width(ph,f,depth,c):
    b=np.linspace(-0.5,0.5,1001); idx=np.digitize(ph,b)-1
    prof=np.array([np.median(f[idx==i]) if np.sum(idx==i)>2 else np.nan for i in range(1000)]); x=(b[:-1]+b[1:])/2
    below=prof<1-0.08*depth; j=np.argmin(np.abs(x-c))
    lo=j; hi=j
    while lo>0 and below[lo-1]: lo-=1
    while hi<999 and below[hi+1]: hi+=1
    return (x[hi]-x[lo])*1.08   # small correction for 8% threshold
res={}
# F: SPOC PDCSAP s33+34
P,t0=4.992027,2202.2618
t,f,h=search.load(search.bytic[53820968]); o=np.argsort(t); t,f=t[o],f[o]
fd=detr(t,f,P,t0,(0,0.5),0.025)
ph=((t-t0)/P+0.25)%1-0.25
dp=1-np.median(fd[np.abs(ph)<0.002]); ds=1-np.median(fd[np.abs(ph-0.5)<0.002])
res['53820968']=dict(P=P,t0=t0,dp=dp,ds=ds,wp=width(((t-t0)/P+0.5)%1-0.5,fd,dp,0),ws=width(((t-t0)/P)%1-0.5,fd,ds,0))
fig,ax=plt.subplots(1,2,figsize=(13,4.5),gridspec_kw={'width_ratios':[2,1]})
ax[0].plot(ph,fd,'.',ms=1.5,color='0.3'); ax[0].set_xlabel('Phase'); ax[0].set_ylabel('Relative flux (TESS band, spot modulation removed)')
ax[0].set_title(f'TIC 53820968 = Gaia DR3 5608963852462065664   P = {P} d, Min I = BJD {t0+2457000:.4f}',fontsize=10)
ax[1].plot(t,f,'.',ms=1,color='0.3'); ax[1].set_xlabel('BTJD (BJD-2457000)'); ax[1].set_title('Raw light curve, TESS sectors 33-34 (TESS-SPOC)',fontsize=10)
plt.tight_layout(); plt.savefig(OUT+'TIC53820968_phased.png',dpi=130); plt.close()
# A: TESScut single pixel, sectors 33,34; scale to deblended depth
P,t0,sp=6.620050,2203.9768,0.5248
TT=[];FF=[]
for sec in (33,34):
    tt,ff=lc('A',sec); TT.append(tt); FF.append(ff)
t=np.concatenate(TT); f=np.concatenate(FF)
fd=detr(t,f,P,t0,(0,sp),0.02)
ph=((t-t0)/P+0.25)%1-0.25
dpix=1-np.median(fd[np.abs(ph)<0.0015]); scale=0.385/dpix   # deblended primary depth from difference imaging (mean of clean sectors)
fA=1-(1-fd)*scale
dp=1-np.median(fA[np.abs(ph)<0.0015]); ds=1-np.median(fA[np.abs(ph-sp)<0.0015])
res['64143368']=dict(P=P,t0=t0,dp=dp,ds=ds,wp=width(((t-t0)/P+0.5)%1-0.5,fA,dp,0),ws=width(((t-t0)/P+0.5-sp)%1-0.5,fA,ds,0),scale=scale)
fig,ax=plt.subplots(1,1,figsize=(11,4.5))
ax.plot(ph,fA,'.',ms=1.5,color='0.3'); ax.set_xlabel('Phase'); ax.set_ylabel('Relative flux of TIC 64143368 (deblended)')
ax.axvline(sp,color='C1',lw=0.6,ls=':'); ax.text(sp+0.005,0.66,'secondary at phase 0.5248 (eccentric)',color='C1',fontsize=8)
ax.set_title(f'TIC 64143368 = Gaia DR3 5610556224480072448   P = {P} d, Min I = BJD {t0+2457000:.4f}   (TESS sectors 33-34, TESScut pixel photometry)',fontsize=9)
plt.tight_layout(); plt.savefig(OUT+'TIC64143368_phased.png',dpi=130); plt.close()
for k,v in res.items(): print(k,{a:round(b,4) for a,b in v.items()}, 'dur_pri_h=%.2f'%(v['wp']*v['P']*24),'dur_sec_h=%.2f'%(v['ws']*v['P']*24))

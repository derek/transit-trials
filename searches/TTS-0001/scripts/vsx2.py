import numpy as np, warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
import search
from scipy.ndimage import median_filter
src=open('oos.py').read().split('for key in T:')[0]; exec(src)
OUT='/mnt/project-files/discovery-tess-ebs/vsx-drafts/'
def detr(t,f,P,t0,phs,hw):
    m=np.ones_like(f,bool)
    for p0 in phs:
        ph=((t-t0)/P-p0+0.5)%1-0.5; m&=np.abs(ph)>hw
    n=int(1.0/np.median(np.diff(t)))|1
    return f/np.interp(t,t[m],median_filter(f[m],size=n,mode='nearest'))
def binned(ph,y,nb=50):
    b=np.linspace(-0.25,0.75,nb+1); i=np.digitize(ph,b)-1
    x=(b[1:]+b[:-1])/2; m=np.array([np.median(y[i==k]) if (i==k).sum()>=3 else np.nan for k in range(nb)]); return x,m
cfg={'F':dict(tic=53820968,gaia='5608963852462065664',name='TYC 6534-2034-1',P=4.992027,t0=2202.2618,sp=0.5,Tmax=11.645,hjd=2459202.2610,asas='ASAS J065443-2856.9',
              asasnote='ASAS-3 V, aperture photometry (grades A/B), 2000-2009'),
     'A':dict(tic=64143368,gaia='5610556224480072448',name='Gaia DR3 5610556224480072448',P=6.620050,t0=2203.9768,sp=0.5248,Tmax=11.324,hjd=2459203.9760,asas='ASAS J070541-2716.9',
              asasnote='ASAS-3 V of the blend with TIC 64143376 (V=10.0, 21" away), 2000-2009')}
for k,c in cfg.items():
    P,t0,sp=c['P'],c['t0'],c['sp']
    if k=='F':
        t,f,h=search.load(search.bytic[c['tic']]); o=np.argsort(t); t,f=t[o],f[o]   # PDCSAP
        fd=detr(t,f,P,t0,(0,sp),0.025); lab='TESS-SPOC PDCSAP, sectors 33-34 (spot modulation removed)'
    else:
        TT=[];FF=[]
        for sec in (33,34): tt,ff=lc('A',sec); TT.append(tt); FF.append(ff)
        t=np.concatenate(TT); f=np.concatenate(FF); fd=detr(t,f,P,t0,(0,sp),0.02)
        ph=((t-t0)/P+0.25)%1-0.25; s=0.385/(1-np.median(fd[np.abs(ph)<0.0015])); fd=1-(1-fd)*s
        lab='TESS FFI pixel photometry (TESScut), sectors 33-34, deblended'
    gaps=np.where(np.diff(t)>0.5)[0]; edges=np.concatenate([[t[0]],t[gaps],t[gaps+1],[t[-1]]])
    keep=np.min(np.abs(t[:,None]-edges[None,:]),axis=1)>0.5; t,fd=t[keep],fd[keep]
    ph=((t-t0)/P+0.25)%1-0.25; mag=c['Tmax']-2.5*np.log10(fd)
    ta,va=np.load(f'asas_{k}.npy'); pha=((ta-(t0+2457000))/P+0.25)%1-0.25
    fig,ax=plt.subplots(2,1,figsize=(10,7.5),sharex=True)
    ax[0].plot(ph,mag,'.',ms=1.5,color='0.35'); ax[0].invert_yaxis(); ax[0].set_ylabel('TESS mag')
    ax[0].set_title(f"{c['name']} (TIC {c['tic']})   P = {P} d,  Min I = HJD {c['hjd']:.4f}\n{lab}",fontsize=9.5)
    ax[1].plot(pha,va,'.',ms=3,color='C0',alpha=0.5,label=c['asasnote']); x,m=binned(pha,va); ax[1].plot(x,m,'o-',color='C3',ms=4,lw=1,label='median in 0.02 phase bins')
    ax[1].invert_yaxis(); ax[1].set_ylabel('V mag'); ax[1].set_xlabel('Phase'); ax[1].legend(fontsize=8,loc='lower left')
    ax[1].set_title(f"{c['asas']}",fontsize=9)
    plt.tight_layout(); plt.savefig(OUT+f"TIC{c['tic']}_VSX_phaseplot.png",dpi=110); plt.close()
    # finding chart from PS1 r
    h=fits.open(f'ps1_{k}.fits')[0]; w=WCS(h.header); d=h.data; v=np.nanpercentile(d,[50,99.7])
    fig=plt.figure(figsize=(5.5,5.5)); a=fig.add_subplot(111,projection=w); a.imshow(np.clip(d,*v),cmap='gray_r',origin='lower')
    cs=SkyCoord(*{'F':(103.677989,-28.948422),'A':(106.425248,-27.285791)}[k],unit='deg',frame='icrs'); x0,y0=w.world_to_pixel(cs)
    a.plot([x0-30,x0-10],[y0,y0],'r-'); a.plot([x0,x0],[y0+10,y0+30],'r-')
    a.set_xlabel('RA'); a.set_ylabel('Dec'); a.set_title(f"{c['name']}  (Pan-STARRS1 r, 4' x 4', N up, E left)",fontsize=8)
    if k=='A':
        for nm,(ra,de) in [('TIC 64143376',(106.420367,-27.281605)),('HD 53914',(106.423354,-27.295550))]:
            xx,yy=w.world_to_pixel(SkyCoord(ra,de,unit='deg')); a.text(xx+12,yy+12,nm,color='C0',fontsize=7)
    plt.tight_layout(); plt.savefig(OUT+f"TIC{c['tic']}_finding_chart.png",dpi=110); plt.close()
print('ok')

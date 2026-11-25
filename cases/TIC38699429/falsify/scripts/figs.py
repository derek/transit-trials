import numpy as np, sys, json, batman, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
from scipy.optimize import minimize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
t0b,Pb=np.load('fitA.npy')[:2]; fitA=np.load('fitA.npy')
z=np.load('lc_psf_det.npz'); info=json.load(open('psfinfo.json'))
t,f,s,e=z['t'],z['f'],z['s'],z['e']; m=(np.abs(phase(t,Pb,t0b))<4*D)&(s>=61); t,f,e=t[m],f[m],e[m]
x=phase(t,Pb,t0b)*24; w=1/e**2
pm=batman.TransitParams(); pm.per=Pb; pm.t0=0; pm.ecc=0; pm.w=90; pm.u=[0.25,0.40]; pm.limb_dark='quadratic'
def mod(tt,rp,ar,b,dil=1):
    pm.rp=rp; pm.a=ar; pm.inc=np.degrees(np.arccos(min(b/ar,1))); return dil*(batman.TransitModel(pm,tt/24.,supersample_factor=3,exp_time=200/86400.).light_curve(pm)-1)
def fit(k):
    fk=lambda p: np.sum(((f-1-mod(x,k,p[0],p[1],p[2])-p[3])/e)**2) if (p[0]>3 and 0<=p[1]<1+k and 0<p[2]<=1) else 1e12
    return min([minimize(fk,[a0,b0,d0,0],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=4000)) for a0 in (45,70) for b0 in (0.0,0.9*(1+k)) for d0 in (min(0.03/k**2,1),0.5)],key=lambda r:r.fun)
rp=fit(0.156); r5=fit(0.5); r1=fit(1.0)
fig,ax=plt.subplots(2,2,figsize=(12.5,9))
a=ax[0,0]; bins=np.linspace(-3,3,73); idx=np.digitize(x,bins)
bx=[];by=[];be=[]
for i in range(1,len(bins)):
    k=idx==i
    if k.sum()>3: bx.append(0.5*(bins[i]+bins[i-1])); by.append(np.sum((f[k]-1-rp.x[3])*w[k])/w[k].sum()); be.append(1/np.sqrt(w[k].sum())*1.25)
a.errorbar(bx,100*np.array(by),100*np.array(be),fmt='o',ms=4,color='#333',lw=1,label='TESS, 200-second images, 5-min bins')
xx=np.linspace(-3,3,600)
a.plot(xx,100*mod(xx,0.156,*rp.x[:3]),color='#1f77b4',lw=2.2,label='small planet crossing the star')
a.plot(xx,100*(mod(xx,0.5,*r5.x[:3])+r5.x[3]-rp.x[3]),color='#ff7f0e',lw=1.8,ls='--',label='brown-dwarf-sized object, diluted')
a.plot(xx,100*(mod(xx,1.0,*r1.x[:3])+r1.x[3]-rp.x[3]),color='#d62728',lw=1.8,ls=':',label='two stars grazing each other')
a.set_xlabel('hours from mid-dip'); a.set_ylabel('brightness change (%)'); a.set_title('A. Shape of the dip: flat-bottomed, like a planet'); a.legend(fontsize=8,loc='lower right'); a.set_xlim(-3,3)
a=ax[0,1]; R=np.load('directcen.npy'); dx=R[:,3]-R[:,1]; dy=R[:,4]-R[:,2]
a.scatter(dx,dy,s=18,color='#999',label='where the dimming comes from, one dot per month of data')
a.errorbar(dx.mean(),dy.mean(),xerr=dx.std()/len(dx)**.5,yerr=dy.std()/len(dy)**.5,fmt='o',color='#1f77b4',ms=8,capsize=3,label='average of all months')
a.plot(0,0,'*',ms=20,color='#111',label='the target star'); a.plot(-16.4,-6.6,'s',ms=10,mfc='none',mec='#2ca02c',mew=2,label='nearest other star (14" away)')
c=plt.Circle((0,0),10.5,fill=False,ls=':',color='#bbb'); a.add_patch(c); a.text(7.6,7.6,'half a TESS pixel',fontsize=8,color='#888')
a.set_xlim(-24,24); a.set_ylim(-24,24); a.set_aspect('equal'); a.invert_xaxis(); a.set_xlabel('offset east-west (arcsec)'); a.set_ylabel('offset north-south (arcsec)'); a.set_title('B. The dimming sits on the target star'); a.legend(fontsize=8,loc='lower left')
a=ax[1,0]; N=np.load('nulls.npy'); a.hist(100*N[:,2],bins=25,color='#bbb'); a.axvline(2.98,color='#1f77b4',lw=2.5)
a.text(2.9,a.get_ylim()[1]*0.8,'real signal\n(29 times the\nnoise scatter)',ha='right',color='#1f77b4'); a.set_xlabel('dip depth (%)'); a.set_ylabel('number of fake trials'); a.set_title('C. 150 fake schedules find nothing')
a=ax[1,1]; d=pd.read_csv('cmd_sample.csv'); d=d[(d.ruwe<1.2)&(d.ipd_frac_multi_peak==0)]; MG=d.phot_g_mean_mag+5*np.log10(d.parallax/100); grp=d.phot_g_mean_mag-d.phot_rp_mean_mag
a.scatter(grp,MG,s=3,color='#bbb',label='1,700 similar nearby red dwarfs'); p=np.load('cmd_fit.npy'); gx=np.linspace(1.30,1.47,50)
a.plot(gx,np.polyval(p[:3],gx),color='#555',lw=1.5,label='typical single star'); a.plot(gx,np.polyval(p[:3],gx)-0.75,color='#d62728',lw=1.5,ls='--',label='two identical stars')
a.plot(1.383,13.008,'*',ms=18,color='#1f77b4',label='TIC 38699429'); a.invert_yaxis(); a.set_xlabel('colour (Gaia G minus RP; redder to the right)'); a.set_ylabel('true brightness (absolute G magnitude)'); a.set_title('D. Slightly bright for its colour, but not a twin pair'); a.legend(fontsize=8)
fig.tight_layout(); fig.savefig('falsify_summary.png',dpi=140)

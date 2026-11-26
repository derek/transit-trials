import sys, numpy as np, json
from scipy.ndimage import median_filter
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
P=11.718161; T0=2458329.5278-2457000
d=lc.lightcurve(38699429,'tess-spoc')
q=np.asarray(d['quality']).astype(int); keep=(q==0)|(q==512)
t=np.asarray(d['time'],float)[keep]; s=np.asarray(d['sector'])[keep]; f=np.asarray(d['pdcsap_flux'],float)[keep]
c1=np.asarray(d['mom_centr1'],float)[keep]; c2=np.asarray(d['mom_centr2'],float)[keep]; bkg=np.asarray(d['sap_bkg'],float)[keep]
ph=((t-T0)/P+0.5)%1-0.5; intr=np.abs(ph*P*24)<1.2
NSIG=float(sys.argv[1]) if len(sys.argv)>1 else 5.0
def find(sign):
    out=[]; expo={}
    for sec in np.unique(s):
        m=(s==sec)&np.isfinite(f)&~intr
        tt=t[m]; ff=f[m]/np.nanmedian(f[m]); cc1=c1[m]; cc2=c2[m]; bb=bkg[m]
        dt=np.median(np.diff(tt)); w=max(int(round(0.25/dt))|1,5)
        base=median_filter(ff,size=w,mode='nearest'); r=sign*(ff-base)
        sd=1.4826*np.median(np.abs(r-np.median(r))); z=r/sd
        gaps=np.diff(tt); expo[int(sec)]=float(np.sum(gaps[gaps<3*dt]))
        i=0;n=len(z)
        while i<n:
            if z[i]>NSIG:
                a=i
                while a-1>=0 and z[a-1]>2 and tt[a]-tt[a-1]<1.5*dt: a-=1
                k=i
                while k+1<n and z[k+1]>1 and tt[k+1]-tt[k]<1.5*dt: k+=1
                seg=slice(a,k+1); pk=a+int(np.argmax(r[seg]))
                cs1=np.nanstd(cc1); cs2=np.nanstd(cc2)
                out.append(dict(sector=int(sec),t=float(tt[pk]),cad_min=round(dt*1440,1),npts=int(k-a+1),n_after_2sig=int(np.sum(z[pk+1:k+1]>2)),
                    peak=float(r[pk]),peak_sig=float(z[pk]),ed_s=float(np.sum(r[seg])*dt*86400),
                    dc1_sig=float((cc1[pk]-np.nanmedian(cc1))/cs1),dc2_sig=float((cc2[pk]-np.nanmedian(cc2))/cs2),
                    dc1=float(cc1[pk]-np.nanmedian(cc1)),dc2=float(cc2[pk]-np.nanmedian(cc2)),bkg_sig=float((bb[pk]-np.nanmedian(bb))/np.nanstd(bb))))
                i=k+1; continue
            i+=1
    return out,expo
real,expo=find(1); inv,_=find(-1)
print('NSIG',NSIG,'real',len(real),'inverted',len(inv))
for x in sorted(real,key=lambda x:x['t']): print({k:(round(v,3) if isinstance(v,float) else v) for k,v in x.items()})
print('--inv'); 
for x in inv: print({k:(round(v,3) if isinstance(v,float) else v) for k,v in x.items() if k in('sector','cad_min','npts','peak','peak_sig','ed_s')})
json.dump(dict(nsig=NSIG,real=real,inv=inv,expo=expo),open(f'flares_{NSIG}.json','w'))

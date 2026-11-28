from base import *
t,f,s=load('spoc2min','pdcsap_flux')
# use measured per-eclipse times to align: simple approach, per-sector shift from the binned O-C table
B=pd.read_csv(R+'etv_sector_binned_TIC167304040.csv')
fn=np.full_like(f,np.nan); tt=t.copy()
for sec in np.unique(s):
    m=s==sec; fn[m]=norm_sector(t[m],f[m])
    r=B[B.sec==sec]
    if len(r): tt[m]=t[m]-float(r.oc.iloc[0])/1440.   # remove that sector's mean O-C
    else: fn[m]=np.nan
ok=np.isfinite(fn); p=ph(tt[ok]); y=fn[ok]
edges=np.concatenate([np.arange(-0.25,-0.04,0.01),np.arange(-0.04,0.04,0.0005),np.arange(0.04,SECOFF-0.045,0.01),np.arange(SECOFF-0.045,SECOFF+0.045,0.0005),np.arange(SECOFF+0.045,0.7501,0.01)])
i=np.digitize(p,edges); px=[];py=[]
for k in range(1,len(edges)):
    m=i==k
    if m.sum()>5: px.append(p[m].mean()); py.append(np.median(y[m]))
px=np.array(px);py=np.array(py); np.save('tpl.npy',np.vstack([px,py]))
print('template pts',len(px),'pri depth',1-py[np.abs(px)<0.002].min(),'sec depth',1-py[np.abs(px-SECOFF)<0.003].min())
for lo,hi in [(-0.04,0.04),(SECOFF-0.045,SECOFF+0.045)]:
    m=(px>lo)&(px<hi); d=1-py[m]; w=px[m][d>0.5*d.max()]; print('FWHM phase',w.max()-w.min(),'=',(w.max()-w.min())*P0*24,'h')

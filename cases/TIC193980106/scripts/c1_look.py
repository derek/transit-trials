import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('lc/193980106.npz'); q=np.load('qlp_193980106.npz'); TC=3575.84
fig,ax=plt.subplots(4,1,figsize=(11,11))
g=(z['q']==0)
for s in np.unique(z['s']):
    m=g&(z['s']==s); ax[0].plot(z['t'][m],z['f'][m],',')
ax[0].axvline(TC,color='r',alpha=.3); ax[0].set_title('TIC 193980106 TESS-SPOC all sectors')
m=g&(np.abs(z['t']-TC)<1.5)
def bn(t,f,w=1/48):
    b=np.arange(t.min(),t.max()+w,w); k=np.digitize(t,b); return np.array([t[k==i].mean() for i in np.unique(k)]),np.array([f[k==i].mean() for i in np.unique(k)])
ax[1].plot(z['t'][m]-TC,z['f'][m],'.',ms=2,color='.7'); ax[1].plot(*[a for a in ((lambda x:(x[0]-TC,x[1]))(bn(z['t'][m],z['f'][m])))],'o-',ms=3,label='TESS-SPOC PDCSAP')
mq=np.abs(q['t']-TC)<1.5; fq=q['f'][mq]/np.nanmedian(q['f'][mq])
ax[1].plot(q['t'][mq]-TC,fq-0.012,'.',ms=3,color='C1',label='QLP KSPSAP (offset)'); ax[1].legend(); ax[1].set_title('event, independent pipelines')
ax[2].plot(z['t'][m]-TC,z['b'][m],'g.',ms=2); ax[2].set_title('SPOC background')
ax[3].plot(z['t'][m]-TC,z['c1'][m]-np.median(z['c1'][m]),'.',ms=2,label='col'); ax[3].plot(z['t'][m]-TC,z['c2'][m]-np.median(z['c2'][m]),'.',ms=2,label='row'); ax[3].legend(); ax[3].set_ylim(-0.03,0.03); ax[3].set_title('flux-weighted centroid (pix)')
for a in ax[1:]: a.axvspan(-0.125,0.125,alpha=.1,color='r')
plt.tight_layout(); plt.savefig('c1/look.png',dpi=70)
